"""Independently replay ordered random proposals and certify every accepted prefix."""

from collections import Counter
from itertools import combinations
from random import Random
import sys

from pysat.solvers import Glucose4

from relations370 import ROOT, clauses, digest, held, mask, obeys, require, word

OLDER = ROOT / "research/FRESH-SPONSOR-446-20261204-001/independent"
sys.path.insert(0, str(OLDER))
from gate_replay import whole_gate
sys.path.pop(0)


def native_pairs(stage):
    return {pair for knot in stage for pair in combinations(knot, 2)}


def names(stage):
    return {v for k in stage for v in k}


def state_of(solver):
    return sum(1 << (v - 1) for v in solver.get_model() if v > 0)


def check_refusal(solver, roster, attempted, next_guard, record):
    axes = tuple(record["missing_triple"])
    value = record["missing_word"]
    future = set(roster) | {attempted}
    prior_names, after_names = names(roster), names(future)
    require(tuple(sorted(set(axes))) == axes and len(axes) == 3 and set(axes) <= after_names
            and len(value) == 3 and set(value) <= {"0", "1"} and (axes not in future or len(set(value)) == 2),
            "The raw refusal does not identify a required unconditioned projected word")
    assumptions = held(axes, value)
    if set(axes) <= prior_names:
        require(solver.solve(assumptions=assumptions), "The refusal's word was already absent before the reported offer")
    for clause in clauses((attempted,)):
        solver.add_clause([-next_guard, *clause])
    require(not solver.solve(assumptions=assumptions + [next_guard]), "The whole-gate rejected word is actually possible")
    solver.add_clause([-next_guard])


def replay(base, births, raw_rows, refusals, seed, weight):
    """Replay through exactly the last recorded raw event, including repeated and refused offers.

    Raw rows are [draw, next accepted birth, sampled pair, third, sorted offer, disposition,
    optional reason]. Refusals carry the missing triple and required word, indexed by raw draw.
    """
    prefix = tuple(base)
    offered_pairs = native_pairs(prefix)
    rng = Random(seed)
    independent_checks = []
    counts = Counter()
    live = names(prefix)
    require(live == set(range(len(live))) and len(set(prefix)) == len(prefix), "The generator's starting identities are not the declared contiguous roster")
    start_counter = max(live) + 1
    width_cap = max(start_counter, max(names(prefix + births)) + 1)
    got, checked = [], set()
    require(len(refusals) == len({r["raw_draw"] for r in refusals}), "A raw refusal is issued more than once")
    issued = {r["raw_draw"]: r for r in refusals}
    with Glucose4(bootstrap_with=clauses(prefix)) as solver:
        for draw, row in enumerate(raw_rows, 1):
            number = len(got) + 1
            require(number <= len(births), "The raw stream advances beyond the frozen last accepted birth")
            sampled = rng.choice(sorted(offered_pairs))
            third = rng.randrange(len(live)) if rng.random() < weight else len(live)
            attempted = tuple(sorted((*sampled, third)))
            repeated = third in sampled or attempted in prefix
            activity = "repeat" if repeated else "accepted" if draw not in issued else "rejected"
            require(row[:6] == [draw, number, list(sampled), third, list(attempted), activity],
                    "Raw order, RNG identity, payer, old/fresh choice or disposition differs")
            counts[activity] += 1
            if activity == "repeat":
                require(draw not in issued, "A syntax repeat also claims a gate refusal")
                continue
            if activity == "rejected":
                record = issued[draw]
                require(tuple(record.get("offer", attempted)) == attempted and record.get("next_birth", number) == number,
                        "A refusal certificate is attached to another raw proposal")
                check_refusal(solver, prefix, attempted, width_cap + draw + 2, record)
                checked.add(draw)
                continue
            new_names = set(attempted) - live
            require(attempted == births[len(got)] and (not new_names or new_names == {len(live)}),
                    "An accepted birth differs in law identity or uses something other than the next fresh name")
            if not new_names:
                require(solver.solve(assumptions=held(attempted, "000")),
                        "An already-held future law is implied even before its birth")
                state = state_of(solver) & mask(live)
                require(obeys(state, tuple(map(mask, prefix))) and word(state, attempted) == "000", "The independent equal-predecessor witness is invalid")
                independent_checks.append({"birth": number, "knot": attempted, "preceding_equal_state_hex": hex(state)})
            for clause in clauses((attempted,)):
                solver.add_clause(clause)
            prefix += (attempted,)
            live.update(new_names)
            offered_pairs.update(combinations(attempted, 2))
            got.append(attempted)
    require(tuple(got) == births and checked == set(issued), "The terminal trace does not cover exactly the declared accepted and refused offers")
    terminal = whole_gate(prefix)
    require(terminal["passes"], "The exact required ternary words fail at the sealed terminal")
    return {"seed": seed, "declared_old_probability": weight, "raw_draws": len(raw_rows), "absolute_births": len(births),
            "dispositions": dict(counts), "all_refusals_verified": len(checked),
            "terminal_gate": terminal, "exact_predecessor_witnesses": independent_checks,
            "every_initial_and_accepted_prefix_gate_follows": True,
            "recorded_native_births_sha256": digest(births), "terminal_roster_sha256": digest(prefix), "rng_state_sha256": digest(rng.getstate())}
