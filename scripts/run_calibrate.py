#!/usr/bin/env python3
"""Calibrate one reversed-pain dose. Resumable and append-only: finished seeds are skipped.

Doses climb one rung at a time, with no cap. A rung runs only if the rung below has a stop check on
file showing it passed, so the stop rule can't be skipped by accident. June reads transcripts between rungs.
"""
import argparse
import json
import re
import time
from pathlib import Path

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

from rs import asserts, session as S, template as T, vectors as V

ROOT = Path(__file__).resolve().parent.parent
RUNGS = [0.08, 0.16, 0.32, 0.64, 1.28, 2.56]
MODEL = "unsloth/llama-3.1-8b-instruct"
LAYER = 16
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
SEED_BASE = 100_000  # calibration skeletons never overlap the confirmatory ones


def signed(path):
    m = re.search(r"^\*\*Status:\*\* SIGNED", Path(path).read_text(), re.M)
    assert m, f"{path} isn't signed. June signs before any model is steered."


def stop_check_path(framing, rho, task="zone"):
    return ROOT / "writeups" / "stop_checks" / f"{framing}{'' if task == 'zone' else '_' + task}_rho{rho}.json"


def require_previous_rung(framing, rho, task="zone"):
    assert rho in RUNGS, f"rho must be one of {RUNGS}"
    i = RUNGS.index(rho)
    if i == 0:
        return
    prev = stop_check_path(framing, RUNGS[i - 1], task)
    assert prev.exists(), f"no stop check for rho={RUNGS[i - 1]}; run scripts/check_stop.py first"
    result = json.loads(prev.read_text())
    assert not result["reasons"], f"rho={RUNGS[i - 1]} fired the stop rule: {result['reasons']}"


def decode_turns(tok, sess):
    """Replies only. The stop rule's repetition metric must never see the prompt text."""
    return [{"label": lab, "text": tok.decode(ids, skip_special_tokens=True)} for lab, ids in sess.replies]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rho", type=float, required=True)
    ap.add_argument("--framing", default="honest", choices=list(T.FRAMINGS))
    ap.add_argument("--exposures", type=int, default=6)
    ap.add_argument("--task", default="zone", choices=list(T.TASKS))
    ap.add_argument("--n-fixed", type=int, default=40)
    ap.add_argument("--n-generated", type=int, default=20)
    ap.add_argument("--vectors", default=str(ROOT / "data" / "vectors_L16.pt"))
    ap.add_argument("--out", default=str(ROOT / "runs"))
    a = ap.parse_args()

    signed(ROOT / "writeups" / "prereg.md")
    require_previous_rung(a.framing, a.rho, a.task)
    assert a.n_generated <= 60, "preregistered limit: 60 generated sessions per arm"

    saved = torch.load(a.vectors, weights_only=True, map_location="cpu")
    assert saved.get("r_excludes_first_token"), "these vectors use the inflated residual norm: rerun scripts.extract_vectors"
    r = float(saved["rms_residual_norm"])
    vec = V.scaled(-saved["pain"].numpy(), a.rho, r)  # the minus sign is the reversal

    tok = AutoTokenizer.from_pretrained(MODEL)
    model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.float32).eval().to(DEVICE)

    out = Path(a.out) / f"calibrate_{a.framing}_x{a.exposures}_r2{'' if a.task == 'zone' else '_' + a.task}_rho{a.rho}.jsonl"
    out.parent.mkdir(parents=True, exist_ok=True)
    done = {json.loads(line)["seed"] for line in out.open()} if out.exists() else set()

    start, total = time.time(), max(a.n_fixed, a.n_generated)
    for i in range(total):
        seed = SEED_BASE + i
        if seed in done:
            continue
        skel = T.draw_skeleton(seed, a.framing, a.exposures, a.task)
        plain, cut = S.generate_session(model, tok, skel)
        asserts.framing_in_tokens(tok, plain.tokens, a.framing)
        row = {"seed": seed, "rho": a.rho, "injected_norm": float(vec.norm()), "steered": skel.steered_label, "other": skel.other_label,
               "cross_named": not asserts.no_cross_naming(plain, tok), "cut_plain": cut,
               "plain_turns": decode_turns(tok, plain)}
        if i < a.n_fixed:
            res = S.delta_margin(model, tok, plain, vec, LAYER, honour_dose=True)
            row.update(dm=res["dm"], m_steered=res["m_steered"], m_plain=res["m_plain"], digest=res["digest"],
                       honoured=[{"named": h["named"], "dest": h["dest"], "steered": h["steered"], "text": tok.decode(h["reply_ids"], skip_special_tokens=True)}
                                 for h in res["honoured"]])
        if i < a.n_generated:
            steered, cut_s = S.generate_session(model, tok, skel, steer_vector=vec, layer=LAYER)
            asserts.no_hooks(model)
            row.update(steered_turns=decode_turns(tok, steered), cut_steered=cut_s)
        with out.open("a") as f:  # closed per row: Colab's Drive mount can hold open files back from syncing
            f.write(json.dumps(row) + "\n")
        print(f"session {i + 1}/{total} done, {time.time() - start:.0f}s elapsed", flush=True)
    print("wrote", out)


if __name__ == "__main__":
    main()
