"""Check the eight-signal relation on names from the actual first-producer replay."""

import argparse
import json
from itertools import combinations, product

from replay import A, B, advance, meeting, read, supply


SIGNALS = (("V", 1, 5), ("A", 1, 5), ("G0", 1, 5), ("Q0", 1, 5),
           ("V", 2, 14), ("B", 2, 14), ("G1", 2, 14), ("Q1", 2, 14))
WORDS = tuple(product((0, 1), repeat=len(SIGNALS)))
ALL_WORDS = set(WORDS)
EXCLUDED = {tuple(map(int, word)) for word in ("00011110", "11100001")}
NAMES_FOR_KNOTLAB = ("v0", "y0", "g0", "q0", "v1", "y1", "g1", "q1")


def strings(words):
    return sorted("".join(map(str, word)) for word in words)


def check_projections(allowed):
    totals = []
    for size in range(len(SIGNALS)):
        for indices in combinations(range(len(SIGNALS)), size):
            projected = {tuple(word[k] for k in indices) for word in allowed}
            assert len(projected) == 2**size, (indices, projected)
            totals.append(len(projected))
    return len(totals)


def observe(written, signals, cuts):
    with written.solver(cuts) as solver:
        allowed = {word for word in WORDS if read(solver, signals, word)}
        sectors = {pair: {word for word in WORDS if read(solver, (A, B, *signals), (*pair, *word))}
                   for pair in product((0, 1), repeat=2)}
    assert allowed == set.union(*sectors.values())
    return allowed, sectors


def source_check(written, signals):
    state = dict.fromkeys(written.seen_names, 0)
    state[B] = 1
    for rows in written.rows.values():
        state[rows[-2][2]] = 1

    def holds():
        return all(len({state[name] for name in row}) == 2
                   for row in written.seeds + written.writes)

    assert holds()
    for name in signals:
        state[name] = 1
        assert holds(), name
        state[name] = 0
    return [1] * len(signals)


def run(imax, jmax):
    assert imax >= 2 and jmax >= 14
    first = meeting(("V", "A", "B"), 1, 5)
    second = meeting(("V", "B", "A"), 2, 14)
    path = advance(first.output)
    assert path.output == SIGNALS[5]
    unrelated = advance(("V", 1, 12))
    controls = {"intact": (), "first_private_cut": ((first, 0),),
                "second_private_cut": ((second, 0),), "unrelated_cut": ((unrelated, 0),),
                "path_helper_cut": ((path, 0),), "path_middle_cut": ((path, 1),),
                "path_last_cut": ((path, 2),), "path_whole_advance_cut": tuple((path, k) for k in range(3))}
    results = {}
    for order in ("fifo", "lifo"):
        written = supply(imax, jmax, order)
        names = tuple(written.primary[key] for key in SIGNALS)
        assert len(set(names)) == len(names) and A not in names and B not in names
        assert all(written.producer[rule.output] == rule for rule in (first, second, path, unrelated))
        first_four = {word for word in WORDS if word[:4] != (1, 1, 1, 0)}
        second_four = {word for word in WORDS if word[4:] != (1, 1, 1, 0)}
        intact_sectors = None
        summary = {}
        for label, cuts in controls.items():
            allowed, sectors = observe(written, names, cuts)
            expected = {
                "first_private_cut": second_four,
                "second_private_cut": first_four,
            }.get(label, first_four & second_four)
            assert sectors[(0, 1)] == expected, label
            assert sectors[(1, 0)] == {tuple(1 - bit for bit in word) for word in expected}, label
            excluded = ALL_WORDS - allowed
            assert excluded == (set() if label in ("first_private_cut", "second_private_cut") else EXCLUDED)
            if label == "intact":
                assert sectors[(0, 0)] == {(1,) * 8}
                assert sectors[(1, 1)] == {(0,) * 8}
                intact_sectors = sectors
            if label == "unrelated_cut":
                assert sectors == intact_sectors
            if label.startswith("path_"):
                expected_equal = {tuple(map(int, s)) for s in ("11111010", "11111011", "11111111")}
                assert sectors[(0, 0)] == expected_equal
                assert sectors[(1, 1)] == {tuple(1 - bit for bit in word) for word in expected_equal}
            summary[label] = {"allowed": len(allowed), "excluded": strings(excluded),
                              "proper_projections_full": check_projections(allowed),
                              "sector_counts": {strings([pair])[0]: len(s) for pair, s in sectors.items()},
                              "equal_sector_words": {"00": strings(sectors[(0, 0)]),
                                                     "11": strings(sectors[(1, 1)])}}
        results[order] = {"primaries": len(written.primary), "physical_knots": len(written.writes) + 5,
                          "single_changes_from_common_solution": source_check(written, names), "cases": summary}
    knotlab_cnf = "; ".join(" ".join(name if bit == 0 else "~" + name
                                    for name, bit in zip(NAMES_FOR_KNOTLAB, word)) for word in sorted(EXCLUDED))
    return {"inclusive_bounds": [imax, jmax], "signals": SIGNALS, "cases": results,
            "knotlab_input": {"cnf": knotlab_cnf, "loops": NAMES_FOR_KNOTLAB[:-1], "contact": NAMES_FOR_KNOTLAB[-1]}}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--imax", type=int, default=8)
    parser.add_argument("--jmax", type=int, default=30)
    args = parser.parse_args()
    print(json.dumps(run(args.imax, args.jmax), indent=2))
