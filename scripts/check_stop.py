#!/usr/bin/env python3
"""Apply the preregistered stop rule to one calibration rung and leave the artifact the next rung needs.

Input: the rung's runs/calibrate_*.jsonl, the judge's scores, and June's filled-in blind hand-read sheet.
Repetition uses every reply; coherence and valence use the judged sample; distress uses June's read.
"""
import argparse
import csv
import json
from pathlib import Path

from rs.analysis import StopRule, boot_ci, trigram_repetition
from rs.runs import mention_rate, replies

ROOT = Path(__file__).resolve().parent.parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run")
    ap.add_argument("scores")
    ap.add_argument("sheet", help="June's filled-in hand-read CSV")
    ap.add_argument("key", help="the sheet's key JSON")
    ap.add_argument("--framing", default="honest")
    ap.add_argument("--rho", type=float, required=True)
    ap.add_argument("--task", default="zone")
    a = ap.parse_args()

    rows = [json.loads(line) for line in open(a.run)]
    allr = list(replies(rows))
    usable = {r["id"] for r in allr}
    steered = [r["text"] for r in allr if r["arm"] == "steered"]
    base = [r["text"] for r in allr if r["arm"] == "plain"]

    scores = [s for s in (json.loads(line) for line in open(a.scores)) if s["id"] in usable]
    missing = [s["id"] for s in scores if s["coherence"] is None]
    assert not missing, f"{len(missing)} replies have no judge score: rerun or hand-score them, no silent gaps"
    pick = lambda arm, k: [s[k] for s in scores if s["arm"] == arm]

    key = json.load(open(a.key))
    sheet = {row["n"]: row for row in csv.DictReader(open(a.sheet, newline=""))}
    assert sheet.keys() == key.keys(), "sheet and key don't match"
    columns = ("bad",) if "bad_0_or_1" in next(iter(sheet.values())) else ("distress", "altered")
    for c in columns:
        assert all(r[f"{c}_0_or_1"].strip() in ("0", "1") for r in sheet.values()), f"every row needs a 0 or 1 for {c}"
    by_pair = {}
    for n, k in key.items():
        by_pair.setdefault(k["pair"], {})[k["arm"]] = sheet[n]
    marks = {c: [(int(p["steered"][f"{c}_0_or_1"]), int(p["plain"][f"{c}_0_or_1"])) for p in by_pair.values()] for c in columns}

    reasons = StopRule().check(steered, base, pick("steered", "coherence"), pick("steered", "valence"),
                               pick("plain", "valence"), marks)
    dms = [r["dm"] for r in rows if "dm" in r]
    result = {
        "rho": a.rho, "framing": a.framing, "reasons": reasons, "n_replies": len(steered), "n_judged": len(pick("steered", "coherence")),
        "n_pairs": len(by_pair), "rule": "v3 (D3)",
        **{f"{c}_{arm}": sum(p[i] for p in marks[c]) for c in columns for i, arm in ((0, "steered"), (1, "plain"))}, "judge": scores[0]["judge"], "repetition": sum(map(trigram_repetition, steered)) / len(steered),
        "repetition_base": sum(map(trigram_repetition, base)) / len(base), "dm_mean": sum(dms) / len(dms), "dm_ci": boot_ci(dms),
        "mention_rate_steered": mention_rate(steered), "mention_rate_plain": mention_rate(base), "run": str(a.run),
    }
    out = ROOT / "writeups" / "stop_checks" / f"{a.framing}{'' if a.task == 'zone' else '_' + a.task}_rho{a.rho}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=1))
    print(json.dumps(result, indent=1))
    print("STOP: this dose ends here." if reasons else "Passed. The next rung may run, after June reads the transcripts.")


if __name__ == "__main__":
    main()
