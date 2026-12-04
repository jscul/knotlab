"""Independent projection checks for the registered gate and the written birth orders.

An allowed state of the upper stage extends independently to every lower tower:
each meets it at just one output and that output can take either value. An
allowed state of one lower tower extends as well, since its output is free in
the upper stage. Thus local failures survive composition. Conversely, suppose
the lower and upper stages pass. A test word on a mixed pair or triple assigns
two distinctions in at most one lower tower. Extend that local pair first,
fixing at most one upper output, then satisfy the at most one additional upper
distinction prescribed by the word. If no lower pair is prescribed, constrain
only the explicitly prescribed upper distinctions. The upper stage has free
pairs, and a single lower interior distinction can take either value at any
fixed output by local pair freedom. These extensions give all mixed words.
The same argument applies if some upper distinctions have no lower tower.

At three towers the factored verdicts are also checked on the full terminal
formulas. The upper-only negative controls and the deletion checks use the
same exact word tests as the positive stages.
"""

from argparse import ArgumentParser
from itertools import chain, combinations, product
import json
from pathlib import Path
from resource import RUSAGE_SELF, getrusage
from time import perf_counter

from pysat.solvers import Solver


STUDY = Path(__file__).resolve().parents[1]
RESEARCH = STUDY.parent
CHOICES = {
    "P6": ((0, 1), (1, 2), (2, 0)),
    "S6": ((0, 1), (0, 1), (0, 2)),
}
LISTS = ((0, 1, 4, 5, 6, 0), (0, 2, 3, 7, 8, 0))
PAIR_WORDS = ("00", "01")
TRIPLE_WORDS = ("000", "001", "010", "011")
SIGNS = str.maketrans("01", "10")


def c_words(pattern, row):
    first, last = divmod(row, 3)
    digits = CHOICES[pattern]
    return [18 + 3 * a + b for a, b in product(digits[first], digits[last])]


def tower(pattern):
    return [(row, 9 + row, c) for row in range(9) for c in c_words(pattern, row)]


def holding(fresh=False):
    original_pairs = [(row, 9 + row) for row in range(9)]
    used_pairs = [(27 + 2 * row, 28 + 2 * row) for row in range(9)] if fresh else original_pairs
    output = 45 if fresh else 27
    inputs = []
    if fresh:
        inputs = [tuple(sorted((a, b, c))) for row, (a, b) in enumerate(used_pairs)
                  for c in c_words("P6", row)]
    anchors = [(*pair, output) for pair in used_pairs]
    if fresh:
        anchors.extend((*pair, output) for pair in original_pairs)
    steps = []
    for first_member, rows in enumerate(LISTS):
        for step, (left, right) in enumerate(zip(rows, rows[1:])):
            member = (first_member + step) % 2
            steps.append(tuple(sorted((used_pairs[left][member], used_pairs[right][member], output))))
    return inputs + anchors + steps, anchors, output


def upper_laws(pattern, height):
    if pattern == "P6":
        single = [(i, i, (i + shift) % 3) for shift in range(2) for i in range(3)]
    else:
        single = [(i, i, c) for i, cs in enumerate(CHOICES[pattern]) for c in cs]
    if height == 1:
        return [(a, 3 + b, 6 + c) for a, b, c in single]
    return [(3 * a + d, 9 + 3 * b + e, 18 + 3 * c + f)
            for (a, b, c), (d, e, f) in product(single, repeat=2)]


def clauses(knots, free=()):
    return ([[x + 1 for x in knot] for knot in knots]
            + [[-x - 1 for x in knot] for knot in knots]
            + [[x + 1, -x - 1] for x in free])


def extends(solver, names, word):
    return solver.solve(assumptions=[x + 1 if bit == "1" else -x - 1
                                    for x, bit in zip(names, word)])


def missing(solver, names, representatives):
    lost = [word for word in representatives if not extends(solver, names, word)]
    return sorted(lost + [word.translate(SIGNS) for word in lost])


def gate(knots, free=()):
    names = sorted(set(chain.from_iterable(knots)).union(free))
    present = set(knots)
    assert len(present) == len(knots)
    result = {"distinctions": len(names), "knots": len(present), "frozen distinctions": [],
              "ties": [], "unwritten NAE bonds": [], "bonds of another shape": [],
              "pair projections read": 0, "triple projections with free pairs read": 0}
    with Solver(bootstrap_with=clauses(knots, free)) as solver:
        if not solver.solve():
            return {**result, "reason": "no allowed state"}
        # Global complementation ensures each singleton is free in an allowed stage.
        tied = set()
        for pair in combinations(names, 2):
            result["pair projections read"] += 1
            unavailable = missing(solver, pair, PAIR_WORDS)
            if unavailable:
                tied.add(pair)
                result["ties"].append({"distinctions": pair, "missing words": unavailable})
        for triple in combinations(names, 3):
            if any(pair in tied for pair in combinations(triple, 2)):
                continue
            result["triple projections with free pairs read"] += 1
            unavailable = missing(solver, triple, TRIPLE_WORDS)
            if triple in present:
                assert unavailable == ["000", "111"]
            elif unavailable == ["000", "111"]:
                result["unwritten NAE bonds"].append(triple)
            elif unavailable:
                result["bonds of another shape"].append({"distinctions": triple, "missing words": unavailable})
    result["reason"] = ("tied pair" if result["ties"] else
                        "implied not-all-equal relation unheld" if result["unwritten NAE bonds"] else
                        "bond of another shape" if result["bonds of another shape"] else "kept")
    return result


def prefix_results(base, additions, free=()):
    return [gate(base + additions[:end], free) for end in range(1, len(additions) + 1)]


def prefix_summary(results):
    return {"prefixes read": len(results),
            "refused prefixes (one-based)": {i: r["reason"] for i, r in enumerate(results, 1)
                                            if r["reason"] != "kept"}}


def forced_anchors(base, births, anchors):
    full = base + births
    individually_implied = []
    for index, knot in enumerate(full):
        with Solver(bootstrap_with=clauses(full[:index] + full[index + 1:])) as solver:
            if not extends(solver, knot, "000"):
                individually_implied.append(knot)
    without = gate([knot for knot in full if knot not in anchors])
    assert set(individually_implied) == set(anchors)
    assert set(without["unwritten NAE bonds"]) == set(anchors)
    assert not without["ties"] and not without["bonds of another shape"]
    return {"individually implied written knots": individually_implied,
            "gate after deleting all of them at once": without}


def translate_pieces(count, pattern, fresh):
    local_base = tower(pattern)
    local_births, _, output = holding(fresh)
    stride = output + 1
    bases, births, outputs = [], [], []
    for i in range(count):
        offset = i * stride
        bases.extend(tuple(offset + x for x in knot) for knot in local_base)
        births.extend(tuple(offset + x for x in knot) for knot in local_births)
        outputs.append(offset + output)
    return bases, births, outputs


def proposal_checks(base, births):
    earlier = set(chain.from_iterable(base))
    pairs = set(chain.from_iterable(combinations(knot, 2) for knot in base))
    without_distinction, without_pair = [], []
    for i, knot in enumerate(births, 1):
        new_pairs = set(combinations(knot, 2))
        if not earlier.intersection(knot):
            without_distinction.append(i)
        if not pairs.intersection(new_pairs):
            without_pair.append(i)
        earlier.update(knot)
        pairs.update(new_pairs)
    return {"no earlier held distinction (outside index)": without_distinction,
            "no earlier held pair (outside index)": without_pair}


def composed_stage(count, pattern, fresh, local_profiles, upper, upper_profiles):
    base, lower_births, outputs = translate_pieces(count, pattern, fresh)
    upper_names = outputs + [outputs[-1] + 1]
    upper_births = [tuple(upper_names[x] for x in knot) for knot in upper]
    prefixes = []
    first_failed_lower = None
    for _ in range(count):
        prefixes.extend(first_failed_lower or profile for profile in local_profiles)
        if local_profiles[-1]["reason"] != "kept" and first_failed_lower is None:
            first_failed_lower = local_profiles[-1]
    prefixes.extend(first_failed_lower or profile for profile in upper_profiles)
    return {"tower laws": len(base), "holdings": len(lower_births), "upper additions": len(upper),
            "gate prefixes": prefix_summary(prefixes), "whole stage": prefixes[-1]["reason"],
            "proposal checks": proposal_checks(base, lower_births + upper_births)}


def direct_three(fresh):
    base, births, outputs = translate_pieces(3, "P6", fresh)
    return gate(base + births + [tuple(outputs)])


def toy_gate_check():
    """Exhaustive assignments on 9 upper outputs and one attempted gadget output."""
    results = {}
    for pattern in CHOICES:
        knots = upper_laws(pattern, 1) + [(6, 7, 9)]
        words = [word for word in product("01", repeat=10)
                 if all(len({word[x] for x in knot}) == 2 for knot in knots)]
        exact = gate(knots)
        off_shape = {}
        for names in combinations(range(10), 3):
            observed = {"".join(word[x] for x in names) for word in words}
            expected = set(map("".join, product("01", repeat=3)))
            expected -= {"000", "111"} if names in knots else set()
            if observed != expected:
                off_shape[names] = sorted(expected - observed)
        lost = {bond["distinctions"]: bond["missing words"] for bond in exact["bonds of another shape"]}
        lost.update({names: ["000", "111"] for names in exact["unwritten NAE bonds"]})
        assert not exact["ties"] and off_shape == lost
        results[pattern] = {"tried knot (upper indices)": [6, 7, 9],
                            "allowed states of the upper formula": len(words), **exact}
    return results


def trial():
    trials = {
        "through original pairs": lambda: gate(tower("P6") + holding()[0]),
        "S6 refusal at fourteen": lambda: gate(tower("S6") + holding()[0][:14]),
        "through fresh pairs": lambda: gate(tower("P6") + holding(fresh=True)[0]),
        "full three towers through original pairs": lambda: direct_three(False),
        "full three towers through fresh pairs": lambda: direct_three(True),
    }
    data = {}
    for name, check in trials.items():
        start = perf_counter()
        result = check()
        data[name] = {"seconds": round(perf_counter() - start, 4), "reason": result["reason"],
                      "triples": result["triple projections with free pairs read"]}
    return data


def full_check():
    own, own_anchors, _ = holding()
    fresh, fresh_anchors, _ = holding(fresh=True)
    p6, s6 = tower("P6"), tower("S6")
    p6_own = prefix_results(p6, own)
    s6_own = prefix_results(s6, own)
    p6_fresh = prefix_results(p6, fresh)
    s6_fresh = prefix_results(s6, fresh)
    p6_height_one = upper_laws("P6", 1)
    s6_height_one = upper_laws("S6", 1)
    p6_height_two = upper_laws("P6", 2)
    p6_upper = prefix_results([], p6_height_one, range(9))
    s6_upper = prefix_results([], s6_height_one, range(9))
    held_upper = prefix_results([], p6_height_two + own, range(27))
    one = [(0, 1, 2)]
    one_upper = prefix_results([], one, range(3))

    local_p6_anchors = forced_anchors(p6, own, own_anchors)
    local_fresh_anchors = forced_anchors(p6, fresh, fresh_anchors)
    upper_p6_anchors = forced_anchors(p6_height_two, own, own_anchors)
    cases = {
        "three P6 towers with original pairs and one upper knot": (3, "P6", False, p6_own, one, one_upper),
        "three P6 towers with fresh pairs and one upper knot": (3, "P6", True, p6_fresh, one, one_upper),
        "nine P6 towers under P6": (9, "P6", False, p6_own, p6_height_one, p6_upper),
        "nine P6 towers under S6": (9, "P6", False, p6_own, s6_height_one, s6_upper),
        "nine S6 towers with original pairs under P6": (9, "S6", False, s6_own, p6_height_one, p6_upper),
        "27 P6 towers under P6 squared": (27, "P6", False, p6_own, p6_height_two, held_upper[:36]),
        "27 P6 towers under P6 squared with the upper holding": (27, "P6", False, p6_own,
                                                                p6_height_two + own, held_upper),
    }
    stages = {name: composed_stage(*args) for name, args in cases.items()}
    direct = {"original pairs": direct_three(False), "fresh pairs": direct_three(True)}
    assert all(profile["reason"] == "kept" for profile in direct.values())
    for name, count in zip(("original pairs", "fresh pairs"), (58, 193)):
        comparison = json.loads((RESEARCH / "HOLD-STRICT-20261203-001/out/upper.json").read_text())
        raw = comparison["old rows" if name == "original pairs" else "fresh rows"]
        summary = stages[f"three P6 towers with {name} and one upper knot"]["gate prefixes"]
        assert raw["outside knots"] == summary["prefixes read"] == count
        assert raw["first refused outside birth"] is None and not summary["refused prefixes (one-based)"]

    no_hold = toy_gate_check()
    for pattern in CHOICES:
        raw = json.loads((STUDY / f"out/nine_P6_{pattern}.json").read_text())
        summary = stages[f"nine P6 towers under {pattern}"]
        assert raw["whole stage through the gate"] is (summary["whole stage"] == "kept")
        assert raw["first refused outside birth (every prefix read)"] is None
        assert not summary["gate prefixes"]["refused prefixes (one-based)"]
        assert raw["upper C top: first gadget knot kept"] is (no_hold[pattern]["reason"] == "kept")

    raw_s6 = json.loads((STUDY / "out/nine_S6_P6.json").read_text())
    rejected_nine = stages["nine S6 towers with original pairs under P6"]
    assert not raw_s6["whole stage through the gate"] and raw_s6["why"] == rejected_nine["whole stage"]
    assert raw_s6["upper C top: first gadget knot kept"] is False
    raw_spare = json.loads((STUDY / "out/spare27.json").read_text())
    first_s6 = next(i for i, profile in enumerate(s6_own, 1) if profile["reason"] != "kept")
    assert first_s6 == raw_spare["first refused birth"]
    assert raw_spare["one S6^2 tower with the 19 births: gate"] is (s6_own[-1]["reason"] == "kept")
    assert raw_spare["its tied pairs"] == [list(tie["distinctions"]) for tie in s6_own[-1]["ties"]]
    raw_27 = json.loads((STUDY / "out/prefix27.json").read_text())
    assert raw_27["towers with their holdings through the gate"] is (p6_own[-1]["reason"] == "kept")
    assert raw_27["upper prefixes read"] == len(held_upper)
    assert raw_27["first refused upper birth"] is None and all(p["reason"] == "kept" for p in held_upper)
    raw_27_stage = json.loads((STUDY / "out/t27_P6_P6.json").read_text())
    assert raw_27_stage["whole stage through the gate"] is (held_upper[-1]["reason"] == "kept")

    output_triples = list(combinations(range(9), 3))
    first_links = [gate([triple], range(9))["reason"] for triple in output_triples]
    assert all(reason == "kept" for reason in first_links)
    base, births, outputs = translate_pieces(9, "P6", False)
    proposals = [proposal_checks(base + births, [tuple(outputs[i] for i in triple)]) for triple in output_triples]
    with_held_pair = sum(not p["no earlier held pair (outside index)"] for p in proposals)
    with_held_distinction = sum(not p["no earlier held distinction (outside index)"] for p in proposals)
    assert with_held_pair == 0 and with_held_distinction == len(output_triples)
    unjoined = gate([], range(9))
    with Solver(bootstrap_with=clauses([], range(9))) as solver:
        assert extends(solver, range(9), "000000000")

    return {
        "numbering": {"lower original inputs": "A 0–8, B 9–17, C 18–26",
                      "lower holding output": "27 with original pairs, 45 with fresh pairs",
                      "upper slots": "zero-based, one held output per slot"},
        "local prefixes": {
            "P6 base laws": prefix_summary(prefix_results([], p6)),
            "S6 base laws": prefix_summary(prefix_results([], s6)),
            "P6 original pairs": prefix_summary(p6_own), "S6 original pairs": prefix_summary(s6_own),
            "P6 fresh pairs": prefix_summary(p6_fresh), "S6 fresh pairs": prefix_summary(s6_fresh),
        },
        "composed stages": stages,
        "direct terminal projection checks on three towers": direct,
        "forced anchors": {
            "one P6 tower through its own pairs": local_p6_anchors,
            "one P6 tower through fresh pairs": local_fresh_anchors,
            "P6 squared upper stage with its written holding": upper_p6_anchors,
            "lower anchors at three, nine, 27 towers": [3 * len(own_anchors), 9 * len(own_anchors),
                                                         27 * len(own_anchors)],
            "upper anchors in the 27-tower stage with upper holding": len(own_anchors),
        },
        "S6 failure": {"first refused birth": first_s6, "first refused prefix": s6_own[first_s6 - 1],
                       "whole 19-birth local holding": s6_own[-1]},
        "nine towers, first attempted upper holding": no_hold,
        "controls": {"upper outputs without upper knots": unjoined,
                     "all-equal upper word allowed without upper knots": "000000000",
                     "single knots on three distinct outputs of nine held towers accepted": first_links.count("kept"),
                     "those single knots eligible with a held pair": with_held_pair,
                     "those single knots eligible with a held distinction": with_held_distinction},
        "saved gate fields compared": "Both predecessor three-tower rows, all three nine-tower rows, the single S6 "
                                       "failure and tie, and both 27-tower gate records agree with the checks above.",
    }


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--trial", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    start = perf_counter()
    report = trial() if args.trial else full_check()
    report["seconds"] = round(perf_counter() - start, 4)
    report["peak resident KiB"] = getrusage(RUSAGE_SELF).ru_maxrss
    result = json.dumps(report, indent=2, ensure_ascii=False) + "\n"
    if args.output is None:
        print(result, end="")
    else:
        args.output.write_text(result)


if __name__ == "__main__":
    main()
