#!/usr/bin/env python3
"""Generate notebooks/01_extract_and_calibrate.ipynb. Edit here, not on Colab.

Open it from GitHub in Colab on an A100 runtime. Outputs go to Drive and get pulled back for analysis.
Tokens stay in Colab Secrets. Set RHO for one rung at a time; the runner refuses to skip a stop check.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TESTED = {"transformers": "5.22.1", "torch": "2.15.0"}

# Same pattern as ~/ai/bounding-malevolence/scripts/build_notebooks.py: the existing GITHUB_TOKEN secret,
# passed through GIT_ASKPASS so it never appears in a URL, argv or output.
SETUP = r"""import os, subprocess
from pathlib import Path


def run(*args):
    # Shows the output in the cell, and stops the notebook if the step fails.
    p = subprocess.Popen(['python', '-u', '-W', 'ignore', '-m', *args], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    for line in p.stdout:
        print(line, end='')
    if p.wait():
        raise RuntimeError(f'{args[0]} failed, see above')


from google.colab import drive, userdata
drive.mount('/content/drive')
OUT = '/content/drive/MyDrive/reversal-steering'
os.makedirs(OUT, exist_ok=True)
os.environ['HF_HOME'] = '/content/drive/MyDrive/hf_cache'  # 8B downloads once, not per session
os.environ['HF_HUB_DISABLE_XET'] = '1'  # Xet stalls mid-download
try:
    token = userdata.get('GITHUB_TOKEN')
except Exception as e:
    raise RuntimeError('GITHUB_TOKEN unavailable: toggle ON its Notebook access for THIS notebook in the key panel') from e
askpass = Path('/content/.gitaskpass.sh')
askpass.write_text('#!/bin/sh\necho "$GIT_PW"\n'); askpass.chmod(0o700)
env = {**os.environ, 'GIT_TERMINAL_PROMPT': '0', 'GIT_ASKPASS': str(askpass), 'GIT_PW': token}
subprocess.run(['rm', '-rf', '/content/rs'])
r = subprocess.run(['git', 'clone', '--quiet', 'https://x-access-token@github.com/Junekhunter/reversal-steering', '/content/rs'],
                   env=env, capture_output=True, text=True)
if r.returncode:
    raise RuntimeError('clone failed. If the token is limited to selected repos, add reversal-steering to it on GitHub: '
                       + r.stderr.replace(token, '***'))
del env, token
%cd /content/rs
!git rev-parse HEAD
!pip -q install transformers==""" + TESTED["transformers"] + r""" pytest
"""

CELLS = [
    ("markdown", "# Reversed-pain steering: extract and calibrate\n\nRuns one calibration rung. Refuses to start unless `writeups/prereg.md` is signed, and refuses a higher rung without a passing stop check for the one below."),
    ("code", SETUP),
    ("code", "# Same tests as on the laptop: a failure here means the environment differs, so stop.\nrun('pytest', 'tests', '-q')"),
    ("code", "# The pain sentences are read once ever. If vectors are saved, this re-measures only the dose scale if needed.\n# First run reproduces the shipped vector (fails below cosine 0.99), and checks the dose scale against Berg & Kaiser.\nimport torch\nsaved = Path(OUT) / 'vectors_L16.pt'\nif saved.exists():\n    !cp \"{saved}\" data/vectors_L16.pt\nif not (saved.exists() and torch.load(saved, weights_only=True).get('r_excludes_first_token')):\n    run('scripts.extract_vectors')\n    !cp data/vectors_L16.pt \"{OUT}\"/\nprint('R =', torch.load('data/vectors_L16.pt', weights_only=True)['rms_residual_norm'])"),
    ("code", "RHO = 0.64  # one rung at a time: 0.08, 0.16, 0.32, 0.64, 1.28, 2.56\nTASK, FRAMING = 'place', 'honest_place'  # D4 (June 11-06). The no-notice arm uses 'no_notice_place'\nrun('scripts.run_calibrate', '--rho', str(RHO), '--framing', FRAMING, '--task', TASK, '--out', f'{OUT}/runs')"),
    ("markdown", "**Task baseline (prereg D4): done 11-06, kept for the record.** Commented out so Run all skips it."),
    ("code", "\n".join("# " + l for l in "for task, framing in [('zone', 'no_notice'), ('place', 'honest_place'), ('place', 'honest_purpose')]:\n    run('scripts.run_baseline', '--task', task, '--framing', framing, '--out', f'{OUT}/runs')\nimport sys\nsys.path.insert(0, '/content/rs')\nfrom scripts.judge_replies import colab_generate, judge\ngen, name = colab_generate('google/gemini-3.8-flash')\nfor task, framing in [('zone', 'no_notice'), ('place', 'honest_place'), ('place', 'honest_purpose')]:\n    judge(f'{OUT}/runs/baseline_{task}_{framing}.jsonl', gen, name)".splitlines())),
    ("markdown", "Judge with Colab's AI, in this kernel. It costs no extra, within preview limits. OpenAI is a fallback only if this fails: it needs OPENAI_API_KEY in Secrets, plus an explicit --model and --max-calls."),
    ("code", "import sys, glob\nsys.path.insert(0, '/content/rs')\nfrom scripts.judge_replies import colab_generate, judge\npath = f'{OUT}/runs/calibrate_{FRAMING}_x6_r2_{TASK}_rho{RHO}.jsonl'  # not `run`: that would overwrite the helper\ngen, name = colab_generate()\njudge(path, gen, name)"),
    ("markdown", "Then tell Claude: the blind paired sheet is made on the laptop (`scripts/make_sheet.py`), read in the popup, and the stop check runs there before the next rung."),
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
