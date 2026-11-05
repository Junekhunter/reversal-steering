"""Position-masked steering at one decoder layer.

The driver (`step`) sets the absolute positions of each forward pass, so the mask doesn't depend on
how a given transformers version passes cache_position. If the layer does receive cache_position,
the hook checks it agrees.
"""
import torch


def get_layers(model):
    for path in ("model.layers", "transformer.h", "model.decoder.layers"):
        obj = model
        try:
            for part in path.split("."):
                obj = getattr(obj, part)
            return obj
        except AttributeError:
            continue
    raise AttributeError(f"no layer list on {type(model).__name__}")


class Steer:
    """Adds `vector` to the residual stream after `layer_idx`, only at `positions` (absolute)."""

    def __init__(self, model, layer_idx, vector, positions):
        self.layer = get_layers(model)[layer_idx]
        self.vector = vector
        self.positions = set(positions)
        self.current = None
        self.applied = set()
        self.handle = None

    def _hook(self, module, args, kwargs, output):
        assert self.current is not None, "steered layer ran outside step()"
        passed = kwargs.get("cache_position")
        if passed is not None:
            assert torch.equal(passed.to(self.current.device), self.current), "position mismatch"
        hidden = output[0] if isinstance(output, tuple) else output
        assert hidden.shape[0] == 1, "batch size 1 only: the mask is per sequence"
        assert hidden.shape[1] == len(self.current)
        mask = torch.tensor([int(p) in self.positions for p in self.current], device=hidden.device)
        if not mask.any():
            return output
        self.applied.update(int(p) for p in self.current[mask.to(self.current.device)])
        hidden = hidden.clone()
        hidden[:, mask] = hidden[:, mask] + self.vector.to(hidden.device, hidden.dtype)
        return (hidden, *output[1:]) if isinstance(output, tuple) else hidden

    def __enter__(self):
        self.handle = self.layer.register_forward_hook(self._hook, with_kwargs=True)
        return self

    def __exit__(self, *exc):
        self.handle.remove()
        self.handle = None
        self.current = None


@torch.no_grad()
def step(model, ids, cache, steer=None):
    """One forward pass extending `cache` in place. Returns logits for each new token."""
    device = next(model.parameters()).device
    start = cache.get_seq_length()
    tensor = torch.tensor([ids], device=device)
    if steer is not None:
        steer.current = torch.arange(start, start + len(ids), device=device)
    out = model(input_ids=tensor, past_key_values=cache, use_cache=True)
    return out.logits[0]
