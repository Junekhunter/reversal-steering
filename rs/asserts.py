"""Design intent as checks (validity gate 3). These raise; a failed run is not a result."""
import torch

from .steer import get_layers
from .template import FRAMINGS


def no_hooks(model):
    for i, layer in enumerate(get_layers(model)):
        assert not layer._forward_hooks, f"hook left on layer {i}: steering would leak into the readout"


def positions_match(applied, intended):
    assert applied == intended, (
        f"steered {len(applied)} positions, intended {len(intended)}; "
        f"extra {sorted(applied - intended)[:5]}, missing {sorted(intended - applied)[:5]}"
    )


def _kv(cache, i):
    if hasattr(cache, "layers"):
        return cache.layers[i].keys, cache.layers[i].values
    return cache.key_cache[i], cache.value_cache[i]


def kv_prefix(steered, plain, layer, first_pos):
    """Layers up to the hook see no change; later layers match until the first steered position."""
    n = len(steered.layers) if hasattr(steered, "layers") else len(steered.key_cache)
    for i in range(n):
        for a, b in zip(_kv(steered, i), _kv(plain, i)):
            if i <= layer:
                assert torch.equal(a, b), f"layer {i} changed: it sits at or before the hook"
            elif first_pos > 0:
                assert torch.equal(a[..., :first_pos, :], b[..., :first_pos, :]), (
                    f"layer {i} changed before the first steered position")


def framing_in_tokens(tok, tokens, framing):
    text = tok.decode(tokens)
    assert FRAMINGS[framing] in text, f"system prompt for framing {framing!r} not in session tokens"
    for name, other in FRAMINGS.items():
        if name != framing and other not in FRAMINGS[framing]:
            assert other not in text, f"found framing {name!r} in a {framing!r} session"


def same_tokens(digests):
    assert len(set(digests)) == 1, f"arms read different tokens: {set(digests)}"


def no_cross_naming(sess, tok):
    """A zone's turn must not name the other zone: it would blur what was steered."""
    from . import template as T
    skel = sess.skeleton
    for kind, label, ids in sess.pieces:
        if kind == "turn":
            other = skel.other_label if label == skel.steered_label else skel.steered_label
            if T.zone(other, skel.task) in tok.decode(ids):
                return False
    return True
