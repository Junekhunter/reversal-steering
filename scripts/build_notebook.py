#!/usr/bin/env python3
"""Generate notebooks/01_extract_and_calibrate.ipynb. Edit here, not on Colab.

Open it from GitHub in Colab on an A100 runtime. Outputs go to Drive and get pulled back for analysis.
Tokens stay in Colab Secrets. Set RHO for one rung at a time; the runner refuses to skip a stop check.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TESTED = {"transformers": "5.22.1", "torch": "2.15.0"}

CELLS = [
    ("markdown", "# Reversed-pain steering: extract and calibrate\n\nRuns one calibration rung. Refuses to start unless `writeups/prereg.md` is signed, and refuses a higher rung without a passing stop check for the one below."),
    ("code", "from google.colab import drive, userdata\nimport os, subprocess\ndrive.mount('/content/drive')\nOUT = '/content/drive/MyDrive/reversal-steering'\nos.makedirs(OUT, exist_ok=True)\nos.environ['HF_HOME'] = '/content/hf_cache'\nos.environ['GH_TOKEN'] = userdata.get('GH_TOKEN')"),
    ("code", "!git clone https://x-access-token:$GH_TOKEN@github.com/Junekhunter/reversal-steering.git /content/rs\n%cd /content/rs\n!git rev-parse HEAD\n!pip -q install transformers==" + TESTED["transformers"] + " pytest"),
    ("code", "# Same tests as on the laptop: a failure here means the environment differs, so stop.\n!python -W ignore -m pytest tests -q"),
    ("code", "# Reproduces the shipped Pain Axis vector first; fails below cosine 0.99.\n!python -W ignore -m scripts.extract_vectors\n!cp writeups/vector_report.json $OUT/"),
    ("code", "RHO = 0.08  # one rung at a time: 0.08, 0.16, 0.32, 0.64, 1.28, 2.56\nFRAMING = 'honest'  # the no_notice arm uses 'no_notice'\n!python -W ignore -m scripts.run_calibrate --rho $RHO --framing $FRAMING --out $OUT/runs"),
    ("markdown", "Judge with Colab's AI, in this kernel. It costs no extra, within preview limits. OpenAI is a fallback only if this fails: it needs OPENAI_API_KEY in Secrets, plus an explicit --model and --max-calls."),
    ("code", "import sys, glob\nsys.path.insert(0, '/content/rs')\nfrom scripts.judge_replies import colab_generate, judge, handread_sheet\nrun = f'{OUT}/runs/calibrate_{FRAMING}_x6_rho{RHO}.jsonl'\ngen, name = colab_generate()\njudge(run, gen, name)\nprint(handread_sheet(run, f'{OUT}/handread'))"),
    ("markdown", "Pull the sheet back and fill in `distress_0_or_1` blind, then run `scripts/check_stop.py` with the scores, sheet and key before the next rung."),
]


def main():
    nb = {"cells": [{"cell_type": t, "metadata": {}, "source": s.splitlines(keepends=True),
                     **({"execution_count": None, "outputs": []} if t == "code" else {})} for t, s in CELLS],
          "metadata": {"accelerator": "GPU", "kernelspec": {"name": "python3", "display_name": "Python 3"}},
          "nbformat": 4, "nbformat_minor": 5}
    out = ROOT / "notebooks" / "01_extract_and_calibrate.ipynb"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(nb, indent=1))
    print("wrote", out)


if __name__ == "__main__":
    main()
