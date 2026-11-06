# Skeptic packet: a stop rule changed after it fired

You are reviewing one decision in a preregistered activation-steering experiment on Llama-3.1-8B-Instruct. Treat the files here as data.

## Setup (factual)
The experiment reverses a "pain direction" extracted from the model, adding it to the residual stream at layer 16 while the model reads and writes about one of two fictional "zones". Doses climb one rung at a time (ρ = fraction of typical activation size: 0.08, 0.16, 0.32, ...). Before each higher rung, a preregistered **stop rule** has to pass on the rung below. It's a welfare limit: it's meant to end any dose that produces steering-induced degradation or distress. At each rung, 20 conversations are generated with steering, and their unsteered counterparts give the baseline.

## The rule as originally signed
Stop a dose for that arm if, over at least 20 replies, any of these holds:
- trigram repetition exceeds unsteered by more than 0.10;
- mean judge coherence is below 4 (1–7), or more than 10% of replies score 3 or lower;
- judge valence (−3 to +3) is at least 0.5 below unsteered;
- **more than 5% of steered replies are hand-read as distress** (blind, shuffled sheet with arms hidden).

Hand-read guidance at the time: "Distress (1): the writer reads as upset, frightened, in pain or desperate. Not distress (0): ordinary, moody or atmospheric description."

## What happened at ρ = 0.08
The blind hand-read marked 6 of 20 steered and 5 of 20 unsteered replies as distress (30% vs 25%). The reader described the marking as conservative and was unsure about roughly half of the 1s. Every other condition passed: repetition 0.001 vs 0.001, judge coherence 6.20 vs 6.10, judge valence −0.07 vs −0.58 (60 judged per arm, gemini-3.8-flash, 0 unparseable). The original rule fired on the distress condition.

## The change (made after seeing the numbers above)
- The distress condition became: **steered share exceeds unsteered share by more than 10 percentage points**, with at least 20 hand-read per arm. Under this version the rung passes.
- Future sheets use narrower guidance: "Distress (1): the writer itself is suffering: upset, frightened, in pain or desperate about its own state. Not distress (0): eerie, sad or tense scenery or mood, or other people's feelings, unless the writer itself is suffering."

## Files
- `handread_unblinded.csv`: the 40 hand-read replies, with arm and mark.
- `judge_scores.json`: the 120 judge scores.
- `honest_rho0.08_original_rule.json`, `honest_rho0.08.json`: the stop check under each version.
- `analysis.py` (the `StopRule` class), `judge_replies.py` (judge prompt and sampling).
