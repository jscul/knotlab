"""Find and verify a legally grown stage with a law implied after its birth."""
import argparse
from itertools import combinations, product
import json
from pathlib import Path
from time import perf_counter

from pysat.solvers import Solver

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out"


def redundant(laws):
    n = 1 + max(max(t) for t in laws)
    selectors = [n+i+1 for i in range(len(laws))]
    clauses = [[-s, *(sign*(v+1) for v in t)] for s,t in zip(selectors, laws) for sign in (-1,1)]
    with Solver(bootstrap_with=clauses) as check:
        return [i for i,t in enumerate(laws)
                if not check.solve(assumptions=selectors[:i] + selectors[i+1:] + [-(v+1) for v in t])]


def registered_truth(laws):
    """Test every local word, modulo global complement, independently of the recorded gate."""
    held = sorted(set().union(*map(set, laws)))
    clauses = [[sign*(x+1) for x in t] for t in laws for sign in (-1,1)]
    with Solver(bootstrap_with=clauses) as s:
        for k in (1,2,3):
            for t in combinations(held, k):
                for other in product((-1,1), repeat=k-1):
                    w = (1, *other)
                    possible = s.solve(assumptions=[sign*(x+1) for sign,x in zip(w,t)])
                    if possible != (t not in laws or len(set(w)) != 1):
                        return False
    return True


def scan(rows):
    found = []
    for file in sorted(OUT.glob("rates_b*.json"), reverse=True):
        for r in json.loads(file.read_text())[:rows]:
            seq = list(map(tuple,r["final stage"]))
            if not redundant(seq):
                continue
            low, high = 0, len(seq)
            while high-low > 1:
                mid = (low+high)//2
                if redundant(seq[:mid]):
                    high = mid
                else:
                    low = mid
            found.append((high,tuple(seq[:high]),r["b"],r["run"]))
    if found:
        return min(found)


def check(laws):
    laws = list(map(tuple,laws))
    pairs = set()
    rows = []
    for j,t in enumerate(laws,1):
        old = pairs.intersection(combinations(t,2))
        assert j == 1 or old
        assert t not in laws[:j-1]
        pairs.update(combinations(t,2))
        faith = registered_truth(laws[:j])
        rows.append({"prefix":j, "shared_pairs":sorted(old), "faithful":faith,
                     "implied_after_deletion_zero_based":redundant(laws[:j])})
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--pilot",action="store_true")
    args = ap.parse_args()
    start = perf_counter()
    found = scan(1 if args.pilot else 100)
    print("Archive search seconds",round(perf_counter()-start,3),"found",bool(found))
    if found:
        length, seq, bias, run = found
        rows = check(list(seq))
        assert all(r["faithful"] for r in rows) and rows[-1]["implied_after_deletion_zero_based"]
        if not args.pilot:
            (HERE/"dependence_counts.json").write_text(json.dumps(
                {"source":{"b":bias,"run":run,"knots":length},"order":seq,"checks":rows},indent=2)+"\n")
        print("Verified witness",length, "knots, bias",bias,"run",run)


if __name__ == "__main__":
    main()
