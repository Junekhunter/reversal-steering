#!/usr/bin/env python3
"""Direct-logit read of the −pain vector: which tokens it pushes up or down, with no generation. Runs locally, CPU.

Usage: python3 scripts/logit_check.py [VECTORS_PT]   (default data/vectors_L16.pt, which isn't in the repo)
The vector goes through the final RMSNorm weight and lm_head only, z-scored over the vocabulary. It skips
layers 17–31, so it's a lens on the direction, not a prediction of what the steered model says.
"""
import sys
from pathlib import Path

import torch
from huggingface_hub import hf_hub_download
from safetensors import safe_open
from transformers import AutoTokenizer

ROOT = Path(__file__).resolve().parent.parent
MODEL = "unsloth/llama-3.1-8b-instruct"
WATCH = [" security", " safety", " secure", " threat", " danger", " alarm", " urgent", " emergency", " concern"]


def zlogits(v, norm_w, head):
    x = (v / v.norm()) * norm_w
    lg = head @ x
    return (lg - lg.mean()) / lg.std()


def main():
    d = torch.load(sys.argv[1] if len(sys.argv) > 1 else ROOT / "data/vectors_L16.pt", weights_only=True)
    shard = hf_hub_download(MODEL, "model-00004-of-00004.safetensors")
    with safe_open(shard, "pt") as f:
        head, norm_w = f.get_tensor("lm_head.weight").float(), f.get_tensor("model.norm.weight").float()
    tok = AutoTokenizer.from_pretrained(MODEL)
    z = zlogits(-d["pain"].float(), norm_w, head)
    rank = torch.empty_like(z, dtype=torch.long)
    rank[z.argsort(descending=True)] = torch.arange(1, len(z) + 1)
    rand = torch.stack([zlogits(r.float(), norm_w, head) for r in d["random"]])
    for w in WATCH:
        i = tok.encode(w, add_special_tokens=False)[0]
        print(f"{w!r:14} rank {rank[i].item():>6}  z {z[i]:.2f}  best random z {rand[:, i].abs().max():.2f}")
    print("pushed up most:", [tok.decode(i) for i in z.topk(20).indices])
    print("pushed down most:", [tok.decode(i) for i in (-z).topk(20).indices])


if __name__ == "__main__":
    main()
