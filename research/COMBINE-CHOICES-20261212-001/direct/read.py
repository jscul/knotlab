"""Recover pending sources at comparison boundaries from a single Boolean function."""

import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("make_comparison", HERE.parent / "direct_replay/check.py")
play = importlib.util.module_from_spec(spec)
spec.loader.exec_module(play)
R = play.R
reader = R.FIRST.READER
sys.setrecursionlimit(10000)


def support(d, root):
    return tuple(sorted({d.nodes[v][0] for v in d.reachable(root)}))


def product_factors(d, root):
    """Pull the common disjoint factors of a node's two cofactors past its variable."""
    assert root
    split = {1: frozenset()}
    for v in d.reachable(root):
        x, l, h = d.nodes[v]
        if not l or not h:
            literal = d.node(x, int(bool(l)), int(bool(h)))
            split[v] = split[l or h] | {literal}
            continue
        left, right = split[l], split[h]
        common = left & right
        if common:
            def rest(side):
                return d.all(sorted(side-common, key=lambda u: -d.nodes[u][0]))
            v1 = d.node(x, rest(left), rest(right))
        else:
            v1 = v
        split[v] = common | {v1}
    result = {support(d, v): v for v in split[root]}
    assert sum(map(len, result)) == len(support(d, root)) == len(set().union(*result))
    assert d.all([result[g] for g in sorted(result, reverse=True)]) == root
    return result


def unmask(d, h, main, bound):
    """Try projecting a single letter. Certify the answer without a supplied spare."""
    parity = d.parity(main, 0)
    p = parity if d.both(h, parity) else d.negate(parity)
    assert d.both(h, p) == h
    for candidate in main:
        trial = d.hide(h, candidate)
        factors = product_factors(d, trial)
        q = sum(len(g) == 6 and v == d.weight(g, range(1, 6)) for g, v in factors.items())
        if q*5 > bound >= max(map(len, factors)) and d.both(trial, p) == h:
            return factors, q, len(main) - sum(map(len, factors))
    raise ValueError("No certified lifting")


def cut_number(n):
    """Physical comparison count from the present width at or within a comparison."""
    def public(k):
        return k - max(0, (k-1)//3)
    k = 1
    while True:
        j = public(k)
        names = 40 + 4*(33*k - 2*public(k-1) + 2*j*j + 9*j)
        if names >= n:
            return k
        k += 1


def read(d, missing):
    components = product_factors(d, missing)
    main = max(components, key=len)
    factors, q, free = unmask(d, components[main], main, 8*cut_number(len(support(d, missing)))+22)
    roles = []
    for detached, parts in ((False, factors), (True, components)):
        for group, root in parts.items():
            if group == main or len(group) < 20:
                continue
            classes = sorted(reader.exchange_classes(d, root, group), key=len)
            sizes = list(map(len, classes))
            if detached:
                depth = (len(group)-6)//4
                assert sizes == [4]*depth+[6]
            else:
                depth = (len(group)-4)//4
                if sizes != [2]+[4]*(depth-1)+[6]:
                    # The two new groups have an extra root of 3 or 4 at public cuts.
                    assert sizes[0] in (3, 4)
                    continue
            assert depth >= 4
            roles.append(dict(depth=depth, report=depth//2-1, side=depth%2, separated=detached,
                              width=len(group), terminal=list(classes[-1])))
    return dict(ordinary_sixes=q, free=free, roles=sorted(roles, key=lambda r: r["depth"]))


def snapshot(state, records, answers):
    # Only this call sees the Boolean function. Compare the original replay identities afterward.
    out = read(*R.missing_diagram(state))
    found = {r["depth"]: r for r in out["roles"]}
    for j in range(1, len(records)):
        for b in (0, 1):
            if len(answers) >= 2*j+2 and b == answers[j-1]:
                continue
            rec = found.pop(2*j+2+b)
            assert rec["terminal"] == list(records[j-1][b].tip)
            assert rec["separated"] == (b != answers[j-1])
    assert not found
    return dict(names=len(state.live), **out)


def history(word):
    state, resources, _ = play.P.opening(0)
    records, answers, rows = [], [], []
    prev = None
    a = 0
    for k, raw in enumerate(word, 1):
        b = int(raw)
        state, resources, bank, _ = play.comparison(state, resources, k, a, b, k if k <= 3 else None,
                                                   prebuilt=prev)
        a ^= b
        prev = bank
        if bank:
            records.append(bank)
            answers.append(a)
        if k >= 2:
            rows.append(snapshot(state, records, answers) if bank else
                        snapshot(state, [*records, None], answers))
    if len(word) == 4:
        plan = play.plan_for(resources, 5)
        prepared, _ = play.P.consecutive(state, (*plan.pre, plan.marker))
        assert len(prepared.live) == 776
        rows.append(snapshot(prepared, [*records, None], answers))
        state, resources, bank, _ = play.comparison(state, resources, 5, a, answers[0], 4, delayed=records[0])
        rows.append(snapshot(state, [*records, bank], [*answers, a ^ answers[0]]))
    return dict(word=word, cuts=rows)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--pilot", action="store_true")
    args = p.parse_args()
    print(json.dumps([history(x) for x in (["11"] if args.pilot else ["1100", "0110"])], indent=2))
