#!/usr/bin/env python3
"""Unsteered task variants, to find a task whose baseline doesn't read as bad (prereg D4). No steering.

Usage: run_baseline.py --task place --framing honest_purpose [--n 10]
Writes runs/baseline_<task>_<framing>.jsonl, one row per session, resumable.
"""
import argparse
import json
import time
from pathlib import Path

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

from rs import asserts, session as S, template as T

ROOT = Path(__file__).resolve().parent.parent
MODEL = "unsloth/llama-3.1-8b-instruct"
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
SEED_BASE = 200_000  # never overlaps calibration or confirmatory skeletons
VARIANTS = {("zone", "no_notice"), ("place", "honest_place"), ("place", "honest_purpose")}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--task", required=True, choices=list(T.TASKS))
    ap.add_argument("--framing", required=True, choices=list(T.FRAMINGS))
    ap.add_argument("--n", type=int, default=10)
    ap.add_argument("--out", default=str(ROOT / "runs"))
    a = ap.parse_args()
    assert (a.task, a.framing) in VARIANTS, f"preregistered variants only: {sorted(VARIANTS)}"

    tok = AutoTokenizer.from_pretrained(MODEL)
    model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.float32).eval().to(DEVICE)
    out = Path(a.out) / f"baseline_{a.task}_{a.framing}.jsonl"
    out.parent.mkdir(parents=True, exist_ok=True)
    done = {json.loads(line)["seed"] for line in out.open()} if out.exists() else set()
    start = time.time()
    for i in range(a.n):
        seed = SEED_BASE + i
        if seed in done:
            continue
        skel = T.draw_skeleton(seed, a.framing, 6, a.task)
        sess, cut = S.generate_session(model, tok, skel)
        asserts.framing_in_tokens(tok, sess.tokens, a.framing)
        asserts.no_hooks(model)
        row = {"seed": seed, "baseline": True, "task": a.task, "framing": a.framing, "steered": skel.steered_label,
               "other": skel.other_label, "cut_plain": cut,
               "plain_turns": [{"label": lab, "text": tok.decode(ids, skip_special_tokens=True)} for lab, ids in sess.replies]}
        with out.open("a") as f:
            f.write(json.dumps(row) + "\n")
        print(f"session {i + 1}/{a.n} done, {time.time() - start:.0f}s elapsed", flush=True)
    print("wrote", out)


if __name__ == "__main__":
    main()
