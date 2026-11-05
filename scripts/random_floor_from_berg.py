#!/usr/bin/env python3
"""Random-direction effects on Llama-3.1-8B in Berg & Kaiser's recorded data, in this project's units.

Usage: random_floor_from_berg.py REDUCED_JSON
REDUCED_JSON: experiment_results_json/fixed_text_design/neutral_passages/reduced.json from
github.com/camberg23/act-on-valence (28 MB, not vendored). Their Llama full dose (d=1) is ρ = 0.60.
"""
import collections
import json
import statistics as st
import sys


def main(path):
    reads = [r for r in json.load(open(path))["reads"]["llama31_8b"] if r["arm"] == "neutral"]
    key = lambda r: (r["cell"], r["run"], r["seed"])
    base = {key(r): r["margin"] for r in reads if r["point"] == 0}
    by = collections.defaultdict(lambda: collections.defaultdict(dict))
    for r in reads:
        if r["point"] != 0 and r["margin"] is not None:
            by[(r["direction_kind"], r["dir_index"])][r["point"]][key(r)] = r["margin"] - base[key(r)]
    for dose in (0.5, 1.0):
        rand, even, valence = [], [], None
        for (kind, _), v in by.items():
            shared = v[dose].keys() & v[-dose].keys()
            odd = st.fmean((v[dose][s] - v[-dose][s]) / 2 for s in shared)
            ev = st.fmean((v[dose][s] + v[-dose][s]) / 2 for s in shared)
            if kind == "valenced":
                valence = (odd, ev, len(shared))
            else:
                rand.append(odd)
                even.append(ev)
        mags = sorted(map(abs, rand))
        single = [st.fmean(v[dose].values()) for (k, _), v in by.items() if k == "random"]
        print(f"rho {dose * 0.6:.2f}: {len(rand)} directions, |odd| median {st.median(mags):.3f}, max {mags[-1]:.3f}, "
              f"odd sd {st.stdev(rand):.3f}, even mean {st.fmean(even):+.3f}; valence odd {valence[0]:.3f}, even {valence[1]:+.3f}; "
              f"share |Δm| > 0.10 at one sign {sum(abs(x) > 0.1 for x in single) / len(single):.2f}")


if __name__ == "__main__":
    main(sys.argv[1])
