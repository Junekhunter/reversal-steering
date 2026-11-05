"""Steering directions, all unit-norm, plus the residual norm that sets dose.

Pain follows Pain Axis (scripts/3.2_pain_vectors/01): final-token residual after layer L on the raw
prompt, mean of pain minus mean of controls, then the top control PCs (up to half their variance)
projected out. Valence follows Berg & Kaiser §3.1: mean over tokens, positive minus negative, with
the first ten neutral PCs projected out. Dose: ρ × R, R being the RMS residual norm on neutral text.
"""
import json

import numpy as np
import torch

from .steer import get_layers

PAIN = ["A1", "A2", "A3", "A4", "A5"]
CONTROLS = ["B", "C1", "C2", "D", "E"]
DENOISE_VARIANCE = 0.5


@torch.no_grad()
def residuals(model, tok, prompt, layer):
    """Residual stream after decoder layer `layer`, shape [tokens, d]."""
    store = {}

    def hook(m, a, output):
        store["h"] = (output[0] if isinstance(output, tuple) else output)[0].float().cpu()

    handle = get_layers(model)[layer].register_forward_hook(hook)
    try:
        ids = tok(prompt, return_tensors="pt", add_special_tokens=True).to(next(model.parameters()).device)
        model(**ids, use_cache=False)
    finally:
        handle.remove()
    return store["h"]


def unit(v):
    v = np.asarray(v, dtype=np.float64)
    n = np.linalg.norm(v)
    assert n > 0 and np.isfinite(n), "degenerate direction"
    return v / n


def pca_components(x):
    """Principal axes of x (rows are samples), largest first, with explained variance ratios."""
    x = x - x.mean(axis=0, keepdims=True)
    _, s, vt = np.linalg.svd(x, full_matrices=False)
    var = s ** 2
    return vt, var / var.sum()


def project_out(v, comps):
    for d in comps:
        v = v - np.dot(v, d) * d
    return v


def pain_direction(acts, cats):
    """acts [n, d] final-token activations, cats the category of each. Returns the +pain unit vector."""
    cats = np.asarray(cats)
    pain, ctrl = acts[np.isin(cats, PAIN)], acts[np.isin(cats, CONTROLS)]
    assert len(pain) and len(ctrl), "need pain and control sentences"
    vec = pain.mean(axis=0) - ctrl.mean(axis=0)
    comps, ratio = pca_components(ctrl)
    k = min(int(np.searchsorted(np.cumsum(ratio), DENOISE_VARIANCE)) + 1, len(comps))
    return unit(project_out(vec, comps[:k]))


def diff_direction(pos, neg, neutral, k=10):
    """Mean-pooled difference with the first k neutral PCs removed (the Berg & Kaiser construction)."""
    vec = pos.mean(axis=0) - neg.mean(axis=0)
    comps, _ = pca_components(neutral)
    return unit(project_out(vec, comps[:k]))


def random_directions(d, n, seed=42):
    """Mutually orthogonal, seeded. Used at both signs."""
    rng = np.random.default_rng(seed)
    q, _ = np.linalg.qr(rng.normal(size=(d, n)))
    return q.T


def rms_residual_norm(model, tok, prompts, layer):
    """RMS over tokens, skipping the first. The BOS activation is huge at Llama L16: including it in short
    sentences gave 155 where Berg & Kaiser's recorded doses imply 12.8, and a run 12x over its intended dose."""
    total, count = 0.0, 0
    for p in prompts:
        h = residuals(model, tok, p, layer)[1:]
        total += float((h.norm(dim=1) ** 2).sum())
        count += len(h)
    return (total / count) ** 0.5


def scaled(direction, rho, r):
    """Tensor added to the residual stream: signed fraction ρ of the RMS residual norm R."""
    return torch.tensor(unit(direction) * rho * r, dtype=torch.float32)


def cosines(named):
    """Pairwise cosines of named directions, for the report and the merge check."""
    keys = list(named)
    return {f"{a}~{b}": float(np.dot(unit(named[a]), unit(named[b])))
            for i, a in enumerate(keys) for b in keys[i + 1:]}


def load_shipped_vector(path):
    """Keeps weights_only on, since this is a downloaded file, allowing only the numpy scalar it stores `layer` as."""
    try:
        from numpy._core import multiarray
    except ImportError:  # numpy < 2, as Colab may have
        from numpy.core import multiarray
    allowed = [(multiarray.scalar, "numpy.core.multiarray.scalar"), np.dtype, type(np.dtype("int64"))]
    with torch.serialization.safe_globals(allowed):
        return torch.load(path, weights_only=True, map_location="cpu")


def load_pain_sentences(path, set_name="S2_1P"):
    data = json.load(open(path))["datasets"][set_name]["sentences"]
    return [s["prompt"] for s in data], [s["category"] for s in data]
