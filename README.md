# Reversed-pain steering

Does reversing a pain direction in an open LLM, applied without saying when or how while it reads one
neutral stimulus, shift later choices about that stimulus? Fixed-text zone design after Berg & Kaiser
(arXiv 2609.35591), direction from Pain Axis (arXiv 2609.16247). A positive result is "residual cache
modulation", not learning.

- **Results: [`writeups/RESULTS.md`](writeups/RESULTS.md)** (stopped in calibration, 2026-11).
- `writeups/prereg.md`: must be signed before any model is steered.
- `writeups/findings_log.md`: what's been found and which gates have passed.
- `rs/`: sessions, position-masked steering, assertions, decision rule. `tests/`: `pytest tests`.
- `scripts/run_calibrate.py`: one dose at a time; needs a passing stop check on the rung below.
- `scripts/build_notebook.py`: generates the Colab notebook.

Research guidelines and validity gates: `~/ai/research-claude-guidelines.md`.
