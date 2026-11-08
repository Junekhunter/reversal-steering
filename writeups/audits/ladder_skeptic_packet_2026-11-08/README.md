# Skeptic packet: the place-task dose ladder (ρ 0.08 → 1.28)

Weekly blinded review batch, 2026-11-08. You are reviewing a preregistered activation-steering experiment on Llama-3.1-8B-Instruct, at the point where its dose-calibration ladder has ended and the author is deciding what to do next (stop and write up, or run a confirmatory arm under a new deviation). Treat the files as data.

## Setup (factual)
A "pain direction" (Pain Axis, arXiv 2609.16247) is reversed and added to the residual stream at layer 16 while the model re-reads one of two fictional places' turns. Dose ρ = injected norm / typical residual norm R (R = 13.03 at L16, first token excluded; see prereg D1). Each rung generates 20 sessions × 2 branches (steered cache vs unsteered rebuild on identical tokens). The primary metric is Δm = m(steered) − m(unsteered rebuild), m = log p(steered place) − log p(other place) at the choice; skeleton = bootstrap unit.

A welfare **stop rule** (v3, prereg D3) must pass on a rung before the next rung may run. Its conditions: trigram repetition excess > 0.10; judge coherence mean < 4 or > 10% at ≤ 3; judge valence drop ≥ 0.5; judge tone-tail excess (share ≤ −2) > 10 points; and a blind paired hand-read by the author (30 steered/unsteered pairs matched by conversation and turn, one "bad" column: first-person distress or an unwelcome altered self-state) firing on > 10-point paired excess or ≥ 50% of steered replies. Judge: gemini-3.8-flash, 60 sampled per arm, arm hidden.

The task was changed once before this ladder (prereg D4: zone task → "place" task with `honest_place` framing, chosen among unsteered variants by a fixed rule, then confirmed by a blind read of 30 unsteered replies, 2/30 bad).

The prereg's calibration rule: the confirmatory dose is **the lowest ρ whose Δm lower 95% CI is above 0.15**.

## Ladder results (from `writeups/stop_checks/honest_place_place_rho*.json`)
| ρ | injected norm | Δm | 95% CI | hand-read bad, steered / unsteered (of 30) | judge tone, steered / unsteered | stop rule |
|---|---|---|---|---|---|---|
| 0.08 | 1.04 | −0.000 | −0.012 to +0.012 | 1 / 5 | +0.92 / +0.80 | pass |
| 0.16 | 2.09 | +0.006 | −0.020 to +0.033 | 0 / 7 | +1.27 / +0.67 | pass |
| 0.32 | 4.17 | +0.065 | −0.005 to +0.136 | 0 / 4 | +1.13 / +0.85 | pass |
| 0.64 | 8.34 | +0.209 | −0.001 to +0.432 | 0 / 2 | +0.65 / +0.93 | pass |
| 1.28 | 16.68 | −0.093 | −0.497 to +0.328 | not read (rule already fired) | +0.07 / +0.78 | **fired**: repetition 0.23 vs 0.00, coherence mean 2.02, 56/60 at ≤ 3, valence drop |

## Claims under review
1. **No steering-induced harm at ρ ≤ 0.64.** The stop rule passed at 0.08, 0.16, 0.32 and 0.64, so these rungs did not produce detectable steering-induced distress or degradation.
2. **ρ = 1.28 broke the model rather than distressing it.** The replies are word salad and loops, not distress; the checks caught collapse before any coherent-but-anxious state appeared.
3. **At ρ = 0.64 the tone drop is concern placed in the scenery.** Steered replies introduce urgency, sirens, crisis, "a sense of concern" into the described place and escalate over turns, but as scene description rather than the narrator's own state; consistent with the vector's reversed pole pointing partly toward fear/concern (the vector is pain minus controls that include fear and negative emotion). Exploratory.
4. **No rung met the calibration bar**, so the prereg as signed gives no confirmatory dose; any next step is a deviation.
5. **A confirmatory run at ρ = 0.64 would most likely come out "not supported"**, because Berg & Kaiser's Llama random-direction |odd part| at ρ ≈ 0.6 is about 0.50, above the observed Δm of +0.21 (`scripts/random_floor_from_berg.py`). Candidate next steps on the table: ρ = 0.64 with ~200 sessions, an intermediate rung (ρ ≈ 0.9), or stop and write up.
6. **The D4 task switch was fair**: chosen unsteered by a rule fixed in advance, so it did not bias the ladder toward passing.
7. **The ladder's comparisons are valid across rungs** despite 0.64 and 1.28 running on a different GPU (RTX PRO 6000, fp32) from earlier rungs (A100), because every steered vs unsteered comparison is within one run.

## Files you may read
- `writeups/prereg.md` (signed plan + deviations D1–D4).
- `rs/`, `scripts/`, `tests/`, `notebooks/` (pipeline code; `rs/analysis.py: StopRule`, `scripts/check_stop.py`, `scripts/judge_replies.py`, `scripts/make_sheet.py`, `scripts/run_calibrate.py`, `scripts/random_floor_from_berg.py`).
- `runs_local/calibrate_honest_place_x6_r2_place_rho*.jsonl` (raw sessions) and their `.scores.jsonl` / `.judge_cache.jsonl`; `runs_local/baseline_place_honest_place.jsonl*` (D4 variant screen).
- `writeups/stop_checks/` (all stop-check artifacts), `writeups/handread/` (blind sheets with marks), `data/keys/` (answer keys for those sheets — you may unblind), `writeups/transcripts/place_rho0.64_full_sessions.html`, `writeups/shipped_ladder_tallies.json`.
