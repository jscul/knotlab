"""Replay the two lost readings and their surviving original inputs at birth 62."""

from hashlib import sha256
from itertools import islice
import json

from pysat.solvers import Minisat22


ORIGINALS = tuple(range(27))
INPUT_MASK = (1 << len(ORIGINALS)) - 1
AXES = (0, 8, 9, 35)
SIGNED = (("0100", "0101"), ("1011", "1010"))
BIRTH = 62
KNOT = (5, 9, 35)
BASE_SHA256 = "752b5b89e40532840a9a77ad2b1b0674f3696c571d778bcc60b65677eec7d473"
PRE_SHA256 = "dcffdc9d30cbe22471ab541e8d2ea68d5102e62954ec9676d866d18ebde2b017"
POST_SHA256 = "b378dd45c0e40d85a5ef2b7439caf6d41b40dbcf086faad945abe2d5cb2edc4b"


def _digest(value):
    return sha256(json.dumps(value, separators=(",", ":")).encode("ascii")).hexdigest()


def _clauses(stage):
    return [[sign * (name + 1) for name in knot] for knot in stage for sign in (1, -1)]


def _pins(axes, word):
    return [name + 1 if bit == "1" else -name - 1 for name, bit in zip(axes, word, strict=True)]


def _original_pins(state):
    return [i + 1 if state >> i & 1 else -i - 1 for i in ORIGINALS]


def _matches(state, laws, word):
    return (all(len({state >> v & 1 for v in law}) == 2 for law in laws)
            and "".join(str(state >> v & 1) for v in AXES) == word)


def _state(solver, stage, word, width):
    model = solver.get_model()
    if {abs(lit) for lit in model} != set(range(1, width + 1)):
        raise ValueError("solver did not assign all physical names")
    value = sum(1 << (lit - 1) for lit in model if lit > 0)
    if not _matches(value, stage, word):
        raise ValueError("complete witness fails its literal roster or reading")
    return value


def _lost_inputs(before, lost, width):
    pins = _pins(AXES, lost)
    states = {}
    with Minisat22(bootstrap_with=_clauses(before)) as solver:
        while solver.solve(assumptions=pins):
            state = _state(solver, before, lost, width)
            original = state & INPUT_MASK
            if original in states:
                raise ValueError("a blocked original input was returned again")
            states[original] = state
            solver.add_clause([-lit for lit in _original_pins(original)])
    return states


def _example(original, before_state, after_state):
    changed = before_state ^ after_state
    return {"original_input_hex": hex(original), "before_state_hex": hex(before_state),
            "after_state_hex": hex(after_state),
            "changed_names": [name for name in range(changed.bit_length()) if changed >> name & 1]}


def check(base, births):
    """Return a JSON-ready census for the sealed group 6 prefix through 62."""
    base = tuple(map(tuple, base))
    births = tuple(map(tuple, islice(births, BIRTH)))
    if len(base) != 32 or len(births) != BIRTH or births[-1] != KNOT:
        raise ValueError("expected the group 6 donor and ordered prefix through birth 62")
    before, after = base + births[:-1], base + births
    if (_digest(base), _digest(before), _digest(after)) != (BASE_SHA256, PRE_SHA256, POST_SHA256):
        raise ValueError("input laws differ from the sealed birth 62 prefix")
    names = {v for knot in before for v in knot}
    width = max(names) + 1
    if names != set(range(width)) or not set(KNOT) <= names:
        raise ValueError("the old name roster differs across birth 62")
    full_mask = (1 << width) - 1
    readouts, all_inputs, all_survivors, examples = {}, [], [], []
    with Minisat22(bootstrap_with=_clauses(after)) as solver:
        for lost, sibling in SIGNED:
            pres = _lost_inputs(before, lost, width)
            original_inputs = sorted(pres)
            lost_post = (hex(_state(solver, after, lost, width))
                         if solver.solve(assumptions=_pins(AXES, lost)) else None)
            survived = {}
            for u in original_inputs:
                if solver.solve(assumptions=_pins(AXES, sibling) + _original_pins(u)):
                    state = _state(solver, after, sibling, width)
                    if state & INPUT_MASK != u:
                        raise ValueError("the surviving sibling changes the original input")
                    survived[u] = state
            example = next((_example(u, pres[u], survived[u]) for u in original_inputs if u in survived), None)
            failed = [u for u in original_inputs if u not in survived]
            readouts[lost] = {"sibling": sibling, "original_input_count": len(original_inputs),
                              "original_inputs_sha256": _digest(original_inputs),
                              "same_input_survivor_count": len(survived),
                              "same_input_survivors_sha256": _digest(sorted(survived)),
                              "missing_same_input_sibling_hex": [hex(u) for u in failed],
                              "lost_word_after_state_hex": lost_post, "example": example}
            all_inputs.append(set(original_inputs))
            all_survivors.append(set(survived))
            examples.append(example)

    exact_complements = ({u ^ INPUT_MASK for u in all_inputs[0]} == all_inputs[1]
                         and {u ^ INPUT_MASK for u in all_survivors[0]} == all_survivors[1])
    mirror = None
    if examples[0] is not None:
        pair = examples[0]
        original = int(pair["original_input_hex"], 16) ^ INPUT_MASK
        pre_model = int(pair["before_state_hex"], 16) ^ full_mask
        post_model = int(pair["after_state_hex"], 16) ^ full_mask
        if (pre_model & INPUT_MASK != original or post_model & INPUT_MASK != original
                or not _matches(pre_model, before, SIGNED[1][0]) or not _matches(post_model, after, SIGNED[1][1])):
            raise ValueError("complemented example fails literal replay")
        mirror = _example(original, pre_model, post_model)

    passes = exact_complements and bool(all_inputs[0]) and all(
        row["lost_word_after_state_hex"] is None and row["original_input_count"] == row["same_input_survivor_count"]
        for row in readouts.values())
    return {"group": 6, "birth": BIRTH, "knot": list(KNOT), "axes": list(AXES), "physical_width": width,
            "before_sha256": PRE_SHA256, "after_sha256": POST_SHA256,
            "input_digest_encoding": "SHA-256 of compact ASCII JSON of numerically sorted original integers",
            "readouts": readouts, "original_sets_complement": exact_complements,
            "complemented_example": mirror, "passes": passes}
