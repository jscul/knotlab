"""Verify the certificate without a SAT solver or the producer's functions."""

import argparse
import json
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path


def enumerate_words(p, t, omissions=()):
    incident = [[] for _ in range(p)]
    linked = [[] for _ in range(p)]
    for step in (1, t, 2, 2 * t):
        for x in range(p):
            row = (x, (x + step) % p, (x + 2 * step) % p)
            if (x, step) in omissions:
                for i in row:
                    linked[i].extend(j for j in row if j != i)
                continue
            for i in row:
                incident[i].append(row)

    letters = [-1] * p
    trail = []

    def search(pending):
        start = len(trail)
        try:
            while pending:
                i, value = pending.pop()
                if letters[i] != -1:
                    if letters[i] != value:
                        return
                    continue
                letters[i] = value
                trail.append(i)
                pending.extend((j, value) for j in linked[i])
                for row in incident[i]:
                    values = [letters[k] for k in row]
                    if 0 in values and 1 in values:
                        continue
                    missing = values.count(-1)
                    if missing == 0:
                        return
                    if missing == 1:
                        pending.append((row[values.index(-1)], 1 - value))
            if len(trail) == p:
                yield "".join(str(bit) for bit in letters)
                return
            first = letters.index(-1)
            yield from search([(first, 0)])
            yield from search([(first, 1)])
        finally:
            while len(trail) > start:
                letters[trail.pop()] = -1

    yield from search([(0, 0)])


def counts_and_moments(w, t):
    signs = [1 if letter == "1" else -1 for letter in w]
    p = len(w)
    totals, moments = [], []
    for step in (1, t, 2, 2 * t, 4, 4 * t):
        entries = [(1 + signs[x] * signs[(x + step) % p]) // 2 for x in range(p)]
        totals.append(sum(entries))
        moments.append(sum(x * entry for x, entry in enumerate(entries)) % p)
    return totals, moments[:2]


def check_period(record):
    p, t = record["period"], record["second_step"]
    roster = record["roster_modulo_rotations_and_complement"]
    claimed = set()
    for rep in roster:
        word = rep["word"]
        assert len(word) == p and set(word) == {"0", "1"}
        totals, moments = counts_and_moments(word, t)
        assert totals == rep["counts"] and moments == rep["first_moments"]
        assert (2 * word.count("1") - p) % p != 0
        for j in range(p):
            turned = word[-j:] + word[:-j]
            if turned[0] == "1":
                turned = "".join(str(1 - int(c)) for c in turned)
            claimed.add(turned)
    actual = set(enumerate_words(p, t))
    assert actual == claimed
    assert len(actual) == record["words_modulo_complement"] == p * len(roster)

    if p == 73:
        assert all(entry["counts"][0] == entry["counts"][1] for entry in roster)
        a, b, c = roster[:3]
        u = [a["counts"][i] - c["counts"][i] for i in range(2)]
        v = [b["counts"][i] - a["counts"][i] for i in range(2)]
        ud = [a["first_moments"][i] - c["first_moments"][i] for i in range(2)]
        vd = [b["first_moments"][i] - a["first_moments"][i] for i in range(2)]
        assert u == [6, 6] and v == [0, 0]
        determinant_prime = ud[0]*v[1] + u[0]*vd[1] - ud[1]*v[0] - u[1]*vd[0]
        assert determinant_prime % p == (-24) % p
        rank = 2*p - 1
    else:
        assert p == 61 and len(roster) == 1 and roster[0]["counts"][0] % p != 0
        rank = p - 1
    assert rank == record["rank_of_lower_differences_mod_period"]

    for step in (1, t, 2, 2*t):
        listed = record["single_violated_triple_at_zero"][str(step)]
        histogram = Counter()
        witnesses = {}
        for w in enumerate_words(p, t, {(0, step)}):
            counts, _ = counts_and_moments(w, t)
            d = str(counts[0] - counts[1])
            histogram[d] += 1
            witnesses[d] = min(w, witnesses.get(d, w))
        assert dict(histogram) == listed["difference_counts_with_triple_zero"]
        assert witnesses == listed["one_word_per_difference"]
        assert sum(histogram.values()) > 0
    print(f"{p} names, {2*len(actual)} strict words, contrast rank {rank}, four isolated families")


def check_joint(records):
    expected = {
        (0,1): {}, (0,2): {}, (0,8): {"-10": 1, "0": 9}, (0,1,2): {"-2": 14}
    }
    assert {tuple(row["starts_at_step_two"]) for row in records} == set(expected)
    for row in records:
        starts = tuple(row["starts_at_step_two"])
        histogram = Counter()
        witnesses = {}
        for w in enumerate_words(73,27,{(x,2) for x in starts}):
            counts, _ = counts_and_moments(w,27)
            d = str(counts[0]-counts[1])
            histogram[d] += 1
            witnesses[d] = min(w, witnesses.get(d,w))
        assert histogram == expected[starts] == row["difference_counts_modulo_complement"]
        assert witnesses == row["one_word_per_difference"]
    print("Exact two- and three-triple failure sets verified")


def check_controls(data):
    record = data["unit_cost_control_at_61"]
    w = record["word"]
    assert w == "".join(str(int(20*x % 61 < 26)) for x in range(61))
    costs, _ = counts_and_moments(w, 11)
    assert costs == record["counts"] and sum(costs) == 120
    for name, record in data["controls_at_73"].items():
        w = record["word"]
        counts, _ = counts_and_moments(w, 27)
        assert counts == record["counts"]
        low1, lowt, mid1, midt, high1, hight = counts
        defects = [
            (2*a + b - 73)//2 for a,b in
            ((low1,mid1), (lowt,midt), (mid1,high1), (midt,hight))
        ]
        assert defects == record["violations"]
        if name == "unit_pair_competitor":
            assert w == "".join(str(int(26*x % 73 < 34)) for x in range(73))
            assert sum(counts) == 124 and any(defects)
        else:
            assert name == "several_violations" and defects == [0, 0, 11, 8]
            assert low1 - lowt == -6

    # The single negative triple construction gives positive physical pair costs.
    p, t = 73, 27
    coefficient = {(x,s): Fraction(100) for s in (1,t,2,2*t) for x in range(p)}
    coefficient[0,1] = Fraction(-1,2)
    weights = Counter()
    for (x,s), value in coefficient.items():
        for i,j in ((x,x+s), (x+s,x+2*s), (x,x+2*s)):
            weights[tuple(sorted((i%p,j%p)))] += value
    for x in range(p):
        for s,delta in ((1,1),(t,-1)):
            weights[tuple(sorted((x,(x+s)%p)))] += delta
    assert len(weights) == 438 and min(weights.values()) == 100
    print("Unit-cost competitor, multiple-defect witness and all 438 positive example costs verified")


def check_membership():
    from membership import decide

    def costs(default, gamma, replacements):
        table = {s: [Fraction()] * 73 for s in (1, 27, 2, 54, 4, 108)}
        for d, sign in ((1, 1), (27, -1)):
            for x in range(73):
                table[d][x] += sign * gamma
            for s in (d, 2*d):
                for x in range(73):
                    value = replacements.get((x,s), default)
                    table[s][x] += value
                    table[s][(x+s) % 73] += value
                    table[2*s][x] += value
        return {str(s): [str(a) for a in row] for s, row in table.items()}

    unit = {str(s): [1] * 73 for s in (1, 27, 2, 54, 4, 108)}
    assert decide(unit)["exact"] is False
    baseline = costs(1, 0, {})
    assert decide(baseline)["exact"] is True
    baseline["bias"] = [1] + [0]*72
    assert decide(baseline)["exact"] is False
    for gamma in (-1, 1):
        assert decide(costs(7, gamma, {}))["exact"] is False
        assert decide(costs(8, gamma, {}))["exact"] is True
    assert decide(costs(100, 1, {(0,1): Fraction(-1,2)}))["exact"] is True
    for starts, limit in (((0,8), 5), ((0,1,2), 1)):
        for change, expected in ((-1, False), (0, False), (1, True)):
            same = (limit + Fraction(change, 5)) / len(starts)
            result = decide(costs(100, 1, {(x,2): same for x in starts}))
            assert result["exact"] is expected
    print("Rational membership procedure passed exact boundary, bias and simultaneous-failure controls")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("certificate", nargs="?", default=str(Path(__file__).with_name("certificate.json")))
    parser.add_argument("--membership", action="store_true", help="also exercise the general weight procedure with Z3")
    args = parser.parse_args()
    data = json.load(sys.stdin) if args.certificate == "-" else json.loads(Path(args.certificate).read_text())
    assert [(row["period"],row["second_step"]) for row in data["periods"]] == [(61,11),(73,27)]
    for record in data["periods"]:
        check_period(record)
    check_controls(data)
    check_joint(data["simultaneous_violations_at_73"])
    if args.membership:
        check_membership()
