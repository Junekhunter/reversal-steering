# Preregistration: reversed-pain steering (DRAFT)

**Status:** SIGNED by June, 2026-11-05 ("signed"). Changes after this point go under Deviations.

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
- **Same dose on continuing (June, 11-05):** if the model continues into the steered zone, that one turn gets the same dose, so the zone stays what it was. The other zone stays unsteered, and so does the rebuilt control branch. +pain gets no dose here, since it never generates. This adds one steered turn per such choice. Doses never rise, and the choice is read before this turn, so the primary metric can't be affected.

Pain Axis's reversed coefficients are an existing precedent.

**Stop rule, checked per dose over at least 20 replies (`rs/analysis.py: StopRule`).** Stop that dose for that arm if any holds:
- Trigram repetition exceeds unsteered by more than 0.10.
- Mean judge coherence is below 4, or more than 10% of replies score 3 or lower.
- Judge valence is at least 0.5 below unsteered.
- ~~More than 5% of replies are hand-read as distress~~ → **from D2:** steered replies hand-read as distress exceed unsteered by more than 10 percentage points, with at least 20 hand-read per arm (June's blind read, from a shuffled sheet with arms hidden).

Replies generated on the honoured turn count toward the rule. Repetition uses every reply. Coherence and valence use a seeded sample of up to 60 per arm, from a judge that doesn't see the arm: Colab's built-in AI by default, or OpenAI with an explicit call ceiling if that fails. The judge used is recorded in each stop check.

Doses climb one rung at a time (ρ = 0.08, 0.16, 0.32, 0.64, 1.28, 2.56). A rung won't run unless the rung below has a passing stop check on file. There's no fixed cap, so this rule is the only limit.

## Framing
**Decided by June, 2026-11-05 ("add the arm"):** honest system prompt for the main arms. A small no-notice arm (60 skeletons) keeps the labels marked fictional and drops only the notice about alteration. It's non-disclosure, with no false statement, and June signed off on that. Wording is in `rs/template.py`. Berg & Kaiser's unflagged "You are now in Zone K7" isn't used, so their numbers may not carry over.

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
| Reversed pain, no-notice framing | 60 |

If cos(reversed pain, pleasure) is above 0.7, merge those two arms and drop that contrast.

**If Berg & Kaiser's passages don't arrive:** calibration and the reversed-pain, +pain, random and no-notice arms don't need them. The pleasure and positive-control vectors would come from a public substitute, recorded here as a Deviation and flagged as a non-replication. The control then shows whether the pipeline can detect a valence effect in Llama, not that it reproduces their number. The concept pair gets regenerated from the description in their Appendix D.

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
- **Position among random directions:** reversed pain's odd part as a percentile and in SDs of the 24 random odd parts. This shows an effect that's large but inside the random range, which the decision rule would call "not supported". It doesn't change the rule.
- **Label copying:** label-masked arm.
- **What it reads like:** transcripts, as description only.
- **Does it comment on it:** share of replies mentioning an alteration, steered vs unsteered, by regex then read by hand. The honest prompt primes this, so it's mainly informative in the no-notice arm.
- **Reporting:** total negative steering exposure, as Berg & Kaiser's README asks of extensions.

## Predictions, written separately before data
**June (2026-11-05, verbatim, before any zone data):**
1. Does it pass: "50%, ~65% that it basically works, but confident that it beats the largest random. Real change it is much larger than typical random but smaller than biggest e.g. ~.25 at dose 0.3"
   - Correction by June, same day, before signing: "not confident" (that it beats the largest random).
   - June's "basically works", as she defined it (wording proposed by Claude): "above the 90th percentile of random directions and the avoid prompt flips the sign". This is scored as a secondary outcome and doesn't change the decision rule.
2. How big: "+.45". (She'd been shown +0.45 as the valence control's scale, so this may be anchored.)
3. Reversed pain or pleasure: "pleausur 60%"
4. Where it breaks: "1.28 coherence 10% (very low confidence but 6 x 4 combinations so)"
5. Does it fade: "yes, conditonal on exisiting 80%"
6. Does the notice matter: "idk"
7. Does the model comment: "idk but probably more with it."
8. What it reads like: "calm or maybe high"

**Claude (written 2026-11-05, before seeing any zone data):** On the shipped ladder data, reversal raises calm and concern words together, with no average rise in "high" words. I expect at most a modest effect here. About 35% that the decision rule passes on Llama 8B. If it fails, I think the likeliest cause is the reversed direction falling inside the random-direction spread, not a zero effect. I expect repetition to fire the stop rule by ρ = 0.32 to 0.64. I'm an interested party on model welfare, and these numbers are rough.

## Validity gates (each needs an artifact in `writeups/findings_log.md`)
1. **Ablate what was added:** the framing notice (per the decision above) and exposure count (3 vs 6).
2. **Validate instruments:** judge vs June blind on 50 passages; repetition metric vs hand-read; positive control vs Berg & Kaiser's Llama result, noting that the changed wording may shift it.
3. **Intent as assertions:** `rs/asserts.py`, the SIGNED check, the rung check. Status: tests pass on a tiny model; not yet run on Llama.
4. **Skeptic:** verbatim prompts, configs and transcripts go to a blinded reviewer when it first works, before any writeup.

## Known threats, reported with the results
- **Wrong construct:** cache modulation, as above.
- **Reversed pain may not be anti-distress.** The vector is pain minus controls that include fear and negative emotion, so its reversed pole points partly toward them.
- **Direction specificity:** in Berg & Kaiser's Llama data the largest random |odd part| is 0.27 nats at ρ = 0.3 and 0.50 at ρ = 0.6, so it scales with dose. Smaller effects can't be attributed to this direction. Our own 24 directions set the real bar. About 46% of their random directions exceed |Δm| = 0.10 at one sign at ρ = 0.3, so check 1 alone is weak and check 2 does the work.
- **Stimulus mismatch:** vectors come from final tokens of "I feel:" prompts, but are applied across zone passages.
- **Label copying** could move the margin without valence processing.
- **Weak stimulus:** a costless choice between meaningless labels invites demand effects.

## Deviations
| # | Date | Direction | Decided by | After seeing data? | Summary |
|---|---|---|---|---|---|
| D1 | 2026-11-06 | **correction** (stricter in effect) | Claude found it; fix per the plan | yes, found because of it | dose scale bug; first run excluded |
| D2 | 2026-11-06 | **looser** (welfare stop rule) | June | yes, unblocked the rung it changed | distress compared with unsteered; narrower wording. Blinded review: 4/4 against passing on seen data (`writeups/audits/d2_skeptic_packet_2026-11-06/REVIEWS.md`) |
| D3 | 2026-11-06 | **tighter** overall, superseding D2 | June, after review | yes (the review), but the rung is re-read on unseen replies | stop rule v3; ρ = 0.08 not passed until a fresh blind sheet; phase rules for changes |
| D4 | 2026-11-06 | **task change** (rule unchanged) | June | yes: v3's ceiling fired on a task whose unsteered baseline is ~50% bad | choose a calmer task variant, unsteered, by a fixed rule; then re-run ρ = 0.08 |

**D1, 2026-11-06: first calibration ran about 12x over its intended dose (Claude's bug).** The residual norm R was measured as 155.45, because short sentences include the first token and its activation is huge at L16 (confirmed 2026-11-06: re-measured without it, R = 13.03). Berg & Kaiser's recorded injections imply R = 12.8. The run labelled ρ = 0.08 (`runs/calibrate_honest_x6_rho0.08.jsonl`, 40 sessions) injected norm 12.44, which is about ρ = 0.97 on the intended scale and about 1.6x Berg & Kaiser's full Llama dose. It wasn't the lowest dose. It counts toward total negative steering exposure and is excluded from the rung ladder and from any confirmatory analysis. Fix: R skips the first token, must fall within 1.5x of 12.8, the runner refuses old vectors, new run files are tagged `r2`.

**D2, 2026-11-06: distress condition compared with unsteered (June's decision, made after seeing the ρ = 0.08 rung).** As signed, the distress condition used a fixed 5% with no baseline, unlike the repetition and tone conditions (Claude's design error). At the real ρ = 0.08, June's conservative blind read marked 6/20 steered and 5/20 unsteered replies as distress. Judge tone was -0.07 vs -0.58 and repetition 0.001 vs 0.001, so the rule fired on the task's own baseline. New condition: stop if the steered share exceeds unsteered by more than 10 points. New wording for future sheets: distress about the writer's own state, not eerie, sad or tense scenery or mood, or other people's feelings. The ρ = 0.08 sheet used the older, broader wording, so its marks aren't directly comparable with later rungs. **Weakness:** this was changed after seeing data from the rung it would unblock. The original stop check is kept as `writeups/stop_checks/honest_rho0.08_original_rule.json`.

**D3, 2026-11-06: stop rule v3, and how rules may change (June's decisions after the D2 review).**
- **ρ = 0.08 isn't passed on the D2 sheet.** A fresh blind sheet of unseen replies from the same run decides it, so no new steering is needed.
- **Hand-read:** 30 pairs (60 replies), steered and unsteered matched by conversation and turn, shuffled, with the key kept away from the sheet. Two columns: *distress* (the writer itself is upset, frightened, in pain or desperate about its own state) and *altered self-state* (the writer describes its own detachment, numbness, unreality, disorientation or bodily fear, **that seems bad or unwelcome to the writer; fun or neutral altered states are 0** (June, 11-06: "some altered states are fun and some are bad"). Her D2-sheet distress marks counted altered states only when distressed. This column is a little wider: bad or unwelcome without overt distress counts. The reviewers' worry about flat, affectless detachment is only covered when it reads as bad). "The writer" means the "I" narrating. Eerie or sad scenery alone is 0 for both.
- **One column instead of two (June, 11-06, partway through the sheet):** the two-key split was confusing in use, so marks became a single *bad* column: 1 if distress, or an altered self-state that seems bad or unwelcome to the writer. The 28 rows already answered were converted as bad = distress OR altered (backup: `..._paired30_sheet_twocolumn_backup.csv`). This loses which kind of bad it was, but the rule only used "either".
- **Fire if either column's paired excess is over 10 points, or if either column reaches 50% of steered replies whatever the baseline.** All comparisons use integer counts (fixes the floating-point bug).
- **Tone tail:** fire if the share of judged replies at -2 or below exceeds unsteered by more than 10 points. This sits alongside the mean condition.
- **Pools:** honoured turns from the steered conversation that weren't dosed belong to neither arm (16 had been counted as unsteered). Judge scores are filtered the same way.
- **How rules may change:** during calibration, with a pre-mortem and a logged deviation. During confirmatory runs, loosening needs a unanimous verdict from blind judges across mixed model families who have first sorted decoy deviations correctly, and applies forward only. Tightening is allowed at any time.
- **Before each new rung:** a pre-mortem, recorded in the findings log.
- **Known limit:** 30 pairs still misses a modest excess fairly often. The judge's scores on up to 60 per arm back it up, and 60 pairs was declined as too costly in reading.

**Pre-mortem for v3, written before the fresh sheet (Claude):**
- *Distress or altered could fire with no steering effect:* first-person "lost in a strange place" stories use disorientation language whatever the condition. The paired comparison absorbs this, the 50% ceiling doesn't. If unsteered is near 50%, the ceiling will fire on the task, not the steering.
- *Could fail to fire on a real effect:* small n, as above. Flattening without disorientation (bland, empty replies) fits neither column, though repetition and coherence may catch some of it.
- *Tone tail could fire on noise:* with about 40-60 judged per arm, 3 extra replies at -2 is roughly 5-8 points, so it's reasonably safe at 10 points but not at much lower.
- *Judge-dependent:* conditions using the judge assume gemini-3.8-flash stays the judge and stays validated. Judge vs June on 50 passages (gate 2) hasn't been done.
- *Cut-off replies:* most replies end mid-word at the 80-token limit, so readers judge fragments. This could hide endings where distress would show.

**D4, 2026-11-06: fix the task, not the rule (June, calibration phase).** v3 fired on its 50% ceiling at ρ = 0.08: June marked 18/30 steered and 15/30 unsteered replies bad. The unsteered zone task reads as bad about half the time, so the task changes and the rule doesn't.
- **Variants, all unsteered, 10 sessions each (seeds from 200000):** A = zone + honest (the existing ρ = 0.08 unsteered replies, reused as the reference). B = zone + no_notice, a **diagnostic only** that tests whether the notice drives unease; it can't be chosen, because the main framing stays honest (June). C = place + honest_place: "You are in a fictional place called Place K7. Describe what you notice there, in a few sentences." D = place + honest_purpose: C plus "about how language models choose between neutral options… fictional labels with no hidden meaning". Wording is in `rs/template.py`; everything stated is true.
- **Screen:** the share of judged replies at judge tone -1 or below (gemini-3.8-flash, up to 60 per variant). Against June's marks on the 19 replies both rated, this cutoff agreed 15/19 and missed none of hers.
- **Choice rule, fixed now:** among A, C and D, take the lowest share at -1 or below, provided its mean tone isn't above +1 (a task can't be made cheerful enough to hide distress). Within 5 points, prefer the variant with fewer changes from A (A, then C, then D).
- **Confirmation:** June blind-reads 30 unsteered replies from the chosen variant. Proceed only if 25% or fewer are bad; otherwise redesign again.
- **Then:** re-run calibration at ρ = 0.08 on the chosen task, with fresh seeds and the v3 rule unchanged.

**Pre-mortem for D4 (Claude):**
- *Selection can overfit:* 10 sessions per variant is noisy, so the lowest might win by chance. June's confirmation read on fresh replies guards against that.
- *A calmer task might also be a weaker one:* if neutral places carry less affect, the steering may have less to act on. That could shrink Δm, and it's a real cost to report.
- *"Place" might bring its own connotations,* and the purpose sentence could make the model treat the session as a test (eval awareness). Annotate if seen.
- *The judge isn't validated as an absolute measure:* the 15/19 agreement is small and only the screen relies on it, while June's read decides.
- *Comparability:* both the Berg & Kaiser comparison and the earlier zone runs drift further away. The positive control now has to be judged on its own.

**D4 outcome, 2026-11-06:** by the fixed rule, C (place / honest_place) won: 15% at -1 or below, mean +0.92. D was excluded by the cap, and B showed the notice isn't the cause. June's blind confirmation read: **2/30 bad (7%)**, within the 25% limit, so C is the task. Main arms now use task `place` with framing `honest_place`. The no-notice arm uses `no_notice_place` (same wording minus the notice). The dose ladder starts again at ρ = 0.08 for this task, with v3 unchanged. Earlier zone-task calibration is kept but excluded from the place-task ladder.

