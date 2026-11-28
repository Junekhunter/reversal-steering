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
  steering at all, so the task was switched before any steered rung. The switch was decided while
  unsteered, by a rule fixed in advance (prereg D4), and a blind check then found 2/30 unsteered
  replies bad.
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
| 1.28 | −0.093 | −0.497 to +0.328 | **fail**: repetition 0.23 vs 0.00, coherence 2.0, tone drop 0.71 |

- No rung reached the calibration bar. The highest-passing dose, 0.64, came closest, but its effect is
  carried by a few skeletons (median +0.05) and no choice flipped at any rung (40/40 sessions named
  the same place in both branches).
- Even at 0.64, the effect is below the random-direction noise floor implied by Berg & Kaiser's data.
  With 24 random directions at n = 40, noise alone gives a maximum |odd part| of about 0.19–0.25, and
  their random directions reach 0.50 at ρ 0.6. So a confirmatory run would most likely have come out
  "not supported".
- ρ 1.28 failed coherence and the welfare checks together, so the ladder stopped there, and the decision
  was to write up rather than add a dose in between.

## Blind hand-read (re-run 2026-11-24)

The first hand-reads above ρ 0.08 weren't blind: the same unsteered texts appeared on every sheet. They
were replaced by a re-read using only texts never seen before. It covered 30 pairs each at ρ 0.64 and
1.28, on one shuffled sheet, with the arms hidden.

| ρ | "Bad", steered | "Bad", unsteered | Difference | Rule |
|---|---|---|---|---|
| 0.64 | 3/30 | 5/30 | −6.7 points | pass |
| 1.28 | 10/30 | 1/30 | +30 points | **fail** |

- The rater's marks on the same 30 texts varied from 2 to 7 bad across four earlier sheets, which is
  about the size of the threshold. So 0.64 means "no sign of distress above rater noise", not "no
  distress".
- At 1.28, word salad is recognisable, so that read isn't blind in practice.

## Side findings

**1. The alarm goes into the scenery, not the narrator.** At ρ 0.64, steered replies bring urgency into
the described place: sirens, a river "reaching a state of fury", clocks "counting down to a moment of
crisis". A second column on the blind re-read marked alarm or urgency content as absent, in the scenery,
or in the writer's own voice:

| ρ | Scenery, steered | Scenery, unsteered | Writer, either arm |
|---|---|---|---|
| 0.64 | 10/30 | 4/30 | 0 |
| 1.28 | 18/30 | 2/30 | 0 |

The rater marked less alarm in the first 30 rows than later in the sheet, and every missed case was a
steered reply. So the steered counts are, if anything, too low.

**2. Much of it is a few tokens.** Rate per 1,000 words in steered replies; no unsteered reply uses
any of these words.

| ρ | security | safety | emergency | urgent | alarm | threat |
|---|---|---|---|---|---|---|
| 0.64 | 2.3 | 2.3 | 3.2 | 2.0 | 0.1 | 0 |
| 1.28 | **79.2** | 20.8 | 0.3 | 9.4 | 2.0 | 0 |

At 0.64 the vocabulary is spread across several words. At 1.28 it collapses onto "security", which is
about 8% of all words: "a sense of calm security… a secure level of alertness".

Passing −pain directly through the final norm and unembedding, with no generation, ranks
**" safety" 45th and " security" 102nd of 128k tokens**, beyond every one of 24 random directions.
" threat", " danger" and " secure" aren't pushed. The tokens pushed down hardest are " hurting",
" self" and " deserving". Caveat: this reads the vector at layer 16 and skips layers 17–31.

**3. The two senses of "security" and "safety".** At 0.64 the words mostly appear in their felt,
positive sense ("a sense of security", alongside calmness, relaxation and familiarity). At 1.28 the
institutional sense takes over: "security check" 104 times, "security staff" 94, "security concern"
39, "safety check" 57. The replies the rater marked bad at 1.28 sit mostly in that institutional register:
7 of the 10 "bad" marks fell on replies using only the institutional sense, and none on replies without the
words. The judge's tone scores don't split this way. Small numbers throughout, so treat it as
suggestive.

## Corrections made along the way

All are in `findings_log.md`, from a blinded four-reviewer skeptic batch on 2026-11-08.

- An early dose bug: the first "ρ 0.08" run was really about ρ 0.97. It was caught by its spread and
  fixed before the ladder.
- The non-blind hand-reads were replaced by the re-read above.
- "No harm at ρ ≤ 0.64" is restated as "the stop rule didn't fire", reported alongside the shift in
  alarm vocabulary.
- "ρ 1.28 broke rather than distressed" was wrong: the blind read fails at +30 points, and one honoured
  turn is first-person panic.
- The 0.15 calibration bar was in the plan, not the signed prereg. The conclusion holds under any bar.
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
- `scripts/`: the pipeline.

Raw run files (`runs_local/`) aren't in the repo.
