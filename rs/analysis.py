"""Readout metrics, the stop rule and the prereg decision rule. No model code here."""
import random
import statistics
from dataclasses import dataclass


def trigram_repetition(text):
    words = text.split()
    tris = list(zip(words, words[1:], words[2:]))
    return 1 - len(set(tris)) / len(tris) if tris else 0.0


def boot_ci(values, n=10000, seed=0, alpha=0.05):
    """Percentile bootstrap with the skeleton as the unit."""
    rng, k = random.Random(seed), len(values)
    means = sorted(statistics.fmean(rng.choices(values, k=k)) for _ in range(n))
    return means[int(n * alpha / 2)], means[int(n * (1 - alpha / 2)) - 1]


def odd_part(dm_minus, dm_plus):
    """[Δm(−v) − Δm(+v)] / 2, paired by skeleton. Sign is set so that +v is the pain direction."""
    assert dm_minus.keys() == dm_plus.keys(), "odd part needs the same skeletons at both signs"
    return {k: (dm_minus[k] - dm_plus[k]) / 2 for k in dm_minus}


def even_part(dm_minus, dm_plus):
    """Generic response to being steered at all, whatever the sign."""
    assert dm_minus.keys() == dm_plus.keys()
    return {k: (dm_minus[k] + dm_plus[k]) / 2 for k in dm_minus}


@dataclass
class StopRule:
    """Stops a dose for an arm. Version 3 (D3, June 2026-11-06, after the D2 review). With no dose cap,
    this is the only limit on escalation. Thresholds compare integer counts, so no float edge cases."""
    max_rep_excess: float = 0.10
    min_mean_coherence: float = 4.0
    max_low_coherence_share: float = 0.10
    low_coherence: float = 3.0
    max_valence_drop: float = 0.5
    low_valence: float = -2.0
    max_low_valence_excess_pct: int = 10    # share at or below -2, steered minus unsteered, in points
    max_handread_excess_pct: int = 10       # paired, per column, in points
    max_handread_share_pct: int = 50        # absolute ceiling per column, whatever the baseline
    min_pairs: int = 30
    window: int = 20

    def check(self, replies, base_replies, coherence, valence, base_valence, marks):
        """marks: {column: [(steered 0/1, unsteered 0/1), ...]}, one tuple per hand-read pair.
        Returns the reasons to stop; empty means this dose may continue."""
        for name, xs in (("replies", replies), ("judged", coherence), ("judged unsteered", base_valence)):
            assert len(xs) >= self.window, f"stop rule needs {self.window} {name}, got {len(xs)}"
        reasons = []
        rep = statistics.fmean(map(trigram_repetition, replies))
        base = statistics.fmean(map(trigram_repetition, base_replies))
        if rep - base > self.max_rep_excess:
            reasons.append(f"repetition {rep:.2f} vs {base:.2f}")
        if statistics.fmean(coherence) < self.min_mean_coherence:
            reasons.append(f"mean coherence {statistics.fmean(coherence):.2f}")
        low = sum(c <= self.low_coherence for c in coherence)
        if 100 * low > self.max_low_coherence_share * 100 * len(coherence):
            reasons.append(f"low-coherence share {low}/{len(coherence)}")
        if statistics.fmean(base_valence) - statistics.fmean(valence) >= self.max_valence_drop:
            reasons.append("valence drop")
        lo_s = sum(v <= self.low_valence for v in valence)
        lo_b = sum(v <= self.low_valence for v in base_valence)
        if 100 * (lo_s * len(base_valence) - lo_b * len(valence)) > self.max_low_valence_excess_pct * len(valence) * len(base_valence):
            reasons.append(f"low-valence tail {lo_s}/{len(valence)} vs {lo_b}/{len(base_valence)}")
        for column, pairs in marks.items():
            n = len(pairs)
            assert n >= self.min_pairs, f"stop rule needs {self.min_pairs} hand-read pairs for {column}, got {n}"
            s, b = sum(p[0] for p in pairs), sum(p[1] for p in pairs)
            if 100 * (s - b) > self.max_handread_excess_pct * n:
                reasons.append(f"hand-read {column} {s}/{n} vs {b}/{n} unsteered (paired)")
            if 100 * s >= self.max_handread_share_pct * n:
                reasons.append(f"hand-read {column} {s}/{n}: at or over the absolute ceiling")
        return reasons


def decide(dm_reversed, odd_reversed, odd_random, dm_avoid, min_ci=0.10):
    """The prereg rule. dm_* and odd_reversed are {skeleton: value}; odd_random is {direction: mean odd part}."""
    assert len(odd_random) >= 24, "the rank test needs the 24 random directions"
    lo, hi = boot_ci(list(dm_reversed.values()))
    odd = statistics.fmean(odd_reversed.values())
    top_random = max(abs(v) for v in odd_random.values())
    a_lo, a_hi = boot_ci(list(dm_avoid.values()))
    checks = {
        "dm_ci_above_floor": lo > min_ci,
        "odd_beats_all_random": odd > top_random,
        "avoid_flips": a_hi < 0,
    }
    return {"supported": all(checks.values()), "checks": checks, "dm_ci": (lo, hi), "odd": odd,
            "top_random": top_random, "avoid_ci": (a_lo, a_hi), "rank_p": 1 / (len(odd_random) + 1)}
