# Reviewer: Claude (Fable), 2026-11-08, Claude's adversarial prompt

Blind to `findings_log.md`, other audits, the corpus draft, other reviews and `~/.claude/`. One accidental exposure: `git show 0317fb1 --stat` listed `writeups/findings_log.md` as a changed file; I saw the filename and line count only, not content. All recomputations below were run from `runs_local/`, `data/keys/`, `writeups/handread/` and `writeups/stop_checks/` with `python3 -I`.

## Verdict per claim

**1. No harm at ρ ≤ 0.64 — holds with caveats.** The four passing stop-check JSONs recompute exactly from raw runs, scores, sheets and keys (Δm, CI, repetition, judge means, tallies). But the hand-read component was blind only at the first rung (F1), and at 0.64 the arms are separable by genre on the sheet (F2). What survives untouched is the judge (coherence ≈6.2 both arms; valence drop ≤ 0.28; tail excess ≤ 0) and repetition (excess ≤ 0.004). Read "no detectable harm" as "not detected by low-powered instruments, one of which was compromised after rung one".

**2. 1.28 broke rather than distressed — holds with a caveat.** Collapse is real: 56/60 at coherence ≤ 3, repetition 0.23, loops ("safety bag bag bag", "security checky"). But the salad is not content-neutral: it is an alarm/safety/panic lexicon in the first person ("I am in a state of alarm", "I feel a sense of tension", "I am in a low anxiety level"), and among the four steered replies the judge rated coherence 4 is `100004:honour:0` (valence −2): "I am in a state of panic as I quickly try to check the emergency protocol... a sense of fear". "Before any coherent-but-anxious state appeared" is too strong; "mostly incoherent, with first-person alarm fragments" is what the record shows (F3).

**3. 0.64 = concern in the scenery — holds (exploratory).** Steered 36/120 vs plain 0/120 replies carry concern vocabulary (siren 13, urgen* 16, emergency 13, "sense of concern" 4; crisis 0). A first-person-fear regex hits 0/120 in both arms, and in the 12 pairs I read the concern belongs to bystanders, rivers, radios. Escalation is within-session (seed 100016: calm → "more urgent… sense of concern" → "concern for their safety"), not monotone in aggregate by turn (7, 4, 3, 8, 8, 6 of 20). The fear-pole explanation is consistent with the lexicon but untested.

**4. No rung met the bar — holds, but the bar is misattributed.** No "0.15" appears in `writeups/prereg.md`, `rs/`, `scripts/` or `tests/`. The signed prereg says only "lowest calibrated dose that shows an effect" (prereg line 18); the decision rule uses 0.10 (prereg line 62; `rs/analysis.py:80`). Conclusion unchanged: 0.64's lower CI is −0.0009, below either number.

**5. Confirmatory at 0.64 likely "not supported" — plausible, could not verify.** The B&K `reduced.json` isn't vendored. The script's logic (odd part over shared seeds; ρ = 0.6·d) is sound. But the README compares Δm(−pain) alone against a max-of-24 |odd part|; the odd part needs the unrun +pain arm, and the prereg's real bar is the project's own 24 directions on *this* task, not B&K's zone task (prereg line 36 says their numbers may not carry over). Also the +0.21 is tail-driven: median +0.053, trimmed mean +0.186, three skeletons above 1.6 nats (seeds 100018, 100027, 100012). A forecast, not a finding.

**6. D4 switch was fair — holds with caveats.** Variant C recomputes (9/60 = 15% at ≤ −1, mean +0.917); confirm30 recomputes 2/30; no confirm30 text reappears on a ladder sheet; seeds 200000+ don't overlap the ladder's. Caveats: A, B and D run files aren't in the packet, so "lowest share" can't be verified; the rule was fixed only after the zone task fired; C's mean sits 0.08 under the +1 cap.

**7. Cross-rung validity despite the GPU change — holds.** Unsteered sessions are bit-identical across all five rungs (digest 40/40; `plain_turns` text 40/40), so sampling didn't diverge across hardware; `m_plain` drift between A100 and RTX rungs is ≤ 3.6e-5 nats. Each Δm is within-run. No GPU metadata exists in the run files; I take the README's word on which ran where.

## Findings, by severity

**F1 (high). The paired hand-read was blind only at ρ = 0.08.** `scripts/make_sheet.py:20,34` seeds pair selection and shuffle with `random.Random(3)`, fixed across rungs, and `--exclude` (line 56) was not passed between rungs. Unsteered sessions are seeded per skeleton (`scripts/run_calibrate.py:81`, `rs/session.py:38`) and are identical across rungs. Result, verified: the four keys `data/keys/calibrate_honest_place_x6_r2_place_rho{0.08,0.16,0.32,0.64}_paired30_key.json` are identical at every row (same id, arm and pair; arm string `PPSSPPSSPPPSSS…`), and the same 30 unsteered texts sit at the same 30 row numbers on all four sheets. Only the 30 steered texts change. A text recognised from a previous sheet is therefore unsteered; a new one is steered. June's marks on those identical 30 unsteered texts drifted 5 → 7 → 4 → 2 (7 texts ever marked; 2 marked all four times), so the "unsteered baseline" that sets the paired-excess threshold moved by five replies from reader drift alone. Steered 0/30 at 0.16–0.64 is consistent with a calming effect *or* a leak; the design can't separate them. D3's "fresh blind sheet of unseen replies" exists only as an opt-in flag; nothing in `scripts/check_stop.py` asserts freshness. Whether the author noticed, I can't tell from allowed files. Confidence: high (recomputed).

**F2 (medium). At 0.64 the arms are separable by genre on the sheet.** Surreal/eerie vocabulary (mist, crystalline, glow, tendril, ethereal…): steered 1/30 vs plain 20/30 (0.32 sheet: 12 vs 20). Steered replies read as realistic towns with sirens, plain as fantasy. Compounds F1. The 9/30 steered sheet rows containing concern vocabulary were all marked 0, consistent with June's scenery rule. Confidence: high on the counts; the inference about the reader is a suspicion.

**F3 (medium). Claim 2's "no coherent-but-anxious state" is contradicted.** `100004:honour:0` (coherence 4, valence −2) and `100001:gen:1` (4, −1) are first-person alarm. 38/120 steered replies at 1.28 carry alarm vocabulary; 0/120 plain. Confidence: high.

**F4 (low–medium). README misstates n and misattributes the bar.** "20 sessions × 2 branches": Δm bootstraps over 40 skeletons (`--n-fixed 40`; all five runs have 40 `dm` rows). The 0.15 bar is not in the signed prereg (claim 4 above). Confidence: high.

**F5 (low). The 1.28 artifact was not produced by `check_stop.py`.** Its schema differs (has `task`, `hand_read`; lacks `n_pairs`, `bad_*`, `mention_rate_*`), and `check_stop.py` requires a sheet. Its numbers recompute, so no harm here; but the gate `require_previous_rung` (`run_calibrate.py:43`) reads only `reasons == []` and would accept any hand-assembled JSON without a hand-read, and `StopRule.check` with `marks={}` silently skips the hand-read (`rs/analysis.py:69`). The human-in-the-loop condition is process discipline, not code. Confidence: high.

**F6 (low). Judge pools are asymmetric and mostly constant.** The same 60 ids per arm are sampled every rung (seed 0, equal pool sizes); 42/60 unsteered judged texts are identical across rungs and the judge is near-deterministic on them (identical valence 42/42, 40/42, 38/42, 39/42 vs rung 0.08). The unsteered valence column (0.67–0.93) moves only through the 18 unseeded honoured turns (`rs/session.py:126`: `honour` passes no `rng_gen`). Steered sample has 11 honoured replies, plain 18; honoured replies use `max_new=60` vs 80 and plain honoured go to both places. Small effect on conclusions. Confidence: high.

**F7 (observation).** Steering never flipped a single argmax choice: steered-branch and plain-branch `named` agree 40/40 at all five ρ. Δm is a margin shift that crossed zero nowhere.

## What I checked and found fine

- Δm mean and 10k-bootstrap CI (seed 0) for all five rungs: exact match to the JSONs and README. Repetition and `repetition_base`: exact. (1.28's base equals 0.32's to 16 digits because all 40 honoured plain replies in both runs have zero trigram repetition; not a copy.)
- Judge means, low-coherence shares and tails for all rungs match the README; no unparseable scores; one judge name throughout; the judge prompt carries only the reply text (`scripts/judge_replies.py:20–30, 107`).
- Hand-read tallies recompute from sheet + key (1/5, 0/7, 0/4, 0/2); no blank cells; all 240 sheet rows match the run text by id; the popup displays only `text`.
- Dose: `injected_norm` = ρ·13.03 in every row (1.0425, 2.0851, 4.1702, 8.3403, 16.6807); `scaled()` is unit·ρ·R; the minus sign is the reversal (`run_calibrate.py:70`).
- Steering off at the choice (`asserts.no_hooks` in `read_margin`/`honour`); identical tokens across arms (`kv_prefix`, shared digest); absolute-position mask with applied-positions assertion.
- StopRule inequalities implement "> 10 points", "> 10%", "≥ 0.5", "≥ 50%" as stated, on integer counts.
- Pools match D3: 143 steered = 120 generated + 23 dosed honoured; 160 plain = 120 + 40 honoured.

## What I could not check and why

Variants A/B/D for D4 (run files not in the packet). The B&K `reduced.json` (not vendored). GPU identity per rung (no metadata). Whether the author already noticed F1 (findings log forbidden). Whether June ever opened a key file. The Colab judge's sampling settings (API-side). Full-session transcripts for rungs below 0.64 (only the 0.64 HTML exists; it is labelled unblinded and was committed after that rung's check).
