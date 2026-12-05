"""Small exact readers for independent, sealed replay."""

from itertools import combinations, product
from random import Random

from pysat.solvers import Minisat22


def need(condition, message):
    if not condition:
        raise ValueError(message)


def names(stage):
    return sorted({name for knot in stage for name in knot})


def word(state, axes):
    return "".join(str((state >> name) & 1) for name in axes)


def held(axes, values):
    return [(name + 1) if value == "1" else -(name + 1)
            for name, value in zip(axes, values, strict=True)]


def admitted(state, knot):
    a, b, c = (state >> name & 1 for name in knot)
    return a != b or b != c


def clauses(stage):
    return [[sign * (name + 1) for name in knot] for knot in stage for sign in (-1, 1)]


def assignments(width):
    return ("".join(bits) for bits in product("01", repeat=width))


def model(sat, stage):
    state = sum(1 << (literal - 1) for literal in sat.get_model() if literal > 0)
    if not all(admitted(state, knot) for knot in stage):
        raise ValueError("A reported complete model violates its exact laws")
    return state


def table(stage, axes, fixed=(), blocked=()):
    result = {}
    exclusions = [[-v for v in disallowed] for disallowed in blocked]
    with Minisat22(bootstrap_with=clauses(stage) + exclusions) as sat:
        for value in assignments(len(axes)):
            if sat.solve(assumptions=list(fixed) + held(axes, value)):
                state = model(sat, stage)
                if word(state, axes) != value:
                    raise ValueError("A reported model does not realize its requested word")
                result[value] = state
    return result


def gate(stage):
    """Check every required projection, directly solving whatever is uncovered."""
    roster = set(stage)
    if len(stage) != len(roster):
        return {"passes": False, "reason": "repeated_law"}
    known = names(stage)
    columns = dict.fromkeys(known, 0)
    model_count = 0
    exact_checks = 0
    rng = Random(658115)

    def retain(state):
        nonlocal model_count
        lane = 1 << model_count
        for name in known:
            if state >> name & 1:
                columns[name] |= lane
        model_count += 1

    with Minisat22(bootstrap_with=clauses(stage)) as sat:
        for _ in range(112):
            sat.set_phases([(name + 1) * (1 if rng.getrandbits(1) else -1) for name in known])
            if not sat.solve():
                return {"passes": False, "reason": "no_complete_state"}
            retain(model(sat, stage))
        projections = 0
        for triple in combinations(known, 3):
            projections += 1
            a, b, c = triple
            for value in ("000", "001", "010", "011"):
                if value == "000" and triple in roster:
                    continue
                # XORs describe the two differences from a in each full model.
                ab, ac = columns[a] ^ columns[b], columns[a] ^ columns[c]
                if (ab if value[1] == "1" else ~ab) & (ac if value[2] == "1" else ~ac) & ((1 << model_count) - 1):
                    continue
                exact_checks += 1
                if not sat.solve(assumptions=held(triple, value)):
                    return {"passes": False, "violated_projection": list(triple), "missing_word": value,
                            "projections_examined": projections, "exact_queries": exact_checks}
                state = model(sat, stage)
                if word(state, triple) != value:
                    raise ValueError("The exact gate obtained a model for a different word")
                retain(state)
    return {"passes": True, "projections_examined": projections, "exact_queries": exact_checks}


def funding(stage, knot, pair, fresh):
    held_names = set(names(stage))
    payer = [old for old in stage if set(pair) <= set(old)]
    added = sorted(set(knot) - held_names)
    expected = [max(held_names) + 1] if fresh else []
    legal = bool(payer) and set(pair) < set(knot) and knot not in stage and added == expected
    return {"passes": legal, "knot": knot, "paying_pair": pair, "payers": payer, "new_names": added}


def chronological(raw, copied, paid, payment_pairs, actual_offer, actual_pair):
    """Check submitted stages directly in writing order, then the off path."""
    stage = raw
    checks = [{"step": "raw", "gate": gate(stage)}]
    if not checks[-1]["gate"]["passes"]:
        return checks
    for i, knot in enumerate(copied):
        stage += (knot,)
        checks.append({"step": "copied", "source_index": i, "knot": knot, "gate": gate(stage)})
        if not checks[-1]["gate"]["passes"]:
            return checks
    for i, (knot, pair) in enumerate(zip(paid, payment_pairs, strict=True)):
        if i == len(paid) - 1:
            off = stage
        debit = funding(stage, knot, pair, fresh=(i == 0))
        step = {"step": "paid", "paid_index": i, "funding": debit, "gate": None}
        checks.append(step)
        if not debit["passes"]:
            return checks
        stage += (knot,)
        step["gate"] = gate(stage)
        if not step["gate"]["passes"]:
            return checks
    for name, before in (("on", stage), ("off", off)):
        debit = funding(before, actual_offer, actual_pair, fresh=False)
        step = {"step": "actual_" + name, "funding": debit, "gate": None}
        checks.append(step)
        if not debit["passes"]:
            return checks
        step["gate"] = gate(before + (actual_offer,))
        if not step["gate"]["passes"]:
            return checks
    return checks
