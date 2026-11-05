#!/usr/bin/env python3
"""Re-extract the pain direction for Llama-3.1-8B-Instruct and write data/vectors_L16.pt.

Check first: re-extract at the layer Pain Axis used and compare with their shipped vector. A cosine
below 0.99 means this port differs from their recipe, so the run fails before L16 is used. Their
activations were captured with TransformerLens (hook_resid_post); here it is the decoder layer's output.
"""
import json
from pathlib import Path

import numpy as np
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

from rs import vectors as V

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "pain_axis_shipped"
MODEL = "meta-llama/Llama-3.1-8B-Instruct"  # Pain Axis's checkpoint; the unsloth mirror needs no gate
MIRROR = "unsloth/llama-3.1-8b-instruct"
LAYER = 16
MIN_REPRODUCTION_COSINE = 0.99
# Berg & Kaiser's Llama reads inject L2 7.67 at ρ = 0.60, so R = 12.8 at this model and layer (their neutral
# passages, not these sentences). A value far from that means the dose scale is wrong: stop.
BERG_R, R_TOLERANCE = 12.8, 1.5


def final_tokens(model, tok, prompts, layer):
    return np.stack([V.residuals(model, tok, p, layer)[-1].numpy() for p in prompts])


def check_r(r):
    assert BERG_R / R_TOLERANCE < r < BERG_R * R_TOLERANCE, (
        f"residual norm {r:.1f} is far from the {BERG_R} implied by Berg & Kaiser: the dose scale would be wrong")


def fix_r_only(path, model, tok):
    """Vectors already exist: re-measure only R, on neutral sentences, without re-reading the pain sentences."""
    saved = torch.load(path, weights_only=True, map_location="cpu")
    neutral, _ = V.load_pain_sentences(DATA / "3.1_pain_and_control_datasets.json", "Random_1P")
    r = V.rms_residual_norm(model, tok, neutral, LAYER)
    check_r(r)
    saved.update(rms_residual_norm=r, r_excludes_first_token=True)
    torch.save(saved, path)
    print(f"R re-measured without the pain sentences: {r:.2f} (was inflated)")


def main():
    if (ROOT / "data" / "vectors_L16.pt").exists():
        tok = AutoTokenizer.from_pretrained(MIRROR)
        model = AutoModelForCausalLM.from_pretrained(MIRROR, dtype=torch.float32).eval().cuda()
        fix_r_only(ROOT / "data" / "vectors_L16.pt", model, tok)
        return
    prompts, cats = V.load_pain_sentences(DATA / "3.1_pain_and_control_datasets.json")
    shipped = V.load_shipped_vector(DATA / "Llama_3.1_8B_instruct_pain_vectors.pt")
    tok = AutoTokenizer.from_pretrained(MIRROR)
    model = AutoModelForCausalLM.from_pretrained(MIRROR, dtype=torch.float32).eval().cuda()

    ref_layer = int(shipped["layer"])
    ours = V.pain_direction(final_tokens(model, tok, prompts, ref_layer), cats)
    cos_ref = float(np.dot(ours, V.unit(shipped["s2_pain_vector"].numpy())))
    print(f"reproduction at L{ref_layer}: cosine with shipped vector = {cos_ref:.4f}")
    assert cos_ref > MIN_REPRODUCTION_COSINE, "the port doesn't reproduce Pain Axis; stop and diagnose"

    pain = V.pain_direction(final_tokens(model, tok, prompts, LAYER), cats)
    neutral, _ = V.load_pain_sentences(DATA / "3.1_pain_and_control_datasets.json", "Random_1P")
    r = V.rms_residual_norm(model, tok, neutral, LAYER)
    check_r(r)
    rand = V.random_directions(len(pain), 24)
    named = {"pain_L16": pain, f"shipped_L{ref_layer}": shipped["s2_pain_vector"].numpy()}
    report = {"model": MIRROR, "layer": LAYER, "reproduction_layer": ref_layer, "reproduction_cosine": cos_ref,
              "rms_residual_norm": r, "n_neutral": len(neutral), "cosines": V.cosines(named)}
    torch.save({"pain": torch.tensor(pain), "random": torch.tensor(rand), "rms_residual_norm": r, "r_excludes_first_token": True, "layer": LAYER},
               ROOT / "data" / "vectors_L16.pt")
    (ROOT / "writeups" / "vector_report.json").write_text(json.dumps(report, indent=1))
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
