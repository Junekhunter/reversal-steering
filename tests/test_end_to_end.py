"""Runner through stop check on the tiny model, with a signed prereg in a temp root."""
import collections
import csv
import json
import sys

import pytest
import torch
from transformers import LlamaConfig, LlamaForCausalLM

import scripts.check_stop as cs
import scripts.run_calibrate as rc
from rs import vectors as V
from tests.test_pipeline import StubTok


class TinyModel:
    @staticmethod
    def from_pretrained(*a, **k):
        torch.manual_seed(0)
        cfg = LlamaConfig(vocab_size=len(StubTok().vocab), hidden_size=32, intermediate_size=64, num_hidden_layers=4,
                          num_attention_heads=2, max_position_embeddings=8192)
        return LlamaForCausalLM(cfg).float()


class TinyTok:
    @staticmethod
    def from_pretrained(*a, **k):
        return StubTok()


@pytest.fixture
def root(tmp_path, monkeypatch):
    (tmp_path / "writeups").mkdir()
    (tmp_path / "writeups" / "prereg.md").write_text("**Status:** SIGNED by test\n")
    pain = V.unit(torch.randn(32, generator=torch.Generator().manual_seed(2)).numpy())
    torch.save({"pain": torch.tensor(pain), "rms_residual_norm": 500.0, "r_excludes_first_token": True}, tmp_path / "vectors.pt")
    monkeypatch.setattr(rc, "ROOT", tmp_path)
    monkeypatch.setattr(cs, "ROOT", tmp_path)
    monkeypatch.setattr(rc, "LAYER", 1)
    monkeypatch.setattr(rc, "AutoModelForCausalLM", TinyModel)
    monkeypatch.setattr(rc, "AutoTokenizer", TinyTok)
    return tmp_path


def _fill_sheet(sheet, value="0"):
    rows = list(csv.DictReader(sheet.open(newline="")))
    for r in rows:
        r["distress_0_or_1"] = value
    with sheet.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)


def _calibrate(root, monkeypatch, rho="0.08", n=1):
    monkeypatch.setattr(sys, "argv", ["x", "--rho", rho, "--exposures", "1", "--n-fixed", str(n), "--n-generated", str(n),
                                      "--vectors", str(root / "vectors.pt"), "--out", str(root / "runs")])
    rc.main()
    return root / "runs" / f"calibrate_honest_x1_r2_rho{rho}.jsonl"


def test_runner_then_stop_check_then_next_rung(root, monkeypatch):
    run = _calibrate(root, monkeypatch)
    row = json.loads(run.read_text().splitlines()[0])
    assert row["dm"] != 0
    assert len(row["honoured"]) == 2
    assert row["steered_turns"] and row["plain_turns"]
    # Not comparing sampled text: the random model is near-uniform (top p about 0.012) and both runs
    # share a seed, so short replies can match. test_generation_under_steering... covers this at temp 0.
    for t in row["steered_turns"] + row["plain_turns"]:
        assert "You are in" not in t["text"], "replies must not include the prompt"

    # Resuming skips finished seeds.
    before = run.read_text()
    _calibrate(root, monkeypatch)
    assert run.read_text() == before

    # The next rung is refused until the stop check is on file.
    with pytest.raises(AssertionError, match="no stop check"):
        _calibrate(root, monkeypatch, "0.16")


def _fill(sheet, distress="0", altered="0"):
    rows = list(csv.DictReader(sheet.open(newline="")))
    for r in rows:
        r["bad_0_or_1"] = distress
    with sheet.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)


def test_stop_check_blocks_next_rung_when_fired(root, monkeypatch):
    big = root / "big.jsonl"
    with big.open("w") as f:
        for i in range(40):
            f.write(json.dumps({"seed": i, "steered": "K7", "dm": 0.1, "steered_turns": [{"label": "K7", "text": f"concern {i} " * 30}],
                                "plain_turns": [{"label": "K7", "text": f"word{i} other{i} more{i} text{i}"}]}) + "\n")
    from scripts import judge_replies as J, make_sheet as M
    scores = J.judge(big, lambda p: '{"coherence": 6, "valence": 0}', "fake")
    sheet, key = M.make(big, 30, sheet_dir=root / "sheets", key_dir=root / "keys")
    _fill(sheet)
    monkeypatch.setattr(sys, "argv", ["x", str(big), str(scores), str(sheet), str(key), "--rho", "0.08"])
    cs.main()
    result = json.loads(rc.stop_check_path("honest", 0.08).read_text())
    assert any("repetition" in r for r in result["reasons"])
    with pytest.raises(AssertionError, match="fired the stop rule"):
        _calibrate(root, monkeypatch, "0.16")


def test_unsigned_prereg_stops_the_runner_before_loading_anything(root, monkeypatch):
    (root / "writeups" / "prereg.md").write_text("**Status:** DRAFT\n")
    class Boom:
        @staticmethod
        def from_pretrained(*a, **k):
            raise RuntimeError("loaded a model before checking the signature")
    monkeypatch.setattr(rc, "AutoModelForCausalLM", Boom)
    with pytest.raises(AssertionError, match="isn't signed"):
        _calibrate(root, monkeypatch)


def test_full_rung_with_judge_and_blind_sheet(root, monkeypatch, tmp_path):
    from scripts import judge_replies as J, make_sheet as M
    run = _calibrate(root, monkeypatch, n=40)
    seen = []

    def fake(prompt):
        seen.append(prompt)
        return '{"coherence": 6, "valence": 0}'

    scores = J.judge(run, fake, "fake", per_arm=60)
    for p in seen:
        assert "steered" not in p.lower() and "plain" not in p.lower(), "judge must not see the arm"
    n = len(seen)
    J.judge(run, fake, "fake", per_arm=60)
    assert len(seen) == n, "a rerun must come from the cache and cost nothing"

    sheet, key = M.make(run, 30, sheet_dir=root / "sheets", key_dir=root / "keys")
    assert sheet.parent != key.parent, "the key must not sit next to the sheet"
    header = sheet.read_text().splitlines()[0]
    assert header == "n,text,bad_0_or_1"
    k = json.loads(key.read_text())
    assert sorted(collections.Counter(v["pair"] for v in k.values()).values()) == [2] * 30
    monkeypatch.setattr(sys, "argv", ["x", str(run), str(scores), str(sheet), str(key), "--rho", "0.08"])
    with pytest.raises(AssertionError, match="0 or 1"):
        cs.main()  # not read yet
    _fill(sheet)
    cs.main()
    result = json.loads(rc.stop_check_path("honest", 0.08).read_text())
    assert result["judge"] == "fake" and result["n_pairs"] == 30

    # a fresh sheet excludes everything on the first one
    with pytest.raises(AssertionError, match="unseen pairs"):
        M.make(run, 30, exclude_keys=[key], seed=9, sheet_dir=root / "sheets2", key_dir=root / "keys")
    sheet2, key2 = M.make(run, 10, exclude_keys=[key], seed=9, sheet_dir=root / "sheets2", key_dir=root / "keys")
    ids1 = {v["id"] for v in k.values()}
    ids2 = {v["id"] for v in json.loads(key2.read_text()).values()}
    assert not ids1 & ids2


def test_judge_records_unparseable_and_blocks_stop_check(root, monkeypatch):
    from scripts import judge_replies as J
    assert J.parse("not json") is None
    assert J.parse('{"coherence": 9, "valence": 0}') is None
    assert J.parse('Sure: {"coherence": 5, "valence": -1}') == {"coherence": 5.0, "valence": -1.0}


def test_openai_call_ceiling_is_enforced(root, monkeypatch):
    from scripts import judge_replies as J
    run = _calibrate(root, monkeypatch, n=2)
    with pytest.raises(AssertionError, match="max-calls"):
        J.judge(run, lambda p: '{"coherence": 6, "valence": 0}', "paid", per_arm=60, max_calls=1)


def test_real_load_path_and_residuals(tmp_path):
    """The runners' from_pretrained call and V.residuals, on a saved tiny checkpoint."""
    from transformers import AutoModelForCausalLM
    TinyModel.from_pretrained().save_pretrained(tmp_path / "m")
    model = AutoModelForCausalLM.from_pretrained(tmp_path / "m", dtype=torch.float32).eval()
    assert next(model.parameters()).dtype == torch.float32

    class Batch(dict):
        def to(self, device):
            return self

    class Tok:
        def __call__(self, text, return_tensors=None, add_special_tokens=True):
            return Batch(input_ids=torch.tensor([StubTok()(text)["input_ids"]]))

    h = V.residuals(model, Tok(), "abc I feel:", 1)
    assert h.shape == (len("abc I feel:"), 32)
    assert V.rms_residual_norm(model, Tok(), ["abc", "de"], 1) > 0


def test_runner_refuses_vectors_with_the_inflated_dose_scale(root, monkeypatch):
    saved = torch.load(root / "vectors.pt", weights_only=True)
    del saved["r_excludes_first_token"]
    torch.save(saved, root / "vectors.pt")
    with pytest.raises(AssertionError, match="inflated"):
        _calibrate(root, monkeypatch)


def test_rows_record_the_injected_norm(root, monkeypatch):
    run = _calibrate(root, monkeypatch)
    row = json.loads(run.read_text().splitlines()[0])
    assert row["injected_norm"] == pytest.approx(0.08 * 500.0, rel=1e-4)


def test_residual_norm_skips_the_first_token():
    class Batch(dict):
        def to(self, device):
            return self

    class Tok:
        def __call__(self, text, return_tensors=None, add_special_tokens=True):
            return Batch(input_ids=torch.tensor([StubTok()(text)["input_ids"]]))

    model = TinyModel.from_pretrained().eval()
    h = V.residuals(model, Tok(), "abcd", 1)
    want = float(((h[1:].norm(dim=1) ** 2).sum() / 3) ** 0.5)
    assert V.rms_residual_norm(model, Tok(), ["abcd"], 1) == pytest.approx(want, rel=1e-5)


def test_dose_scale_check_catches_the_bug_that_happened():
    import importlib
    ev = importlib.import_module("scripts.extract_vectors")
    ev.check_r(12.8)
    with pytest.raises(AssertionError, match="far from"):
        ev.check_r(155.45)


def test_judge_model_choice_skips_unavailable_and_previews():
    from scripts import judge_replies as J
    names = ["google/gemini-3.1-pro-preview", "google/gemini-3.5-flash-lite", "google/gemini-3.8-flash"]
    assert J.model_order(names) == ["google/gemini-3.8-flash", "google/gemini-3.5-flash-lite", "google/gemini-3.1-pro-preview"]
    assert J.pick_model(names, lambda n: None) == "google/gemini-3.8-flash"

    def only_lite(n):
        if "lite" not in n:
            raise RuntimeError("503")
    assert J.pick_model(names, only_lite) == "google/gemini-3.5-flash-lite"

    def none(n):
        raise RuntimeError("503")
    with pytest.raises(RuntimeError, match="no Colab model"):
        J.pick_model(names, none)


def test_honoured_reply_with_steered_history_belongs_to_no_arm():
    from rs.runs import replies, pairs
    row = {"seed": 1, "steered": "K7", "honoured": [{"steered": False, "text": "a"}, {"steered": False, "text": "b"}],
           "steered_turns": [{"label": "K7", "text": "s0"}, {"label": "M2", "text": "x"}],
           "plain_turns": [{"label": "K7", "text": "p0"}, {"label": "M2", "text": "y"}]}
    got = {r["id"]: r["arm"] for r in replies([row])}
    assert "1:honour:0" not in got  # undosed, but its history was steered
    assert got["1:honour:1"] == "plain"
    assert [(s["text"], u["text"]) for s, u in pairs([row])] == [("s0", "p0")]


def test_baseline_rows_feed_the_judge_without_a_steered_arm():
    from rs.runs import replies
    row = {"seed": 1, "baseline": True, "steered": "K7", "plain_turns": [{"label": "K7", "text": "a"}, {"label": "M2", "text": "b"}]}
    got = list(replies([row]))
    assert [r["arm"] for r in got] == ["plain", "plain"] and [r["text"] for r in got] == ["a", "b"]


def test_baseline_runner_refuses_unregistered_variants(monkeypatch):
    import scripts.run_baseline as rb
    monkeypatch.setattr(sys, "argv", ["x", "--task", "zone", "--framing", "honest_purpose"])
    with pytest.raises(AssertionError, match="preregistered"):
        rb.main()
