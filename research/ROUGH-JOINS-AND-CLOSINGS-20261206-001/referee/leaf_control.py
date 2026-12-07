"""Exact binary truth tables and matched paid branches on two fixed supplied prefixes."""

from fractions import Fraction
from functools import cache
from itertools import combinations, product
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
sys.path.insert(0, str(RESEARCH / "ROUGH-WEAVE-20261206-001/referee"))
from local_check import Words


CORE = ((0, 1, 2), (0, 1, 3), (0, 2, 4), (1, 3, 5))
EXTENDED = CORE + ((0, 4, 6), (4, 6, 7))


@cache
def symbols(n):
    count = 1 << n
    all_bits = (1 << count) - 1
    ones = []
    for v in range(n):
        half = (1 << v)
        stripes = all_bits // ((1 << (2 * half)) - 1)
        ones.append(stripes * (((1 << half) - 1) << half))
    return all_bits, tuple(ones)


@cache
def pattern(n, axes, bits):
    full, ones = symbols(n)
    selected = full
    for v, b in zip(axes, bits, strict=True):
        selected &= ones[v] if b else full ^ ones[v]
    return selected


@cache
def models(n, rows):
    full, _ = symbols(n)
    valid = full
    for row in rows:
        valid &= full ^ (pattern(n, row, (0, 0, 0)) | pattern(n, row, (1, 1, 1)))
    return valid


@cache
def faithful(rows):
    names = sorted({v for t in rows for v in t})
    n = max(names) + 1
    valid = models(n, rows)
    for t in combinations(names, 3):
        for word in product(range(2), repeat=3):
            expected = t not in rows or len(set(word)) > 1
            if bool(valid & pattern(n, t, word)) != expected:
                return t, word
    return None


def projection(rows, axes, pins=()):
    n = 1 + max(max(t) for t in rows)
    valid = models(n, rows)
    valid &= pattern(n, tuple(v for v, _ in pins), tuple(b for _, b in pins))
    return {"".join(map(str, w)) for w in product(range(2), repeat=len(axes))
            if valid & pattern(n, tuple(axes), w)}


def available_pairs(rows):
    return {p for t in rows for p in combinations(t, 2)}


def add(rows, move):
    payer, third, fresh = move
    t = tuple(sorted((*payer, third)))
    assert len(set(t)) == 3 and t not in rows and payer in available_pairs(rows)
    assert (third not in {v for row in rows for v in row}) == fresh
    return (*rows, t)


def rough_source(rows):
    w = Words(rows[:1])
    prices = [Fraction(1), Fraction(1)]
    for t in rows[1:]:
        menu = w.menu(True)
        fresh = sum(any(v not in w.incident for v in row) for row in menu)
        assert t in menu and any(v not in w.incident for v in t)
        prices[0] /= len(menu)
        prices[1] /= fresh + 2 * (len(menu) - fresh)
        w.add(t)
    return [str(x) for x in prices]


def signed_case(base, upper, axes):
    a, b, o = upper[0][1], upper[1][1], upper[2][1]
    all_words = {"".join(map(str, w)) for w in product(range(2), repeat=5)}
    out = []
    for role, drop in (("intact", None), ("lower_012", 0), ("lower_013", 1)):
        start = tuple(t for i, t in enumerate(base) if i != drop)
        real = start
        assert faithful(real) is None
        for move in upper[:-1]:
            real = add(real, move)
            assert faithful(real) is None
        last = add(real, upper[-1])
        assert faithful(last) is None
        missing = sorted(all_words - projection(last, axes))
        assert projection(real, axes) == all_words
        expected = ["00110", "11001"] if drop is None else []
        assert missing == expected
        for removed in range(len(axes)):
            assert len(projection(last, axes[:removed] + axes[removed+1:])) == 16
        record = {"role": role, "after_missing": missing, "signed": []}
        for u in (0, 1):
            sign = 1 - u
            shared = [(0, u), (1, u)]
            antecedent = [*shared, (4, sign), (5, sign)]
            word = [*antecedent, (o, u)]
            hidden = sorted(projection(start, (2, 3), antecedent))
            operands_before = sorted(projection(real, (a, b), word))
            operands_after = sorted(projection(last, (a, b), word))
            intact_pair = f"{u}{u}"
            own = (f"{sign}{u}" if drop == 0 else f"{u}{sign}")
            assert operands_before == ([intact_pair] if drop is None else sorted((intact_pair, own)))
            assert operands_after == ([] if drop is None else [own])
            hidden_own = f"{u}{sign}" if drop == 0 else f"{sign}{u}"
            assert hidden == ([f"{sign}{sign}"] if drop is None else sorted((f"{sign}{sign}", hidden_own)))
            for idx, (m, h) in enumerate(((4, 2), (5, 3))):
                individual = projection(start, (h,), [*shared, (m, sign)])
                assert individual == ({"0", "1"} if idx == drop else {str(sign)})
            record["signed"].append({"public_and_output_bit": u, "hidden_pair_under_joint_word": hidden,
                                     "operands_before": operands_before, "operands_after": operands_after})
        out.append(record)

    full = base
    for move in upper[:-1]:
        full = add(full, move)
    post = add(full, upper[-1])
    # Hold all original names. The grown output is pinned while the two operands vary.
    fixed = (0, 0, 1, 1, 0, 0, 1, 0)[:a]
    products = []
    for flip in (0, 1):
        pins = [(v, bit ^ flip) for v, bit in enumerate(fixed)] + [(o, 1 ^ flip)]
        pre = projection(full, (a, b), pins)
        aft = projection(post, (a, b), pins)
        assert pre == {"00", "01", "10", "11"} and pre - aft == {str(1 ^ flip) * 2}
        products.append({"complete_original": "".join(str(x ^ flip) for x in fixed),
                         "output": 1 ^ flip, "before": sorted(pre), "after": sorted(aft)})
    return out, products


def lift_equal(real, arm, pivot):
    width = 1 << pivot
    full, _ = symbols(pivot)
    valid = models(pivot + 2, arm)
    projected = 0
    for index in range(4):
        projected |= (valid >> (index * width)) & full
    assert projected == models(pivot, real)


def chronological_names(rows, n):
    by_birth = {v: v for v in range(n)}
    for t in rows:
        introduced = [v for v in t if v not in by_birth]
        assert len(introduced) <= 1
        if introduced:
            by_birth[introduced[0]] = len(by_birth)
    return {v: w for v, w in sorted(by_birth.items()) if v != w}


def fork(prefix, marked, tail, axes, n_original, pivot):
    """Test the exact archive anchor restriction and all modeled private-prefix words."""
    used = set(axes) | set(marked[0]) | {marked[1]}
    choices = [p for p in sorted(available_pairs(prefix)) if max(p) < n_original and used.isdisjoint(p)]
    receipt = {"anchor_candidates": choices, "accepted": False}
    if not choices:
        return receipt, {}
    assert choices == [(6, 7)]
    anchor, = choices
    p, q = pivot, pivot+1
    private = prefix
    for move in ((anchor, p, True), ((anchor[0], p), q, True)):
        private = add(private, move)
        fault = faithful(private)
        if fault:
            receipt["failure"] = ["sponsor", move, fault]
            return receipt, {}
    ends = {}
    receipt["arms"] = {}
    for label, pick in (("true", marked), ("fresh", ((p, q), marked[1], False))):
        test = private
        real = prefix
        for index, move in enumerate((pick, *tail)):
            test = add(test, move)
            if index or label == "true":
                real = add(real, move)
            lift_equal(real, test, pivot)
            fault = faithful(test)
            if fault:
                receipt["arms"][label] = {"failed_step": index, "row_and_word": fault}
                break
        else:
            receipt["arms"][label] = {"all_prefixes_faithful": True, "exact_real_projection": True,
                                      "chronological_relabeling_fixing_originals": chronological_names(test, n_original)}
            ends[label] = test
    receipt["accepted"] = len(ends) == 2
    return receipt, ends


def experiment(base):
    n = max(max(t) for t in base) + 1
    a, b, o = n, n+1, n+2
    upper = (((2, 4), a, True), ((3, 5), b, True), ((4, a), o, True), ((a, o), b, False))
    axes = (0, 1, 4, 5, o)
    signed, products = signed_case(base, upper, axes)
    comparisons = {}
    for label, drop in (("intact", None), ("lower_012", 0), ("lower_013", 1)):
        start = tuple(t for i, t in enumerate(base) if i != drop)
        prefix = start
        for move in upper[:-1]:
            prefix = add(prefix, move)
        comparisons[label + "_closing"], _ = fork(prefix, upper[-1], (), axes, n, n+3)
        if drop is None:
            continue
        marked = ((0, 1), 2+drop, False)
        comparisons[label + "_earlier"], endpoints = fork(start, marked, upper, axes, n, n+3)
        for arm, endpoint in endpoints.items():
            comparisons[label + "_nested_after_" + arm], _ = fork(endpoint[:-1], upper[-1], (), axes, n, n+5)
    all_paid = len(comparisons) == 9 and all(c["accepted"] for c in comparisons.values())
    return {"lower": base, "ordered_labeled_path_probability_written_then_double": rough_source(base),
            "upper_offers": upper, "axes": axes, "signed": signed, "fixed_original": products,
            "paid": comparisons, "all_nine_paid_forks": all_paid}


def mixed_public_control():
    rows = ((0,1,2), (0,1,3), (0,2,4), (0,3,4))
    source = Words(rows[:1])
    for row in rows[1:]:
        assert row in source.menu(True)
        source.add(row)
    assert faithful(rows) is None
    axes = (1,2,4,3)
    allowed = projection(rows, axes)
    missing = sorted({"".join(map(str,w)) for w in product(range(2), repeat=4)} - allowed)
    assert missing == ["0011", "0110", "1001", "1100"]
    assert "0111" in allowed and "0110" not in allowed
    for dropped in (1,2):
        cut = rows[:dropped] + rows[dropped+1:]
        assert faithful(cut) is None and "0110" in projection(cut, axes)
        assert {(1,2),(3,4)} <= available_pairs(cut)
    return {"lower": rows, "axes": axes, "forbidden_intact": missing,
            "minus_word": "0110", "plus_word": "0111", "separately_restoring_lower_rows": [rows[1],rows[2]]}


if __name__ == "__main__":
    print(json.dumps({"bare": experiment(CORE), "extended": experiment(EXTENDED),
                      "mixed_public_control": mixed_public_control()}, indent=2))
