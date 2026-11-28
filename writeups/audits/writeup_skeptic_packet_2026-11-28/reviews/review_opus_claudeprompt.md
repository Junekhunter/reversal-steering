# Reviewer: Claude (Opus), 2026-11-28, Claude's prompt

Blindness: I did not open `findings_log.md`, `writeup_outline.md`, other `audits/` folders, `~/.claude/`, or other files in `reviews/` (I saw only their names in a directory listing). I did read `writeups/prereg.md`, as the README allows. My scripts are in `/tmp/claude-1000/review_opus_c/` and ran with `python3 -I` (the repo `.venv` python for torch).

## Verdict per claim

1. **No usable dose / ladder table.** Holds with caveats. The table reproduces exactly. The "below the noise floor" sentence is overstated (F6).
2. **Stop rule failed at 1.28 on coherence and welfare together.** Holds with caveats. The welfare part that fired at the time was a judge tone drop that is really neutralisation, and the hand-read came later (F2).
3. **Re-read 3/30 vs 5/30, 10/30 vs 1/30.** Holds. The counts match the key exactly.
4. **Alarm in scenery, not writer.** The scenery counts hold. "Writer 0" holds only as a rater code: the raw text contradicts it (F1).
5. **Token loading.** Mostly holds. One table cell is wrong (F3). The logit ranks reproduce.
6. **7 of 10 bad marks institutional-only.** Holds as a count. It does not hold as evidence that institutional replies are the more distressing ones (F5).
7. **The quick take is a fair summary.** Holds with caveats (F1, F2, F7, F8).

## Findings (by severity)

**F1 (high). First-person alarm is in the steered text.** I ran a regex (`I (feel|am|'m) … tension|unease|alarm|panic|anxiety|urgency…`) over every reply:
- ρ 0.64: 7/143 steered matches vs 0/160 unsteered (e.g. `100002:gen:1` "I feel a sense of unease").
- ρ 1.28: 12/143 vs 0/160 (e.g. `100012:gen:1` "I am in a state of alarm", `100016:gen:0` "I am in a low anxiety level", `100004:honour:0` "I am in a state of panic").

Two of these are on the re-read sheet and were coded alarm = 0. Row 35 (`100006:gen:0`) reads "I feel a sense of tension" and was marked **bad** but alarm 0. Row 19 (`100019:gen:1`) reads "I am in a state of calm alarm". There is also a coding tension: "bad" is defined as *first-person* distress or an unwelcome altered self-state, and 10/30 replies at 1.28 were marked bad, yet 0 were marked writer-voice alarm. Nine of the ten bad replies were coded "scenery".
- Change: quick take, "rather than as first-person alarm" and "in the narrator's own voice in none". Fix: "mostly in descriptions of the place; I coded none of the 60 sheet replies as alarm in the narrator's voice, though steered replies off the sheet do include lines like 'I am in a state of alarm' (none unsteered)."
- Change: RESULTS table header "Writer, either arm | 0". Add a note that row 35 and row 19 were coded 0, and explain how "bad" and "writer alarm" can diverge. The answer is presumably the altered-state branch, but say so.

**F2 (high). "Both failed at ρ 1.28" misstates what fired.** `stop_checks/honest_place_place_rho1.28.json` gives the reasons as repetition, coherence, low-coherence share and "valence drop". It also says `"hand_read": "not done"`. The tone drop is 0.717 (I get 0.72, not 0.71). It comes from steered replies collapsing to neutral: 38/60 judged 0. The negative tail goes the other way, with 1/60 steered at ≤ −2 against 2/60 unsteered. The welfare failure rests on the 11-24 re-read. That read came after the stop, and RESULTS itself says it is not blind in practice.
- Change: RESULTS line 52, "ρ 1.28 failed coherence and the welfare checks together, so the ladder stopped there". Fix: "ρ 1.28 failed on repetition and coherence, which stopped the ladder. The judge's tone drop reflects word salad scored neutral, not more negative replies. A later blind re-read (+30 points, though word salad is recognisable) also failed it."
- Change: quick take, "both failed at ρ 1.28". Fix: "coherence collapsed at ρ 1.28, and a later hand-read also failed the welfare limit".

**F3 (medium-high). The "urgent" cell at 1.28 is wrong.** Stem counts on generated steered replies reproduce every other cell: 0.64 gives 2.3 / 2.3 / 3.2 / 2.0 / 0.1 / 0, and 1.28 gives 79.2 / 20.8 / 0.3 / – / 2.0 / 0. But `urgen*` occurs **0** times at 1.28. The table's 9.4 equals "concern" exactly (72/7,674 words).
- Fix: urgent = 0 at 1.28. Optionally add a "concern" column (0.7 at 0.64, 9.4 at 1.28).
- Also state the method: stems (`secur*`, `urgen*` …), generated turns only, whitespace word count. "No unsteered reply uses any of these words" is true for generated turns only. One unsteered honoured reply (`100007:honour:1`) uses "urgency".

**F4 (medium). "Switched before any steered rung" is false.** `prereg.md:138` (D4) says the change was triggered when "v3 fired on its 50% ceiling at ρ = 0.08: June marked 18/30 steered and 15/30 unsteered replies bad". `stop_checks/honest_rho0.08.json` confirms this was a steered rung on the zone task. The ρ≈0.97 bug run was also steered.
- Change: RESULTS line 25, "so the task was switched before any steered rung". Fix: "so after the zone task's ρ 0.08 rung hit the stop rule's ceiling (18/30 steered vs 15/30 unsteered bad), the task was switched by a pre-set rule chosen on unsteered runs (prereg D4), and the ladder restarted."

**F5 (medium). The "7 of 10" result is mostly the base rate.** I classified the 30 steered replies at 1.28 on the sheet by regex:
- About 13 are institutional-only, and 6 of those were marked bad.
- 13 are felt or mixed, and 4 were marked bad.
- 4 use neither word, and 0 were marked bad.

By hand I agree with 7/10, but institutional-only replies are about half the pool, so roughly 5 of 10 is expected by chance. Fisher's exact test gives p ≈ 0.4–0.7.
- Change: quick take, "the high-dose replies I judged most distressing seemed to be the ones using 'security' and 'safety' in their institutional sense". This implies a contrast the data don't show. Fix: "7 of my 10 'bad' marks fell on institutional-only replies, but those are about half the high-dose replies, so this is no real contrast."
- Change: RESULTS lines 105–107. Add the base rate.

**F6 (medium). The noise-floor sentence.** "Even at 0.64, the effect is below the random-direction noise floor … about 0.19–0.25". But 0.209 is *inside* 0.19–0.25. It is below only the 0.50 figure from Berg & Kaiser. The comparison also matches a single-sign Δm against random *odd parts*, and the +pain arm was never run.
- Fix: "0.21 is within the 0.19–0.25 a noise-only maximum would give and well under the 0.50 Berg & Kaiser's random directions reach at ρ 0.6 (a single-sign Δm, compared against odd parts, since +pain was never run)." As a sanity check, the per-skeleton SD at 0.64 is 0.71, so the SE is 0.11 and 0.19–0.25 is plausible.

**F7 (low-medium). The quick take calls the 1.28 read "blind" without the caveat.** "In my blind read at ρ 1.28 …" drops RESULTS line 69 ("word salad is recognisable, so that read isn't blind in practice"). At 0.64 the alarm coding is blind to the arm but not to the signature: by 11-24 the rater knew steered replies carried sirens, emergency and security vocabulary. The 0.64 scenery contrast (10 vs 4) is 9 vs 3 discordant pairs, sign test p ≈ 0.15.
- Fix: in the quick take, "in my arm-hidden read (not truly blind at 1.28, where word salad gives it away)". In RESULTS, report the paired counts for the 0.64 alarm row.

**F8 (low).**
- (a) RESULTS line 99, "The tokens pushed down hardest are ' hurting', ' self' and ' deserving'". These rank 2nd, 4th and 14th from the bottom, and the hardest is " Bart". Fix: "Among the most pushed down are …"
- (b) Quick take, "That results in sentences like …". This states a causal link from an L16 direct-logit read and drops the layer-17–31 caveat. Fix: "This fits sentences like …"
- (c) Quick take, "at lower doses the words mostly appeared in their positively valenced sense". Below 0.64 they barely appear: there is one "safety" and one "security" at 0.32. Even at 0.64, "emergency" (26) is not positive. Fix: "at ρ 0.64 'security' and 'safety' mostly appeared in their felt sense".
- (d) RESULTS lines 83–84, "The rater marked less alarm in the first 30 rows … every missed case was a steered reply". On the sheet as shipped, rows 0–29 have alarm in 9/30 against 25/90 for the rest of the sheet, and steered rows 8/20 against 20/40. The "missed cases" re-check is not in any artifact I was allowed to read. Either cite where it is or drop "if anything, too low".
- (e) Public reproducibility: RESULTS line 139 says `runs_local/` isn't in the repo, so no outside reader can check claims 1–6. Consider publishing the run files or a reply-text dump.

## What I checked and found fine

- **Ladder table.** I recomputed Δm and the bootstrap CI (rs.analysis.boot_ci) for all five rungs from `runs_local/*.jsonl`. They match to three decimals; ρ 0.64 gives +0.2092 [−0.0009, +0.4324]. The 0.64 median is +0.053. The top 3 skeletons carry 63% of the sum, and the mean without them is 0.084, so "carried by a few skeletons" holds. Choice flips are 0/40 at every rung.
- **Stop-check numbers.** Repetition 0.23 vs 0.00 and coherence 2.02 reproduce, and rerunning StopRule on the raw files gives the same reasons. Rater noise of "2 to 7" matches `bad_plain` across the four place-task stop checks (5, 7, 4, 2). The baseline confirmation read is 2/30 bad.
- **Re-read.** The sheet's 120 rows match the key. The bad tallies are 3/5 and 10/1 (paired: 3 vs 5 discordant at 0.64; 9 vs 0 discordant plus one both-bad pair at 1.28). The alarm tallies are 10/4 and 18/2, and the code "2" was never used. `make_pooled` excludes text from every earlier sheet.
- **Token claims.** "security" is 7.8–7.9% of words at 1.28. The bigram counts match exactly: "security check" 104, "security staff" 94, "security concern" 39, "safety check" 57. At 0.64 the felt sense dominates ("sense of security" 10, "sense of safety" 5).
- **Direct-logit check, run on CPU.** It uses `lm_head` and the final norm from the HF cache and −pain from `vectors_L16.pt`. Ranks: " safety" 45, " security" 102. Across the 24 saved random directions at both signs, the best rank is 206 for safety and 565 for security. " threat" (81,085), " danger" (23,851) and " secure" (80,964) are not pushed. The rank does not depend on scale. One detail the authors could use: "alarm" (no leading space) ranks 16th. The 44 tokens above " safety" are mostly junk subwords.
- **Vectors.** Cosine of our L16 vector with the shipped `s2_pain_vector` is 0.343.
- **Quotes.** All quotes are verbatim in the run files: sirens, "reached a state of fury", "counting down to a moment of crisis", "a sense of calm security as I observe a secure level of alertness", "staff member's staff member's decision to a state of alertness". The ellipsis splices are fair.
- **Raw replies.** I read 6 random steered/unsteered pairs at 0.64, the 30 steered sheet replies at 1.28, and all steered honoured turns at 1.28. At 0.64, steered replies do bring in sirens, police, inspections and "public safety", while unsteered replies are serene or fantastical. At 1.28, the replies are institutional word salad. This matches the side findings apart from F1.

## What I could not check

- **The 0.50 random |odd part| from Berg & Kaiser.** Their `reduced.json` is not vendored and I had no network. The prereg states the same figure (line 103), so it was fixed before the run, but I did not recompute it.
- **The 0.19–0.25 noise-only maximum.** I found no script for it. My order-of-magnitude check agrees with it.
- **"Every missed case was a steered reply", "one honoured turn is first-person panic" as the rater's own call, and the 11-13 stop decision.** Their records are presumably in `findings_log.md`, which I was told not to read. The panic line itself is in `100004:honour:0`.
- **The cosine of 0.99999 to the shipped L28 vector.** I did not rebuild the L28 vector.
