"""Runner through stop check on the tiny model, with a signed prereg in a temp root."""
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
    torch.save({"pain": torch.tensor(pain), "rms_residual_norm": 500.0}, tmp_path / "vectors.pt")
    monkeypatch.setattr(rc, "ROOT", tmp_path)
    monkeypatch.setattr(cs, "ROOT", tmp_path)
    monkeypatch.setattr(rc, "LAYER", 1)
    monkeypatch.setattr(rc, "AutoModelForCausalLM", TinyModel)
    monkeypatch.setattr(rc, "AutoTokenizer", TinyTok)
    return tmp_path


def _calibrate(root, monkeypatch, rho="0.08", n=1):
    monkeypatch.setattr(sys, "argv", ["x", "--rho", rho, "--exposures", "1", "--n-fixed", str(n), "--n-generated", str(n),
                                      "--vectors", str(root / "vectors.pt"), "--out", str(root / "runs")])
    rc.main()
    return root / "runs" / f"calibrate_honest_x1_rho{rho}.jsonl"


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

    scores = root / "scores.jsonl"
    rows = [{"arm": "steered", "coherence": 6, "valence": 0, "distress": 0}] * 20 + [{"arm": "plain", "coherence": 6, "valence": 0, "distress": 0}]
    scores.write_text("\n".join(map(json.dumps, rows)))
    monkeypatch.setattr(sys, "argv", ["x", str(run), str(scores), "--rho", "0.08"])
    # One steered reply is below the 20-reply window and doesn't match the scores: both must refuse.
    with pytest.raises(AssertionError):
        cs.main()


def test_stop_check_blocks_next_rung_when_fired(root, monkeypatch):
    run = _calibrate(root, monkeypatch, n=2)
    rows = [json.loads(x) for x in run.read_text().splitlines()]
    # Build a run file big enough for the window, with looping steered replies.
    big = root / "big.jsonl"
    with big.open("w") as f:
        for i in range(20):
            f.write(json.dumps({"steered": "K7", "dm": 0.1, "steered_turns": [{"label": "K7", "text": "concern " * 30}],
                                "plain_turns": [{"label": "K7", "text": f"word{i} other{i} more{i} text{i}"}]}) + "\n")
    scores = root / "scores.jsonl"
    base = {"coherence": 6, "valence": 0, "distress": 0}
    scores.write_text("\n".join(json.dumps({"arm": a, **base}) for a in ["steered"] * 20 + ["plain"] * 20))
    monkeypatch.setattr(sys, "argv", ["x", str(big), str(scores), "--rho", "0.08"])
    cs.main()
    result = json.loads(rc.stop_check_path("honest", 0.08).read_text())
    assert any("repetition" in r for r in result["reasons"])
    with pytest.raises(AssertionError, match="fired the stop rule"):
        _calibrate(root, monkeypatch, "0.16")
    assert rows


def test_unsigned_prereg_stops_the_runner_before_loading_anything(root, monkeypatch):
    (root / "writeups" / "prereg.md").write_text("**Status:** DRAFT\n")
    class Boom:
        @staticmethod
        def from_pretrained(*a, **k):
            raise RuntimeError("loaded a model before checking the signature")
    monkeypatch.setattr(rc, "AutoModelForCausalLM", Boom)
    with pytest.raises(AssertionError, match="isn't signed"):
        _calibrate(root, monkeypatch)
