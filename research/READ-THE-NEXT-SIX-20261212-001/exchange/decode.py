"""Can the comparison matrix alone recover the Boolean function on the named inputs?"""
import argparse
from fractions import Fraction
import json
from pathlib import Path
from random import Random
import sys

from gram import TYPES

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "policy"))
# 'check' also exists in the exchange directory. The policy directory comes first.
from check import components, physical, seed, trial

CERT = json.loads((HERE / "gram.json").read_text())
BY_SIZES = {tuple(sizes): (kind, bit) for kind, sizes, bit in TYPES}
assert len(BY_SIZES) == len(TYPES) == 11


def matrix(state):
    """Collect row disagreements, reusing rows related by a transposition."""
    d = physical.PHYSICAL.Diagram()
    h = d.negate(state.dd.copy_to(state.allowed, d))
    m = d.count(h, state.live)
    groups = []
    def rows(i,j):
        a,b = sorted((i,j))
        return d.fix(d.fix(h,b,1),a,0), d.fix(d.fix(h,b,0),a,1)
    for x in sorted(state.live):
        for group in groups:
            r,s = rows(x,group[0])
            if r == s:
                group.append(x)
                break
        else:
            groups.append([x])
    table = {i:{} for i in state.live}
    for k, a in enumerate(groups):
        for j in range(k+1):
            b = groups[j]
            if j == k:
                value = Fraction()
            else:
                r,s = rows(a[0], b[0])
                diff = d.both(d.either(r,s), d.negate(d.both(r,s)))
                value = Fraction(d.count(diff,state.live - {a[0], b[0]}), m)
            for first in a:
                for second in b:
                    table[first][second] = table[second][first] = value
    return table


def decode(t):
    """Only the matrix is available. Return the missing-function conditions or abstain."""
    names = set(t)
    blocks = components(names, ((i,j) for i in names for j in names if 2*t[i][j] < 1))
    found = []
    for block in blocks:
        groups = components(block, ((i,j) for i in block for j in block if t[i][j] == 0))
        groups = sorted(groups, key=len)
        key = tuple(map(len, groups))
        if key not in BY_SIZES:
            return None
        kind, parity = BY_SIZES[key]
        witness = CERT[kind]
        for i, a in enumerate(groups):
            for j, b in enumerate(groups):
                target = Fraction(witness["differences"][i][j], witness["missing"])
                if any(t[x][y] != target for x in a for y in b):
                    return None
        if any(2*t[x][y] != 1 for x in block for y in names - block):
            return None
        found.append((kind, groups, parity))
    return found


def exact(state, idmap, result, wrong=False):
    # The arbitrary names are returned to their physical input columns only here.
    d = physical.PHYSICAL.Diagram()
    h = d.negate(state.dd.copy_to(state.allowed, d))
    parts = []
    for k, (kind, groups, parity) in enumerate(result):
        groups = [{idmap[v] for v in g} for g in groups]
        names = set().union(*groups)
        p = d.parity(names, parity ^ (wrong and k == 0))
        for i,g in enumerate(groups):
            if i or kind not in ("twelve", "fourteen"):
                p = d.both(p, d.weight(g, range(1,len(g))))
        if kind == "fourteen":
            p = d.both(p, d.either(d.parity(groups[1],0), d.parity(groups[2],0)))
        parts.append(p)
    return d.all(parts) == h


def run(row, strict, limit=None):
    s = seed()
    rng = Random(20261212)
    receipts = []
    for n in range(1+len(row["trace"])):
        if limit is not None and n > limit:
            break
        t = matrix(s)
        keys = rng.sample(range(1000000), len(t))
        perm = dict(zip(sorted(t),keys))
        labels = {v:k for k,v in perm.items()}
        anon = {perm[i]: {perm[j]:t[i][j] for j in t} for i in sorted(t, key=perm.get)}
        result = decode(anon)
        receipt = {"births": n, "outcome":"unknown"}
        if result is not None:
            restored = exact(s,labels,result)
            receipt.update(outcome="equal" if restored else "different",
                           factors=sorted(name for name,_,_ in result))
            assert not exact(s,labels,result,wrong=True)
        if strict:
            assert receipt["outcome"] == "equal", (n, receipt)
        receipts.append(receipt)
        if n < len(row["trace"]):
            s, detail = s.attempt(trial(tuple(row["trace"][n]["pair"]),n))
            assert s is not None, detail
    return {"tie_rule_or_seed":row["tie_rule_or_seed"],"readings":receipts}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    trajectories = json.loads((HERE.parent / "policy" / "results.json").read_text())
    if args.pilot:
        result = run(trajectories["preference"][0], True, limit=10)
    else:
        result = {group:[run(record,group=="preference") for record in rows]
                  for group, rows in trajectories.items()}
    print(json.dumps(result,indent=2))
