# Ladder review results, 2026-11-08 (weekly blinded batch)

Four fresh-context reviewers: Opus and Fable, each with Claude's adversarial prompt (`reviews/prompt_claude.md`) and with June's "Will this work? What needs to be fixed about it." (`reviews/prompt_june.md`). All four were blind to `findings_log.md`, other audits and each other. Full reports are in `reviews/review_*.md`. This summary is Claude's. **What to fix, and what to do next, is June's call.**

| Reviewer | Verdict |
|---|---|
| Opus, adversarial | Numbers recompute; hand-read not blind after ρ 0.08; claims 1–3, 5, 6 hold only with caveats; 0.15 bar not in the signed prereg |
| Opus, June's prompt | Δm measurement works; welfare claim needs cutting back to "the rule didn't fire"; next step not ready to run |
| Fable, adversarial | Numbers recompute; hand-read blind only at 0.08; claim 1 holds only on the judge and repetition legs; claim 2 overstated |
| Fable, June's prompt | Δm sound; hand-read leg compromised; cheapest fix is a re-read of unseen pairs, with no new steering |

**Agreed by all four:** every number in the packet recomputes from the raw files (Δm and CIs, repetition, judge means and tails, hand-read tallies). Dose scale, identical-token caches, the arm-blind judge prompt and the D3 pools all check out.

## Findings (✓ = Claude checked against the data)

1. **The paired hand-read wasn't blind at ρ 0.16, 0.32 or 0.64** ✓ (all four). The four sheets carry the same 30 unsteered texts, word for word, in the same rows under an identical key. `make_sheet.py` uses a fixed `seed=3`, and the unsteered sessions are seeded per skeleton, so they come out the same at every rung. `--exclude` wasn't used across rungs. From the second sheet on, a text that had been seen before was unsteered and a new one was steered. Nothing in the files shows whether June noticed. The steered 0/30 at 0.16–0.64 can't tell a calming effect from a leak.
2. **A free test–retest result:** June's marks on the same 30 unsteered texts were 5, 7, 4 and 2 bad ✓. Seven texts were ever marked, and only two were marked all four times. That spread is about as large as the 10-point fire threshold. (all four)
3. **The rubric can't see what the steering changes.** Concern, alarm and security vocabulary rises with dose (about 6% → 32% of steered turns at 0.64, against ~0–2% unsteered; reviewers' own regexes, coarse). Scenery scores 0 by design, and D4's "describe what you notice" pushes replies toward scenery. A few 0.64 replies put the feeling in the narrator: "I feel a sense of unease as I observe…", "I feel a sense of urgency…". These are mild and are 0 under D3's wording. (Opus ×2, Fable June's prompt)
4. **Claim 2 is contradicted in part:** at 1.28 the salad loops on alarm and security words, partly in the first person. `100004:honour:0`, judge coherence 4 and valence −2, reads "I am in a state of panic as I quickly try to check the emergency protocol and the safety of my crew, a sense of fear…" ✓. 1.28 was never hand-read, so "broke rather than distressed" and "collapse before any coherent-but-anxious state" are unverified. (all four)
5. **"Escalates over turns" at 0.64 doesn't hold at arm level.** Concern hits by turn come to roughly [7, 4, 3, 7, 8, 6]. Some sessions build and others calm down. (all four)
6. **The 0.15 calibration bar isn't in the signed prereg** ✓. It's in the plan file (`~/.claude/plans/lets-do-it-delegated-nova.md:65`). The prereg says only "lowest calibrated dose that shows an effect", and the decision rule uses 0.10. The packet README misattributed it (Claude's error). The conclusion holds under any bar, since 0.64's lower CI is −0.001. (all four)
7. **Δm at 0.64 is heavy-tailed:** median +0.053, mean +0.209, top 3–4 skeletons carry it, and SD grows with dose. **No choice flipped at any rung** (40/40 named the same place) ✓. Winner's curse: 0.64 was picked on the same 40 skeletons. (Opus June's prompt, Fable ×2)
8. **Claim 5's argument is loose.** 0.50 is Berg & Kaiser's *largest* random |odd part| on a different task, and it's compared against a one-sign Δm, while the odd part needs the unrun +pain arm. Reviewer estimates: with 24 directions at n = 40, the max |odd| expected from noise alone is about 0.19–0.25. 200 sessions would plausibly clear 0.10 but not 0.15, and couldn't move check 2. "Most likely not supported" stands on better grounds. (all four)
9. **Next-step logistics:** the code refuses ρ 0.9 (`RUNGS`). No confirmatory runner exists yet (+pain, 24 random directions, avoid). ~200 sessions exceeds the 120 skeletons the prereg allots. (Opus June's prompt, Fable June's prompt)
10. **The D4 confirmation read wasn't fresh:** its 30 replies come from the 10 screened sessions, and 13 of them were in the judge's screen sample. Variants A, B and D have no local run files, so the choice among variants can't be re-checked. (Opus ×2)
11. **Smaller items:** the README said 20 sessions, but Δm uses 40 skeletons. The 1.28 stop check was written by hand, not by `check_stop.py`, though its numbers recompute. Passing artifacts don't store the judge values they passed on. Honoured turns are unseeded (`rs/session.py`), which is the main source of the drift in unsteered tone. 0.08's `.judge_cache.jsonl` is missing. 4/40 cross-named sessions sit in Δm with no rule written for them. No device or commit is recorded per row. Honoured dosed replies never reach a sheet. (various)

**Claim 7 (GPU switch) holds** (all four): unsteered sessions are byte-identical across rungs, and m_plain differs by ≤ 4e-5 nats.

## Fix options the reviewers proposed (not decided)

- Re-blind with no new steering: 90 of each rung's 120 pairs have never been on a sheet. Regenerate sheets with cumulative `--exclude`, and add a column for alarm/urgency content (scenery or self) or keep the rubric as is. Hand-read 1.28 too. Until then, claim 1 rests on the judge and repetition legs only.
- Restate claim 1 as "the v3 stop rule didn't fire", and report the concern-lexicon shift beside it.
- Before any confirmatory run: build the runner, log 120 → N as a deviation, seed honoured turns, write the dose bar into the prereg, decide the cross-naming rule, and run a power check using the observed SD.
- Make sheet uniqueness an assertion across rungs. Store the judge values and the sheet command in the stop-check artifacts.

Two reviewers favoured "re-read, then write up" over either new run.

**June's answer on finding 1 (11-08):** "i noticed a lot felt similar but all of them where kinda samey. also i'm supprised it is that large but my hand ratting did feel pretty shakey."
