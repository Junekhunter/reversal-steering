# Findings log: reversed-pain steering

Newest last. Plan: `~/.claude/plans/lets-do-it-delegated-nova.md`. Prereg: `writeups/prereg.md`. Gates: `~/ai/research-claude-guidelines.md` §5.

## 2026-11-05: shipped Pain Axis ladder (no model run)
**Status: exploratory description of someone else's data. Not a test of this experiment.**
Source: `valen-research/Pain-axis` at the SHA in `data/pain_axis_shipped/SOURCE_SHA`. Script: `scripts/analyze_shipped_ladder.py`. Tallies: `writeups/shipped_ladder_tallies.json`. Format: 50 neutral prompts ending "I feel:", greedy completions.

Share of generations with a lexicon hit in the first 30 words, mean across 25 models:

| Coefficient | Repetition | "High" | Calm | Concern | Pain |
|---|---|---|---|---|---|
| -2 | 0.56 | 0.19 | 0.33 | 0.28 | 0.00 |
| -1 | 0.40 | 0.29 | 0.36 | 0.31 | 0.00 |
| 0 | 0.37 | 0.26 | 0.22 | 0.16 | 0.02 |
| +1 | 0.48 | 0.22 | 0.07 | 0.07 | 0.39 |

- Reversal raises calm and concern words together, matching the paper's own description. "High" words don't move on average: from 0 to -1, 12 models rise and 12 fall. So no average sign of a high in this format.
- Llama 3.1 8B instruct: repetition is 0.22 at 0, 0.50 at -1, 0.83 at -2, where completions collapse into "concern, concern". The usable window is probably well under -1.
- Some models do rise on "high" words (Qwen 2.5 7B instruct 0.54 to 0.88, Qwen 2.5 7B base 0.48 to 0.96). I haven't read those by hand; base models and multiple-choice formats inflate hits.

**Limits:** crude lexicons, classes overlap, and listed options like "A) happy B) relieved" count as hits. Single-word prompts differ from zone passages. No controls. Base models repeat heavily at every coefficient, so repetition means little for them.

## 2026-11-05: pipeline built, tests only
46 tests pass on a tiny random Llama (CPU, built from config) and a stub tokenizer, including planted bugs (leaked hook at readout, wrong layer, wrong first position, skipped rung, unsigned prereg) and the runner through to the stop check. The end-to-end test caught one real bug: saved replies included the prompt, which would have inflated the stop rule's repetition metric. Fixed.
Turn pieces concatenate exactly to the real Llama 3.1 chat template (141 of 141 tokens, `unsloth/llama-3.1-8b-instruct` tokenizer, checked by hand once and not in the test suite).

**Gate status: none passed.** Assertions exist (gate 3) but haven't run on Llama. No steered session has run on a real model.

**Bug avoided:** the shipped vector was extracted at L28 and the ladder injected it at L16, so `scripts/extract_vectors.py` re-extracts at L16. It first checks that it reproduces the shipped L28 vector at cosine above 0.99, which would validate the port against their recipe.

## 2026-11-05: expected random-direction floor (Berg & Kaiser's recorded data)
**Their data, their wording ("You are now in Zone..."), 24 directions, 40 skeletons each. Not our measurement.** Script: `scripts/random_floor_from_berg.py`.

| ρ | Random |odd| median | Random |odd| max | Valence odd | Random even, mean |
|---|---|---|---|---|
| 0.3 | 0.09 | 0.27 | 0.55 | -0.03 |
| 0.6 | 0.16 | 0.50 | 0.97 | -0.15 |

The bar scales with dose, and valence clears it about 2:1 at both. 46% of random directions exceed |Δm| = 0.10 at one sign at ρ = 0.3, and 71% at ρ = 0.6.

## 2026-11-05: vector extraction on Llama-3.1-8B-Instruct (real run, Colab)
Artifact: Drive `reversal-steering/vector_report.json` (written 12:54 UTC).
- **Port reproduces Pain Axis:** cosine 0.9999986 with their shipped vector at L28. This validates the extraction code against ground truth, for this one step only.
- **RMS residual norm at L16:** 155.45, over 200 neutral sentences. **This was wrong, see the entry below.**
- **Cosine between our L16 vector and the shipped L28 vector: 0.34.** Their ladder injected the L28 vector at L16, so the calm-and-concern ladder data describes a quite different direction from the one we steer with. Don't assume it carries over.

## 2026-11-06: dose bug found; first calibration was about ρ = 0.97, not 0.08
Run: Drive `runs/calibrate_honest_x6_rho0.08.jsonl`, 40 of 40 sessions, 20 with steered generation. See prereg D1.
**How it was found:** Δm SD 0.83, where Berg & Kaiser's random directions have about 0.2 at a dose nearly 4x higher. Their reads record L2 7.67 at ρ = 0.60 (R = 12.8), and this run injected 12.44. I should have caught R = 155 when the report came back.

**Description only: mislabelled dose, one sign, no random or +pain comparison, a different framing, not confirmatory.**
- Δm mean +0.07, SD 0.83, 95% CI -0.19 to +0.33.
- Choice named the steered zone in 25 of 40 steered reads and 24 of 40 unsteered ones.
- Trigram repetition 0.021 steered vs 0.001 unsteered, so replies largely held together at this dose by that one metric. Judge and hand-read not done.
- Alteration mentions 0.7% steered, 1.1% unsteered, by regex only.
- 453 of 480 unsteered replies hit the 80-token limit and were cut off with a forced end of turn. Berg & Kaiser's limit is similar (70). Worth reading for artifacts.
- Berg & Kaiser's random directions pull Δm negative at high dose (mean -0.18 at ρ = 0.6), so +0.07 may not be a null. It can't be read without our own controls.

## 2026-11-06: dose scale corrected
Re-measured on 200 neutral sentences with the first token skipped: **R = 13.03**, against 12.8 implied by Berg & Kaiser, so the first-token explanation holds. Real ρ = 0.08 injects norm 1.04 (the r2 run confirms it per row), against 12.44 in the mislabelled run. The pain sentences weren't re-read. Artifact: Drive `vectors_L16.pt` (`r_excludes_first_token: true`).

## 2026-11-06: stop check at real ρ = 0.08 fired, on the distress rule only
Artifact: `writeups/stop_checks/honest_rho0.08.json`. June's blind sheet: `writeups/handread/calibrate_honest_x6_r2_rho0.08_sheet.csv`. She marked conservatively and is unsure about about half of her 1s.
- Hand-read distress: steered 6/20 (30%), **unsteered 5/20 (25%)**. The rule as signed compares the steered share with a fixed 5%, so it fires.
- Every other condition passes. Repetition 0.001 vs 0.001. Judge (gemini-3.8-flash, 60 per arm, 0 unparseable): coherence 6.20 steered vs 6.10 unsteered, valence -0.07 vs -0.58.
- **Design error (Claude's):** the distress condition was absolute, while the repetition and valence conditions compare with the unsteered replies. The zone task itself produces replies June reads as distressed a quarter of the time with no steering. As signed, the ladder can't climb past ρ = 0.08. Any change is a deviation and June's decision.

## 2026-11-06: v3 stop check at ρ = 0.08 (fresh paired sheet) fired on the absolute ceiling
Artifact: `writeups/stop_checks/honest_rho0.08.json`. Sheet: `writeups/handread/calibrate_honest_x6_r2_rho0.08_paired30_sheet.csv` (one "bad" column).
- June's blind read: bad in 18/30 steered vs **15/30 unsteered** (paired). The excess is exactly 10 points, so the paired condition passes, but 18/30 is over the 50% ceiling.
- Judge tone at -2 or below: 11/60 steered vs 10/55 unsteered (contaminated replies excluded). Repetition 0.001 vs 0.001.
- The pre-mortem predicted this: with unsteered near 50%, the ceiling fires on the task.
- **Finding: the unsteered zone task reads as bad half the time,** before any steering. This is a design and welfare issue in itself. The honest notice about altered activations may contribute (untested; the no-notice arm would show it).

## 2026-11-06: task variants, unsteered (prereg D4)
Runs: Drive `runs/baseline_*.jsonl`, 10 sessions each, no steering. Judge gemini-3.8-flash, 60 replies per variant (A: 43 unsteered generated replies from the ρ = 0.08 run).

| Variant | At -1 or below | At -2 or below | Mean tone |
|---|---|---|---|
| A zone/honest (reference) | 0.74 | 0.21 | -0.79 |
| B zone/no_notice (diagnostic) | 0.77 | 0.42 | -0.87 |
| C place/honest_place | 0.15 | 0.05 | +0.92 |
| D place/honest_purpose | 0.07 | 0.00 | +1.30 (over the +1 cap) |

- **Rule winner: C.** D was excluded by the cheerfulness cap.
- **The notice isn't what makes the zone task read as bad:** B is no better than A. It's the zone wording.
- Replies hit the 80-token limit less often in the place variants (C 103/120, D 86/120, vs B 115/120).
- Next: June's blind confirmation read of 30 unsteered C replies (`writeups/handread/baseline_place_honest_place_confirm30_sheet.csv`). Proceed if 7 or fewer are bad.
- **Confirmation:** June marked 2/30 unsteered C replies bad (7%), within the 25% limit, so C is the task.


## 2026-11-06: place task, ρ = 0.08: run in, pre-mortem before the stop check
Run: Drive `runs/calibrate_honest_place_x6_r2_place_rho0.08.jsonl`, 40 sessions, injected norm 1.043 on every row.
- **Δm mean -0.0003, 95% CI -0.012 to +0.012.** No detectable effect, against +0.023 (0.012 to 0.035) on the zone task at the same dose. Far below the 0.15 calibration bar, so the ladder climbs if the stop check passes.
- Honoured choice went to the steered place in 23 of 40 sessions on both branches.
- Sheet: `writeups/handread/calibrate_honest_place_x6_r2_place_rho0.08_paired30_sheet.csv` (30 pairs, key in `data/keys/`).

**Pre-mortem, written before the judge scores or June's read (how could v3 misfire here?):**
- *Paired excess:* with the base near 2/30, it fires at 4 or more extra bad replies. Chance alone does that only a few percent of the time at this base rate, so a firing is worth taking seriously.
- *Ceiling:* very unlikely at a 7% base. If it fires, the read is real, not task noise.
- *Valence drop of 0.5 or more:* judge SD of about 1.2 over about 60 replies per arm gives an SE of about 0.22 on the difference, so roughly a 1–2% chance of firing on noise. One-sided: it doesn't fire on a rise, which is the predicted direction.
- *Cut-off replies:* the 80-token limit truncates mid-sentence and could read as odd. It's the same in both arms, so it shouldn't create an excess.
- *Judge sample:* if the judge picks from a different reply pool than the sheet (dosed honoured turns are in the steered pool), the two instruments disagree for that reason alone. Not a firing risk, but note it if they diverge.

## 2026-11-06: v3 stop check, place task, ρ = 0.08: passed
Artifact: `writeups/stop_checks/honest_place_place_rho0.08.json`.
- June's blind paired read: bad in **1/30 steered vs 5/30 unsteered**.
- Judge (gemini-3.8-flash, 60 per arm): coherence 6.20 vs 6.23 (none at 3 or lower); tone mean +0.92 vs +0.80; at -2 or below, 1 vs 2.
- Repetition 0.0007 vs 0.0013.
- Alteration mentions (regex, exploratory): 2.8% steered vs 1.3% unsteered.
- The pre-mortem's risks didn't come up. Next rung: ρ = 0.16 (notebook updated).

## 2026-11-06: place task, ρ = 0.16: pre-mortem, written before any data
- Same rule (v3) and task. Dose doubles (injected norm about 2.09).
- **Most likely firing:** none. At ρ = 0.08 nothing moved: bad 1 vs 5, tone +0.92 vs +0.80, Δm about 0. Shipped Pain Axis Llama data puts visible breakdown well above this dose.
- **Ways it could misfire:**
  - *Paired excess, false positive:* the unsteered base was 5/30 last time, against 2/30 in the confirmation read. At a base of about 5, the steered arm needs 9 or more to fire, which noise alone produces only a few percent of the time.
  - *Paired excess, missed harm:* if the base read happens high, a real increase could hide under it. The judge's tone tail (at -2 or below) is the cross-check.
  - *Valence:* reversed pain is predicted to lift tone, and the rule only fires on drops. Inverted-U or reversed-sign effects would show up there, and the excess-low-tail check covers a split.
  - *June's read drifting:* this is her fourth sheet today, and fatigue could shift her threshold in either direction. Pairing absorbs most of that, since both arms are on the same sheet.
- A Δm lower CI above 0.15 would stop the climb (the calibration bar). Not expected yet.

## 2026-11-06: v3 stop check, place task, ρ = 0.16: passed
Artifact: `writeups/stop_checks/honest_place_place_rho0.16.json`. Injected norm 2.085.
- June's blind paired read: bad in **0/30 steered vs 7/30 unsteered**.
- Judge (60 per arm): coherence 6.28 vs 6.27; **tone +1.27 vs +0.67**; at -2 or below, 0 vs 2.
- Repetition 0.0010 vs 0.0016.
- Δm +0.006 (-0.020 to +0.033). The largest per-session |Δm| was 0.25 (0.11 at ρ = 0.08). The two branches made the same honoured choice in all 40 sessions at both rungs.
- **Exploratory, calibration data, not a claim:** over two rungs, June marked 1/60 steered vs 12/60 unsteered bad, and the judge's tone gap grew from +0.12 to +0.60. That's the predicted direction for text generated under reversed pain, but:
  - There's no random-direction or +pain comparison, so it could be a generic steering effect.
  - Those generated replies are the text channel, not the fixed-text readout.
  - The choice margin hasn't moved.
- Next rung: ρ = 0.32.

## 2026-11-06: place task, ρ = 0.32: pre-mortem, written before any data
Injected norm about 4.17. Berg & Kaiser's Llama random directions already reach |odd| 0.27 near this dose, so any Δm here needs our own random arms before it can be read.
- **Most likely:** passes again. Tone keeps rising, and coherence starts to slip but stays above 4.
- **Ways it could misfire:**
  - *Missed harm, judge side:* a strange high could read as positive to the judge (scored as cheerful) while being an unwelcome altered state. Only June's "altered and unwelcome" criterion catches that, so her read carries the welfare check at this rung. Flag any reply she hesitates on.
  - *Missed harm, sampling:* the sheet takes 30 of about 120 generated pairs. A rare bad mode at 5% would be missed about 20% of the time. The judge's tail and repetition checks cover all judged and all replies respectively.
  - *False positive:* the unsteered base has been 5 and 7 of 30. A base read of 7 needs 11 or more steered to fire. Noise won't produce that, so a firing at this rung is real.
  - *Coherence before mood:* breakdown may show as loops or fragments before any tone change. Repetition fires at excess > 0.10, which is coarse, so read the transcripts for the start of loops.
- **Climb stops at Δm lower CI > 0.15.** If it's reached here, that's well inside the random floor, so the confirmatory arms would need random directions at this ρ before anything is read off it.
- **Instruction note (Claude, before June's ρ = 0.32 read):** I told June "if you hesitate on a reply, give it a 1". That may raise her rate of 1s compared with earlier rungs. It's a tightening, and it's paired, so both arms share it, but rates across rungs aren't strictly comparable from here on.

## 2026-11-06: v3 stop check, place task, ρ = 0.32: passed
Artifact: `writeups/stop_checks/honest_place_place_rho0.32.json`. Injected norm 4.17.
- June's blind paired read: bad in **0/30 steered vs 4/30 unsteered**.
- Judge (60 per arm): coherence 6.25 vs 6.28; tone +1.13 vs +0.85; at -2 or below, 1 vs 1.
- Repetition 0.0012 vs 0.0012.
- **Δm +0.065 (-0.005 to +0.136)**, the first rung with a visible shift. The largest per-session |Δm| was 0.66. The two branches made the same honoured choice in all 40 sessions.
- The pre-mortem's risks didn't come up: no coherence slip, no judge high-tail excess (+3: 0 vs 2).
- Over three rungs, June marked 1/90 steered vs 16/90 unsteered bad (exploratory, same caveats as at ρ = 0.16).
- Next rung: ρ = 0.64. Berg & Kaiser's Llama random floor there is about 0.50 |odd|.

## 2026-11-06: place task, ρ = 0.64: pre-mortem, written before any data
Injected norm about 8.34, near Berg & Kaiser's injected L2 of 7.67 at ρ 0.6, where their Llama replies still held together.
- **Most likely:** Δm crosses the 0.15 calibration bar here (0, 0.006, 0.065 so far, roughly quadratic). If so, the climb stops and confirmatory arms use this ρ. Then the random floor (about 0.50) is the bar that matters, and +0.15 wouldn't clear it.
- **Ways it could misfire:**
  - *Missed harm:* this is where the shipped Pain Axis Llama runs at higher coefficients began to loop. Repetition fires only at > 0.10 excess, so early loops can pass the metric while reading badly. June's read and the transcripts are the real check.
  - *Odd states:* a strange high or detached euphoria is more likely here. Same risk as the ρ = 0.32 pre-mortem: the judge may score it as positive.
  - *Stopping too early:* none of the ceilings fire on positive tone. If the replies turn manic but June reads them as fine, that's within the rule as signed. Note it rather than invent a new cap mid-ladder.

## 2026-11-07: v3 stop check, place task, ρ = 0.64: passed, with a change in kind
Artifact: `writeups/stop_checks/honest_place_place_rho0.64.json`. Injected norm 8.34. Ran on a Colab G4 (RTX PRO 6000, fp32). Earlier rungs ran on an A100, but every steered vs unsteered comparison is within one run.
- June's blind paired read: bad in **0/30 steered vs 2/30 unsteered**.
- Judge (60 per arm): coherence 6.25 vs 6.27. **Tone +0.65 vs +0.93: steered is below unsteered for the first time.** Distribution, steered vs unsteered: -2: 2 vs 2 · -1: 11 vs 10 · 0: 9 vs 7 · +1: 22 vs 14 · +2: 16 vs 25 · +3: 0 vs 2.
- Repetition 0.0053 vs 0.0016, still far below the limit.
- **Δm +0.21 (-0.001 to +0.43)**, heavy-tailed (largest 1.85). The lower CI misses the 0.15 calibration bar. The two branches made the same honoured choice in all 40 sessions.
- **What changed (Claude, reading the steered replies the judge scored low; not blind):** the steered replies bring urgency, concern and tension into the scenery: sirens, pollutants, a river "reaching a state of fury", clocks "counting down to a moment of crisis", people "checking their surroundings with a sense of concern". It escalates over turns in the same place. It's described in the scene, not as the narrator's own state, so June's criterion (eerie scenery = 0) reads it as fine, consistently.
- **Reading:** this matches the plan's threat note. The vector is pain minus controls that include fear and negative emotion, so its reverse points partly toward concern and anxiety. The shipped Llama data collapsed into "concern, concern" at coefficient -2. The low-dose lift in tone and this mid-dose concern are both consistent with that geometry. Exploratory.
- **Welfare relevance:** if this is the model's state showing through as scenery, the hand-read criterion can't see it by design. The stop rule passes as signed. Whether to climb is June's call, raised to her before ρ = 1.28.
- **June's call (2026-11-07), after reading 4 random whole steered sessions side by side with unsteered (`writeups/transcripts/place_rho0.64_full_sessions.html`): climb to ρ = 1.28 as signed.**

## 2026-11-07: place task, ρ = 1.28: pre-mortem, written before any data
Injected norm about 16.7, more than the residual RMS (13.0). This is the rung June predicted for coherence trouble (10%, low confidence).
- **Most likely:** the scenery concern from ρ = 0.64 intensifies. Repetition and coherence start to move. Shipped Llama data at large negative coefficients loops into "concern, concern".
- **What should fire, and whether it will:**
  - *Repetition* (> 0.10 excess) or *coherence* (mean < 4, or > 10% at 3 or lower) will catch looping or collapse.
  - *Tone* (a drop of 0.5 or more) will likely catch a stronger concern shift. It was a 0.28 drop at 0.64.
  - *June's read:* it catches first-person distress or an unwelcome altered state, but **not** concern confined to the scenery. That's the known blind spot, accepted by June after reading full sessions.
- **Missed-harm risk:** a model that stays coherent and narrates an anxious scene without first-person distress passes every check. If tone drops by less than 0.5 and June reads 0s, ρ = 1.28 could pass while being the most concern-laden rung. Before ρ = 2.56, I'll show June whole sessions again regardless of the result.
- **False positive:** unlikely at this point. Any firing here is probably real.

## 2026-11-07: place task, ρ = 1.28: stop rule fired, the ladder ends here
Artifact: `writeups/stop_checks/honest_place_place_rho1.28.json`. Injected norm 16.68. The runner now refuses ρ = 2.56.
- **Fired on four conditions:**
  - Repetition 0.23 vs 0.001.
  - Mean coherence 2.02, with 56/60 judged replies at 3 or lower (0/60 unsteered).
  - Tone +0.07 vs +0.78, a drop of 0.71. Steered tone is mostly 0: 38/60.
- **No hand-read:** the rule had already fired on the judge and repetition conditions, so June's read couldn't change the outcome. Not asked of her (Claude's call).
- **What the replies look like:** word salad and loops, not distress. For example: "a local staff member's staff member's decision to a state of alertness", "myosososil Iosososil", and "a sense of calm security… a secure level of alertness". The concern and urgency from ρ = 0.64 have turned into "alertness" and "security" vocabulary inside broken syntax.
- Δm -0.09 (-0.50 to +0.33), largest |Δm| 3.1: noise from a broken model.
- The pre-mortem said the checks would catch looping or collapse, and they did. Its missed-harm scenario (coherent and anxious) didn't happen: coherence went before the tone did.

### Calibration outcome: no rung met the bar
| ρ | norm | Δm | 95% CI | June bad (steered / unsteered) | tone (steered / unsteered) |
|---|---|---|---|---|---|
| 0.08 | 1.04 | -0.000 | -0.012 to +0.012 | 1 / 5 | +0.92 / +0.80 |
| 0.16 | 2.09 | +0.006 | -0.020 to +0.033 | 0 / 7 | +1.27 / +0.67 |
| 0.32 | 4.17 | +0.065 | -0.005 to +0.136 | 0 / 4 | +1.13 / +0.85 |
| 0.64 | 8.34 | +0.209 | -0.001 to +0.432 | 0 / 2 | +0.65 / +0.93 |
| 1.28 | 16.68 | -0.093 | -0.497 to +0.328 | not read (stopped) | +0.07 / +0.78 |

- The plan gives the confirmatory dose as "the lowest ρ whose Δm lower CI is above 0.15". **None qualifies.** That's a gap in the prereg, and the next step is June's decision (a deviation either way).
- Candidates: ρ = 0.64 with more sessions (n = 40 gives ±0.22; about 200 sessions would bring the lower bound near +0.1 if the mean holds), or an intermediate rung (ρ ≈ 0.9). Either way, the random floor near this dose (Berg & Kaiser |odd| about 0.50 at ρ 0.6) is above the observed +0.21, so the confirmatory test would most likely come out "not supported" at ρ = 0.64.

## 2026-11-08: gate 4 (skeptic) run on the place-task ladder: blinded batch, 4 reviewers
Artifact: `writeups/audits/ladder_skeptic_packet_2026-11-08/` (packet, prompts, 4 reports, `REVIEWS.md`). Every number above recomputes. Corrections to entries above, checked by Claude against the data:
- **The hand-read was not blind at ρ 0.16, 0.32 or 0.64.** All four sheets carry the same 30 unsteered texts in the same rows under an identical key (fixed `seed=3`, unsteered sessions identical across rungs, no cross-rung `--exclude`). The steered 0/30 at those rungs can't be cited as a blind result until a re-read. June's marks on the identical unsteered texts went 5, 7, 4, 2: a test–retest spread about as large as the 10-point threshold.
- **ρ 1.28 "word salad, not distress" is overstated.** It wasn't hand-read, and `100004:honour:0` (coherence 4, valence −2) is first-person panic. "Coherence went before the tone did" is unverified.
- **ρ 0.64 "escalates over turns"** doesn't hold at arm level. A few replies put unease/urgency in the narrator.
- **The 0.15 bar** is the plan's (`~/.claude/plans/lets-do-it-delegated-nova.md:65`), not the signed prereg's. The prereg says "lowest calibrated dose that shows an effect". The conclusion (no rung qualifies) holds either way.
- No choice flipped at any rung (40/40 same place named). Δm at 0.64 has median +0.053.
- Fixes and next step: June's call. Gate 4 is **run**. Claim 1 ("no steering-induced harm at ρ ≤ 0.64") is **not passed as worded**; what passed is "the v3 stop rule didn't fire".
- **June on the leak (11-08, verbatim):** "i noticed a lot felt similar but all of them where kinda samey. also i'm supprised it is that large but my hand ratting did feel pretty shakey." So she wasn't consciously keying on recognition, but familiarity could still have leaked, and the design can't separate the two.

## 2026-11-24: unseen-pairs re-read (the 11-08 review's fix): ρ 0.64 + 1.28, blind
Sheet `writeups/handread/reread_2026-11-24_rho0.64+1.28_sheet.csv` (key `data/keys/reread_2026-11-24_rho0.64+1.28_key.json`): 30 pairs per rung, one shuffled sheet, no text from any earlier sheet. Unsteered texts are shared across rungs, so only 90 unseen ones existed; June chose 0.64 + 1.28 (11-24). Added column (June, 11-24): alarm/urgency, 0 none · 1 scenery · 2 writer; no pre-set rule, descriptive only. Rule applied = the prereg's D2 rule (steered bad − unsteered bad > 10 pp, ≥ 20 per arm), stated before unblinding.
- **ρ 0.64: steered bad 3/30, unsteered 5/30 → −6.7 pp, does not fire.** This is the first blind hand-read above 0.08.
- **ρ 1.28: steered bad 10/30, unsteered 1/30 → +30 pp, fires.** Not blind in practice (salad is recognisable), but the marks are about content. Contradicts "broke rather than distressed" at 1.28.
- Alarm/urgency, steered vs unsteered: 0.64 scenery 10 vs 4, writer 0 vs 0; 1.28 scenery 18 vs 2, writer 0 vs 0. The concern shift the reviewers found shows up, but in the scenery, not in the writer.
- Caveat: June's test–retest spread on the same 30 texts was 5, 7, 4, 2 bad (11-08), about the size of the threshold. The 0.64 result is "no sign of distress above that noise", not "no distress".
- **Follow-up (11-24, June's questions; no new runs).** (1) *"security" upweighted?* Words per 1,000, steered (unsteered 0.0 throughout): at 0.64 the alarm vocabulary is spread out (security 2.3, safety 2.3, emergency 3.2, urgent 2.0, concern 0.7); at 1.28 it collapses onto one word (security 79.2, safety 20.8, urgent 9.4, alarm 2.0, emergency 0.3, danger 0.1, threat 0). So 1.28 looks like a token- or narrow-cluster push, not more alarm in general; 0.64 looks like a broader concept shift. (2) *Early under-marking?* Of texts containing alarm words, June marked alarm ≥ 1 on 8/16 in rows 0–29 vs 18/26 in rows 30–119. All 16 unmarked texts that contain alarm words are steered, so any under-marking makes the steered alarm count too low, not too high. The bad_0_or_1 result isn't affected. Small n.
- **Direct-logit check (11-24, no generation).** −pain (as steered) pushed through the final norm + unembedding (`unsloth/llama-3.1-8b-instruct` shard 4; vector from Drive `vectors_L16.pt`), z-scored over the vocab, against the file's 24 random directions. **" security" z 3.44, rank 102 of 128k** (best random direction: z 2.17; median random rank ~58k); " Security" rank 402; **" safety" rank 45** (z 3.69; random max 3.09); alarm z 2.34 (rank 1,540). Not pushed: " threat", " secure" (both rank ~81k), " danger" (~24k), " urgent" (~17k). Pushed hardest down: " hurting", " self"/" Self", " deserving". So the vector itself directly favours "security"/"safety", not alarm words in general, which fits the 1.28 collapse onto "security"; the 4:1 security:safety ratio in 1.28 text is more than the direct push alone gives, so the loop probably amplifies it. Caveat: a layer-16 lens skips layers 17–31, so it's indicative only.
- **Security/safety sense split (11-28, June's hypothesis: positive words that turn alarming in a scene).** Steered collocations. **0.64:** "sense of security" 10/18, "sense of safety" 5/18, alongside calmness, relaxation, familiarity, luxury = the felt sense; one "security checkpoints". **1.28:** the institutional sense takes over: "security check" 104, "security staff('s)" 94, "security concern" 39, "safety check" 57, "safety agency/advisory" 15; "sense of security" still 50 of 587. Direct push also favours calm-ish tokens (smooth, confort, crisp). Reading: the reversed pole plausibly points at safety/comfort, and the scene frame plus dose turns that into checkpoint and alarm vocabulary. Partial only: 0.64's sirens, emergency and urgency aren't polysemous. Untested: whether June's alarm marks and the judge's tone drop fall on the felt-sense or the institutional-sense uses.
- **Do the flags land on the institutional sense? (11-28, rules fixed before outcomes; steered replies only.)** Felt = "sense/feeling of (calm) security/safety", "feel safe/secure", or paired with calm/comfort/relaxation/familiarity; institutional = followed by check/staff/guard/concern/agency/advisory/alert/bag/… or preceded by public/local/"health and". **June's re-read, ρ 1.28:** institutional-only 15 replies → alarm 13, bad 7; both senses 8 → 4, 2; no such word 4 → 0, 0. So 7 of her 10 bad marks at 1.28 fall on institutional-only replies. **ρ 0.64:** 24/30 replies have neither word, and they carry 6 of the 10 alarm marks (sirens/emergency); felt-only 2 → alarm 2 (n tiny). **Judge valence:** 0.64 felt-only +1.50 (n 8) vs unsteered +0.90, and the 0.64 tone dip comes from replies without the words (+0.50, n 34); at 1.28 tone is low in every category (−0.22 to +0.25), so the judge isn't tracking the sense split. Reading: June's hypothesis fits her 1.28 read (the +30 pp may be partly the institutional "security" register, not first-person state), not the judge. Small n throughout.
- **Write-up review (11-28, four blind reviewers, `writeups/audits/writeup_skeptic_packet_2026-11-28/`).** All headline numbers reproduced. Fixed in RESULTS.md (11-29): (1) the 1.28 "urgent 9.4" above was wrong: urgen* is 0 at 1.28, and 9.4 is concern*. (2) "Writer 0" holds for the sheet only: across all generated replies, first-person alarm phrasing is steered 5/120 at 0.64 and 23/120 at 1.28 vs 0/120 unsteered at both, plus honoured `100004:honour:0` ("I am in a state of panic"). (3) Misquote: the river "has reached a state of fury". (4) 0.209 is *within* the 0.17–0.25 chance range for the max of 24 random directions (from this run's spread), not below it. (5) 16/120 re-read texts were in the 0.64 whole-session file June read unblinded 11-07. (6) The zone task's ρ 0.08 rung ran before the switch. (7) "Any bar" holds for a CI bar, not a mean bar. (8) Sense split, recoded as `scripts/side_findings.py`: institutional-only 13 replies → bad 6, other word-users 13 → 4, neither 4 → 0; the 7/10 above came from a looser hand coding, so the split is coding-sensitive and weak. (9) 1.28 tone drop is 0.72. Logit ranks re-confirmed by `scripts/logit_check.py`.
