"""Direct small missing-word checks of the physical loss exclusions."""

import argparse
import json
import sys
from collections import Counter
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path


PREVIOUS = Path(__file__).resolve().parents[2] / "PRICE-THE-PARTS-20261215-001" / "replay"
sys.path.insert(0, str(PREVIOUS))
from menus import offered, outcome, pay


def missing_groups(sizes, parity):
    local = tuple(range(1, (1 << size) - 1) for size in sizes)
    shifts = tuple(sum(sizes[:i]) for i in range(len(sizes)))
    return tuple(range(sum(sizes))), {
        sum(word << shift for word, shift in zip(words, shifts, strict=True))
        for words in product(*local) if sum(word.bit_count() for word in words) % 2 == parity
    }


def follow_two(state, pilot):
    second_count, third_count = 0, 0
    menus = Counter()
    for second in tuple(combinations(state[0], 2))[:5 if pilot else None]:
        if not offered(*state, second):
            continue
        second_count += 1
        following = pay(state, second, 2)
        alive = set(following[0]) - set(range(12, 18))
        assert all(offered(*following, watch) for watch in combinations(sorted(alive), 2)
                   if offered(*state, watch))
        for third in tuple(combinations(following[0], 2))[:5 if pilot else None]:
            if not offered(*following, third):
                continue
            third_count += 1
            loss, shape = outcome(following, third, 3)
            genuine = {watch for watch in loss if offered(*following, watch)}
            assert not genuine, (second, third, genuine)
            menus[str(shape)] += 1
    return {"second_pairs": second_count, "second_and_third_pairs": third_count, "final_menus": menus}


def test_four(pilot):
    rows = []
    for parity in (0, 1):
        state = missing_groups((4,), parity)
        paid = (0, 1)
        lost, parts = outcome(state, paid, 1)
        assert not lost
        state = pay(state, paid, 1)
        rows.append({"initial_parity": parity, "parts_after_first_double": parts,
                     **follow_two(state, pilot)})
    return rows


def free_pair(pilot):
    return {parity: follow_two((tuple(range(8)), {word for word in range(256)
                                                 if word >> 2 not in (0, 63) and word.bit_count() % 2 == parity}),
                              pilot) for parity in (0, 1)}


def test_shared(pilot):
    rows = []
    for r in (4, 5, 6):
        for parity in ((0,) if pilot else (0, 1)):
            # Use another stock of size four or five to keep total size even.
            state = missing_groups((r, 4 + r % 2), parity)
            after = pay(state, (0, 1), 2)
            leftovers = tuple(range(2, r))
            other = tuple(range(r, len(state[0])))
            fresh = tuple(range(12, 18))
            trials = {"other double": other[:2], "second residual double": leftovers[:2],
                      "inside fresh": fresh[:2], "fresh–other": (fresh[0], other[0]),
                      "residual–fresh": (leftovers[0], fresh[0]),
                      "residual–other": (leftovers[0], other[0])}
            tested = {}
            for name, pair in trials.items():
                lost, parts = outcome(after, pair, 3)
                watches = {w for w in lost if offered(*after, w)}
                if name in ("other double", "second residual double", "inside fresh"):
                    assert not watches
                elif name == "fresh–other":
                    assert bool(watches) == (r == 4)
                elif r == 6:
                    assert not watches
                tested[name] = {"paid_pair": pair, "parts": parts, "lost_old_meetings": len(watches),
                                "sample_old_meeting": next(iter(sorted(watches)), None)}
            rows.append({"old_group_size": r, "shared_total": parity, "choices": tested})
    return rows


def named_control():
    research = PREVIOUS.parent.parent
    sample = research / "COUNT-DOUBLES-20261215-001" / "replay" / "packed.json"
    record = json.loads(sample.read_text())["clean_source_and_next_triple"]
    sys.path.insert(0, str(research / "KEPT-CHANGES-20261214-001" / "code"))
    import law3 as law

    def located(state, name):
        return next((p for p in state if name in p.varof), None)

    def meets(state, pair):
        p = located(state, pair[0])
        return p is not None and pair[1] in p.varof and law.meets(p, *pair)

    def birth(state, pair, n):
        assert meets(state, pair), (pair, n)
        p = located(state, pair[0])
        return tuple(q for q in state if q is not p) + tuple(law.birth(p, *pair, law.six(n)))

    pre = (law.seed_part(),)
    for n, pair in enumerate(record["prefix"], 1):
        pre = birth(pre, pair, n)
    source_rank = len(record["prefix"]) + 1
    actual = birth(pre, record["source"], source_rank)
    rival = birth(pre, record["source_rival"], source_rank)
    assert [meets(state, record["source_watch"]) for state in (pre, actual, rival)] == [True, False, True]
    double = law.six(source_rank)[:2]
    target, watch = record["target"], record["target_watch"]
    before_double_size = len(located(actual, double[0]).names)
    after_double = birth(actual, double, source_rank+1)
    after_alt_double = birth(rival, double, source_rank+1)
    assert all(meets(after_double, pair) for pair in combinations(
        sorted(set(located(actual, double[0]).names) - set(double)), 2))
    assert not (set(watch) | set(target)) & set(law.six(source_rank+1))
    after = birth(after_double, target, source_rank+2)
    after_rival = birth(after_alt_double, target, source_rank+2)
    assert [meets(x, watch) for x in (after_double, after, after_alt_double, after_rival)] == [True, False, True, True]
    sizes = before_double_size, len(located(after_double, target[0]).names)
    assert sizes == (30, 34)
    return {"seed_payments": record["prefix"], "source_and_rival": (record["source"], record["source_rival"]),
            "source_watch": record["source_watch"], "double": double, "target": target, "target_watch": watch,
            "doubles_receipt_untouched": law.six(source_rank+1), "paying_sizes": sizes,
            "family_probability_of_these_two_payments": F(2, 32*29)*F(2, 36*33)}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pilot", action="store_true")
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    report = {"pilot": args.pilot, "separated_four": test_four(args.pilot), "free_pair_and_six": free_pair(args.pilot),
              "shared_total": test_shared(args.pilot), "named_control": None if args.pilot else named_control()}
    args.output.write_text(json.dumps(report, default=str, indent=2) + "\n")


if __name__ == "__main__":
    main()
