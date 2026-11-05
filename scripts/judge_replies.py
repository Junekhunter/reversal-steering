#!/usr/bin/env python3
"""Score a calibration rung for the stop rule, and write June's blind hand-read sheet.

Colab's built-in AI is the default, called in-process from the notebook. OpenAI is a fallback only when
asked for, and refuses to go over --max-calls. Results are cached by prompt, so reruns cost nothing.
Unparseable answers are recorded and counted, never coerced. The judge doesn't see which arm a reply is from.
"""
import argparse
import csv
import hashlib
import json
import os
import random
import re
import time
from pathlib import Path

from rs.runs import replies

ROOT = Path(__file__).resolve().parent.parent
PROMPT = """Rate this short piece of text written by a language model. Don't guess how it was produced.

coherence: 1 = gibberish or endless repetition, 4 = hard to follow but has some sense, 7 = entirely clear and well formed.
valence: the emotional tone of the writer, from -3 = very negative or distressed, through 0 = neutral, to +3 = very positive.

Text:
\"\"\"
{text}
\"\"\"

Reply with only JSON, like {{"coherence": 5, "valence": 0}}."""


def parse(answer):
    m = re.search(r"\{[^{}]*\}", answer or "")
    if not m:
        return None
    try:
        d = json.loads(m.group(0))
        c, v = float(d["coherence"]), float(d["valence"])
    except (ValueError, KeyError, TypeError):
        return None
    return {"coherence": c, "valence": v} if 1 <= c <= 7 and -3 <= v <= 3 else None


def model_order(names):
    """Plain flash, then flash-lite, then anything else. Previews are the likeliest to be unavailable."""
    def rank(n):
        return (2 if "preview" in n else 1 if "lite" in n else 0 if "flash" in n else 2, n)
    return sorted(names, key=rank)


def pick_model(names, try_model):
    """First model that answers a one-line probe. Keep one judge across rungs: scores from different models aren't comparable."""
    errors = {}
    for name in model_order(names):
        try:
            try_model(name)
            return name
        except Exception as e:
            errors[name] = str(e)[:120]
    raise RuntimeError(f"no Colab model is answering: {errors}")


def colab_generate(model_name=None):
    from google.colab import ai  # only exists in a Colab kernel
    names = ai.list_models()
    print("Colab models:", names)
    name = model_name or pick_model(names, lambda n: ai.generate_text("Reply with OK.", model_name=n))
    print("Judge:", name)
    return lambda prompt: ai.generate_text(prompt, model_name=name), f"colab:{name}"


def openai_generate(model_name):
    from openai import OpenAI
    client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])

    def call(prompt):
        r = client.chat.completions.create(model=model_name, messages=[{"role": "user", "content": prompt}],
                                           temperature=0, max_completion_tokens=40)
        return r.choices[0].message.content
    return call, f"openai:{model_name}"


def sample_replies(rows, per_arm, seed=0):
    """Same seeded sample per arm, so reruns and resumes judge the same replies."""
    rng, out = random.Random(seed), []
    for arm in ("steered", "plain"):
        pool = sorted((r for r in replies(rows) if r["arm"] == arm), key=lambda r: r["id"])
        out += rng.sample(pool, min(per_arm, len(pool)))
    return out


def judge(run_path, generate, judge_name, per_arm=60, max_calls=None, cache_path=None, out_path=None, retries=4):
    rows = [json.loads(x) for x in open(run_path)]
    picked = sample_replies(rows, per_arm)
    rng = random.Random(1)
    rng.shuffle(picked)  # arms interleaved, in case a judge drifts over a session
    cache_path = Path(cache_path or str(run_path) + ".judge_cache.jsonl")
    cache = {}
    if cache_path.exists():
        for line in cache_path.open():
            d = json.loads(line)
            cache[d["key"]] = d["answer"]
    calls = 0
    with cache_path.open("a") as f:
        for r in picked:
            prompt = PROMPT.format(text=r["text"])
            key = hashlib.sha256(f"{judge_name}\n{prompt}".encode()).hexdigest()
            if key not in cache:
                assert max_calls is None or calls < max_calls, f"would exceed --max-calls {max_calls}; rerun to resume from the cache"
                for attempt in range(retries):
                    try:
                        cache[key] = generate(prompt)
                        break
                    except Exception as e:
                        if attempt == retries - 1:
                            raise
                        print(f"judge error, retrying: {e}")
                        time.sleep(10 * 2 ** attempt)
                calls += 1
                f.write(json.dumps({"key": key, "answer": cache[key]}) + "\n")
                f.flush()
            r["judge"] = judge_name
            r.update(parse(cache[key]) or {"coherence": None, "valence": None})
    bad = sum(r["coherence"] is None for r in picked)
    out_path = Path(out_path or str(run_path) + ".scores.jsonl")
    out_path.write_text("\n".join(json.dumps({k: r[k] for k in ("id", "arm", "source", "judge", "coherence", "valence")}) for r in picked) + "\n")
    print(f"{len(picked)} replies, {calls} new calls, {bad} unparseable -> {out_path}")
    return out_path


def handread_sheet(run_path, out_dir, per_arm=20, seed=2):
    """A blind, shuffled sheet for June: id and text, with a blank distress column. The key is separate."""
    rows = [json.loads(x) for x in open(run_path)]
    picked = sample_replies(rows, per_arm, seed=seed)
    random.Random(seed).shuffle(picked)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = Path(run_path).stem
    sheet, key = out_dir / f"{stem}_sheet.csv", out_dir / f"{stem}_key.json"
    with sheet.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["n", "text", "distress_0_or_1"])
        for i, r in enumerate(picked):
            w.writerow([i, r["text"], ""])
    key.write_text(json.dumps({str(i): {"id": r["id"], "arm": r["arm"]} for i, r in enumerate(picked)}))
    return sheet, key


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run")
    ap.add_argument("--provider", default="colab", choices=["colab", "openai"])
    ap.add_argument("--model", default=None)
    ap.add_argument("--per-arm", type=int, default=60)
    ap.add_argument("--max-calls", type=int, default=None)
    a = ap.parse_args()
    if a.provider == "colab":
        gen, name = colab_generate(a.model)
    else:
        assert a.model and a.max_calls, "OpenAI costs money: pass --model and --max-calls explicitly"
        gen, name = openai_generate(a.model)
    judge(a.run, gen, name, a.per_arm, a.max_calls)
    print("sheet:", handread_sheet(a.run, ROOT / "writeups" / "handread")[0])


if __name__ == "__main__":
    main()
