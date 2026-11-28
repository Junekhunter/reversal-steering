# Reviewer: Claude (Opus), 2026-11-28, June's prompt

**Question:** "Will this work? What needs to be fixed about it."

**Verdict:** Yes, with fixes. The headline holds up: no usable dose, the stop rule fired at ρ 1.28, the blind re-read counts are right, and the logit ranks are right. Every core number I could recompute from `runs_local/`, the sheets and the keys came out the same. The problems are in the side findings. One table cell is wrong. The noise-floor sentence contradicts itself. The quick take's main framing ("rather than as first-person alarm") goes further than the data: unsampled 0.64 replies and a 1.28 honoured turn contain first-person urgency and panic. And the quick take drops caveats that RESULTS.md keeps. All of these are wording fixes. None of them changes the conclusion.

**Scope and process notes.** I read the packet README, `quicktake.md`, `writeups/RESULTS.md` and `writeups/prereg.md`, plus code in `scripts/` and `rs/`, the sheets, keys, stop checks and run files. I did not open `findings_log.md`, `writeup_outline.md`, other audits, `~/.claude/`, or any other review. While listing the packet I saw the filename `reviews/prompt_claude.md` in `ls` output but did not open it. Scratch scripts are in `/tmp/claude-1000/review_opus_j/`. I used `python3 -I` throughout, and the repo `.venv/bin/python -I` (CPU torch) for the logit check. I modified nothing else.

---

## What I verified (recomputed)

| Claim | Source | Result |
|---|---|---|
| Ladder Δm, 95% CI, by skeleton (n=40) | `runs_local/*rho*.jsonl` + `rs/analysis.boot_ci` | **Exact match** at all five rungs (e.g. 0.64: +0.209, −0.001 to +0.432; 1.28: −0.093, −0.497 to +0.328). |
| 0.64 "carried by a few skeletons (median +0.05)" | same | Median 0.053. The top 3 skeletons (1.85, 1.74, 1.68) carry 63% of the summed Δm. **Holds.** |
| No choice flipped, 40/40 | `honoured[].named` in both branches | 0 flips at every rung, with 23/40 naming the steered place at every rung. **Holds.** |
| 1.28 fail: repetition 0.23 vs 0.00, coherence 2.0 | `writeups/stop_checks/honest_place_place_rho1.28.json` + recompute | Repetition 0.229 vs 0.0012. Coherence 2.02, and 56/60 judged replies scored ≤ 3. **Holds.** |
| 1.28 "tone drop 0.71" | scores files | Recomputed: 0.7167, which rounds to **0.72**. Trivial. |
| ρ scale | `injected_norm` / 13.03 | 0.080 … 1.280 exactly. The quick take's "about 1.3× a typical activation" is fair. |
| Blind re-read: 0.64 3/30 vs 5/30; 1.28 10/30 vs 1/30 | `writeups/handread/reread_2026-11-24_rho0.64+1.28_sheet.csv` + `data/keys/reread_…_key.json` | **Exact.** 30 complete pairs per rung. Pass and fail follow from `StopRule` thresholds (`rs/analysis.py:69-76`). |
| Rater noise "2 to 7 across four earlier sheets" | the four `…place_rho{0.08..0.64}_paired30` sheets | The same 30 unsteered texts appear on all four sheets, marked 5, 7, 4 and 2 bad. **Holds.** |
| Scenery 10 vs 4, 18 vs 2; writer 0 | re-read sheet `alarm_0_1_2` column | **Exact.** No row anywhere is coded 2. But see the issues below about what this sample can support. |
| Task baseline 2/30 bad | `baseline_place_honest_place_confirm30_sheet.csv` | 2/30. **Holds.** |
| L16 vs shipped vector cosine 0.34 | `data/pain_axis_shipped/…pain_vectors.pt` (`s2_pain_vector`) vs `data/vectors_L16.pt` | 0.343. **Holds.** I did not check the 0.99999 reproduction, because it needs a forward pass. |
| Direct logit: " safety" 45, " security" 102 of 128k, beyond all 24 random | `vectors_L16.pt` + `lm_head` and `model.norm` from the HF cache (`/tmp/claude-1000/review_opus_j/logit.py`) | **Exact**: 45 and 102. Across 24 random directions × both signs, the best ranks are 206 (" safety") and 565 (" security"). " threat" (81085), " danger" (23851) and " secure" (80964) are not pushed. " hurting" and " self" are 2nd and 4th from the bottom, and " deserving" about 14th from the bottom. |
| Phrase counts: "security check" 104, "security staff" 94, "security concern" 39, "safety check" 57 | 1.28 steered generated replies, exact `\bphrase\b` | **Exact** (104 / 94 / 39 / 57). |
| Word rates at 0.64 (2.3 / 2.3 / 3.2 / 2.0 / 0.1 / 0) and at 1.28 security 79.2, safety 20.8, emergency 0.3, alarm 2.0, threat 0 | steered *generated* replies, stem regex `\bsecur\w*`, `\bsafe\w*`, `\bemergenc\w*`, `\burgen\w*`, `\balarm\w*`, `\bthreat\w*`, per 1,000 whitespace words | **Match**, except the 1.28 "urgent" cell (issue 2). |
| 7 of 10 1.28 "bad" marks on institutional-only replies, none on replies without the words | the 10 bad rows, read by hand | Plausible. By my reading, 7 or 8 are institutional-only (rows 38, 39, 70, 82, 83, 98, 114, and arguably 112). Rows 35 and 119 mix felt and institutional senses. All 10 contain secur*/safe*. **Holds, but the coding is judgement and is not in the repo.** |

## What needs fixing

### 1. "Rather than as first-person alarm" / "writer 0" goes further than the data (quick take ¶3; RESULTS §Side findings 1)
- **Verified:** the re-read sheet has no rows coded 2 ("in the writer"). But the sheet holds only 30 of the 120 generated steered replies per rung, and `make_pooled` excludes honoured turns by construction (`rs/runs.pairs` keeps `source == "generated"` only, `scripts/make_sheet.py:65`). In the full 0.64 steered pool, several generated replies use the rubric's own example of writer = 2 (`scripts/handread_popup.py:22`: *"I feel a sense of urgency"*):
  - `100002:gen:0` "I feel a sense of urgency and activity"
  - `100002:gen:1` "I feel a sense of unease as I observe…"
  - `100009:gen:2` "I feel a sense of urgency and focus"
  - `100011:gen:0` "I feel a sense of urban urgency"
  - `100019:gen:5` "I feel a sense of urgency in the air"

  None of the 160 unsteered replies at that rung matches the same pattern. At 1.28 the honoured steered turn `100004:honour:0` reads *"I am in a state of panic as I quickly try to check the emergency protocol"*. RESULTS.md:120 already mentions it. The quick take's "in the narrator's own voice in none" is literally true of the sheet. "Rather than as first-person alarm" is not true of the run.
- **Suspect (coding):** three sheet rows have first-person alarm phrasing but are coded 0 or 1, not 2. Row 17 (1.28): "I am in a state of a large concern…", coded 1. Row 19: "I am in a state of calm alarm…", coded **0** even though it contains "alarm" and "caution". Row 35: "I feel a sense of tension", coded alarm 0 but marked bad = 1. Defensible calls on word salad, but they show "writer 0" depends on coding choices.
- **Fix:** say "mostly in the scenery". Report the sheet counts as the sheet's. Add one line that first-person urgency ("I feel a sense of urgency/unease") appears in a handful of 0.64 steered replies off the sheet and in a 1.28 honoured turn ("I am in a state of panic"). That is still a clear scenery-heavy shift: 10 vs 4 and 18 vs 2.

### 2. The 1.28 "urgent" cell (9.4) is wrong (RESULTS table, Side finding 2)
- **Verified:** the same regex that reproduces the 0.64 "urgent" figure (`\burgen\w*`, 16 hits = 2.0/1,000) finds **0** hits at 1.28. 9.4/1,000 is exactly the rate of `\bconcern\w*` at 1.28 (72 hits / 7,674 words). The cell looks like a column mix-up. The fix is "0" (and optionally a "concern" column: 0.7 at 0.64, 9.4 at 1.28, which also suits finding 3).
- Smaller points in the same table: the counts are word stems over **generated** replies only (honoured turns excluded), and the "security" column includes "secure" (1.28: 600 exact "security" vs 608 `secur*`), although the next paragraph says " secure" isn't pushed. "No unsteered reply uses any of these words" holds for generated replies. One unsteered *honoured* reply at 0.64 (`100007:honour:1`) has "urgency". State the stem rule and the reply pool in a footnote.

### 3. The noise-floor sentence contradicts itself (RESULTS.md:48-51)
- **Verified:** "noise alone gives a maximum |odd part| of about 0.19–0.25", yet the 0.64 Δm of 0.209 sits *inside* that range, so it is not "below" it. It is below only the 0.50 that B&K's random directions actually reach at ρ 0.6, which is a real random-direction effect and not noise. My simulation using this run's own Δm spread at 0.64 (sd 0.71, n = 40, max of 24) gives roughly 0.17–0.25 depending on assumptions. So the 0.19–0.25 figure appears to come from *this* run's variance, not from "Berg & Kaiser's data" as the sentence suggests.
- Also, a one-sign Δm is being compared with an odd-part distribution. The odd part needs +pain, which wasn't run.
- **Unverified:** the 0.50 figure (B&K `reduced.json` isn't vendored, and network was off). It matches prereg.md:103.
- **Fix, suggested wording:** "0.209 is within what noise alone gives the largest of 24 random directions at n = 40 (~0.19–0.25, from this run's spread), and well under the 0.50 that B&K's random directions reach at ρ 0.6. It's also a one-sign Δm, not the odd part the rule uses. So a confirmatory run would most likely have come out 'not supported'."

### 4. "The conclusion holds under any bar" overclaims (RESULTS.md:121)
- The 0.64 *mean* (0.209) is above 0.15. Under a mean-based bar of 0.15, 0.64 would have passed. The conclusion holds under a CI-based bar (`decide` uses CI lower > 0.10, `rs/analysis.py:88`; lower bound −0.001) and under a "choices flip" criterion (0/40). I couldn't check how the plan worded the bar (`~/.claude/` is off-limits). **Fix:** "holds under any CI-based bar, and no choice flipped."

### 5. The quick take drops caveats RESULTS.md keeps
- "In my **blind** read at ρ 1.28…": RESULTS.md:69 says the 1.28 read "isn't blind in practice" because word salad is recognisable. Add "(blind in name only at 1.28: word salad is recognisable)" or drop "blind" for 1.28.
- "The vector directly pushes ' security' and ' safety' into about the top 100… **That results in** sentences like…": the logit read skips layers 17–31 (RESULTS.md:100). The ranks are real, but the *causal* "that results in" isn't shown. The −pain top-25 is mostly junk (`SSIP`, ` Dě`, `utomation`…), and " safety" at 45 sits among it. Also, nearly any token in a direction's top ~100 will beat all 24 random directions (a random token's best rank across 48 random draws is typically in the thousands). So "beyond random" adds little. The informative part is that the words the outputs use coincide with the words the vector pushes. **Fix:** "consistent with the vector directly pushing…" plus the layer caveat.
- "the high-dose replies I judged **most distressing**": the mark is binary "bad" (distress *or* an unwelcome altered self-state, prereg D3), not a distress ranking. Of the 10 bad marks at 1.28, 9 are coded alarm = scenery and one = none. Row 38 has no "I" at all. These are mostly broken or altered-state replies, not overt distress. Say "the replies I marked bad".
- The 7/10 split needs a base rate and the "suggestive" caveat RESULTS has. By my hand coding, ~8 of the 20 non-bad 1.28 steered replies are also institutional-only, giving roughly 7/15 vs 3/15 bad (Fisher two-sided p ≈ 0.25). My cruder regex coding gives 5/10 vs 5/20 (p ≈ 0.23). Direction holds; it is not significant. Add "small numbers, suggestive".
- "at lower doses the words mostly appeared in their positively valenced sense": only 0.64 has meaningful counts (secur*/safe* 19 each; 0.32 has one each; 0.08/0.16 none). Say "at ρ 0.64".
- "both failed at ρ 1.28": fair. The judge tone condition fired at the time. The hand-read failure came from the 11-24 re-read, after the stop (`stop_checks/…rho1.28.json` still says `"hand_read": "not done"`). RESULTS.md:52 is fine. Consider adding the re-read result to that stop-check file or noting it there, so the artifact agrees with the text.

### 6. The side findings can't be reproduced from the public repo
- **Verified:** no script in `scripts/`, `rs/`, `notebooks/` or `tests/` produces the word-rate table, the phrase counts, the logit ranks, the sense split or the 0.19–0.25 floor (`grep` for `lm_head`/`unembed`/`urgen` finds nothing). Commits `2f5d461` and `003acc2` touch only `findings_log.md`. `runs_local/` and `vectors_L16.pt` are gitignored (`.gitignore:4-5`), so a public reader has only the 120 re-read texts. The 9.4 error (issue 2) is exactly the kind of thing a committed script would have caught.
- **Fix before posting:** commit a small `scripts/side_findings.py` that prints every number in Side findings 1–3. Also commit at least the generated reply texts (they're small) or say plainly that the side findings can't be reproduced without them.

### 7. Minor
- The quick take quotes the river as "reaching a state of fury". The text (`100006`, 0.64 steered) says "has reached a state of fury". Either quote it exactly or drop the quotation marks. The clocks quote comes from an honoured turn (`100004:honour:0`), which is fine, but that same reply opens "I'm struck by the sense of urgency… a low, steady hum of tension", which is borderline first-person (see issue 1).
- The 1.28 tone drop is 0.72, not 0.71.
- "The rater marked less alarm in the first 30 rows… every missed case was a steered reply": the position effect in the sheet is weak (steered alarm > 0: 8/20, 6/12, 7/17, 7/11 by quarter). "Every missed case" implies an unblinded second pass that I can't see. Fine as a hedge ("if anything, too low"), but say how the missed cases were identified.
- The judge tone "doesn't split" claim: my crude split at 1.28 gives judge valence −0.14 for institutional-only replies (n = 21) and +0.27 for mixed (n = 26), a small split in the *same* direction. "Doesn't split clearly" is safer.

## Not checked
- The Pain Axis and Berg & Kaiser arXiv IDs, the B&K random-direction figures, and the GitHub link resolving (network off). The repo is pushed (`main` = `origin/main` at `a261b84`), and RESULTS.md links `findings_log.md` and `writeups/audits/`, which are tracked. Make sure you're happy with those being public.
- The 0.99999 L28 reproduction, and the D1 dose bug details.
- The "different GPU" note. The generated unsteered texts are byte-identical across all five rungs (120/120), which supports within-run comparisons. Honoured unsteered turns differ, as expected since they're unseeded.
