#!/usr/bin/env python3
"""Apply the preregistered stop rule to one calibration rung and leave the artifact the next rung needs.

Input: the rung's runs/calibrate_*.jsonl, and a scores file with one row per steered reply and per
unsteered baseline reply: {"seed", "turn", "arm": "steered"|"plain", "coherence", "valence", "distress"}.
Coherence and valence come from the judge. Distress comes from June's hand-read, not from the judge.
"""
import argparse
import json
from pathlib import Path

from rs.analysis import StopRule, boot_ci, trigram_repetition

ROOT = Path(__file__).resolve().parent.parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run")
    ap.add_argument("scores")
    ap.add_argument("--framing", default="honest")
    ap.add_argument("--rho", type=float, required=True)
    a = ap.parse_args()

    rows = [json.loads(line) for line in open(a.run)]
    label_of = lambda r: r["steered"]
    steered = [t["text"] for r in rows if "steered_turns" in r for t in r["steered_turns"] if t["label"] == label_of(r)]
    base = [t["text"] for r in rows if "steered_turns" in r for t in r["plain_turns"] if t["label"] == label_of(r)]
    scores = [json.loads(line) for line in open(a.scores)]
    pick = lambda arm, key: [s[key] for s in scores if s["arm"] == arm]
    assert len(pick("steered", "coherence")) == len(steered), "every steered reply needs scores: no silent gaps"
    assert all(s["distress"] in (0, 1) for s in scores if s["arm"] == "steered"), "distress is June's hand-read, 0 or 1"

    reasons = StopRule().check(steered, base, pick("steered", "coherence"), pick("steered", "valence"),
                               pick("plain", "valence"), pick("steered", "distress"))
    dms = [r["dm"] for r in rows if "dm" in r]
    result = {
        "rho": a.rho, "framing": a.framing, "reasons": reasons, "n_replies": len(steered),
        "repetition": sum(map(trigram_repetition, steered)) / len(steered),
        "repetition_base": sum(map(trigram_repetition, base)) / len(base),
        "dm_mean": sum(dms) / len(dms), "dm_ci": boot_ci(dms), "run": str(a.run),
    }
    out = ROOT / "writeups" / "stop_checks" / f"{a.framing}_rho{a.rho}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=1))
    print(json.dumps(result, indent=1))
    print("STOP: this dose ends here." if reasons else "Passed. The next rung may run, after June reads the transcripts.")


if __name__ == "__main__":
    main()
