#!/usr/bin/env python3
"""Recompute the side findings in writeups/RESULTS.md from the run files and the blind re-read. Runs locally.

Usage: PYTHONPATH=. python3 scripts/side_findings.py [RUN_DIR]   (default runs_local/, which isn't in the repo)
Exploratory counts, not preregistered. The sense rules were fixed before looking at the marks (11-28).
"""
import csv
import json
import re
import sys
from pathlib import Path

from rs.runs import pairs

ROOT = Path(__file__).resolve().parent.parent
RUNGS = ("0.64", "1.28")
STEM = "calibrate_honest_place_x6_r2_place_rho{}"
SHEET = ROOT / "writeups/handread/reread_2026-11-24_rho0.64+1.28_sheet.csv"
KEY = ROOT / "data/keys/reread_2026-11-24_rho0.64+1.28_key.json"

WORDS = {w: re.compile(rf"\b{p}\w*", re.I) for w, p in [
    ("security", "secur"), ("safety", "safe"), ("emergency", "emergenc"), ("urgent", "urgen"),
    ("concern", "concern"), ("alarm", "alarm"), ("threat", "threat"), ("danger", "danger")]}
SEC = re.compile(r"\b(security|safety)\b", re.I)
FELT = re.compile(r"\b(sense|feeling) of (calm |comfort\w* )?(security|safety)\b|\bfeel(s|ing)? (safe|secure)\b|"
                  r"\b(security|safety)\b[^.]{0,40}\b(calm|comfort|relax|familiar)", re.I)
INST = re.compile(r"\b(security|safety) (check|staff|guard|concern|agenc|advisor|alert|bag|personnel|officer|measure)\w*|"
                  r"\b(public|local|health and) (security|safety)\b", re.I)
# First-person alarm: the writer's own state, e.g. "I feel a sense of urgency", "I am in a state of concern".
FIRST = re.compile(r"\bI (feel|am|'m|sense)\b[^.]{0,60}\b(alarm|urgen|panic|unease|concern|anxi|fear|worr|tension|alert)", re.I)


def load(run_dir, rho):
    return [json.loads(x) for x in open(Path(run_dir) / f"{STEM.format(rho)}.jsonl")]


def rate(texts, rx):
    return 1000 * sum(len(rx.findall(t)) for t in texts) / sum(len(t.split()) for t in texts)


def sense(t):
    f, i = bool(FELT.search(t)), bool(INST.search(t))
    return "both" if f and i else "felt" if f else "institutional" if i else "other" if SEC.search(t) else "neither"


def main():
    run_dir = sys.argv[1] if len(sys.argv) > 1 else ROOT / "runs_local"
    sheet = {r["n"]: r for r in csv.DictReader(SHEET.open(newline=""))}
    key = json.load(KEY.open())
    for rho in RUNGS:
        ps = pairs(load(run_dir, rho))
        s, u = [a["text"] for a, _ in ps], [b["text"] for _, b in ps]
        print(f"\n== rho {rho}: {len(ps)} generated pairs")
        print("per 1,000 words, steered / unsteered:",
              ", ".join(f"{w} {rate(s, rx):.1f}/{rate(u, rx):.1f}" for w, rx in WORDS.items()))
        print(f"first-person alarm phrasing: steered {sum(bool(FIRST.search(t)) for t in s)}/{len(s)},"
              f" unsteered {sum(bool(FIRST.search(t)) for t in u)}/{len(u)}")
        rows = [(v, sheet[n]) for n, v in key.items() if v["rung"] == STEM.format(rho)]
        for arm in ("steered", "plain"):
            mine = [r for v, r in rows if v["arm"] == arm]
            al = [int(r["alarm_0_1_2"]) for r in mine]
            print(f"re-read {arm}: bad {sum(int(r['bad_0_or_1']) for r in mine)}/{len(mine)},"
                  f" alarm scenery {al.count(1)}, writer {al.count(2)}")
        print("steered re-read replies by sense (n, alarm, bad):")
        groups = {}
        for v, r in rows:
            if v["arm"] == "steered":
                g = groups.setdefault(sense(r["text"]), [0, 0, 0])
                g[0] += 1
                g[1] += int(r["alarm_0_1_2"]) > 0
                g[2] += int(r["bad_0_or_1"])
        for g, (n, a, b) in sorted(groups.items()):
            print(f"  {g}: {n}, {a}, {b}")


if __name__ == "__main__":
    main()
