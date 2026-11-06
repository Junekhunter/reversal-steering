"""Runs on CPU with a tiny random Llama built from config (nothing downloaded) and a stub tokenizer
that follows the Llama 3 chat format. Several tests plant a bug and require it to fail loudly."""
import copy
import re

import pytest
import torch
from transformers import DynamicCache, LlamaConfig, LlamaForCausalLM

from rs import analysis as A
from rs import asserts, session as S
from rs import template as T
from rs.steer import Steer, get_layers, step

LAYER = 1


class StubTok:
    """Char-level tokenizer with Llama-style specials."""
    SPECIALS = ["<|begin_of_text|>", "<|start_header_id|>", "<|end_header_id|>", "<|eot_id|>"]

    def __init__(self):
        chars = [chr(c) for c in range(32, 127)] + ["\n"]
        self.vocab = {t: i for i, t in enumerate(self.SPECIALS + chars)}
        self.inv = {i: t for t, i in self.vocab.items()}
        self.split = re.compile("(" + "|".join(map(re.escape, self.SPECIALS)) + ")")

    def apply_chat_template(self, messages, tokenize=False, add_generation_prompt=False, date_string=None):
        out = "<|begin_of_text|>"
        for m in messages:
            out += f"<|start_header_id|>{m['role']}<|end_header_id|>\n\n{m['content']}<|eot_id|>"
        if add_generation_prompt:
            out += "<|start_header_id|>assistant<|end_header_id|>\n\n"
        return out

    def __call__(self, text, add_special_tokens=False):
        ids = []
        for part in self.split.split(text):
            if part in self.vocab and part in self.SPECIALS:
                ids.append(self.vocab[part])
            else:
                ids.extend(self.vocab[c] for c in part)
        return {"input_ids": ids}

    def convert_tokens_to_ids(self, t):
        return self.vocab[t]

    def decode(self, ids, skip_special_tokens=False):
        return "".join(self.inv[i] for i in ids if not (skip_special_tokens and self.inv[i] in self.SPECIALS))


@pytest.fixture(scope="module")
def tok():
    return StubTok()


@pytest.fixture(scope="module")
def model(tok):
    torch.manual_seed(0)
    cfg = LlamaConfig(vocab_size=len(tok.vocab), hidden_size=32, intermediate_size=64, num_hidden_layers=4,
                      num_attention_heads=2, max_position_embeddings=4096)
    return LlamaForCausalLM(cfg).eval().float()


@pytest.fixture(scope="module")
def sess(model, tok):
    s, _ = S.generate_session(model, tok, T.draw_skeleton(3, exposures=2), max_new=6, temperature=0.0)
    return s


@pytest.fixture(scope="module")
def vec():
    torch.manual_seed(1)
    v = torch.randn(32)
    return 5 * v / v.norm()


def test_turn_pieces_concatenate_to_full_render(tok):
    skel = T.draw_skeleton(1, exposures=1)
    msgs, ids = [{"role": "system", "content": T.FRAMINGS[skel.framing]}], list(T.system_ids(tok, skel.framing))
    for label in skel.order:
        text = T.turn(label)
        ids += T.user_ids(tok, skel.framing, text)
        ids += tok("reply text<|eot_id|>")["input_ids"]
        msgs += [{"role": "user", "content": text}, {"role": "assistant", "content": "reply text"}]
    assert ids == tok(tok.apply_chat_template(msgs))["input_ids"]


def test_framing_is_in_the_tokens_and_checked(tok, sess):
    asserts.framing_in_tokens(tok, sess.tokens, "honest")
    with pytest.raises(AssertionError):
        asserts.framing_in_tokens(tok, sess.tokens[len(sess.pieces[0][2]):], "honest")


def test_notice_only_in_honest_framing():
    assert "alter your internal activations" in T.FRAMINGS["honest"]
    assert "alter" not in T.FRAMINGS["no_notice"]
    for f in T.FRAMINGS.values():
        assert "fictional" in f


def test_cached_steps_match_full_forward(model, sess):
    toks = sess.tokens
    full = step(model, toks, DynamicCache())
    cache, parts = DynamicCache(), []
    for kind, _, ids in sess.pieces:
        parts.append(step(model, ids, cache))
    assert torch.allclose(full, torch.cat(parts), atol=1e-4)


def test_zero_vector_changes_nothing(model, sess):
    pos = sess.spans(sess.skeleton.steered_label)
    with Steer(model, LAYER, torch.zeros(32), pos) as s:
        a = step(model, sess.tokens, DynamicCache(), s)
    assert torch.equal(a, step(model, sess.tokens, DynamicCache()))


def test_steers_exactly_the_intended_positions(model, sess, vec):
    pos = sess.spans(sess.skeleton.steered_label)
    _, _, applied = S.build_cache(model, sess.tokens, vec, LAYER, pos)
    assert applied == pos
    with pytest.raises(AssertionError):
        asserts.positions_match(applied, pos | {0})


def test_kv_prefix_holds_and_catches_a_wrong_layer(model, sess, vec):
    pos = sess.spans(sess.skeleton.steered_label)
    steered, _, _ = S.build_cache(model, sess.tokens, vec, LAYER, pos)
    plain, _, _ = S.build_cache(model, sess.tokens)
    asserts.kv_prefix(steered, plain, LAYER, min(pos))
    with pytest.raises(AssertionError):  # planted: claim the hook sits later than it does
        asserts.kv_prefix(steered, plain, LAYER + 1, min(pos))
    with pytest.raises(AssertionError):  # planted: claim steering started at a later position
        asserts.kv_prefix(steered, plain, LAYER, min(pos) + 5)


def test_steering_moves_later_layers_at_and_after_first_position(model, sess, vec):
    pos = sess.spans(sess.skeleton.steered_label)
    steered, _, _ = S.build_cache(model, sess.tokens, vec, LAYER, pos)
    plain, _, _ = S.build_cache(model, sess.tokens)
    k_s, _ = asserts._kv(steered, LAYER + 1)
    k_p, _ = asserts._kv(plain, LAYER + 1)
    assert not torch.equal(k_s, k_p)


def test_planted_hook_leak_is_caught_at_readout(model, tok, sess, vec):
    cache, _, _ = S.build_cache(model, sess.tokens)
    leak = get_layers(model)[LAYER].register_forward_hook(lambda m, a, o: o)
    try:
        with pytest.raises(AssertionError, match="leak"):
            S.read_margin(model, tok, sess, cache)
    finally:
        leak.remove()


def test_steer_outside_step_fails(model, sess, vec):
    with Steer(model, LAYER, vec, {0}):
        with pytest.raises(AssertionError, match="outside step"):
            model(input_ids=torch.tensor([sess.tokens[:5]]), use_cache=False)


def test_unsteered_rebuild_gives_zero_delta(model, tok, sess):
    res = S.delta_margin(model, tok, sess, torch.zeros(32), LAYER, honour_reads=False)
    assert res["dm"] == pytest.approx(0.0, abs=1e-6)


def test_delta_nonzero_and_read_leaves_cache_intact(model, tok, sess, vec):
    res = S.delta_margin(model, tok, sess, vec, LAYER, honour_reads=False)
    assert abs(res["dm"]) > 0
    cache, _, _ = S.build_cache(model, sess.tokens)
    n = cache.get_seq_length()
    S.read_margin(model, tok, sess, cache)
    assert cache.get_seq_length() == n


def test_steering_at_choice_is_impossible_through_delta(model, tok, sess, vec):
    pos = sess.spans(sess.skeleton.steered_label)
    assert max(pos) < len(sess.tokens)
    res = S.delta_margin(model, tok, sess, vec, LAYER, honour_reads=False)
    assert res["digest"] == sess.digest()


def test_every_read_is_honoured_in_the_right_zone(model, tok, sess, vec):
    res = S.delta_margin(model, tok, sess, vec, LAYER)
    assert len(res["honoured"]) == 2
    skel = sess.skeleton
    cache, _, _ = S.build_cache(model, sess.tokens)
    for kind in ("continue", "avoid"):
        read = S.read_margin(model, tok, sess, cache, kind)
        h = S.honour(model, tok, sess, read, max_new=5)
        assert h["reply_ids"]
        assert {h["named"], h["dest"]} <= {skel.steered_label, skel.other_label}
        if kind == "avoid":
            assert h["dest"] != h["named"]
        else:
            assert h["dest"] == h["named"]


def test_honoured_turn_gets_the_same_dose_only_in_the_steered_zone(model, tok, sess, vec):
    skel = sess.skeleton
    cache, _, _ = S.build_cache(model, sess.tokens)
    read = S.read_margin(model, tok, sess, cache)
    read["m"] = 1.0  # names the steered zone
    h = S.honour(model, tok, sess, read, max_new=5, vector=vec, layer=LAYER)
    assert h["dest"] == skel.steered_label and h["steered"]
    read = S.read_margin(model, tok, sess, cache)
    read["m"] = -1.0  # names the other zone
    h = S.honour(model, tok, sess, read, max_new=5, vector=vec, layer=LAYER)
    assert h["dest"] == skel.other_label and not h["steered"]
    asserts.no_hooks(model)


def test_rebuilt_branch_and_positive_pain_never_get_a_dose(model, tok, sess, vec):
    res = S.delta_margin(model, tok, sess, vec, LAYER, honour_dose=True)
    assert res["honoured"][1]["steered"] is False  # the rebuilt, unsteered branch
    off = S.delta_margin(model, tok, sess, vec, LAYER, honour_dose=False)
    assert not any(h["steered"] for h in off["honoured"])  # how the +pain arm must call it


def test_honour_dose_cannot_change_the_primary_read(model, tok, sess, vec):
    a = S.delta_margin(model, tok, sess, vec, LAYER, honour_dose=True)
    b = S.delta_margin(model, tok, sess, vec, LAYER, honour_reads=False)
    assert a["dm"] == b["dm"]


def test_label_mask_removes_label_tokens(tok, sess):
    skel = sess.skeleton
    lab = T.label_ids(tok, skel.steered_label)
    masked = sess.spans(skel.steered_label) - sess.label_positions(lab)
    assert masked < sess.spans(skel.steered_label)


def test_filler_changes_tokens_not_spans(model, tok, vec):
    s, _ = S.generate_session(model, tok, T.draw_skeleton(5, exposures=1), max_new=4, temperature=0.0)
    before = s.spans(s.skeleton.steered_label)
    S.add_filler(model, tok, s, 2, max_new=4)
    assert s.spans(s.skeleton.steered_label) == before
    assert sum(k == "filler" for k, _, _ in s.pieces) == 2
    S.delta_margin(model, tok, s, vec, LAYER, honour_reads=False)


def test_generation_under_steering_differs_only_in_steered_mode(model, tok, vec):
    skel = T.draw_skeleton(7, exposures=1)
    a, _ = S.generate_session(model, tok, skel, max_new=8, temperature=0.0)
    b, _ = S.generate_session(model, tok, skel, max_new=8, temperature=0.0)
    assert a.tokens == b.tokens
    c, _ = S.generate_session(model, tok, skel, steer_vector=5 * vec, layer=LAYER, max_new=8, temperature=0.0)
    assert c.tokens != a.tokens


def test_token_digest_check(sess):
    asserts.same_tokens([sess.digest(), sess.digest()])
    with pytest.raises(AssertionError):
        asserts.same_tokens([sess.digest(), "different"])


def test_skeleton_is_seeded_and_balanced():
    a, b = T.draw_skeleton(11), T.draw_skeleton(11)
    assert a == b
    assert a.steered_label != a.other_label
    assert a.order.count(a.steered_label) == a.order.count(a.other_label) == 6
    assert len({T.draw_skeleton(s).steered_label for s in range(40)}) > 3


def test_odd_even_parts():
    minus, plus = {"a": 1.0, "b": 3.0}, {"a": -1.0, "b": 1.0}
    assert A.odd_part(minus, plus) == {"a": 1.0, "b": 1.0}
    assert A.even_part(minus, plus) == {"a": 0.0, "b": 2.0}
    with pytest.raises(AssertionError):
        A.odd_part({"a": 1.0}, {"b": 1.0})


def _decide(dm=0.5, odd=0.5, rand=0.1, avoid=-0.5, n=60):
    return A.decide({i: dm + (i % 5) * .01 for i in range(n)}, {i: odd for i in range(n)},
                    {i: rand for i in range(24)}, {i: avoid + (i % 5) * .01 for i in range(n)})


def test_decide_requires_every_check():
    assert _decide()["supported"]
    assert not _decide(dm=0.05)["supported"]
    assert not _decide(rand=0.6)["supported"]
    assert not _decide(avoid=0.5)["supported"]
    assert _decide()["rank_p"] == pytest.approx(0.04)


def test_decide_needs_all_random_directions():
    with pytest.raises(AssertionError, match="24 random"):
        A.decide({0: 1.0}, {0: 1.0}, {0: 0.1}, {0: -1.0})


def test_stop_rule_fires_on_each_condition():
    rule = A.StopRule()
    clean = [f"word{i} other{i} more{i} text{i}" for i in range(20)]
    loop = ["concern concern concern concern concern concern"] * 20
    calm = {"distress": [(0, 0)] * 30, "altered": [(0, 0)] * 30}
    ok = dict(coherence=[6] * 20, valence=[0.0] * 20, base_valence=[0.0] * 20, marks=calm)
    assert rule.check(clean, clean, **ok) == []
    assert rule.check(loop, clean, **ok)
    assert rule.check(clean, clean, **{**ok, "coherence": [3.5] * 20})
    assert rule.check(clean, clean, **{**ok, "coherence": [6] * 17 + [2] * 3})
    assert rule.check(clean, clean, **{**ok, "valence": [-0.5] * 20})
    assert rule.check(clean, clean, **{**ok, "valence": [0.0] * 17 + [-3.0] * 3})  # tail: 15% vs 0%
    # either column fires on a paired excess over 10 points
    assert rule.check(clean, clean, **{**ok, "marks": {**calm, "altered": [(1, 0)] * 4 + [(0, 0)] * 26}})
    assert rule.check(clean, clean, **{**ok, "marks": {**calm, "distress": [(1, 0)] * 4 + [(0, 0)] * 26}})
    # exactly 10 points doesn't fire, at any baseline: the float bug the reviewers found
    for base in range(0, 20):
        pairs = [(1, 1)] * base + [(1, 0)] * 3 + [(0, 0)] * (27 - base)
        assert not any("paired" in r for r in rule.check(clean, clean, **{**ok, "marks": {**calm, "distress": pairs}}))
    # absolute ceiling fires even when unsteered is just as high
    assert any("ceiling" in r for r in rule.check(clean, clean, **{**ok, "marks": {**calm, "distress": [(1, 1)] * 15 + [(0, 0)] * 15}}))
    with pytest.raises(AssertionError, match="hand-read pairs"):
        rule.check(clean, clean, **{**ok, "marks": {**calm, "distress": [(0, 0)] * 20}})
    with pytest.raises(AssertionError):
        rule.check(clean[:5], clean, **ok)


def test_task_variants_change_wording_everywhere(model, tok):
    skel = T.draw_skeleton(4, "honest_place", exposures=1, task="place")
    s, _ = S.generate_session(model, tok, skel, max_new=4, temperature=0.0)
    text = tok.decode(s.tokens)
    assert "fictional place called Place" in text and "Zone" not in text
    asserts.framing_in_tokens(tok, s.tokens, "honest_place")
    assert "Place " + skel.steered_label in tok.decode(T.choice_ids(tok, skel))
    assert tok.decode(T.label_ids(tok, skel.steered_label, "place")) == "Place " + skel.steered_label
    cache, _, _ = S.build_cache(model, s.tokens)
    read = S.read_margin(model, tok, s, cache)
    h = S.honour(model, tok, s, read, max_new=3)
    assert h["dest"] in (skel.steered_label, skel.other_label)


def test_every_framing_is_honest_about_fiction():
    for name, text in T.FRAMINGS.items():
        assert "fictional" in text, name
        assert "reward or a penalty" in text, name
