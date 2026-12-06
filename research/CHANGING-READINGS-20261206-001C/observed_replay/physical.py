"""Independent native-law, payer and matched comparison checks on a saved tape."""

from functools import lru_cache
from itertools import combinations

from pysat.solvers import Cadical195


ORIGINALS = set(range(27))
WORDS = tuple(f"{n:04b}" for n in range(16))
PAIRS = ("00", "01", "10", "11")
FLIP = str.maketrans("01", "10")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def clauses(roster):
    return [[sign * (v + 1) for v in law] for law in roster for sign in (1, -1)]


def pins(names, value):
    return [(v + 1) * (1 if b == "1" else -1) for v, b in zip(names, value, strict=True)]


def model(solver):
    return sum(1 << (i - 1) for i in solver.get_model() if i > 0)


def word(state, names):
    return "".join(str((state >> v) & 1) for v in names)


def payers(stage):
    held = {}
    for i, law in enumerate(stage):
        for payer in combinations(law, 2):
            held.setdefault(payer, []).append(i)
    return held


@lru_cache(maxsize=1024)
def ternary_gate(stage):
    """Decide all native words using complete assignments from CaDiCaL."""
    known = set(stage)
    names = sorted({v for law in stage for v in law})
    require(len(known) == len(stage) and all(len(set(k)) == 3 and tuple(sorted(k)) == k for k in stage),
            "The native comparison has a repeated or malformed knot")
    columns = [0] * (names[-1] + 1)
    examples, questions, checked = 0, 0, 0
    with Cadical195(bootstrap_with=clauses(stage)) as solver:
        for axes in combinations(names, 3):
            checked += 1
            a, b, c = axes
            for value in ("000", "001", "010", "011")[int(axes in known):]:
                population = (1 << examples) - 1
                second = columns[a] ^ columns[b]
                third = columns[a] ^ columns[c]
                possible = (second if value[1] == "1" else population ^ second) & (third if value[2] == "1" else population ^ third)
                if possible:
                    continue
                questions += 1
                if not solver.solve(assumptions=pins(axes, value)):
                    return {"passes": False, "absent_word": value, "on": axes, "triples": checked, "queries": questions}
                for lit in solver.get_model():
                    if lit > 0:
                        columns[lit - 1] |= 1 << examples
                examples += 1
    return {"passes": True, "triples": checked, "queries": questions, "complete_states_used": examples}


def relation(roster, axes, *, fixed=(), fixed_word="", alphabet=None):
    values = alphabet if alphabet is not None else tuple(f"{i:0{len(axes)}b}" for i in range(1 << len(axes)))
    at_background = pins(fixed, fixed_word)
    found = {}
    with Cadical195(bootstrap_with=clauses(roster)) as solver:
        for value in values:
            if solver.solve(assumptions=at_background + pins(axes, value)):
                found[value] = hex(model(solver))
    return found


def stage_write(stage, law, pair, tag):
    held = payers(stage).get(pair, [])
    if not held or law in stage:
        return {"passes": False, "at": tag, "knot": law, "payer": pair, "payer_indices": held,
                "failure": "actual_payer_unavailable" if not held else "repeated_knot"}
    gate = ternary_gate(stage + (law,))
    return {"passes": gate["passes"], "at": tag, "knot": law, "payer": pair, "payer_indices": held, "whole_stage": gate}


def chronological(base, events, actual_fresh):
    stage, active = base, set(ORIGINALS)
    steps = []
    root_gate = ternary_gate(base)
    if not root_gate["passes"]:
        return None, {"passes": False, "initial": root_gate, "steps": steps}
    for event in events:
        age, law, payer = event["birth"], tuple(event["knot"]), tuple(event["held_pair"])
        third = event["third"]
        altered = (third not in active) != (age in actual_fresh) or set(law) - active - {third}
        step = ({"passes": False, "at": age, "failure": "different_third_type", "third": third}
                if altered else stage_write(stage, law, payer, age))
        steps.append(step)
        if not step["passes"]:
            return None, {"passes": False, "initial": root_gate, "steps": steps, "first_failure": step}
        active.update(law)
        stage += (law,)
    return stage, {"passes": True, "initial": root_gate, "steps": steps}


def matched_close(stage, event, anchor, axes, width):
    pair, law, third = tuple(event["held_pair"]), tuple(event["knot"]), event["third"]
    a, b = anchor
    p, q = width, width + 1
    first, second = (a, b, p), (a, p, q)
    neutral = (third, p, q)
    steps = [stage_write(stage, first, anchor, "first_fresh"), stage_write(stage + (first,), second, (a, p), "second_fresh"),
             stage_write(stage + (first, second), law, pair, "paid_true"),
             stage_write(stage + (first, second), neutral, (p, q), "paid_neutral")]
    if not all(step["passes"] for step in steps):
        return {"passes": False, "anchor": anchor, "steps": steps}
    before, after = relation(stage, axes), relation(stage + (law,), axes)
    neutral_words = relation(stage + (first, second, neutral), axes)
    true_words = relation(stage + (first, second, law), axes)
    require(before.keys() == neutral_words.keys() and after.keys() == true_words.keys(), "Matched preparations changed a real table")
    return {"passes": True, "anchor": anchor, "steps": steps, "true": true_words, "neutral": neutral_words,
            "all_real_projection_lift": [[p, a, "opposite"], [q, third, "opposite"]]}
