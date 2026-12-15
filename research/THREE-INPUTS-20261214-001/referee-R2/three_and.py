"""Literal check of three independently varied A/B contributions on one common tape."""

import argparse
from itertools import product
import json
from time import perf_counter

from literal_replay import Diagram, SEED, Solver, mask, match_history, physical_clauses, prepare, witness
from exact_replay import Position
from sample_engine import read_menus


def candidate():
    next_name = 9
    prelude = []
    common = []
    source = SEED
    pairs = []
    indices = []

    def issue(tape, pair):
        nonlocal next_name
        tape.append(tuple(pair))
        fresh = tuple(range(next_name, next_name + 6))
        next_name += 6
        return fresh

    for _ in range(3):
        parent = issue(prelude, source[:2])
        indices.extend((len(prelude), len(prelude) + 1))
        left = issue(prelude, parent[:2])
        right = issue(prelude, parent[2:4])
        pairs.append((left, right))
        source = issue(prelude, parent[4:])
    probe = (SEED[2], source[0])
    # Each of the six contributions issues two private sixes before the common tape.
    next_name += 6 * 2 * 6
    joins = [(left[i], right[i]) for left, right in pairs for i in (4, 5)]
    receipts = [issue(common, pair) for pair in joins]
    for six in receipts:
        child = issue(common, six[:2])
        other = issue(common, six[2:4])
        issue(common, (six[4], child[0]))
        issue(common, (six[5], other[0]))
    ordered_indices = indices[1::2] + indices[::2]  # fixed B's first, then the three inputs
    return {"k": 6, "prelude": prelude, "contrib": ordered_indices, "joins": joins,
            "tape": common, "probe": probe}


def replay(spec, tape, rank, choices, baseline):
    started = perf_counter()
    label = "BBB" + choices
    diagram = Diagram()
    root = diagram.primitive(tuple(rank[n] for n in SEED))
    live = set(SEED)
    swaps = {}
    prefix = []
    with Solver(name="g4", bootstrap_with=list(physical_clauses(SEED))) as physical:
        for i, (birth, new_swaps) in enumerate(match_history(tape, spec, label)):
            assert len(set(birth.pair)) == 2 and set(birth.pair) <= live
            if i >= len(tape.prelude) + 2 * len(tape.contributions):
                assert all(n not in swaps for n in birth.pair)
            paid = tuple(rank[n] for n in birth.pair)
            assert diagram.meet(root, paid), (choices, i, birth.pair)
            names = birth.pair + birth.fresh
            physical.append_formula(list(physical_clauses(names)))
            joint = diagram.and_(root, diagram.primitive(tuple(rank[n] for n in names)))
            root = diagram.exists(joint, set(paid))
            assert root not in (0, 1)
            live.difference_update(birth.pair)
            live.update(birth.fresh)
            swaps.update(new_swaps)
            prefix.append(mask(swaps.get(n, n) for n in live))
        assert baseline is None or baseline == prefix
        assert set(tape.probe) <= live and all(n not in swaps for n in tape.probe)
        positive = diagram.meet(root, tuple(rank[n] for n in tape.probe))
        probe_witness = witness(diagram, root, tape.probe, live, rank, physical)
        assert positive == (probe_witness is not None)
        return prefix, {"legal": positive, "earlier_births": len(prefix), "unpaid": len(live),
                        "probe_witness_ones": probe_witness, "seconds": perf_counter() - started}


def majority_on_this_tape(spec, tape, histories):
    """Check all pairs of matched names at every cut of the 30 common payments."""
    menus = [[] for _ in range(1 + len(tape.common))]
    first_cut = len(tape.prelude) + 2 * len(tape.contributions)
    for choices, record in histories.items():
        position = Position()
        swaps = {}
        for step, (birth, transposition) in enumerate(match_history(tape, spec, "BBB" + choices), 1):
            assert position.pay(birth.pair, (choices, step)) == birth.fresh
            swaps.update(transposition)
            if step >= first_cut:
                menu = read_menus(position.relabel(swaps).knots)
                menus[step - first_cut].append((choices.count("A") >= 2, menu))
        a, b = tape.probe
        assert bool(menu[a] & (1 << b)) == record["legal"]
    cuts = []
    for cut, readings in enumerate(menus):
        names = set(readings[0][1])
        assert len(readings) == 8 and all(menu.keys() == names for _, menu in readings)
        all_names = sum(1 << n for n in names)
        matches = []
        for a in sorted(names):
            # Count each unordered pair once. On a majority history keep the legal
            # partners of a. On every other history keep the refused partners.
            partners = all_names & ~((1 << (a + 1)) - 1)
            for expected, menu in readings:
                partners &= menu[a] if expected else ~menu[a]
            while partners:
                bit = partners & -partners
                matches.append([a, bit.bit_length() - 1])
                partners ^= bit
        cuts.append({"common_births": cut, "pairs_tested": len(names) * (len(names)-1) // 2,
                     "majority_pairs": matches})
    return cuts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    spec = candidate()
    tape, rank = prepare(spec)
    histories = {}
    baseline = None
    for choices in (["AAA"] if args.pilot else map("".join, product("AB", repeat=3))):
        baseline, histories[choices] = replay(spec, tape, rank, choices, baseline)
    result = {"spec": spec, "variable_contributions_one_based": [4, 5, 6],
              "fixed_B_contributions_one_based": [1, 2, 3], "histories": histories}
    if not args.pilot:
        result["incidence_majority_checks"] = majority_on_this_tape(spec, tape, histories)
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
