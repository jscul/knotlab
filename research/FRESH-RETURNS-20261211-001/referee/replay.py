"""Check fresh writes, signal projections, and rival production independently."""

import argparse
import heapq
import json
from collections import defaultdict
from dataclasses import dataclass
from itertools import combinations, product


Block = tuple[str, int, int]
ADVANCE = {"H": (1, 0), "V": (0, 1), "A": (1, 3), "B": (1, 9)}
MEET = {"makeA": ("V", "B", "A"), "makeB": ("V", "A", "B")}
SEEDS = frozenset({("H", 0, 0), ("V", 1, 0), ("A", 1, 5), ("G0", 1, 5), ("G1", 2, 14)})
for e, kind in enumerate("BA"):
    g, p, q, r = (f"{letter}{e}" for letter in "GPQR")
    rise = 5 + 2 * e
    ADVANCE.update({g: (3, 3 * rise), p: (0, 1), q: (0, 1), r: (1, -rise)})
    MEET.update({f"to{p}": (g, "V", p), f"to{q}": (kind, p, q),
                 f"to{r}": (q, g, r), f"via{r}": (r, "H", "V")})


@dataclass(frozen=True)
class Occurrence:
    label: str
    inputs: tuple[Block, ...]
    output: Block


def catalogue(width):
    top = 9 * width + 5
    for i, j in product(range(width + 1), range(top + 1)):
        for kind, (di, dj) in ADVANCE.items():
            if i + di <= width and 0 <= j + dj <= top:
                yield Occurrence("advance", ((kind, i, j),), (kind, i + di, j + dj))
        for label, (left, right, out) in MEET.items():
            yield Occurrence(label, ((left, i, j), (right, i, j)), (out, i, j))


def supply(rules, seeds, last=None):
    """Complete eligible targets one at a time, retaining the first producer."""
    known = set(seeds)
    sources = {}
    waiting = []
    dependents = defaultdict(list)
    for index, rule in enumerate(rules):
        for source in rule.inputs:
            dependents[source].append(index)

    def offer(block):
        for index in dependents[block]:
            rule = rules[index]
            if rule.output not in known and all(source in known for source in rule.inputs):
                key = rule.label, rule.output
                heapq.heappush(waiting, (key == last, index))

    for block in seeds:
        offer(block)
    while waiting:
        _, index = heapq.heappop(waiting)
        rule = rules[index]
        if rule.output in known:
            continue
        known.add(rule.output)
        sources[rule.output] = rule
        offer(rule.output)
    return known, sources


def pulses(known):
    return {i for kind, i, j in known if kind == "V" and j == 0}


def product_at(n):
    return ("A" if n % 2 else "B", 1 << n, (5 + 2 * (n % 2)) << n)


def check_supply(depth):
    rules = tuple(catalogue(1 << depth))
    rival = ("Q0", 4, 26)
    baseline, first = supply(rules, SEEDS, ("toQ0", rival))
    other_baseline, other_first = supply(rules, SEEDS, ("advance", rival))
    assert baseline == other_baseline
    assert first[rival].label == "advance" and other_first[rival].label == "toQ0"
    assert pulses(baseline) == {1 << n for n in range(depth + 1)}
    records = []
    for n in range(depth - 1):
        target = product_at(n)
        cut = first[target]
        i = target[1]
        assert cut.label == f"make{target[0]}"
        assert cut == other_first[target]
        full = tuple(rule for rule in rules if rule != cut)
        chosen = tuple(rule for rule in first.values() if rule != cut)
        for available in (full, chosen):
            damaged, _ = supply(available, SEEDS)
            assert target not in damaged and pulses(damaged) == {1 << k for k in range(n + 1)}
            pulse_repair, _ = supply(available, SEEDS | {("V", 2 * i, 0)})
            assert pulses(pulse_repair) == {1 << k for k in range(n + 2)}
            assert target not in pulse_repair
            product_repair, _ = supply(available, SEEDS | {target})
            assert product_repair == baseline
        records.append(target)

    cut_at_four = first[product_at(2)]
    for available, expected in ((rules, True), (tuple(first.values()), False),
                                (tuple(other_first.values()), True)):
        remaining = tuple(rule for rule in available if rule != cut_at_four)
        after, _ = supply(remaining, SEEDS)
        assert (rival in after) == expected
    off_branch = ("B", 2, 8)
    unrelated = ("Q0", 1, 6)
    for target in (off_branch, unrelated):
        cut = first[target]
        for available in (rules, tuple(first.values())):
            remaining = tuple(rule for rule in available if rule != cut)
            damaged, _ = supply(remaining, SEEDS)
            assert target not in damaged and pulses(damaged) == pulses(baseline)
    intervening = ("B", 2, 14)
    assert first[intervening].label == "advance"
    for available in (rules, tuple(first.values())):
        remaining = tuple(rule for rule in available if rule != first[intervening])
        damaged, _ = supply(remaining, SEEDS)
        assert intervening not in damaged and pulses(damaged) == {1, 2}
    return {"baseline_signals": len(baseline), "selected_cuts_and_repairs": records,
            "rival": rival, "survives_all_rivals_and_two_recordings": [True, False, True],
            "off_branch": off_branch, "unrelated": unrelated, "intervening_advance": intervening}


def mixed(values):
    return len(set(values)) > 1


def check_template(advance):
    results = []
    for cut in range(-1, 3 if advance else 2):
        old = set()
        new = set()
        for a, b, c, u, d, r in product((0, 1), repeat=6):
            if not mixed((a, b, c)) or (not advance and not mixed((a, b, u))):
                continue
            knots = [(c, u, d), (d, a, r)]
            if advance:
                knots.insert(0, (a, b, u))
            if all(mixed(values) for k, values in enumerate(knots) if k != cut):
                old.add((a, b, c) if advance else (a, b, c, u))
                new.add((a, b, r))
        assert len(old) == (6 if advance else 10)
        assert len(new) == (6 if cut == -1 else 8)
        results.append({"omitted_knot": cut, "old_words": len(old), "output_words": len(new)})
    return results


def close_binary(initial, rules):
    reached = set(initial)
    while True:
        additions = {out for left, right, out in rules if left in reached and right in reached}
        if additions <= reached:
            return reached
        reached |= additions


def rejected(names, rules):
    failures = []
    for bits in product((0, 1), repeat=len(names)):
        fits = False
        for a in (0, 1):
            positives = {name for name, bit in zip(names, bits) if bit != a}
            negatives = set(names) - positives
            if not (close_binary(positives, rules) & negatives):
                fits = True
                break
        if not fits:
            failures.append("".join(map(str, bits)))
    return failures


def check_forgotten():
    all_meets = tuple(MEET.values())
    pairs = [frozenset((left, right)) for left, right, _ in all_meets]
    for left, right, out in all_meets:
        alternate = right if left == "V" else left
        assert frozenset((alternate, out)) not in pairs
    four_name_rosters = tuple(combinations(ADVANCE, 4))
    assert not any(rejected(roster, all_meets) for roster in four_name_rosters)
    results = {}
    for e, arriving in enumerate("AB"):
        out = "B" if arriving == "A" else "A"
        p, q = f"P{e}", f"Q{e}"
        names = ("V", arriving, out, p, q)
        selected = (("V", arriving, out), (out, p, q))
        assert rejected(names, selected) == rejected(names, all_meets) == ["00110", "11001"]
        assert not rejected(names, selected[:1]) and not rejected(names, selected[1:])
        assert not rejected(names, (selected[0], (arriving, p, q)))
        results[e] = {"names": names, "intact_and_full_rivals_reject": rejected(names, all_meets),
                      "either_omission_or_shared_input_control_rejects": []}
    return {"five_name_gates": results, "four_name_type_rosters": len(four_name_rosters),
            "safe_common_source_pairs": len(pairs)}


def support_width(rules):
    names = sorted({name for rule in rules for name in rule})
    greatest = 0
    for count in range(1, len(names)):
        for initial in combinations(names, count):
            reached = close_binary(initial, rules) - set(initial)
            for removed in initial:
                narrower = close_binary(set(initial) - {removed}, rules)
                reached -= narrower
            if reached:
                greatest = max(greatest, count)
    return greatest


def check_width():
    gates = []
    observed = []
    possible = [(), (("V", "A", "B"),), (("V", "B", "A"),)]
    for e, arriving in enumerate("AB"):
        produced = "B" if arriving == "A" else "A"
        g, p, q, r = (f"{letter}{e}" for letter in "GPQR")
        gate = (("V", arriving, produced), (g, "V", p), (produced, p, q), (q, g, r))
        possible.extend((gate, (MEET[f"via{r}"],), (gate[2],), (gate[0], gate[2]),
                         (("V", produced, arriving), gate[2])))
        assert support_width((gate[0], gate[2], gate[3])) == 4
        gates.extend(tuple(f"{e}:{name}" for name in clause) for clause in gate)
        observed.extend(f"{e}:{name}" for name in ("V", arriving, g, q))
    assert max(map(support_width, possible)) == 3
    expected = ["00011110", "11100001"]
    assert rejected(observed, gates) == expected
    for name in observed:
        assert not rejected([other for other in observed if other != name], gates)
    for k in (0, 1, 2, 4, 5, 6):
        assert not rejected(observed, gates[:k] + gates[k + 1:])
    for k in (3, 7):
        assert rejected(observed, gates[:k] + gates[k + 1:]) == expected
    return {"intact_local_patterns": len(possible), "maximum_minimal_support": 3,
            "two_gate_observations": observed, "excluded_words": expected,
            "after_local_dependency_cut": [], "after_unrelated_binary_cut": expected}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--depth", type=int, default=5)
    args = parser.parse_args()
    if args.depth < 4:
        parser.error("depth must reach the pulse after the repaired return at i=4")
    result = {"bounds_inclusive": [1 << args.depth, 9 * (1 << args.depth) + 5],
              "supply": check_supply(args.depth), "advance": check_template(True),
              "meeting": check_template(False), "forgotten": check_forgotten(), "width": check_width()}
    print(json.dumps(result, indent=2))
