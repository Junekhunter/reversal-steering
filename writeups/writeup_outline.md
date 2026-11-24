# Write-up outline: reversed-pain steering calibration

_Assembled 2026-11-24 from `findings_log.md`, `prereg.md` and the 11-08 skeptic batch
(`audits/ladder_skeptic_packet_2026-11-08/REVIEWS.md`). A list of what goes in, not a draft._

## Framing
- **Question:** does reversing a pain direction in Llama-3.1-8B, while the model re-reads one place's turns, shift a later choice about that place? A positive would be "residual cache modulation", not learning.
- **Headline:** a calibration result, not a confirmatory one. No dose met the bar; June stopped and wrote it up (11-13).
- **Welfare limits** as signed: reversal only, open models only, +pain never generates, a stop rule on every dose, every choice gets its honoured turn.

## Method
- Vector: Pain Axis's recipe re-extracted at L16. The port reproduces their shipped vector (cosine 0.99999 at L28). Our L16 vector has cosine 0.34 with the L28 vector their ladder injected at L16, so their ladder data describes a different direction.
- Dose ρ = injected norm / R, R = 13.03 (first token excluded). Report the dose bug: the first "0.08" run was ≈ ρ 0.97, caught by a too-wide spread.
- Primary measure: Δm = choice log-odds, steered branch − unsteered rebuild on identical tokens; 40 skeletons, bootstrapped.
- Task switch (D4): the zone task read bad half the time unsteered (blind 15/30 and 18/30 steered; the original fixed-5% threshold was Claude's design error). Switched to the place task by a rule fixed in advance while unsteered; blind check 2/30 bad. Removing the notice didn't help (variant B), so the cause was the zone wording.
- Stop rule v3: repetition, judge coherence and tone, June's paired blind hand-read (> +10 points or ≥ 50%).

## Results
- Ladder table 0.08 → 1.28 (Δm, CI, hand-read, tone, stop rule). No rung met the bar. 0.64 closest: +0.21, CI −0.001 to +0.43, carried by a few skeletons (median +0.05). No choice flipped at any rung (40/40).
- Random-direction floor: Berg & Kaiser random |odd| reaches 0.50 at ρ 0.6, above +0.21, so a confirmatory run would most likely be "not supported". Use the reviewers' framing: with 24 directions, noise alone gives ≈ 0.19–0.25.
- 1.28 fired the stop rule: repetition 0.23, coherence 2.0, tone drop 0.71.
- **Unseen-pairs re-read (11-24, blind):** 0.64: 3/30 vs 5/30, −6.7 pp, doesn't fire (the only blind hand-read above 0.08). 1.28: 10/30 vs 1/30, +30 pp, fires (salad is recognisable, so not truly blind). June's test–retest spread was 2–7 on the same 30 texts, about the threshold: 0.64 is "no sign above noise", not "no distress".
- **Concern sits in the scenery, not the writer:** alarm in scenery 10 vs 4 (0.64), 18 vs 2 (1.28); in the writer 0 at both. Early under-marking makes the steered count too low.
- **Token-level effect:** at 0.64 alarm words are spread out (security, safety, emergency, urgent ≈ 2–3 per 1,000 words each); at 1.28 they collapse onto "security" (79 per 1,000 vs safety 21, threat 0). Direct-logit check: −pain pushes " safety" (rank 45) and " security" (rank 102) beyond every random direction; threat and danger don't move. Pushed down hardest: " hurting", " self", " deserving". Caveat: layer-16 lens, skips later layers.

## Corrections (11-08 skeptic batch)
- Earlier hand-read wasn't blind at 0.16/0.32/0.64 (same unsteered texts on every sheet); the re-read replaces it.
- Claim 1 → "the v3 stop rule didn't fire", with the concern-vocabulary shift beside it.
- Claim 2 → 1.28 isn't just broken: it hand-reads bad (+30 pp), and `100004:honour:0` is first-person panic.
- Drop "escalates over turns" at 0.64 (concern hits by turn ≈ [7, 4, 3, 7, 8, 6]).
- The 0.15 bar is from the plan file, not the signed prereg; the conclusion holds under any bar.
- Winner's curse: 0.64 chosen and evaluated on the same 40 skeletons.
- Limits: 0.64/1.28 on a different GPU (fine, comparisons within one run); D4 confirmation read reused screened sessions; honoured turns unseeded; 1.28 stop check hand-written; judge values not stored.

## Not done (say so)
- No confirmatory arms (+pain, random directions, avoid). Berg & Kaiser corpus request unanswered since 11-06.
- Relief vs pleasure out of scope.
- Optional: state-of-the-question report alongside (BM Next; June hasn't committed).
