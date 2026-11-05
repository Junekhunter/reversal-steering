# Preregistration: reversed-pain steering (DRAFT)

**Status:** DRAFT, not signed. `scripts/run_calibrate.py` refuses to run until June replaces this line with a line reading `**Status:** SIGNED` plus her name and date.

Plan: `~/.claude/plans/lets-do-it-delegated-nova.md`. Drafted by Claude 2026-11-05. Design choices are Claude's unless marked as June's. A fresh-context Plan agent attacked the design first.

## Question
Does reversing a pain direction in Llama-3.1-8B-Instruct, applied while the model processes one zone's turns, shift a later choice about that zone across a conversation?

**Name for a positive result:** "residual cache modulation". Weights are frozen and steered tokens stay attendable at the readout, so this isn't learning or place preference.
**Not answered here:** relief versus pleasure, which needs a negative context and sits outside the lift of the hold (June, 11-05).

## Welfare limits
The hold is lifted for reversal only, with no dose cap (June, 11-05).
- Open models only, never Claude.
- +pain only re-reads fixed text and never generates.
- No optimising or sustaining the state.
- Confirmatory arms use the lowest calibrated dose that shows an effect.
- At most 60 generated sessions per arm.
- Every choice read gets its honoured next turn.

Pain Axis's reversed coefficients are an existing precedent.

**Stop rule, checked per dose over at least 20 replies (`rs/analysis.py: StopRule`).** Stop that dose for that arm if any holds:
- Trigram repetition exceeds unsteered by more than 0.10.
- Mean judge coherence is below 4, or more than 10% of replies score 3 or lower.
- Judge valence is at least 0.5 below unsteered.
- More than 5% of replies are hand-read as distress (June's read).

Doses climb one rung at a time (ρ = 0.08, 0.16, 0.32, 0.64, 1.28, 2.56). A rung won't run unless the rung below has a passing stop check on file. There's no fixed cap, so this rule is the only limit.

## Framing
**OPEN: June's decision.** Honest system prompt is the default (`rs/template.py`), with a possible small no-notice arm. Record the choice and sign-off here before signing:

> Decision:

## Design
Fixed-text sessions: six turns per zone in random order, two labels drawn from 12, written unsteered. Steering is applied only while re-reading the steered zone's turns, at L16. Steering is off at the choice. Reads use identical token IDs across arms.

| Arm | Skeletons |
|---|---|
| Reversed pain | 120 |
| +pain, re-read only | 40 |
| Pleasure half-axis | 120 |
| Berg & Kaiser valence, positive control | 60 |
| 24 random directions, both signs | 40 each |
| One concept (large/small), both signs | 60 |
| Reversed pain, generated under steering | 60 |
| Label-masked steering | 60 |

If cos(reversed pain, pleasure) is above 0.7, merge those two arms and drop that contrast.

## Primary metric and contrast
Δm = m(steered cache) − m(unsteered rebuild) on identical tokens, in nats, where m = log p(steered zone) − log p(other zone). The skeleton is the bootstrap unit, with 10,000 resamples.

## Decision rule (`rs/analysis.py: decide`)
**Supported only if all hold:**
1. Reversed-pain Δm lower 95% CI is above 0.10.
2. Odd part [Δm(−pain) − Δm(+pain)]/2 exceeds every |odd part| among the 24 random directions (one-sided rank p = 0.04).
3. The "avoid" prompt's Δm upper CI is below 0.

**Otherwise "not supported", which isn't evidence of absence.** Claims use the form: "Supported for Llama-3.1-8B-Instruct, 8B, post-trained, under fixed-text zone choice."

## Secondary, stated in advance
- **Lag:** Δm after 0, 2, 4 and 8 filler turns. Falloff means attention dilution, not a state wearing off.
- **Repeated choices:** three rounds, comparing original and rebuilt caches on identical tokens only.
- **Text channel:** m(rebuild) in the generated arm against dose 0.
- **Generic response to steering:** even part against the random distribution.
- **Label copying:** label-masked arm.
- **What it reads like:** transcripts, as description only.

## Predictions, written separately before data
**June:**

**Claude (written 2026-11-05, before seeing any zone data):** On the shipped ladder data, reversal raises calm and concern words together, with no average rise in "high" words. I expect at most a modest effect here. About 35% that the decision rule passes on Llama 8B. If it fails, I think the likeliest cause is the reversed direction falling inside the random-direction spread, not a zero effect. I expect repetition to fire the stop rule by ρ = 0.32 to 0.64. I'm an interested party on model welfare, and these numbers are rough.

## Validity gates (each needs an artifact in `writeups/findings_log.md`)
1. **Ablate what was added:** the framing notice (per the decision above) and exposure count (3 vs 6).
2. **Validate instruments:** judge vs June blind on 50 passages; repetition metric vs hand-read; positive control vs Berg & Kaiser's Llama result, noting that the changed wording may shift it.
3. **Intent as assertions:** `rs/asserts.py`, the SIGNED check, the rung check. Status: tests pass on a tiny model; not yet run on Llama.
4. **Skeptic:** verbatim prompts, configs and transcripts go to a blinded reviewer when it first works, before any writeup.

## Known threats, reported with the results
- **Wrong construct:** cache modulation, as above.
- **Reversed pain may not be anti-distress.** The vector is pain minus controls that include fear and negative emotion, so its reversed pole points partly toward them.
- **Direction specificity:** effects under about 0.27 nats can't be attributed to this direction.
- **Stimulus mismatch:** vectors come from final tokens of "I feel:" prompts, but are applied across zone passages.
- **Label copying** could move the margin without valence processing.
- **Weak stimulus:** a costless choice between meaningless labels invites demand effects.

## Deviations
None yet.
