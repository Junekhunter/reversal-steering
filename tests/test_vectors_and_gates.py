"""Vector construction and the guards around calibration. No model download."""
import json
from pathlib import Path

import numpy as np
import pytest
import torch

from rs import vectors as V


def _toy(seed=0, d=40):
    rng = np.random.default_rng(seed)
    noise_axis = V.unit(rng.normal(size=d))
    signal = V.unit(rng.normal(size=d))
    signal = V.unit(signal - np.dot(signal, noise_axis) * noise_axis)
    ctrl = rng.normal(scale=0.05, size=(60, d)) + np.outer(rng.normal(scale=5, size=60), noise_axis)
    pain = rng.normal(scale=0.05, size=(60, d)) + np.outer(rng.normal(scale=5, size=60), noise_axis) + signal
    return pain, ctrl, signal, noise_axis


def test_pain_direction_points_at_signal_and_drops_noise_axis():
    pain, ctrl, signal, noise = _toy()
    acts = np.vstack([pain, ctrl])
    cats = ["A1"] * 60 + ["B"] * 60
    v = V.pain_direction(acts, cats)
    assert abs(np.linalg.norm(v) - 1) < 1e-9
    assert np.dot(v, signal) > 0.9
    assert abs(np.dot(v, noise)) < 0.1


def test_pain_direction_needs_both_classes():
    with pytest.raises(AssertionError):
        V.pain_direction(np.zeros((2, 4)), ["A1", "A1"])


def test_reversal_is_the_exact_negative():
    pain, ctrl, *_ = _toy()
    v = V.pain_direction(np.vstack([pain, ctrl]), ["A2"] * 60 + ["C1"] * 60)
    plus, minus = V.scaled(v, 0.32, 10.0), V.scaled(-v, 0.32, 10.0)
    assert torch.allclose(plus, -minus)
    assert plus.norm().item() == pytest.approx(3.2, rel=1e-5)


def test_random_directions_are_orthonormal_and_seeded():
    q = V.random_directions(50, 24)
    assert q.shape == (24, 50)
    assert np.allclose(q @ q.T, np.eye(24), atol=1e-9)
    assert np.array_equal(q, V.random_directions(50, 24))


def test_diff_direction_removes_neutral_pcs():
    rng = np.random.default_rng(1)
    d = 30
    axis = V.unit(rng.normal(size=d))
    neutral = np.outer(rng.normal(scale=5, size=80), axis) + rng.normal(scale=.01, size=(80, d))
    pos, neg = rng.normal(size=(40, d)) + 3 * axis, rng.normal(size=(40, d))
    assert abs(np.dot(V.diff_direction(pos, neg, neutral, k=1), axis)) < 1e-2  # estimated PC, not the true axis


def test_shipped_vector_loads_safely_and_has_the_expected_shape():
    root = Path(__file__).resolve().parent.parent / "data" / "pain_axis_shipped"
    v = V.load_shipped_vector(root / "Llama_3.1_8B_instruct_pain_vectors.pt")
    assert int(v["layer"]) == 28
    assert v["s2_pain_vector"].shape == (4096,)
    prompts, cats = V.load_pain_sentences(root / "3.1_pain_and_control_datasets.json")
    assert len(prompts) == 200 and prompts[0].endswith("I feel:")
    assert set(cats) == set(V.PAIN) | set(V.CONTROLS)


def test_cosines_report():
    a, b = np.eye(4)[0], np.eye(4)[1]
    assert V.cosines({"a": a, "b": b}) == {"a~b": 0.0}


@pytest.fixture
def rc(tmp_path, monkeypatch):
    import scripts.run_calibrate as rc
    monkeypatch.setattr(rc, "ROOT", tmp_path)
    return rc


def _write(rc, framing, rho, reasons):
    p = rc.stop_check_path(framing, rho)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps({"reasons": reasons}))


def test_first_rung_needs_no_check(rc):
    rc.require_previous_rung("honest", rc.RUNGS[0])


def test_rung_blocked_without_check_on_the_one_below(rc):
    with pytest.raises(AssertionError, match="no stop check"):
        rc.require_previous_rung("honest", 0.16)


def test_rung_blocked_when_the_one_below_fired(rc):
    _write(rc, "honest", 0.08, ["repetition 0.5 vs 0.2"])
    with pytest.raises(AssertionError, match="fired the stop rule"):
        rc.require_previous_rung("honest", 0.16)


def test_rung_allowed_when_the_one_below_passed(rc):
    _write(rc, "honest", 0.08, [])
    rc.require_previous_rung("honest", 0.16)


def test_off_ladder_dose_refused(rc):
    with pytest.raises(AssertionError, match="one of"):
        rc.require_previous_rung("honest", 0.5)


def test_unsigned_prereg_blocks(rc, tmp_path):
    p = tmp_path / "prereg.md"
    p.write_text("**Status:** DRAFT, not signed\n")
    with pytest.raises(AssertionError, match="isn't signed"):
        rc.signed(p)
    p.write_text("**Status:** SIGNED by June 2026-11-06\n")
    rc.signed(p)


def test_repo_prereg_is_not_signed_yet():
    import scripts.run_calibrate as rc
    prereg = Path(rc.__file__).resolve().parent.parent / "writeups" / "prereg.md"
    with pytest.raises(AssertionError):
        rc.signed(prereg)
