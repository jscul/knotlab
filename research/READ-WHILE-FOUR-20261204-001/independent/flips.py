"""Replay the fixed-input solo-change diagnostic with two SAT copies."""

import json
from time import perf_counter

from pysat.card import CardEnc, EncType
from pysat.solvers import Glucose3

from audit import COUNT, HERE, START_NAMES, exact, earlier, file_sha, put_receipt, read, starting_knots
from verdict import ELIGIBILITY_SHA, GROWTH


def held_fixed_except(stage, holder):
    return tuple(v for v in exact.names(stage) if v != holder)


def incident(stage, holder):
    return [list(v for v in knot if v != holder) for knot in stage if holder in knot]


def check_solo(stage, holder, reported):
    unchanged = held_fixed_except(stage, holder)
    states = exact.reading_disagreement(stage, unchanged, holder)
    if (states is not None) != reported["single_flip_exists"] or incident(stage, holder) != reported["incident_pairs"]:
        raise ValueError("Exactly fixing the other names changes the reported solo-flip verdict")
    if states:
        a, b = (int(s, 16) for s in reported["states"])
        if a ^ b != 1 << holder or not exact.valid(a, stage) or not exact.valid(b, stage):
            raise ValueError("The stored solo flip does not change precisely the disclosed holder")
    return states


def one_more_fresh(stage, holder):
    """Allow at most one other fresh distinction to differ across the copies."""
    n = max(exact.names(stage)) + 1
    before = set(START_NAMES)
    copied = {x: x if x in before else x + n for x in exact.names(stage)}
    reflected = tuple(tuple(copied[x] for x in law) for law in stage)
    clauses = list(exact.nae(stage + reflected))
    flags = []
    for index, x in enumerate(v for v in exact.names(stage) if v not in before and v != holder):
        z = 2 * n + 1 + index
        a, b = x + 1, copied[x] + 1
        flags.append(z)
        clauses.extend(((-a, b, z), (a, -b, z)))
    clauses.extend(CardEnc.atmost(lits=flags, bound=1, encoding=EncType.seqcounter).clauses)
    with Glucose3(bootstrap_with=clauses) as solver:
        if not solver.solve(assumptions=(-holder - 1, copied[holder] + 1)):
            return None
        positive = {p - 1 for p in solver.get_model() if p > 0}
    first = sum(1 << x for x in copied if x in positive)
    second = sum(1 << x for x, y in copied.items() if y in positive)
    difference = first ^ second
    if (not exact.valid(first, stage) or not exact.valid(second, stage) or difference.bit_count() != 2
            or not difference & (1 << holder) or difference & ((1 << len(START_NAMES)) - 1)):
        raise ValueError("The two-change witness does not preserve the shared original input")
    return {"states": [hex(first), hex(second)], "other_changed_name": (difference ^ (1 << holder)).bit_length() - 1}


def main():
    beginning = perf_counter()
    source = HERE.parent / "first_holder_flips.json"
    claim = read(source)
    ledger = read(GROWTH / "eligibility.json")
    if (claim["ledger_sha256"] != ELIGIBILITY_SHA or file_sha(GROWTH / "eligibility.json") != ELIGIBILITY_SHA
            or claim["early_reuse_sha256"] != file_sha(HERE.parent / "early_reuse.json")
            or [p["case"] for p in claim["rows"]] != [f"h{i:04d}" for i in range(COUNT)]):
        raise ValueError("The diagnostic uses another population or reuse stage")
    base = starting_knots()
    rows = []
    known = {}
    for index, item in enumerate(claim["rows"]):
        raw = GROWTH / "histories" / f"h{index:04d}.json"
        hist = read(raw)
        if file_sha(raw) != ledger["histories"][str(raw.relative_to(GROWTH.parents[3]))] or item["holder"] != 27:
            raise ValueError("A first-holder flip came from a different stored history")
        births = exact.raw_knots(earlier.evidence(hist["births_zlib"], hist["births_sha256"]))
        terminal = base + births
        states = check_solo(terminal, 27, item)
        if index == 0:
            known["h0000_pre_use"] = check_solo(base + births[:14], 27, claim["before_h0000_birth15"])
        coupled = one_more_fresh(terminal, 27) if states is None else None
        rows.append({"case": item["case"], "solo": states, "witness_with_one_other_fresh_name": coupled})
    old, old_base, old_births, _, _ = earlier.load_selection(earlier.GROWTH / "selection.json")
    for age, test in claim["calibration"].items():
        known["predecessor_" + age] = check_solo(old_base + old_births[:int(age)], old["holder"], test)
    solo = sum(r["solo"] is not None for r in rows)
    coupled = sum(r["witness_with_one_other_fresh_name"] is not None for r in rows)
    if solo != claim["flippable_alone"] or COUNT - solo != claim["ambiguity_requires_another_fresh_name"]:
        raise ValueError("The independent first-holder flip counts disagree")
    result = {"source_sha256": file_sha(source), "ledger_sha256": ELIGIBILITY_SHA, "histories": len(rows),
              "solo": solo, "needs_at_least_one_other_fresh_name": COUNT - solo,
              "exactly_one_other_fresh_name_suffices": coupled, "needs_at_least_two_other_fresh_names": COUNT - solo - coupled,
              "known_pairs": known, "seconds": round(perf_counter() - beginning, 6)}
    put_receipt(HERE / "first_holder_flips.json", result | {"rows": rows})
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
