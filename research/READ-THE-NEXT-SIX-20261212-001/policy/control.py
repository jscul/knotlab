"""Independent literal checks of the shorter choice and a retained rival."""
import argparse
from collections import Counter
from itertools import combinations, product
import json

from check import HERE, physical, seed, trial, pair, test_prediction, read


def joint_pairs(bits, h):
    """Apply all flips by permuting packed binary indicator vectors."""
    size = 1 << bits
    full = (1 << size) - 1
    mask = [(full // ((1 << (1 << i)) + 1)) for i in range(bits)]

    def flip(row, ij):
        for i in ij:
            step = 1 << i
            row = ((row & mask[i]) << step) | ((row >> step) & mask[i])
        return row

    offers = {}
    for ij in combinations(range(bits), 2):
        both = h & flip(h, ij)
        assert both
        offers[ij] = both
    tests = Counter()
    for u, v in combinations(offers, 2):
        if not set(u).intersection(v):
            feasible = bool(offers[u] & flip(offers[u], v))
            tests["both" if feasible else "refused"] += 1
    return dict(tests)


def retained_rival():
    trace = json.loads((HERE / "results.json").read_text())["preference"][0]["trace"]
    earlier = seed()
    for i in range(8):
        earlier = earlier.attempt(trial(tuple(trace[i]["pair"]), i))[0]
    # The 14 live names are discovered before consulting any recorded parent identities.
    offers, candidates, components, sizes, fallback = read(
        earlier.dd, earlier.allowed, {i: i for i in earlier.live})
    block, = [c for c in components if len(c) == 14]
    assert not fallback and sizes == [[2, 6, 6]]
    X, first, second = [trial(tuple(trace[j]["pair"]), j) for j in (8, 9, 10)]
    supplies = set(first.pair + second.pair)
    R = {a for a in block if sum(a in p for p in candidates) == 12}
    groups = [set(g.output) for g in [trial(tuple(trace[j]["pair"]), j) for j in (6, 7)]]
    B, = [g for g in groups if supplies <= g]
    A, = [g for g in groups if g != B]
    assert len(R) == 2 and R | B | A == block
    rival = trial(pair(min(R.difference(X.pair)), min(B - supplies)), 21)
    assert rival.pair in candidates and not set(X.pair).intersection(rival.pair)
    assert test_prediction(earlier, [rival], True)
    assert not test_prediction(earlier, [X, rival], False)
    later = physical.write_all(earlier, [first, second])[0]
    assert set(X.pair + rival.pair) <= later.live
    verdicts = [test_prediction(later, [proposal]) for proposal in [X, rival]]
    assert verdicts == [True, True]
    assert not test_prediction(later, [X, rival], False)
    # Read H on this component by forgetting every outside variable in H, not in the allowed set.
    d = physical.PHYSICAL.Diagram()
    f = d.negate(earlier.dd.copy_to(earlier.allowed, d))
    for name in sorted(earlier.live - block, reverse=True):
        f = d.hide(f, name)
    columns = sorted(R) + sorted(A) + sorted(B)
    table = 0
    for x in range(1 << 14):
        word = [(x >> i) & 1 for i in range(14)]
        a, b = sum(word[2:8]), sum(word[8:])
        expected = (sum(word) % 2 == 0 and 0 < a < 6 and 0 < b < 6
                    and (a % 2 == 0 or b % 2 == 0))
        actual = d.evaluate(f, dict(zip(columns, word)))
        assert actual == expected
        table |= int(actual) << x
    assert table.bit_count() == 5640
    return table, {"candidate": X.pair, "rival": rival.pair,
                   "preparation": [first.pair, second.pair], "survivors": sorted(B - supplies),
                   "both_inputs_preserved": True, "later_individual": verdicts, "joint": False}


def projection_counts():
    result = {}
    source = HERE.parents[1] / "CHOICE-FROM-CHOICE-20261212-001" / "exterior" / "results.json"
    for case in json.loads(source.read_text()):
        h = set(case["words_missing_at_setting"])
        pooled = h | {"".join(str(1-int(i)) for i in w) for w in h}
        def count(names, words):
            return len({tuple(w[i] for i in names) for w in words})
        pairs = list(combinations(range(6), 2))
        detected = [p for p in pairs if count(p, h) != 4]
        assert detected == [(0,1), (2,3), (4,5)]
        assert all(count(p, pooled) == 4 for p in pairs)
        triples = [count(subset, h) for subset in product(*detected)]
        assert set(triples) == {7 + case["entrance"]}
        result[len(h)] = {"pairs_one_based": [[i+1, j+1] for i,j in detected],
                           "pooled_two_letter_sizes": [4], "across_triples": triples}
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    table, control = retained_rival()
    out = {"retained_rival": control, "conditional": projection_counts()}
    if not args.pilot:
        out["all_14_disjoint_pairs"] = joint_pairs(14, table)
        assert out["all_14_disjoint_pairs"] == {"both": 2211, "refused": 792}
    print(json.dumps(out, indent=2))
