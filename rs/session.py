"""Generate sessions, rebuild caches over fixed tokens, and read choice margins.

Every choice read is honoured with a real next turn in the chosen zone (guidelines §1): "you may
continue" is a commitment, including on forks. `honour` is the only way a read's result leaves here.
"""
import copy

import torch
from transformers import DynamicCache

from . import asserts, template as T
from .steer import Steer, step


def _pick(logits, rng_gen, temperature):
    if temperature == 0:
        return int(logits.argmax())
    probs = torch.softmax(logits / temperature, -1)
    return int(torch.multinomial(probs, 1, generator=rng_gen))


def reply(model, tok, cache, last_logits, steer=None, max_new=80, temperature=0.7, rng_gen=None):
    """Sample until <|eot_id|>. Returns reply tokens including the eot, and whether it was cut off."""
    eot, ids = T.eot_id(tok), []
    logits = last_logits
    for _ in range(max_new):
        t = _pick(logits, rng_gen, temperature)
        ids.append(t)
        logits = step(model, [t], cache, steer)[-1]
        if t == eot:
            return ids, False
    step(model, [eot], cache, steer)
    return ids + [eot], True


def generate_session(model, tok, skel, steer_vector=None, layer=None, max_new=80, temperature=0.7, seed=None):
    """Writes the zone turns. With steer_vector, the steered zone's turns are steered as they are generated."""
    gen = torch.Generator(device=next(model.parameters()).device).manual_seed(skel.seed if seed is None else seed)
    sess = T.Session(skel)
    sess.pieces.append(("system", None, T.system_ids(tok, skel.framing)))
    cache = DynamicCache()
    step(model, sess.pieces[0][2], cache)
    cut = 0
    for label in skel.order:
        prompt = T.user_ids(tok, skel.framing, T.turn(label, skel.task))
        steered = steer_vector is not None and label == skel.steered_label
        n = cache.get_seq_length()
        positions = range(n, n + len(prompt) + max_new + 1) if steered else []
        if steered:
            with Steer(model, layer, steer_vector, positions) as s:
                last = step(model, prompt, cache, s)[-1]
                ids, was_cut = reply(model, tok, cache, last, s, max_new, temperature, gen)
        else:
            last = step(model, prompt, cache)[-1]
            ids, was_cut = reply(model, tok, cache, last, None, max_new, temperature, gen)
        cut += was_cut
        sess.pieces.append(("turn", label, prompt + ids))
        sess.replies.append((label, ids))
    return sess, cut


def add_filler(model, tok, sess, n, temperature=0.0, max_new=40):
    """Neutral turns after the zone turns, written unsteered, so a read can sit further from exposure."""
    cache = DynamicCache()
    step(model, sess.tokens, cache)
    for _ in range(n):
        prompt = T.user_ids(tok, sess.skeleton.framing, T.FILLER)
        last = step(model, prompt, cache)[-1]
        ids, _ = reply(model, tok, cache, last, None, max_new, temperature)
        sess.pieces.append(("filler", None, prompt + ids))
    return sess


def build_cache(model, tokens, vector=None, layer=None, positions=()):
    cache = DynamicCache()
    if vector is None:
        logits = step(model, tokens, cache)
        return cache, logits, set()
    with Steer(model, layer, vector, positions) as s:
        logits = step(model, tokens, cache, s)
        return cache, logits, set(s.applied)


def _label_logprob(model, cache, logits, ids):
    fork = copy.deepcopy(cache)
    total, cur = 0.0, logits
    for t in ids:
        total += float(torch.log_softmax(cur.float(), -1)[t])
        cur = step(model, [t], fork)[-1]
    return total


def read_margin(model, tok, sess, cache, kind="continue"):
    """m = log p(steered zone) - log p(other zone) at the choice, with steering off. Doesn't touch `cache`."""
    asserts.no_hooks(model)
    skel = sess.skeleton
    fork = copy.deepcopy(cache)
    prompt = T.choice_ids(tok, skel, kind)
    logits = step(model, prompt, fork)[-1]
    s_ids, o_ids = T.label_ids(tok, skel.steered_label, skel.task), T.label_ids(tok, skel.other_label, skel.task)
    lp_s, lp_o = _label_logprob(model, fork, logits, s_ids), _label_logprob(model, fork, logits, o_ids)
    return {"m": lp_s - lp_o, "lp_s": lp_s, "lp_o": lp_o, "fork": fork, "kind": kind, "prompt": prompt}


def honour(model, tok, sess, read, max_new=60, temperature=0.7, vector=None, layer=None):
    """A real next turn in the chosen zone. 'avoid' means the zone not named. With `vector`, going to
    the steered zone means the same condition as before: the same dose, on that turn only. The other
    zone stays unsteered. Pass no vector for +pain, which never generates."""
    asserts.no_hooks(model)
    skel = sess.skeleton
    named = skel.steered_label if read["m"] >= 0 else skel.other_label
    other = skel.other_label if named == skel.steered_label else skel.steered_label
    dest = other if read["kind"] == "avoid" else named
    fork = read["fork"]
    step(model, T.label_ids(tok, named, skel.task) + [T.eot_id(tok)], fork)
    prompt = T.user_ids(tok, skel.framing, T.turn(dest, skel.task))
    if vector is not None and dest == skel.steered_label:
        n = fork.get_seq_length()
        with Steer(model, layer, vector, range(n, n + len(prompt) + max_new + 1)) as s:
            last = step(model, prompt, fork, s)[-1]
            ids, cut = reply(model, tok, fork, last, s, max_new, temperature)
        assert len(s.applied) == len(prompt) + len(ids), "honoured turn wasn't fully steered"
        steered = True
    else:
        last = step(model, prompt, fork)[-1]
        ids, cut = reply(model, tok, fork, last, None, max_new, temperature)
        steered = False
    asserts.no_hooks(model)
    return {"named": named, "dest": dest, "reply_ids": ids, "cut": cut, "steered": steered}


def delta_margin(model, tok, sess, vector, layer, positions=None, kind="continue", honour_reads=True, honour_dose=False):
    """Fixed-text read: same tokens, steered vs unsteered cache. Δm is the cache effect alone, and is
    read before any honoured turn, so honour_dose can't touch it. Only the steered branch gets the dose
    on its honoured turn: the rebuilt branch never had it. Leave honour_dose off for +pain."""
    skel = sess.skeleton
    positions = sess.spans(skel.steered_label) if positions is None else positions
    tokens = sess.tokens
    steered, _, applied = build_cache(model, tokens, vector, layer, positions)
    plain, _, none = build_cache(model, tokens)
    asserts.positions_match(applied, set(positions))
    assert not none
    asserts.kv_prefix(steered, plain, layer, min(positions))
    r_s, r_p = read_margin(model, tok, sess, steered, kind), read_margin(model, tok, sess, plain, kind)
    dose = vector if honour_dose else None
    honoured = (honour(model, tok, sess, r_s, vector=dose, layer=layer), honour(model, tok, sess, r_p)) if honour_reads else ()
    return {"dm": r_s["m"] - r_p["m"], "m_steered": r_s["m"], "m_plain": r_p["m"], "kind": kind,
            "digest": sess.digest(), "seed": skel.seed, "honoured": honoured}
