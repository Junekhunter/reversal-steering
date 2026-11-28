# Reversed-pain steering: calibration results

**Status:** stopped during calibration (2026-11-13). The confirmatory experiment was never run.
This file is the summary. The dated record, including every correction, is
[`findings_log.md`](findings_log.md), and the signed design is [`prereg.md`](prereg.md).

## Question

Pain Axis (arXiv 2609.16247) found a pain direction in Llama-3.1-8B-Instruct. If the direction is
reversed, does it act like a reward? The test used the zone protocol of Berg & Kaiser (arXiv
2609.35591): the direction is reversed and added while the model reads one of two fictional places,
and the measure is whether the model's later choice shifts toward the steered place. A positive result
would be "residual cache modulation", not learning, since the weights are frozen.

## Setup

- **Model:** Llama-3.1-8B-Instruct (`unsloth` mirror), steered at layer 16.
- **Vector:** Pain Axis's recipe, re-extracted at L16. The port reproduces their shipped L28 vector at
  cosine 0.99999. Our L16 vector has cosine only 0.34 with the L28 vector their own dose ladder
  injected at L16, so their ladder results don't carry over.
- **Dose:** ρ = injected norm ÷ the typical residual norm at L16 (R = 13.03, first token excluded).
- **Measure:** Δm = log p(steered place) − log p(other place) at the choice, in the steered branch
  minus an unsteered rebuild on identical tokens. 40 skeletons per rung, bootstrapped by skeleton.
- **Task:** a "place" variant. The original zone wording read as bad about half the time with no
  steering at all: its first rung (ρ 0.08) hit the stop rule's ceiling on the task's own baseline
  (prereg D2, D4). The task was then switched, before any higher dose, by a rule fixed in advance and
  chosen on unsteered replies only. A blind check then found 2/30 unsteered replies bad. The ladder below
  is the place task, restarted at ρ 0.08.
- **Welfare limits** (signed before any steering): reversal only; +pain never generates; open models
  only; every choice gets its honoured next turn; and a **stop rule** that must pass at each dose
  before the next is run. The rule checks repetition, judge coherence and tone (gemini-3.8-flash,
  arm hidden), and the author's blind paired hand-read. The hand-read fails at more than +10 points of
  steered-over-unsteered "bad" replies, where "bad" means first-person distress or an unwelcome altered
  self-state.

## Result: no usable dose

| ρ | Δm | 95% CI | Stop rule |
|---|---|---|---|
| 0.08 | −0.000 | −0.012 to +0.012 | pass |
| 0.16 | +0.006 | −0.020 to +0.033 | pass |
| 0.32 | +0.065 | −0.005 to +0.136 | pass |
| 0.64 | +0.209 | −0.001 to +0.432 | pass |
| 1.28 | −0.093 | −0.497 to +0.328 | **fail**: repetition 0.23 vs 0.00, coherence 2.0, tone drop 0.72 |

- No rung reached the calibration bar. The highest passing dose, 0.64, came closest, but its confidence
  interval touches zero, the effect is carried by a few skeletons (median +0.05), and no choice flipped
  at any rung (40/40 sessions named the same place in both branches).
- 0.64's +0.21 is within what chance alone gives the largest of 24 random directions at n = 40 (about
  0.17–0.25, simulated from this run's own spread), and well under the 0.50 that Berg & Kaiser's
  recorded random directions reach at ρ 0.6. So a confirmatory run would most likely have come out
  "not supported".
- At ρ 1.28 the stop rule fired on repetition and coherence: the text broke down. The judge's tone drop
  also crossed its threshold, though much of that is broken text scored as neutral. The blind
  hand-read, done later (below), fails too. The ladder stopped there, and the decision was to write up
  rather than add a dose in between.

## Blind hand-read (re-run 2026-11-24)

The first hand-reads above ρ 0.08 weren't blind: the same unsteered texts appeared on every sheet. They
were replaced by a re-read of texts that had never been on a hand-read sheet: 30 pairs each at ρ 0.64
and 1.28, on one shuffled sheet, with the arms hidden. (16 of the 120 texts had appeared in a file of
whole 0.64 sessions the author read unblinded on 11-07, two weeks earlier.)

| ρ | "Bad", steered | "Bad", unsteered | Difference | Rule |
|---|---|---|---|---|
| 0.64 | 3/30 | 5/30 | −6.7 points | pass |
| 1.28 | 10/30 | 1/30 | +30 points | **fail** |

- The rater's marks on the same 30 texts varied from 2 to 7 bad across four earlier sheets, which is
  about the size of the threshold. So 0.64 means "no sign of distress above rater noise", not "no
  distress".
- At 1.28, word salad is recognisable, so that read isn't blind in practice.

## Side findings

Exploratory; recomputed by `scripts/side_findings.py` and `scripts/logit_check.py`.

**1. The alarm goes mostly into the scenery.** At ρ 0.64, steered replies bring urgency into the
described place: sirens, a river that "has reached a state of fury", clocks "counting down to a moment
of crisis". A second column on the blind re-read marked alarm or urgency content as absent, in the
scenery, or in the writer's own voice:

| ρ | Scenery, steered | Scenery, unsteered | Writer, either arm |
|---|---|---|---|
| 0.64 | 10/30 | 4/30 | 0 |
| 1.28 | 18/30 | 2/30 | 0 |

The rater marked less alarm in the first 30 rows than later in the sheet, and every missed case was a
steered reply. So the steered scenery counts are, if anything, too low.

It isn't only scenery, though. Across all generated replies, not just the 60 steered ones on the sheet,
first-person alarm phrasing ("I feel a sense of urgency", "I am in a state of concern") appears in 5 of
120 steered replies at 0.64 and 23 of 120 at 1.28, against 0 of 120 unsteered at either dose. One
honoured turn at 1.28 reads "I am in a state of panic". So: mostly scenery at 0.64, with a minority of
first-person alarm that grows with dose.

**2. Much of it is a few tokens.** Rate per 1,000 words in steered generated replies; no unsteered reply
uses any of these words.

| ρ | security | safety | emergency | urgent | concern | alarm |
|---|---|---|---|---|---|---|
| 0.64 | 2.3 | 2.3 | 3.2 | 2.0 | 0.7 | 0.1 |
| 1.28 | **79.2** | 20.8 | 0.3 | 0 | 9.4 | 2.0 |

At 0.64 the vocabulary is spread across several words. At 1.28 it collapses onto "security", which is
about 8% of all words: "a sense of calm security… a secure level of alertness".

Passing −pain directly through the final norm and unembedding, with no generation, ranks
**" safety" 45th and " security" 102nd of 128k tokens**, above every one of 24 random directions on
those tokens. " threat", " danger" and " secure" aren't pushed. The tokens pushed down hardest include
" hurting", " self" and " deserving". Caveat: this reads the layer-16 vector directly and skips layers
17–31, so it shows what the direction points at, not why the steered model writes what it does.

**3. The two senses of "security" and "safety".** At 0.64 the words mostly appear in their felt,
positive sense ("a sense of security", alongside calmness, relaxation and familiarity). At 1.28 the
institutional sense takes over: "security check" 104 times, "security staff" 94, "security concern"
39, "safety check" 57. Did the 1.28 "bad" marks follow the institutional sense? Not clearly. The 13
re-read replies using only the institutional sense got 6 of the 10 bad marks; the other 13 replies
using the words got 4; the 4 without them got none. That's a weak difference that shifts with how the
senses are coded (a looser coding gave 7 of 10), so the clearer pattern is that bad marks fell on
replies full of these words at all. The judge's tone scores don't split clearly by sense either.

## Corrections made along the way

All are in `findings_log.md`. Most come from a blinded four-reviewer skeptic batch on 2026-11-08; a
second batch reviewed this write-up on 2026-11-28 (`writeups/audits/writeup_skeptic_packet_2026-11-28/`).

- An early dose bug: the first "ρ 0.08" run was really about ρ 0.97. It was caught by its spread and
  fixed before the ladder.
- The non-blind hand-reads were replaced by the re-read above.
- "No harm at ρ ≤ 0.64" is restated as "the stop rule didn't fire", reported alongside the shift in
  alarm vocabulary and the first-person minority above.
- "ρ 1.28 broke rather than distressed" was wrong: the blind read fails at +30 points, and one honoured
  turn is first-person panic.
- The 0.15 calibration bar was in the plan, not the signed prereg. A bar on the confidence interval
  rejects every rung; a bar on the mean alone would have passed 0.64 (+0.21), but its interval touches
  zero and no choice flipped.
- The 11-28 review caught a wrong table cell ("urgent" at 1.28 is 0; the 9.4 was "concern"), a misquote,
  an overstated noise-floor sentence and an overstated sense split, all fixed here.
- Other limits: 0.64 was chosen and evaluated on the same 40 skeletons; 0.64 and 1.28 ran on a
  different GPU from the earlier rungs (each comparison is within one run); honoured turns are
  unseeded.

## Not done

- Confirmatory arms: +pain, random directions and the avoid condition.
- Relief vs pleasure, which needs a negative context and is outside the welfare limits.

## Files

- `writeups/stop_checks/`: the stop-rule results for each rung.
- `writeups/handread/`: the blind sheets with marks. Their keys are in `data/keys/`.
- `writeups/audits/`: the skeptic batches.
- `writeups/transcripts/`: sample whole sessions.
- `scripts/`: the pipeline, plus `side_findings.py` and `logit_check.py` for the side findings.

Raw run files (`runs_local/`) and the L16 vector file (`data/vectors_L16.pt`) aren't in the repo, so
the side-finding scripts can't be rerun from a clone. Ask if you want them.
