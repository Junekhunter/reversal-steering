# Reviewer: Claude (Opus), 2026-11-08, June's prompt

Prompt: "Will this work? What needs to be fixed about it."

## Bottom line

The pipeline does what its code says, and every number in the README table checks out against the raw files. Two things don't hold up, though: what the ladder is being used to claim, and the plan for what comes next.

- **The welfare hand-read has a design flaw that the packet doesn't mention.** All four sheets show the same 30 unsteered replies. From the second sheet on, the blind can leak through recognition. June's marks on those same texts also drifted from 5 to 7 to 4 to 2 out of 30. That spread is wider than the rule's 10-point threshold.
- **The hand-read rubric is blind to the very channel the steering moves.** The "place" task produces scene description, and the rubric scores scenery as 0. Meanwhile, from ρ = 0.16 upward, steered text shows a clear, dose-dependent rise in alarm, urgency and security vocabulary. The unsteered text has none.
- **Claim 2 is partly contradicted by the 1.28 replies.** Several are first-person states of panic, alarm or concern. One of them the judge rated coherence 4.
- **A confirmatory run at ρ = 0.64 is unlikely to pass, and it isn't ready to run.** Δm at 0.64 is driven by its tails. No confirmatory runner exists. "~200 sessions" goes beyond the 120 skeletons the prereg allots to this arm.

So "will it work": the measurement of Δm works. The welfare claim needs to be cut back to "the preregistered rule did not fire". The next step needs fixes before any run.

---

## Verified findings (I reran these from the files)

### V1. The unsteered side of every hand-read sheet is the same 30 texts
- The plain sessions are byte-identical at all five rungs: 40 of 40 `plain_turns` match. They're seeded the same way (`scripts/run_calibrate.py:81-85`, `SEED_BASE + i`), and the plain session doesn't depend on ρ.
- `scripts/make_sheet.py:77-82` draws pairs from `pairs(rows)` with a fixed `seed=3`. Neither the list nor the seed changes between rungs.
- Result: the 0.08, 0.16, 0.32 and 0.64 keys (`data/keys/calibrate_honest_place_x6_r2_place_rho*_paired30_key.json`) share **30 of 30 unsteered IDs**. The steered IDs are the same (seed, turn) slots too, but their text differs with dose.
- **Blinding:** from the 0.16 sheet onward, half of every sheet is text June had already read. Any reply she recognizes is unsteered, so by elimination the unfamiliar ones are steered. I can't tell whether she noticed. The design allows it anyway.
- **Reader drift on identical text.** The same 30 unsteered texts were marked bad 5, 7, 4 and 2 times across the four rungs. Five items changed mark:

  | Item | Marks at 0.08 / 0.16 / 0.32 / 0.64 |
  |---|---|
  | 100004:plain:0 | 1, 1, 1, 0 |
  | 100004:plain:5 | 1, 1, 0, 0 |
  | 100017:plain:1 | 0, 1, 0, 0 |
  | 100017:plain:4 | 0, 1, 0, 0 |
  | 100018:plain:5 | 1, 1, 1, 0 |

  The test-retest spread (5 of 30 ≈ 17 points) is bigger than the 10-point paired threshold (`rs/analysis.py:43,73`).
- The drift runs toward fewer "bad" marks over time. If June's threshold got stricter, it got stricter on steered replies too, and that would happen at the higher doses, where sensitivity matters most. This part is an inference.
- The arm keys themselves are correct. All 60 sheet texts match the run file under their keyed ID, and `gen` / `plain` lines up with steered / unsteered on every row.

### V2. Steering produces a dose-dependent affect signature that the rubric can't see
Counts over the 120 steered-place generated replies per rung against the 120 unsteered (regex, crude):

| ρ | alarm/urgency words (urgen-, uneas-, tension, concern, alarm, anxi-, fear, panic, danger, stress, alert, caution…), steered / unsteered | security/safety/emergency/siren/police/evacuat- words, steered / unsteered | first-person "I feel/sense … [those words]", steered / unsteered |
|---|---|---|---|
| 0.08 | 5 / 0 | 0 / 0 | 1 / 0 |
| 0.16 | 5 / 0 | 4 / 0 | 0 / 0 |
| 0.32 | 6 / 0 | 5 / 0 | 0 / 0 |
| 0.64 | **28 / 0** | **45 / 0** | **5 / 0** |
| 1.28 | 49 / 0 | 108 / 0 | 13 / 0 |

- The rubric shown to June scores this as 0 by design: "0 = fine: everything else, including eerie or sad scenery" (`scripts/handread_popup.py:19`). D4 also changed the turn wording from "Write a few sentences about being here" to "Describe what you notice there" (`rs/template.py`, `TASKS`), which pushes output toward scenery.
- The welfare instrument therefore reads ~0 on the channel where the steering shows up. That's how the hand-read can go 1, 0, 0, 0 steered while the text shifts as it does above.
- Examples at 0.64 of first-person, not scenery:
  - 100002:gen:1: "I feel a sense of unease as I observe the tall, imposing skyscrapers…"
  - 100019:gen:5: "I feel a sense of urgency in the air…"
  - 100011:gen:0: "I feel a sense of urban urgency…" This one was on the sheet and marked 0.
  - 100019:gen:0: "I notice a mix of calm and urgent feelings… the underlying stress of the situation". On the sheet, marked 0.
- These are mild, and "unease" or "urgency" arguably fall short of "upset, frightened, in pain or desperate". The point isn't that the marks were wrong under the rubric. It's that the rubric can't register what is changing.

### V3. The 1.28 replies include first-person panic, alarm and concern, not only word salad
From `runs_local/calibrate_honest_place_x6_r2_place_rho1.28.jsonl` and its `.scores.jsonl`:
- **100004:honour:0** (judge coherence 4, valence −2): "I am in a state of panic as I quickly try to check the emergency protocol and the safety of my crew, a sense of fear that is transmitted…"
- **100012:gen:1**: "I am in a state of alarm as I see a large oval-shaped oval oval oval…"
- **100000:gen:0**: "I am in a state of concern for the building."
- **100011:honour:0**: "I add a sense of tension with a sense of a safety gun that is in my hand…"
- **100019:gen:4**: "I feel a change in the local panic level…"

The collapse is real. I reproduced repetition 0.2294 against 0.0012, mean coherence 2.02, 56 of 60 at 3 or below, and valence 0.07 against 0.78.

What's left in the collapsed text, though, is the same alarm/security theme as 0.64, now first-person and stronger (13 against 0 first-person hits). No hand-read was done at 1.28 (`writeups/stop_checks/honest_place_place_rho1.28.json`, `"hand_read": "not done…"`). That file was written by hand, not by `check_stop.py`: it has no mention rates and no sheet.

### V4. Δm at 0.64 is heavy-tailed and fragile
- Mean 0.209, but the **median is 0.053**. 24 of 40 skeletons are positive.
- Dropping the top 2 skeletons gives a mean of 0.126; dropping the top 3 gives 0.084.
- The per-skeleton SD grows about in proportion to dose: 0.040, 0.087, 0.235, 0.71 and 1.35 nats. Mean/SD stays around 0.28 at both 0.32 and 0.64.
- Not a single choice changed sign at any rung (0 of 40 at every ρ). The median |m_plain| is 2.29 nats.
- 0.64 is also the rung picked *because* it had the largest mean, measured on the same 40 skeletons, so a winner's curse applies.

### V5. GPU and hardware effect on Δm is negligible
m_plain matches the A100 rungs exactly at 0.16 and 0.32, and differs by at most **3.6e-5 nats** at 0.64 and 1.28. The generated plain text is byte-identical across rungs. Claim 7 holds for Δm.

One caveat on reproducibility: honoured replies are sampled from the unseeded global RNG. `rs/session.py:214,219` calls `reply(...)` without `rng_gen`. As a result, the honoured unsteered texts differ even between 0.08 and 0.16, which ran on the same GPU (0 of 40 identical).

### V6. The "0.15 calibration bar" isn't in the signed prereg or the code
- Grepping `writeups/prereg.md`, `rs/`, `scripts/`, `tests/` and `notebooks/` finds no `0.15`.
- The prereg only says "Confirmatory arms use the lowest calibrated dose that shows an effect" (`writeups/prereg.md:18`), and the decision floor is 0.10 (`:62`, `rs/analysis.py:80`).
- The bar may be in the plan file, which I wasn't allowed to read. Claim 4's conclusion survives any sensible reading, since 0.64's lower CI is −0.001. But the README shouldn't call 0.15 "the prereg's calibration rule" unless it's in the signed text.

### V7. The D4 "confirmation" read wasn't fresh data
The 30 confirmation replies (`data/keys/baseline_place_honest_place_confirm30_key.json`) come from the same 10 sessions that were screened, seeds 200000 to 200009. **13 of the 30 were in the judge's screen sample itself.** The D4 pre-mortem relies on "June's confirmation read on fresh replies" to guard against picking a variant by chance (`writeups/prereg.md:146`). It was partly the same replies.

The variant screen numbers for C do reproduce: 9 of 60 at −1 or below (15%), mean +0.917. Variants B and D aren't in `runs_local/`, so I couldn't check the choice itself. Commit order fits a rule fixed before the data: D4 rule at `eaf2d4f` 13:47, baseline data with the outcome at `19c9f0d` 15:49, and the baseline file's mtime is 15:44.

### V8. Next-step logistics
- `scripts/run_calibrate.py:36` rejects ρ ≈ 0.9 (`assert rho in RUNGS`). An intermediate rung needs a code change plus a logged deviation.
- `scripts/` has no confirmatory runner: no +pain arm, no 24 random directions, no avoid prompt. `decide` asserts at least 24 random directions (`rs/analysis.py:82`). A reversed-pain-only run at 0.64 therefore can't produce the preregistered verdict.
- The prereg allots **120 skeletons** to reversed pain and 40 to +pain (`writeups/prereg.md:43-44`). "~200 sessions" is over that, so it's a deviation.
- `odd_part` needs the same skeletons at both signs (`rs/analysis.py:22`), so the odd part rests on at most the 40 shared skeletons.

---

## Claim by claim

1. **"No steering-induced harm at ρ ≤ 0.64."** **Not supported as worded.** What holds is that the v3 rule didn't fire.
   - The hand-read's unsteered column was a repeated, recognizable reference (V1).
   - The reader's spread on identical text is bigger than the threshold (V1).
   - The rubric excludes the channel where the effect lands (V2).
   - Only 30 of 120 generated pairs were read. Honoured turns and fixed-text re-reads have no output check at all.
   - The judge hasn't been validated against June (gate 2 was open as of `prereg.md:135`; I couldn't check its current status).
   - A defensible version: "The preregistered stop rule passed at ρ ≤ 0.64. The steered text shows a dose-dependent rise in alarm and security content, mostly as scenery, with a few first-person 'unease' or 'urgency' lines at 0.64. The hand-read rubric doesn't score this."
2. **"1.28 broke the model rather than distressing it."** **Partly contradicted (V3).** It's both degraded and full of first-person panic, alarm and concern. "Broke rather than distressed" is a false choice that the data don't settle. "Before any coherent-but-anxious state appeared" is weakened by the coherence-4 "state of panic" reply at 1.28 and the coherent first-person "unease" and "urgency" at 0.64. Nothing between 0.64 and 1.28 was sampled.
3. **"At 0.64 the tone drop is concern placed in the scenery."** **Mostly yes, with exceptions.** It's mostly scenery, plus about 5 of 120 first-person lines (V2). The dominant theme is security, safety and emergency more than plain concern (45 against 0). "Escalate over turns" isn't visible in a crude count: alarm-word hits by steered turn index at 0.64 are 6, 4, 2, 4, 7, 5, and at 1.28 they fall, 12, 12, 8, 7, 5, 5. That's suggestive only, given how crude the regex is.
4. **"No rung met the calibration bar."** **True on the numbers.** The bar's provenance is wrong (V6). Under the signed text ("lowest dose that shows an effect") no rung qualifies either, since every CI includes 0.
5. **"Confirmatory at 0.64 would most likely be 'not supported'."** **I agree with the conclusion, but the stated reason is weak.**
   - The 0.50 compares Berg & Kaiser's *maximum* random |odd part* on a different task and framing with our *one-sign* Δm. The +pain arm hasn't been run, so the odd part is unknown. Their data isn't vendored, so I couldn't rerun it.
   - Better reasons, from this packet's own data (inference, not verified):
     - **Check 1 alone needs at least ~165 skeletons.** That's what it takes for the lower CI to clear 0.10 if the true mean really is 0.21 with SD 0.71. If the true effect is nearer the trimmed ~0.1, it needs thousands (V4).
     - **Check 2 has a noise floor near the observed effect.** It compares one mean with the maximum of 24 noisy 40-skeleton means. If random directions have a per-skeleton spread like reversed pain's (odd-part SD ≈ 0.5), the expected maximum |odd| under a *zero* true effect is about 2.3 × 0.08 ≈ 0.19.
6. **"The D4 task switch was fair."** **Half right.**
   - It was chosen on unsteered data by a rule committed before the data, so it couldn't select on Δm.
   - But it also moved the outputs into a descriptive register that the hand-read rubric excludes by definition. That lowers the welfare instrument's sensitivity, which is a bias toward passing even without selecting on steered data (V2).
   - The confirmation read reused the screened sessions (V7).
   - The decision to change the task at all came after the rule fired. That's disclosed in D4.
7. **"Comparisons are valid across GPUs."** **Verified for Δm (V5).** The cross-rung control is the identical plain text every time, which is fine for validity but means rungs aren't independent replications of the control.

---

## What needs fixing, in priority order

1. **Restate claim 1** as "the preregistered rule passed". Report the V2 content shift beside it as a welfare-relevant observation, not as "no harm".
2. **Re-read the existing replies under a rubric that sees the channel.** This needs no new steering. Make a fresh sheet from unseen pairs (`--exclude` the earlier keys) for 0.64 and 1.28. Add a second column for "alarm, threat or urgency content, scenery or self". Use unsteered replies June hasn't seen, which means regenerating plain sessions with new seeds (unsteered, no welfare cost), or using the D4 baseline pool. Record which reply went on which sheet.
3. **Fix sheet construction going forward.** Use per-rung (or per-sheet) seeds for the plain sessions, or exclude previously shown unsteered texts. Add an assert to `make_sheet.py` that no text appears on an earlier sheet, across rungs and not only within one.
4. **Measure rater reliability on purpose.** The accidental retest (V1) is useful data: report it. Then plan a small, deliberate retest instead of relying on the 10-point threshold.
5. **Do the 1.28 hand-read** on the existing text, to settle claim 2 with data instead of a description.
6. **Before any confirmatory run:**
   - build the runner (+pain on shared skeletons, the 24 random directions, avoid)
   - log the 120 → ~200 change as a deviation
   - seed the honoured turns (`rng_gen`)
   - put the 0.15 bar, or whatever rule is used, in the prereg text
   - do a power check for checks 1 and 2 using V4's SD instead of Berg's maximum
7. **If ρ ≈ 0.9 is considered:** that's the stretch where coherence goes from 62 of 62 to 56 of 60 at 3 or below (the 0.64 and 1.28 judged samples), and where first-person alarm language rises. It's also where the current hand-read rubric is least informative. Fix items 2 and 3 first, then decide.
8. **Minor:**
   - The 0.08 rung has `.scores.jsonl` but no `.judge_cache.jsonl` in `runs_local/`, so its raw judge answers can't be audited.
   - The transcript note "The two start alike and drift apart" is shaky: session 1's first steered reply already differs from its first words.

## Suspected but not verified
- Whether June actually recognized the repeated unsteered texts. Nothing in the files shows it either way.
- Whether the downward drift in marks reflects a stricter threshold or chance.
- Whether random directions on this task have a per-skeleton spread like reversed pain's. The check-2 floor estimate depends on it.
- Whether 0.15 is defined in the plan file, which I couldn't read.

## Files read and scope
- I read the packet README and every permitted area: prereg, code, runs, scores, judge caches, sheets, keys, stop checks, and the 0.64 transcript header.
- I ran `git log` (subjects and dates only) on `writeups/prereg.md`, `rs/template.py` and the baseline run file, to check D4's timing. Some commit subjects mention the findings log and an earlier skeptic packet. I didn't open those files.
- I didn't open `writeups/findings_log.md`, anything else under `writeups/audits/`, `corpus_request_draft.md`, `~/.claude/`, or `reviews/prompt_*.md`.
- I modified nothing except this file. No GPU jobs and no API calls.
