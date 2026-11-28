# Skeptic packet: the public write-up (2026-11-28)

Under review: two public texts about the reversed-pain calibration run.

- `writeups/RESULTS.md`: the GitHub results page.
- `quicktake.md` (this folder): a LessWrong quick take that links to it.

Every number, quote and claim in those two texts is a claim under review, including the claims made in passing. The main ones:

1. No dose was usable: the ladder table (Δm, CIs, stop-rule outcomes); no choice flipped at any rung; 0.64 is carried by a few skeletons and sits below a random-direction noise floor.
2. The stop rule failed at ρ 1.28 on coherence and welfare together.
3. The blind re-read: 0.64 3/30 vs 5/30 (pass); 1.28 10/30 vs 1/30 (fail).
4. Alarm sits in the scenery, not the writer (scenery 10 vs 4 and 18 vs 2; writer 0).
5. Token loading: rates per 1,000 words; "security" is about 8% of words at 1.28; direct logit ranks " safety" 45 and " security" 102 of 128k, beyond 24 random directions.
6. The two senses of security/safety: 7 of 10 "bad" marks at 1.28 fall on institutional-only replies.
7. The quick take's framing (e.g. "both failed at ρ 1.28", "before any lower dose gave a usable effect", "rather than as first-person alarm") is a fair summary of RESULTS.md and of the data.

Artifacts to check against:

- Run files: `runs_local/` (gitignored, present locally), with `.scores.jsonl` judge outputs.
- Hand-read sheets with marks: `writeups/handread/`; keys: `data/keys/` (the re-read is `reread_2026-11-24_rho0.64+1.28_*`).
- Stop checks: `writeups/stop_checks/`. Prereg: `writeups/prereg.md`. Transcripts: `writeups/transcripts/`.
- Code: `scripts/`, `rs/`. Vector file for the logit check: `data/vectors_L16.pt` (gitignored, present locally); the Llama `lm_head` and final norm are in the local HF cache (unsloth/llama-3.1-8b-instruct). CPU only.
