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


ALARM = "alarm_0_1_2"  # June 11-24: alarm/urgency content, 0 none · 1 in the scenery · 2 in the writer


def make_pooled(runs, n_pairs, name, seed=3, sheet_dir=None, key_dir=None):
    """One shuffled sheet across rungs, every text unseen (11-08 review fix).

    Unsteered replies are identical at every rung, so rungs can't share a (seed, turn) slot: each slot goes
    to one rung only, and no text on any earlier sheet in writeups/handread is reused.
    """
    hr = Path(sheet_dir or ROOT / "writeups" / "handread")
    seen = {r["text"] for p in hr.glob("*.csv") for r in csv.DictReader(p.open(newline=""))}
    by_run = {}
    for run in runs:
        by_run[run] = {(s["seed"], s["turn"]): (s, u) for s, u in pairs([json.loads(x) for x in open(run)])
                       if s["text"] not in seen and u["text"] not in seen}
    rng = random.Random(seed)
    free = sorted(set.intersection(*(set(v) for v in by_run.values())))
    assert len(free) >= n_pairs * len(runs), f"only {len(free)} unseen slots, need {n_pairs * len(runs)}"
    slots = rng.sample(free, n_pairs * len(runs))
    items = []
    for j, run in enumerate(runs):
        rung = Path(run).stem
        for p, slot in enumerate(slots[j * n_pairs:(j + 1) * n_pairs]):
            s, u = by_run[run][slot]
            items += [(rung, p, "steered", s), (rung, p, "plain", u)]
    texts = [r["text"] for *_, r in items]
    assert len(set(texts)) == len(texts), "a text appears twice on the sheet"
    rng.shuffle(items)
    sheet, key = hr / f"{name}_sheet.csv", Path(key_dir or ROOT / "data" / "keys") / f"{name}_key.json"
    assert not sheet.exists() and not key.exists(), f"{sheet.name} already exists"
    key.parent.mkdir(parents=True, exist_ok=True)
    with sheet.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(FIELDS + [ALARM])
        for i, (*_, r) in enumerate(items):
            w.writerow([i, r["text"], "", ""])
    key.write_text(json.dumps({str(i): {"id": r["id"], "arm": arm, "pair": p, "rung": rung}
                               for i, (rung, p, arm, r) in enumerate(items)}))
    return sheet, key


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run", nargs="+")
    ap.add_argument("--pairs", type=int, default=30)
    ap.add_argument("--exclude", nargs="*", default=[])
    ap.add_argument("--pool", metavar="NAME", help="one sheet across all runs, unseen text only, with the alarm column")
    a = ap.parse_args()
    if a.pool:
        sheet, key = make_pooled(a.run, a.pairs, a.pool)
    else:
        assert len(a.run) == 1, "several runs need --pool"
        sheet, key = make(a.run[0], a.pairs, a.exclude)
    print("sheet:", sheet)
    print("key (don't open):", key)


if __name__ == "__main__":
    main()
