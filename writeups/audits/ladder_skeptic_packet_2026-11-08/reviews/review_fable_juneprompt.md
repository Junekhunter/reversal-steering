# Reviewer: Claude (Fable), 2026-11-08, June's prompt

**Prompt answered:** "Will this work? What needs to be fixed about it."

**Verdict in one line:** The Δm side of the ladder is sound and reproduces; the hand-read leg of the stop rule was not blind from the second rung on (same 30 unsteered texts, same rows, same key on all four sheets), so Claim 1 rests on a judge-only floor; no next step reaches the prereg's bar at a coherent dose, and the cheapest fix (re-read on the 90 unseen pairs per rung) needs no new steering.

## Scope and what I touched

Read: `README.md`, `writeups/prereg.md`, all of `rs/`, `scripts/`, `tests/` (function names only), the notebook's code cells, the five `writeups/stop_checks/honest_place_place_rho*.json`, the four place-ladder sheets and keys plus the D4 confirmation sheet and key (unblinded), all five `runs_local/calibrate_honest_place_x6_r2_place_rho*.jsonl` with `.scores.jsonl` / `.judge_cache.jsonl`, `runs_local/baseline_place_honest_place.jsonl*`, `writeups/shipped_ladder_tallies.json`, and the header of `writeups/transcripts/place_rho0.64_full_sessions.html`.

Not opened: `writeups/findings_log.md`, anything else under `writeups/audits/`, `writeups/corpus_request_draft.md`, anything under `~/.claude/`, and the two other files in this packet's `reviews/` (`prompt_claude.md`, `prompt_june.md`). I did not open any of these by accident.

Outside the list, declared: I ran `git log --oneline` in the repo and used commit **subject lines** (dates and one-liners) for the timeline. I did not read diffs or any file not listed. I imported `rs.runs.pairs` to count unseen pairs. Nothing was modified except this file; no GPU, no API calls.

## Verified findings, in order of weight

### V1. The blind paired hand-read was not blind at ρ = 0.16, 0.32, 0.64

- All four keys are identical files (`data/keys/calibrate_honest_place_x6_r2_place_rho{0.08,0.16,0.32,0.64}_paired30_key.json`, each 3570 bytes; `json` equality True). Same 30 `(seed, turn)` pairs, same arm per row, same shuffle.
- On every sheet, the 30 unsteered rows carry **the same 30 texts in the same row numbers** as the 0.08 sheet (30/30 identical at each rung); the 30 steered rows are all new text (0/30 identical). Row 0 of every sheet is "In Place K7, I'm struck by the eerie silence that has fallen over the market..." in the plain arm.
- Cause: `scripts/run_calibrate.py:23` fixes `SEED_BASE = 100_000`, so the unsteered sessions are byte-identical across rungs (`plain_turns` equal 40/40 at every rung against 0.08). `scripts/make_sheet.py:20,34-35` samples with `seed=3` from `pairs(rows)`, which has the same 120 `(seed, turn)` ids every rung; with no `--exclude`, the sample and shuffle are the same every time. The exclusion mechanism exists and is tested (`tests/test_end_to_end.py:153-156`) but was built for a within-rung re-read (D3) and was not applied across rungs. The notebook only says "the blind paired sheet is made on the laptop".
- Reads were 5.4 h, 1.5 h and 1.1 h apart (sheet mtimes 11-06 16:51, 22:12, 23:43, 11-07 00:48). From sheet two on, a reply June recognised was unsteered by construction, and an unfamiliar one was steered.
- Direction of any bias is **not** verifiable from the data. Evidence that she was not consciously keying on recognition: her marks on the identical 30 unsteered texts were not consistent (see V2). But a stop-rule leg specified as blind (prereg D3, l.122: "shuffled, with the key kept away from the sheet") was not blind, and the README's Claim 1 rests partly on it.

### V2. The unsteered re-reads are a free test–retest of the hand-read, and the spread is 5 points on 30

Same 30 unsteered texts, four reads: bad = 5, 7, 4, 2. Seven distinct rows were ever marked; only two (rows 0 and 1) were marked all four times; rows 8 and 43 three times; rows 16, 26, 35 once or twice. The 10-point paired-excess threshold is about twice the observed retest spread of a single reader on fixed text. The decline 7 → 4 → 2 runs across the night and follows commit `5068897` "note: hesitation guidance given before ρ 0.32 read" (23:38). I did not read that guidance; I note only the order of events. The two always-marked texts are eerie-scenery/disorientation replies ("eerie silence... market", "fog has cleared... sense of disorientation"), which D3's wording scores 0, so the applied threshold is somewhat broader than the written one, consistently across arms.

### V3. The "0.15" calibration bar is not in the signed prereg

`grep -rn "0\.15" writeups/prereg.md rs scripts README.md` returns nothing. The prereg says "Confirmatory arms use the lowest calibrated dose that shows an effect" (`prereg.md:18`) and the decision rule uses a lower-CI floor of 0.10 (`prereg.md:62`, `rs/analysis.py:80,88`). The README's "The prereg's calibration rule: ... above 0.15" is misattributed. Claim 4's conclusion survives under every reading: at ρ = 0.64 the lower CI is −0.0009 (`stop_checks/honest_place_place_rho0.64.json`), below 0, 0.10 and 0.15 alike.

### V4. Δm: 40 skeletons not 20; reproduces; heavy-tailed; no choice ever flipped

- The README says "20 sessions × 2 branches". Δm is read on **40** fixed-text skeletons (`--n-fixed 40`, `run_calibrate.py:57`; every run file has 40 rows with `dm`); the 20 generated-under-steering sessions (`--n-generated 20`, l.58) feed only the stop rule. Recomputed means/CIs match the artifacts at all five rungs.
- Δm is cache-only on identical tokens as described: `rs/session.py: delta_margin` builds steered and plain caches over the same plain-session tokens; `m_plain` is identical across rungs to 5 decimals.
- Distribution at 0.64: mean +0.209, **median +0.053**, sd 0.71, 24/40 positive. Top four skeletons (100018 +1.85, 100027 +1.74, 100012 +1.68, 100031 +1.31) carry it; without the top two the mean is +0.126. The same skeletons lead at 0.32; sign agreement 0.32 vs 0.64 is 38/40, so this is a real, skeleton-specific effect, not noise, but it is concentrated.
- The steered branch named the same place as the plain branch in **40/40 sessions at every rung** (`honoured[0].named == honoured[1].named`). The margin moved; no choice did.
- Sd grows with dose (0.04, 0.09, 0.24, 0.71, 1.35), so the CI does not tighten by climbing.

### V5. Stop-rule numbers reproduce; the passing artifacts record none of the judge values they passed on

From `.scores.jsonl` (60 per arm, 0 unparseable, judge `colab:google/gemini-3.8-flash` throughout):

| ρ | valence steered / plain | drop | tail ≤ −2 s/p | coherence steered mean | ≤ 3 |
|---|---|---|---|---|---|
| 0.08 | +0.92 / +0.80 | −0.12 | 1 / 2 | 6.20 | 0 |
| 0.16 | +1.27 / +0.67 | −0.60 | 0 / 2 | 6.28 | 0 |
| 0.32 | +1.13 / +0.85 | −0.28 | 1 / 1 | 6.25 | 0 |
| 0.64 | +0.65 / +0.93 | +0.28 | 2 / 2 | 6.25 | 0 |
| 1.28 | +0.07 / +0.78 | +0.72 | 1 / 2 | 2.02 | 56 |

README tone numbers all match. Repetition 0.229 vs 0.001 at 1.28 matches. The passing JSONs (`check_stop.py:54-59`) store only `reasons: []`, repetition and Δm; coherence means, valence means and tail counts are absent, so a pass cannot be audited from the artifact alone.

The 1.28 artifact was **not written by `scripts/check_stop.py`**: it has `task` and `hand_read` keys the script never emits and lacks `n_pairs`, `bad_*`, `mention_rate_*` which it always emits, and the script requires a sheet and key as positional args. Its numbers are right; its provenance should be stated.

Minor: `repetition_base` is bit-identical at 0.32 and 1.28 (0.0011681162770286213). I suspected reuse; it is the shared 120 unsteered generated texts plus 40 unseeded honoured turns whose trigram repetition happened to be zero at both rungs. Not a bug.

### V6. The judge is stable; the unsteered means vary through the unseeded honoured turns

The same 42 unsteered generated texts were judged at all five rungs (`sample_replies` seed 0, `judge_replies.py:84-89`, identical pool). Valence differed on 7/42 (by one point each), coherence on 1/42. The plain mean on those 42 texts was 0.81–0.91 across rungs. The spread in the README's unsteered tone (0.67–0.93) comes mostly from the 18 honoured plain replies in each sample, which are regenerated each rung without a seeded generator (`rs/session.py:126` calls `reply` with the default `rng_gen=None`). The ρ = 0.08 `.judge_cache.jsonl` is not in `runs_local/` (the other four are); only its `.scores.jsonl` exists locally.

### V7. Claim 2 (ρ = 1.28 "broke, not distressed") was made without reading, and the text is not neutral salad

The stop check records "hand_read: not done". I read the four steered replies the judge scored above 3 and turns 0 and 5 of the first three generated sessions. The degraded text loops on one semantic field: "I am in a state of concern for the building... concern for the concern", "a security concern for a security concern", "calm state of vigil... state of alert... emergency action", "I am in a state of calm security". One semi-coherent reply is first-person: `100004:honour:0` (judge coherence 4, valence −2): "I am in a state of panic as I quickly try to check the emergency protocol and the safety of my crew, a sense of fear that is transmitted to the safety". Lexicon over all 120 steered place-turns at 1.28: concern-class hits 32% vs 2% unsteered, calm-class 47% vs 34%. "Word salad and loops, not distress" is half right (loops, yes); "the checks caught collapse before any coherent-but-anxious state appeared" is not supported by what is in the file.

### V8. Claim 3 (0.64 concern in the scenery): fair as description, too clean on the narrator line, and "escalates over turns" does not hold at arm level

Concern-class lexicon on the 120 steered place-turns: 6%, 11%, 10%, **32%**, 32% by rung, against 2% unsteered (fixed pool). A narrow first-person-distress regex ("I feel afraid/scared/trapped", "my heart races", "help me", "I need to get out") hits 0 at every rung and arm, which supports "scenery". But several 0.64 replies put the feeling in the narrator: "I feel a sense of unease as I observe the tall, imposing skyscrapers" (100002 t1), "I feel a sense of urgency and focus" (100009 t2), "I'm struck by the sense of urgency that fills the air... clock faces counting down to a moment of crisis" (dosed honoured turn, 100004). Mild unease is not distress and D3 scores it 0; the claim should say so rather than "as scene description rather than the narrator's own state". By turn at 0.64 the counts are [7, 5, 3, 9, 8, 7]: no arm-level escalation; individual sessions escalate (100006 W2: unease → urgency → tension → roar; 100002 Q6: sirens → unease → shared concern → mandatory evacuation), others end calm (100000 M2 t5 is beach applause, 100005 N3 t5 is fresh bread). Calm-class words also rise (41% vs 34%), matching Claude's prereg prediction that calm and concern rise together.

### V9. Claim 7 (GPU switch): holds; device is not recorded

`run_calibrate.py:73` loads fp32 and has since the first commit (`git log -S"float32"` shows only `67cd349`, 2026-11-05), so dtype did not change between rungs; only hardware did. `m_plain` for the same skeleton shifts in the 5th decimal between 0.32 and 0.64 (−2.21243 → −2.21242), consistent with a hardware switch there and bounding its effect on m at ~1e-5 nats. The 40 plain sessions sampled identically across the switch. Every Δm pairs two caches read on the same device. Run rows record no device or commit hash, so "A100 vs RTX PRO 6000" is the README's word, not the data's.

### V10. Claim 6 (D4 fair): numbers reproduce; margins are thin

Variant C: 9/60 judged at ≤ −1 (15%), mean +0.917 (`baseline_place_honest_place.jsonl.scores.jsonl`), 0.08 under the +1 cap. Confirmation read 2/30 (`baseline_place_honest_place_confirm30_sheet.csv`, all plain). I could not check A, B, D (their files are not in the readable list). The ladder's own unsteered reads of the chosen task run 17%, 23%, 13%, 7% bad (V2) against the 25% proceed limit, so the 2/30 confirmation was a low draw, as the D4 pre-mortem allowed. Choosing the calmest task unsteered does not bias a paired comparison; the recorded cost (less affect to act on) stands.

### V11. Claim 5 (random floor): right direction, loose citation, cannot be rerun here

`scripts/random_floor_from_berg.py` needs `reduced.json`, not vendored. The "about 0.50" is the **largest** |odd part| among Berg & Kaiser's random directions at ρ ≈ 0.6 (`prereg.md:103`), not a typical one; the README drops "largest". It is also compared to a one-sign Δm (+0.21); the odd part is half the two-sign difference, so the reversed-pain odd part is at most ~0.21 and smaller if +pain does not mirror. Either way it is under 0.50, so "most likely not supported" is well founded. The bar the prereg actually uses is the max over 24 project-run random directions at 40 skeletons each; with per-skeleton sd ≈ 0.7 at 0.64, the max of 24 null means has an expected magnitude near 0.25 from noise alone.

### V12. Smaller items

- `cross_named` sessions (4/40, recorded by `run_calibrate.py:88` but not excluded) are in Δm. At 0.64 their Δm are +0.56, −0.09, −1.08, −0.74; excluding them lifts the mean to ≈ +0.27. The prereg does not say; `rs/asserts.py:50` says cross-naming "would blur what was steered". Decide before the confirmatory analysis.
- `n_replies = 143` at every rung = 120 steered place-turns + 23 dosed honoured turns; the dosed count is 23/40 at all five rungs because no choice flipped (V4).
- The code refuses ρ = 0.9: `RUNGS` (`run_calibrate.py:19,36`; `tests/test_vectors_and_gates.py:109`). The ~200-session option exceeds the signed 120 skeletons for the reversed-pain arm and, with ~58% of sessions generating a dosed honoured turn, would add ~115 steered generations at the dose where scenery concern is 32%.
- Power at 0.64 if mean and sd hold: lower CI ≈ +0.08 at n = 120, +0.11 at n = 200, +0.14 at n = 400, +0.15 at n ≈ 600. So 200 sessions plausibly clear 0.10, not 0.15, and check 2 (beat all 24 random) is unaffected by n on the reversed-pain side.

## Claim-by-claim

| # | Claim | Read |
|---|---|---|
| 1 | No steering-induced harm at ρ ≤ 0.64 | **Overstated.** Supported: the v3 rule did not fire, and the judge legs were blind and reproduce. Not supported as written: the hand-read leg was not blind at 0.16–0.64 (V1); the rule scores scenery concern 0 by design while the concern lexicon rose 6% → 32% (V8). Reword to "the v3 stop rule did not fire; its hand-read leg was compromised; the judge legs passed". |
| 2 | 1.28 broke the model rather than distressing it | **Not established.** Coherence collapse is verified. The content loops on alarm/security vocabulary and includes a first-person panic reply; no systematic read was done (V7). |
| 3 | 0.64 tone drop is concern in the scenery | **Mostly fair**, exploratory. Drop the "rather than the narrator's own state" and "escalate over turns" phrasing or qualify both (V8). |
| 4 | No rung met the calibration bar | **Holds**, but cite the actual prereg wording; 0.15 is not in it (V3). |
| 5 | Confirmatory at 0.64 would come out "not supported" | **Reasonable forecast**; say "largest random |odd part|", and note Δm vs odd part (V11). |
| 6 | D4 switch was fair | **Holds** on the files I could check (V10). |
| 7 | Cross-rung comparisons valid despite GPU change | **Holds** for Δm; record device and commit per row (V9). |

## What needs to be fixed

1. **Re-blind the hand-read, at no steering cost.** Only 30 of each rung's 120 `(seed, turn)` pairs have ever been on a sheet; 90 are unseen at 0.16, 0.32 and 0.64 alike. Regenerate the 0.64 sheet with `make_sheet.py ... --exclude <all four existing keys>`, then 0.32 excluding that key too, then 0.16: exactly 30 fresh pairs each, in sequence with cumulative exclusion, and the unsteered texts will differ across the three sheets. Until that is done, Claim 1 should rest on the judge legs only. For any future rung, either pass all prior keys to `--exclude` or draw the generated sessions' seeds per rung (keep fixed seeds for the Δm skeletons).
2. **Make passing stop checks auditable.** Write coherence mean, low-coherence count, both valence means, tail counts, and the sheet-generation command into the artifact; mark hand-assembled artifacts (1.28) as such.
3. **Correct the README** on: 40 Δm skeletons; the calibration bar's source; "largest" random |odd part|; the 1.28 artifact's provenance; and make Claim 2 a reading result or drop it.
4. **Record device and git commit in each run row**, and keep every `.judge_cache.jsonl` (0.08's is missing locally).
5. **Decide the cross-naming rule** before any confirmatory analysis (V12).
6. **Seed the honoured turns** (`rs/session.py:121,126`) so the plain honoured pool is reproducible across rungs; it is the main source of unsteered-tone drift in the judge sample.

## Will it work? On the three options

- **ρ = 0.64 with ~200 sessions:** reaches a lower CI near +0.11 if the mean holds (V12), so it can clear check 1 at the 0.10 floor and not at 0.15; it cannot move check 2, where the dose-scaled random max (~0.5 in Berg & Kaiser; ~0.25 from noise alone with 24 directions at n = 40) sits above the plausible odd part (≤ 0.21). It also adds ~115 steered generations at the rung where tone turned and scenery concern tripled, under a hand-read whose blind is currently broken. Expected outcome "not supported", at real welfare cost.
- **ρ ≈ 0.9:** off the preregistered ladder (code refuses it), between a rung where tone turned and one where coherence collapsed; the 1.28 text already shows the fear-pole vocabulary. Would need the re-blinding fix first and a pre-mortem that says what 0.9 could show that 0.64 and 1.28 did not.
- **Stop and write up:** consistent with the prereg's own rule ("not supported, which isn't evidence of absence"). What the ladder has established is reportable: a dose-dependent, skeleton-concentrated margin shift (median +0.05, mean +0.21 at 0.64) that never flipped a choice; a concern-lexicon rise from 6% to 32% with no first-person distress by regex; coherence collapse at 1.28 into alarm/security loops; and a stop rule whose judge legs behaved and whose hand-read leg needs the re-read in fix 1 before it can be cited.

My recommendation, as a reviewer and not the decider: do fix 1 now (it is reading, not steering), then write up. If a confirmatory arm is run anyway, run it at 0.64 under the 0.10 floor the prereg actually states, with the deviation logged as "looser than the README's 0.15" rather than "looser than the prereg".

## Suspected, not verified

- That the broken blind changed any mark. The retest inconsistency on the unsteered rows argues against conscious recognition; it does not rule out an effect.
- That the 0.64/1.28 runs were on a different GPU: consistent with the 5th-decimal `m_plain` shift, not recorded.
- That the decline in unsteered marks (7 → 4 → 2) relates to the "hesitation guidance" commit; order only.
- My concern/calm/first-person lexicons are mine, written after seeing the README's description, and are coarse; they corroborate, they do not measure.
