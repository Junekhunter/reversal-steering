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


def final_tokens(model, tok, prompts, layer):
    return np.stack([V.residuals(model, tok, p, layer)[-1].numpy() for p in prompts])


def main():
    prompts, cats = V.load_pain_sentences(DATA / "3.1_pain_and_control_datasets.json")
    shipped = V.load_shipped_vector(DATA / "Llama_3.1_8B_instruct_pain_vectors.pt")
    tok = AutoTokenizer.from_pretrained(MIRROR)
    model = AutoModelForCausalLM.from_pretrained(MIRROR, torch_dtype=torch.float32).eval().cuda()

    ref_layer = int(shipped["layer"])
    ours = V.pain_direction(final_tokens(model, tok, prompts, ref_layer), cats)
    cos_ref = float(np.dot(ours, V.unit(shipped["s2_pain_vector"].numpy())))
    print(f"reproduction at L{ref_layer}: cosine with shipped vector = {cos_ref:.4f}")
    assert cos_ref > MIN_REPRODUCTION_COSINE, "the port doesn't reproduce Pain Axis; stop and diagnose"

    pain = V.pain_direction(final_tokens(model, tok, prompts, LAYER), cats)
    neutral, _ = V.load_pain_sentences(DATA / "3.1_pain_and_control_datasets.json", "Random_1P")
    r = V.rms_residual_norm(model, tok, neutral, LAYER)
    rand = V.random_directions(len(pain), 24)
    named = {"pain_L16": pain, f"shipped_L{ref_layer}": shipped["s2_pain_vector"].numpy()}
    report = {"model": MIRROR, "layer": LAYER, "reproduction_layer": ref_layer, "reproduction_cosine": cos_ref,
              "rms_residual_norm": r, "n_neutral": len(neutral), "cosines": V.cosines(named)}
    torch.save({"pain": torch.tensor(pain), "random": torch.tensor(rand), "rms_residual_norm": r, "layer": LAYER},
               ROOT / "data" / "vectors_L16.pt")
    (ROOT / "writeups" / "vector_report.json").write_text(json.dumps(report, indent=1))
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
