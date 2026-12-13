"""Compare integer transfers with the original conjoin-and-forget rule and all its rows."""
import argparse
from itertools import combinations
from math import comb
from pathlib import Path
import sys,json
from collections import defaultdict
from random import Random

from trees import measure, legal, fraction, birth, tree_code, SEED
from census import named
from partition import compress, row_keys
HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1] / "READ-THE-NEXT-SIX-20261212-001" / "policy"))
from check import seed, trial


def physical(steps):
    state = seed()
    for n,pair in enumerate(steps):
        state,info = state.attempt(trial(pair,n))
        assert state, info
    return state


def direct(state,p,q):
    d = state.dd
    missing = d.negate(state.allowed)
    fixed = [d.fix(d.fix(missing,q,b),p,a) for a in range(2) for b in range(2)]
    a,b,c,e = fixed
    remaining = state.live-{p,q}
    def count(node):
        return d.count(node, remaining)
    den = d.count(missing,state.live)
    mismatch = count(b)+count(c)
    A = count(d.both(b,c))
    B = count(d.both(a,e))
    return den,(fraction(mismatch-2*A,den),fraction(mismatch,den),fraction(B,den)),bool(A+B)


def test(s,tape):
    real = physical(named(tape))
    expected,mass = measure(s)
    pool = [[i for i in g if i in real.live] for g in real.roster]
    assert s[0]==tuple(map(len,pool))
    passed = 0
    for (i,j),label in expected.items():
        den,got,action = direct(real,pool[i][0],pool[j][int(i==j)])
        assert (den,got,action)==(mass,label,legal(label)), (s,tape,label,got)
        passed += 1
    return passed


def expand(front):
    result = {}
    for s,tape in front.values():
        values,_ = measure(s)
        for p,value in values.items():
            if legal(value):
                t = birth(s,*p)
                result.setdefault(tree_code(t),(t,tape+(p,)))
    return result


def cases(pilot):
    front = {tree_code(SEED):(SEED,())}
    receipts = []
    for n in range(5 if pilot else 8):
        selected = list(front.values())
        if n>5:
            # Keep every apparent collision of the row keys, plus 32 fixed extra inputs.
            keys = defaultdict(list)
            for s,tape in selected:
                values,m = measure(s)
                groups,table = compress(s,values)
                keys[tuple(sorted(row_keys(table)))].append((s,tape))
            tied = [item for group in keys.values() if len(group)>1 for item in group]
            additional = [item for group in keys.values() if len(group)==1 for item in group]
            selected = tied+Random(1009+n).sample(additional,32)
        checked = sum(test(s,tape) for s,tape in selected)
        receipts.append(dict(births=n,available=len(front),tested=len(selected),pair_types=checked))
        if n<(4 if pilot else 7):
            front = expand(front)
    return receipts


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot",action="store_true")
    print(json.dumps(cases(parser.parse_args().pilot),indent=2))
