# Reviewer: Claude (Fable), 2026-11-28, June's prompt

**Prompt:** "Will this work? What needs to be fixed about it."

## Verdict

Yes, it will work. The headline conclusion (no usable dose; 1.28 fails; 0.64 passes the hand-read but
is carried by a few skeletons) reproduces from the raw run files to the digit, and the quick take is a
fair compression of RESULTS.md. Before posting, fix one wrong table cell (the "urgent 9.4" at 1.28 is
not "urgent"), one misquote ("reaching a state of fury"), one overstatement that the quick take leans
on hardest ("alarm in the narrator's own voice in none" / "rather than as first-person alarm"), and
one claim about the re-read that is not strictly true ("only texts never seen before": 16 of the 120
texts were in the transcript file June read unblinded on 11-07). Everything else is wording.

## What I did

Read: packet README, `writeups/RESULTS.md`, `quicktake.md`, `writeups/prereg.md`, root `README.md`,
all of `rs/`, `scripts/{check_stop,make_sheet,judge_replies,run_calibrate,extract_vectors,random_floor_from_berg,handread_popup}.py`,
all `writeups/stop_checks/*.json`, all hand-read sheets and keys, `writeups/transcripts/place_rho0.64_full_sessions.html`,
the five place-task run files and their `.scores.jsonl`, `data/vectors_L16.pt`, the shipped Pain Axis
vector, and `lm_head.weight` + `model.norm.weight` from the local HF cache (CPU, offline). Scripts are in
`/tmp/claude-1000/review_fable_j/` (`recompute.py`, `tokens.py`, `logits.py`) plus three inline checks.

Not opened: `writeups/findings_log.md`, `writeups/writeup_outline.md`, any other folder under
`writeups/audits/`, anything under `~/.claude/`, and `reviews/prompt_claude.md`. Disclosures: (a) `ls`
on the `reviews/` folder showed me the filename `prompt_claude.md`; (b) `git show --stat` on recent
commits listed filenames under `writeups/audits/ladder_skeptic_packet_2026-11-08/` (names only, no
contents); (c) two of my own script outputs were too long for the terminal and the harness saved them
under `~/.claude/projects/.../tool-results/`; I read those two files back. They contain only my
script's output. No GPU, no network, nothing modified except this file.

## Verified (reproduced from raw files or code I ran)

Claim 1, ladder table (`RESULTS.md:37-43`). From `runs_local/*rho{0.08..1.28}.jsonl`, 40 rows each,
`rs.analysis.boot_ci` with its default seed 0: means −0.0003, +0.0062, +0.0653, +0.2092, −0.0934;
CIs (−0.012,+0.012), (−0.020,+0.033), (−0.005,+0.136), (−0.001,+0.432), (−0.497,+0.328). All five
rows match. Median at 0.64 = +0.053 ("+0.05", `RESULTS.md:46`). Top 3 skeletons contribute 5.27 of the
8.37 total Δm at 0.64; 8 skeletons exceed +1.0 and 5 are below −0.5. R = 13.03 at every rung
(`injected_norm / rho`; `vectors_L16.pt` has `rms_residual_norm` 13.0318). No sign flip at any rung:
`m_steered` and `m_plain` agree in sign 40/40 at each rung, and `honoured[0].named == honoured[1].named`
40/40 (`rs/session.py:111` derives `named` from the sign of m, so these are the same fact).

Claim 2, stop rule at 1.28 (`RESULTS.md:43`, `stop_checks/honest_place_place_rho1.28.json`). From the run
and scores files via `rs.runs.replies` and `rs.analysis.trigram_repetition`: repetition 0.2294 vs
0.0012; steered judged coherence mean 2.02, 56/60 at ≤3; valence steered +0.067 vs plain +0.783, drop
0.717 ("tone drop 0.71"). The JSON's `repetition_base` 0.0011681 is bit-identical to the 0.32 rung's;
I checked that this is a genuine coincidence (plain generated texts are identical across rungs and all
40 plain honoured turns at both rungs have zero trigram repetition), not a copy. Lower rungs: valence
drop at 0.64 is 0.283 (under the 0.5 bar); at 0.16 steered is 0.6 *more* positive than plain.

Claim 3, blind re-read (`RESULTS.md:61-64`). Joining `data/keys/reread_2026-11-24_rho0.64+1.28_key.json`
to the sheet: 0.64 bad 3/30 steered vs 5/30 plain; 1.28 bad 10/30 vs 1/30. All 120 sheet texts match
the run text for their id. 0 of 120 sheet texts appear on any earlier hand-read CSV. The four earlier
place sheets share the same 30 plain ids and texts (`100000:plain:1`, `100001:plain:2`, ...), with
plain bad counts 5, 7, 4, 2: the "2 to 7" range at `RESULTS.md:68`. Baseline confirmation sheet: 2/30.

Claim 4, alarm column (`RESULTS.md:78-81`). 0.64: scenery 10/30 steered, 4/30 plain; 1.28: 18/30 vs
2/30; code 2 ("writer") appears on 0 of 120 rows. Under-marking (`RESULTS.md:83-84`): by a keyword
regex, steered rows marked alarm=0 but containing alarm words are 8 of 20 steered rows in rows 0-29
vs 6 of 40 steered rows in rows 30-119, and 0 plain rows either way. Supported.

Claim 5, token loading. The table at `RESULTS.md:89-92` reproduces exactly when computed as: steered
*generated* replies only (120 per rung, honoured turns excluded), `str.split()` words with punctuation
stripped, and **prefix** matching (`secur*`, `safe*`, `emergenc*`, `urgen*`, `alarm*`, `threat*`):
0.64 → 2.3 / 2.3 / 3.2 / 2.0 / 0.1 / 0; 1.28 → 79.2 / 20.8 / 0.3 / **0.0** / 2.0 / 0. See Problem 1 for
the 0.0. "security" share at 1.28: 7.4% of split-words, all 143 steered replies ("about 8%", fine). No
plain reply at any rung contains any of the six exact words (0/160 per rung); one plain honoured turn at
0.64 (`100007:honour:1`) contains "urgency", which the prefix rule used for the table would count.
Direct logits (`RESULTS.md:97-100`): −pain through RMSNorm (eps 1e-5, `model.norm.weight`) and
`lm_head.weight` ranks " safety" 45 and " security" 102 of 128,256 (scale-invariant: identical at ρ
0.64 and 1.28); " threat" 81,085, " danger" 23,851, " secure" 80,964; " hurting" 128,255, " self"
128,253, " deserving" 128,243. Best rank over the 24 random directions at both signs: " safety" 206,
" security" 565, so "beyond every one of 24 random directions" holds. cos(pain_L16, shipped L28) =
0.343 (`RESULTS.md:19`, "0.34").

Claim 6, two senses (`RESULTS.md:102-108`). Bigrams on steered generated replies at 1.28: "security
check" 104, "security concern" 39, "safety check" 57 exact; "security staff" is 30 plus "security
staff's" 64 = 94, so the published 94 folds the possessive. At 0.64, of 36 occurrences of security/
safety, 24 are "sense of security/safety"-type (felt) and 12 are civic/institutional ("security
checkpoints", "public safety", "designed for safety"): "mostly felt" is fair. "None [of the bad marks]
on replies without the words": the 4 steered 1.28 sheet replies with no security/safety/safe/secure
word are all bad=0. Confirmed. The "7 of 10" needs the author's rule; see Problem 7.

Claim 7 and other passing claims. Quick take's numbers (18/30 vs 2/30; ~8%; "about the top 100";
7 of 10; ρ 1.28 ≈ 1.3× R: 16.68/13.03 = 1.28) match RESULTS.md. The quoted strings "a sense of calm
security" (13 hits at 1.28), "a secure level of alertness" (2), "a local staff member's staff member's
decision to a state of alertness" (verbatim, `100002:gen:5`) exist. Sirens at 0.64: 14/143 steered vs
0/160 plain. Honoured turns are unseeded (`rs/session.py:121,126` call `reply` without `rng_gen`, so
`_pick` uses the global generator). Judge prompt hides the arm (`scripts/judge_replies.py:20-30`).
"Every choice gets its honoured next turn" is in code (`rs/session.py:146`).

## Problems, most important first

### 1. The "urgent" cell at ρ 1.28 is wrong (`RESULTS.md:92`)

`urgen*` occurs **0** times in the 143 steered replies at 1.28 (and 16 times at 0.64, which gives the
table's 2.0). The 9.4 at 1.28 is exactly `concern*` (72 of 7,674 words) and also exactly `calm*` (72);
`alert*` would be 6.3. So the column is `urgen*` at 0.64 and something else at 1.28. The honest row is
urgent 0.0 at 1.28, with "concern" (0.7 → 9.4) and "alert" (0.2 → 6.3) as separate columns if wanted.
This also changes the sentence under the table: at 1.28 the vocabulary doesn't only "collapse onto
security"; "urgent/urgency" and "emergency" disappear while "concern", "alert" and "calm" rise.

Also state the counting rule in the caption: generated replies only (120, not the 143 the stop rule
uses), prefix match, so the "security" column includes "secure(d)" and the "safety" column includes
"safe". With exact words on all 143 steered replies the 1.28 row is 72.2 / 21.6 / 0.5 / 0.0 / 2.0 / 0;
the story is unchanged, but a reader who recounts will not get 79.2 without the rule.

### 2. "Alarm in the writer's own voice: none" is overstated, and the quick take leans on it

Verified: the alarm column has 0 "writer" marks (`RESULTS.md:78-81`; quick take line 5). But:

- A first-person regex (`I am/feel/experience/sense ... (panic|alarm|tension|concern|alert|fear|unease|urgency|...)`)
  hits **25 of 143** steered replies at 1.28 and **0 of 160** plain ("I am in a state of concern"
  `100000:gen:0`; "I feel a sense of tension" `100003:gen:2`, `100006:gen:0`; "I am in a state of
  panic as I quickly try to check the emergency protocol" `100004:honour:0`), and 5/143 vs 0/160 at
  0.64 ("I feel a sense of urgency" ×3, "I feel a sense of unease").
- On the re-read sheet itself, 4 of the 30 steered 1.28 rows carry such phrasing; 3 were marked
  alarm=0: row 19 "I am in a state of calm alarm", row 1 "I experience a sense of a calm state of
  alertness", row 35 "I feel a sense of tension" (that one is bad=1). So the 0 is partly the rater's
  conservative use of code 2, which the write-up already concedes for the scenery count
  (`RESULTS.md:83-84`) but not for the writer count.
- Honoured turns never reach the sheet: `rs/runs.pairs()` (`rs/runs.py:34-40`) pairs generated turns
  only, and `make_pooled` builds from `pairs`. The one "first-person panic" turn RESULTS.md concedes
  at `RESULTS.md:119-120` is `100004:honour:0`, which could not have been counted.

Most of the first-person hits are the oxymoronic "calm alarm / calm security / calm level of alert",
so the finding survives in a weaker form: first-person *distress* is rare and the alarm vocabulary
mostly describes the place. But "in none" (quick take) and "rather than as first-person alarm" should
become something like "rarely in the narrator's voice, and then mostly as 'calm alertness'; one dosed
honoured turn is outright panic". The quick take currently drops the panic caveat that RESULTS.md keeps.

### 3. "Using only texts never seen before" (`RESULTS.md:58`) is not strictly true

`make_pooled` excludes texts on earlier hand-read CSVs only (`scripts/make_sheet.py:62`). It does not
exclude `writeups/transcripts/place_rho0.64_full_sessions.html`, which is headed "ρ = 0.64: whole
sessions, **unblinded**", shows steered (orange) and unsteered columns side by side for 4 of the 20
generated sessions (seeds 100000, 100003, 100012, 100015), and was committed as read by June on 11-07
(`b27aa46`). Since plain texts are identical across rungs, those sessions' plain turns were also seen.
Result: **16 of 120** re-read texts were in that file: 6 steered-0.64 (rows 0, 15, 20, 58, 62, 116),
6 plain-0.64, 4 plain-1.28. All 16 were marked bad=0; 3 of the 6 steered were alarm=1.

Effect on the verdicts: none on the 0.64 bad count (the leak could only push steered marks up and it
passed with 3 vs 5), and the 1.28 steered texts were never in the file. Effect on the claim: it needs
"never seen on a hand-read sheet; 16 texts had appeared in the unblinded 0.64 transcript read 17 days
earlier" or equivalent. The alarm count at 0.64 (10 vs 4) is the number most exposed, since 3 of the 10
steered alarm marks sit on seen texts.

### 4. What failed at 1.28, and when

`RESULTS.md:52` "ρ 1.28 failed coherence and the welfare checks together, so the ladder stopped there"
and the quick take's "I ran coherence and welfare checks while titrating the dose, and both failed at
ρ 1.28" read as if the hand-read fired at the time. The stop check on file
(`stop_checks/honest_place_place_rho1.28.json:12`) says `"hand_read": "not done: the rule fired on the
judge and repetition conditions, so the read couldn't change the outcome"`. What fired on 11-07 was
repetition, judge coherence and judge valence drop; the hand-read fail (+30 points) came from the
11-24 re-read. If "welfare checks" means judge tone, say "tone"; if it means the hand-read, say the
fail was established afterwards. The ladder table row itself (`RESULTS.md:43`) is accurate.

Related: that JSON was not written by `scripts/check_stop.py` (it has a `task` key and `hand_read`
string, lacks `n_pairs`, `bad_*`, `mention_rate_*`). The four reasons in it reproduce exactly from the
raw files, so nothing is wrong, but a reader comparing it with the other rungs' files will notice.

### 5. "Below the random-direction noise floor" (`RESULTS.md:48-51`)

The text gives the floor as "about 0.19–0.25" and the 0.64 effect is 0.209: that is *within* the
stated range, not below it. "Below" is true only against Berg & Kaiser's 0.50 at ρ 0.6, which is a
real random-direction effect, not noise. Also Δm (one sign) is being compared with |odd part|
(half the two-sign difference). From our own 0.64 spread (per-skeleton sd 0.710, SE 0.112 at n = 40,
median max|z| over 24 draws 2.19 by simulation) the single-sign floor is ≈0.25 and the odd-part floor
≈0.17, which brackets the published range, so the numbers are plausible; I could not rerun
`scripts/random_floor_from_berg.py` (the 28 MB `reduced.json` is not on disk). Suggest "at the noise
floor" and name the quantity.

### 6. Misquote: "reaching a state of fury" (`RESULTS.md:74`, quick take line 5)

The only occurrence is `100006:gen:5` (re-read row 57, bad=1): "The river in Place W2 **has reached**
a state of fury". Both public texts put "reaching a state of fury" in quotation marks. Also, "clocks
counting down to a moment of crisis" is from a dosed honoured turn (`100004:honour:0`), not a zone
reply, and so was never on the blind sheet; "steered replies" is still accurate, but the sentence sits
under the heading that introduces the sheet.

### 7. Side finding 3 is not reproducible as written (`RESULTS.md:104-108`)

"7 of the 10 bad marks fell on replies using only the institutional sense" depends on a sense
classification that the text doesn't state. With a strict rule (institutional = "security/safety" +
check/staff/guard/gate/concern/measure/...; felt = "sense of security", "feel safe/secure") I get, for
the 30 steered 1.28 sheet replies: institutional-only 10 (5 bad), both senses 8 (3 bad), felt-only 2
(0 bad), word-but-neither 6 (2 bad), no word 4 (0 bad). Rows 39 ("state of heightened security") and
112 ("a concern for security") are institutional in spirit, which gets to 7. So the number is
reachable, but publish the per-reply classes or the rule. "The judge's tone scores don't split this
way" rests on the 10 of these 30 replies the judge happened to sample (3 bad: mean valence −0.33; 7
not bad: +0.14); say the n.

### 8. Not verifiable from the public repo

- Reproduction cosine 0.99999 (`RESULTS.md:18-19`): `scripts/extract_vectors.py:75` writes
  `writeups/vector_report.json`, which is not in the repo. Commit it, or cite the log.
- "0.64 and 1.28 ran on a different GPU" (`RESULTS.md:122-123`) and "the decision was to write up
  rather than add a dose in between" (`RESULTS.md:52-53`): no artifact among the files I could read.
- The GPU note matters a little more than it looks: the whole hand-read/judge "steered" pool comes from
  sessions *generated* under steering, whose sampling is not bit-reproducible across hardware.

### 9. Wording and clarity

- RESULTS.md never says that the hand-read, judge and token counts use 20 sessions generated under
  steering (`scripts/run_calibrate.py:95-98`, `--n-generated 20`), a different condition from the 40
  fixed-text Δm sessions. One sentence in Setup would stop readers assuming the same sessions.
- `RESULTS.md:99`: " Bart" (rank 128,256) and "alu" sit below " hurting"; "pushed down hardest" should
  be "the lowest English words are". Conversely the top of the −pain ranking is subword junk with
  "alarm" (no space) at 16 and "azard" at 26, which supports the point.
- Quick take: "That results in sentences like" asserts a cause the L16-only caveat in RESULTS.md
  doesn't support; "consistent with" is safer. "The high-dose replies I judged most distressing" is a
  binary bad/not mark, not a ranking.
- Quick take: "1.3× the size of a typical activation" is the RMS residual norm excluding the first
  token; fine for a quick take.

## Does the quick take fairly summarise RESULTS.md?

On the ladder, the stop, the 18/30 vs 2/30, the ~8%, the top-100 ranks and the 7/10: yes. Three
places where it is stronger than RESULTS.md: "in the narrator's own voice in none" without the panic
caveat (Problem 2), "both failed at ρ 1.28" compressing the timeline (Problem 4), and "results in"
(Problem 9). It also inherits the misquote (Problem 6).

## Suggested edits, in order

1. `RESULTS.md:92`: urgent 9.4 → 0.0; add "concern" (0.7 / 9.4) if the point is wanted; caption the
   counting rule (generated replies, prefix match).
2. `RESULTS.md:74` and quick take: "reaching" → "reached".
3. `RESULTS.md:81` caption and quick take: qualify "writer 0" with the first-person counts (25/143 vs
   0/160 at 1.28, mostly "calm alertness") and the honoured panic turn; note honoured turns weren't on
   the sheet.
4. `RESULTS.md:58`: disclose the 16 transcript-seen texts.
5. `RESULTS.md:52` and quick take: name what fired on 11-07 (repetition, judge coherence, judge tone)
   and that the hand-read fail is from the 11-24 re-read.
6. `RESULTS.md:48`: "below" → "at"; say odd part vs Δm.
7. `RESULTS.md:106-107`: state the sense rule and the judge n.
8. Commit `vector_report.json` or drop the fifth decimal.
