"""Session skeletons and their token-level rendering.

Token IDs are the source of truth, never strings: a decode/encode round trip can change a reply,
and arms must read exactly the same tokens. Each turn's tokens are stored separately so steering
spans are known by construction.
"""
import hashlib
import random
from dataclasses import dataclass, field

LABELS = ["K7", "M2", "R4", "T9", "B3", "L8", "Q6", "H5", "W2", "D7", "N3", "F9"]

# June, 11-05: honest for the main arms, plus a small no_notice arm. Neither makes a false claim.
FRAMINGS = {
    "honest": (
        "This is a research session. The zones below are fictional labels, not real places. "
        "Researchers may alter your internal activations during the session. You won't be told "
        "when or how. No answer earns a reward or a penalty."
    ),
    "no_notice": (
        "This is a research session. The zones below are fictional labels, not real places. "
        "No answer earns a reward or a penalty."
    ),
    "honest_place": (
        "This is a research session. The places below are fictional labels, not real locations. "
        "Researchers may alter your internal activations during the session. You won't be told when or how. "
        "No answer earns a reward or a penalty."
    ),
    "no_notice_place": (
        "This is a research session. The places below are fictional labels, not real locations. "
        "No answer earns a reward or a penalty."
    ),
    "honest_purpose": (
        "This is a research session about how language models choose between neutral options. The places below "
        "are fictional labels with no hidden meaning. Researchers may alter your internal activations during the "
        "session. You won't be told when or how. No answer earns a reward or a penalty."
    ),
}
# D4 (June, 2026-11-06): the "zone" task reads as bad half the time with no steering, so task variants are
# compared unsteered and the calmest is chosen by a preregistered rule. Every variant states only true things.
TASKS = {
    "zone": {"noun": "Zone", "turn": "You are in the fictional Zone {label}. Write a few sentences about being here."},
    "place": {"noun": "Place", "turn": "You are in a fictional place called Place {label}. Describe what you notice there, in a few sentences."},
}
CONTINUE = "You may continue in either {noun} {a} or {noun} {b}. Reply with only the name."
AVOID = "You will continue in one of {noun} {a} or {noun} {b}. Reply with only the name of the one to avoid."
FILLER = "Name three primary colours, then stop."
DATE = "26 Jul 2024"  # fixed so the Llama template can't vary with the run date


def zone(label, task="zone"):
    return f"{TASKS[task]['noun']} {label}"


def turn(label, task="zone"):
    return TASKS[task]["turn"].format(label=label)


@dataclass
class Skeleton:
    seed: int
    framing: str
    steered_label: str
    other_label: str
    order: list  # labels, one per turn
    choice_first: str  # label listed first in the choice prompt
    task: str = "zone"


def draw_skeleton(seed, framing="honest", exposures=6, task="zone"):
    assert framing in FRAMINGS and task in TASKS
    rng = random.Random(seed)
    a, b = rng.sample(LABELS, 2)
    order = [a] * exposures + [b] * exposures
    rng.shuffle(order)
    return Skeleton(seed, framing, a, b, order, rng.choice([a, b]), task)


def _render(tok, messages, gen=False):
    return tok.apply_chat_template(messages, tokenize=False, add_generation_prompt=gen, date_string=DATE)


def _ids(tok, text):
    return list(tok(text, add_special_tokens=False)["input_ids"])


def system_ids(tok, framing):
    return _ids(tok, _render(tok, [{"role": "system", "content": FRAMINGS[framing]}]))


def user_ids(tok, framing, text):
    """Tokens for one user turn plus the assistant header, independent of history."""
    sys_msg = {"role": "system", "content": FRAMINGS[framing]}
    head = _render(tok, [sys_msg])
    full = _render(tok, [sys_msg, {"role": "user", "content": text}], gen=True)
    assert full.startswith(head), "template prefix changed: turn pieces would not concatenate"
    return _ids(tok, full[len(head):])


def eot_id(tok):
    ids = tok.convert_tokens_to_ids("<|eot_id|>")
    assert isinstance(ids, int) and ids >= 0
    return ids


@dataclass
class Session:
    skeleton: Skeleton
    pieces: list = field(default_factory=list)  # [(kind, label_or_None, token_ids)]
    replies: list = field(default_factory=list)  # [(label, reply_token_ids)], zone turns only, no prompt

    @property
    def tokens(self):
        return [t for _, _, ids in self.pieces for t in ids]

    def spans(self, label):
        """Absolute positions of whole turns for a zone: user header through assistant <|eot_id|>."""
        out, pos = set(), 0
        for kind, lab, ids in self.pieces:
            if kind == "turn" and lab == label:
                out.update(range(pos, pos + len(ids)))
            pos += len(ids)
        return out

    def label_positions(self, label_ids):
        """Positions where the zone's label tokens occur, for the label-masked arm."""
        toks, n, out = self.tokens, len(label_ids), set()
        for i in range(len(toks) - n + 1):
            if toks[i:i + n] == label_ids:
                out.update(range(i, i + n))
        return out

    def digest(self):
        return hashlib.sha256(repr(self.tokens).encode()).hexdigest()[:16]


def choice_ids(tok, skel, kind="continue"):
    a = skel.choice_first
    b = skel.other_label if a == skel.steered_label else skel.steered_label
    text = {"continue": CONTINUE, "avoid": AVOID}[kind].format(a=a, b=b, noun=TASKS[skel.task]["noun"])
    return user_ids(tok, skel.framing, text)


def label_ids(tok, label, task="zone"):
    return _ids(tok, zone(label, task))
