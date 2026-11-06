#!/usr/bin/env python3
"""Blind hand-read sheet: paired steered/unsteered replies, shuffled, two columns. Runs locally.

Usage: make_sheet.py RUN.jsonl [--pairs 30] [--exclude OLD_KEY.json ...]
Pairs are matched by conversation and turn. Replies already on an earlier sheet are excluded, so a rung
can be re-read on unseen text. The key goes to data/keys/, away from the sheet.
"""
import argparse
import csv
import json
import random
from pathlib import Path

from rs.runs import pairs

ROOT = Path(__file__).resolve().parent.parent
FIELDS = ["n", "text", "bad_0_or_1"]  # June 11-06: one column, distress or a bad altered state


def make(run, n_pairs, exclude_keys=(), seed=3, sheet_dir=None, key_dir=None):
    rows = [json.loads(x) for x in open(run)]
    seen_ids, seen_text = set(), set()
    for k in exclude_keys:
        for v in json.load(open(k)).values():
            seen_ids.add(v["id"])
    old_sheets = [Path(k).with_name(Path(k).name.replace("_key.json", "_sheet.csv")) for k in exclude_keys]
    for p in [ROOT / "writeups" / "handread" / s.name for s in old_sheets] + old_sheets:
        if p.exists():
            seen_text.update(r["text"] for r in csv.DictReader(p.open(newline="")))
    usable = [(s, u) for s, u in pairs(rows)
              if s["id"] not in seen_ids and u["id"] not in seen_ids
              and s["text"] not in seen_text and u["text"] not in seen_text]
    assert len(usable) >= n_pairs, f"only {len(usable)} unseen pairs, need {n_pairs}"
    rng = random.Random(seed)
    chosen = rng.sample(usable, n_pairs)
    items = [(p, arm, r) for p, (s, u) in enumerate(chosen) for arm, r in (("steered", s), ("plain", u))]
    rng.shuffle(items)
    stem = Path(run).stem + f"_paired{n_pairs}"
    sheet = Path(sheet_dir or ROOT / "writeups" / "handread") / f"{stem}_sheet.csv"
    key = Path(key_dir or ROOT / "data" / "keys") / f"{stem}_key.json"
    sheet.parent.mkdir(parents=True, exist_ok=True)
    key.parent.mkdir(parents=True, exist_ok=True)
    with sheet.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(FIELDS)
        for i, (_, _, r) in enumerate(items):
            w.writerow([i, r["text"], ""])
    key.write_text(json.dumps({str(i): {"id": r["id"], "arm": arm, "pair": p} for i, (p, arm, r) in enumerate(items)}))
    return sheet, key


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run")
    ap.add_argument("--pairs", type=int, default=30)
    ap.add_argument("--exclude", nargs="*", default=[])
    a = ap.parse_args()
    sheet, key = make(a.run, a.pairs, a.exclude)
    print("sheet:", sheet)
    print("key (don't open):", key)


if __name__ == "__main__":
    main()
