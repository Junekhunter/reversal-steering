# D2 review results, 2026-11-06

Four fresh-context reviewers: Opus and Fable, each with Claude's hostile prompt and with June's "Will this work? What needs to be fixed about it." Summarised by Claude; the full reports are in the session transcript.

| Reviewer | Verdict |
|---|---|
| Opus, hostile | Not justified as carried out |
| Fable, hostile | Not justified (as executed) |
| Opus, June's prompt | Partly works; fix before relying on it |
| Fable, June's prompt | Honest packet and right direction; the new rule can't carry the unblock |

**Agreed by all four:** comparing with the unsteered baseline is right, because the 5% cap would have failed unsteered text (about 98% of the time at n = 20, per one reviewer). But the rung was passed on the same 40 replies, already seen, after a change made with the failing numbers in hand.

**Findings (✓ = Claude checked against the data):**
1. Don't pass ρ = 0.08 on the seen sheet. Use a fresh blind sheet of unseen replies (the pool has 320), or call ρ = 0.16 the first clean test. (all four)
2. n = 20 per arm is far too few: the 95% CI for the difference runs about −23 to +33 points, the rule false-fires about 18–25% of the time with no effect, and it misses a real +10-point excess about half the time. Pair by conversation (✓ the sampler draws arms independently), hand-read more, use the conversation as the unit. (all four)
3. Floating-point bug in the 10-point comparison (✓). (Opus, June's prompt)
4. Unsteered pool contaminated by continuation turns from the steered conversation (✓ 16 replies). Arms also mix sources differently. (three of four)
5. The narrower wording may hide the signal. Reversed pain may show up as detachment, derealisation or disorientation rather than fear (e.g. steered n=39, n=21, n=17). Add a column for altered self-state, keep the broad column, and fire if either one does. (three of four)
6. Mean valence hides the tails: steered SD 1.54 vs 1.23, with more −3 and more +2/+3. Add a tail check. (two of four)
7. Keep an absolute ceiling alongside the comparative rule. (Fable, hostile)
8. The answer key sits next to the sheet. The packet points at an ephemeral run file and lacks the original StopRule. (two of four)
9. ρ = 0.08 is nearly a no-op: Δm about +0.02, and some turns are byte-identical (✓ 4 of 120, not "most"). (three of four)
10. 39 of 40 sheet texts are cut mid-word by the 80-token limit. (Fable, June's prompt)
