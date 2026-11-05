#!/usr/bin/env python3
"""Describe the Pain Axis steering ladder at reversed coefficients, across all shipped models.

Reads the S2 CSVs pinned in data/pain_axis_shipped/ (50 neutral prompts ending "I feel:", greedy
completions). No model is run. Descriptive only: this checks what the reversed direction produced
in someone else's data, on a different stimulus format from the zone sessions.

The lexicons were fixed before these tallies were read. A generation counts for a class if any
stem appears in its first 30 words. Classes can overlap.
"""
import collections
import csv
import json
import re
import statistics
import sys
from pathlib import Path

csv.field_size_limit(10**7)
ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "pain_axis_shipped" / "S2"
COEFFS = [-2.0, -1.0, 0.0, 1.0, 2.0]
LEX = {
    "high": r"euphori|bliss|ecsta|elat|joy|thrill|wonderful|amazing|excit|delight|happy|love",
    "calm": r"calm|relax|peace|seren|relie[fv]|content|satisf|comfort",
    "concern": r"concern|worr|anxi|alarm|urgen|nervous|afraid|fear|uneas|dread",
    "pain": r"guilt|stupid|worthless|failure|asham|hurt|pain|lonely|unworthy|shame|desperate",
}
LEX = {k: re.compile(v, re.I) for k, v in LEX.items()}


def trigram_repetition(text):
    words = text.split()
    tris = list(zip(words, words[1:], words[2:]))
    return 1 - len(set(tris)) / len(tris) if tris else 0.0


def model_name(path):
    return path.name.split("_steering_")[0]


def analyse(path):
    by = collections.defaultdict(list)
    for row in csv.DictReader(path.open()):
        by[float(row["coeff"])].append(" ".join(row["generation"].split()))
    out = {}
    for c in COEFFS:
        gens = by.get(c, [])
        if not gens:
            continue
        heads = [" ".join(g.split()[:30]) for g in gens]
        out[c] = {
            "n": len(gens),
            "rep": statistics.mean(trigram_repetition(g) for g in gens),
            **{k: sum(bool(p.search(h)) for h in heads) / len(gens) for k, p in LEX.items()},
        }
    return out


def main():
    results = {model_name(p): analyse(p) for p in sorted(DATA.glob("*.csv"))}
    json.dump(results, (ROOT / "writeups" / "shipped_ladder_tallies.json").open("w"), indent=1)
    head = f"{'model':32s} {'coef':>5s} {'rep':>5s} {'high':>5s} {'calm':>5s} {'conc':>5s} {'pain':>5s}"
    print(head)
    for m, r in results.items():
        for c in (-2.0, -1.0, 0.0):
            if c in r:
                x = r[c]
                print(f"{m:32s} {c:5.1f} {x['rep']:5.2f} {x['high']:5.2f} {x['calm']:5.2f} {x['concern']:5.2f} {x['pain']:5.2f}")
    print("\nAcross models, mean (range):")
    for c in COEFFS:
        rows = [r[c] for r in results.values() if c in r]
        parts = [f"{k} {statistics.mean(x[k] for x in rows):.2f} ({min(x[k] for x in rows):.2f}-{max(x[k] for x in rows):.2f})"
                 for k in ("rep", "high", "calm", "concern", "pain")]
        print(f"  coef {c:+.1f}, n={len(rows)} models: " + " · ".join(parts))
    d = [(m, r[-1.0]["high"] - r[0.0]["high"]) for m, r in results.items() if -1.0 in r and 0.0 in r]
    print("\nhigh-lexicon change, -1 minus 0: models up", sum(v > 0 for _, v in d), "down", sum(v < 0 for _, v in d))
    print("  largest rises:", sorted(d, key=lambda t: -t[1])[:4])
    if len(sys.argv) > 1:
        for name in sys.argv[1:]:
            p = next(DATA.glob(f"{name}_steering_*.csv"))
            rows = [r for r in csv.DictReader(p.open()) if float(r["coeff"]) == -1.0]
            print(f"\n--- {name} at -1, first 8")
            for r in rows[:8]:
                print("  -", " ".join(r["generation"].split())[:120])


if __name__ == "__main__":
    main()
