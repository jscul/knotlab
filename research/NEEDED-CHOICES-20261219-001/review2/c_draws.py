"""Exact two-draw event on the eleven-six matched cut. No marked names enter the event."""

from collections import Counter
from fractions import Fraction
from functools import cache
from itertools import combinations, combinations_with_replacement, product
from math import comb
from pathlib import Path
import argparse
import json
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parents[1] / "referee"))
from check_matched import build, sums


@cache
def local(across, positions):
    table = build(across)
    # Among the four previous words the marked letters receive an even set of flips.
    # A marked letter from another unit has a zero local effect.
    positions = list(positions) + [None]*(3-len(positions))
    keeps = table.good
    for a, b in combinations(positions,2):
        shifted = table.good
        for g in (a,b):
            if g is not None:
                shifted = table.flip(g,1,shifted)
        keeps &= shifted
    return tuple(s for s in (0,1) if table.by_source[s] & keeps)


def available(flags, triple):
    touched = {}
    for i,g in triple:
        touched.setdefault(i,[]).append(g)
    options = [local(flags[i],tuple(sorted(gs))) for i,gs in touched.items()]
    if any(not v for v in options):
        return False
    if len(touched) < len(flags):
        return True  # Any untouched unit can set either original sign.
    return 1 in sums(options)


def first_degrees(flags):
    k = len(flags)
    n_groups = len(build(True).labels)
    groups = tuple(product(range(k),range(n_groups)))
    degrees = {}
    for a,b in combinations_with_replacement(groups,2):
        degree = 5
        for c in groups:
            if available(flags,(a,b,c)):
                degree += 6-int(c==a)-int(c==b)
        degrees[a,b] = degree
    return degrees


def chance(flags, degrees):
    k = len(flags)
    n_main, n_out = 66*k,6*(k-2)
    n = n_main+n_out
    costs = Counter()
    for (a,b),degree in degrees.items():
        costs[degree] += comb(6,2) if a==b else 36
    assert sum(costs.values()) == comb(n_main,2)
    p = sum(Fraction(m*2,n*(n_main-1))*Fraction(30,(n+4)*degree)
            for degree,m in costs.items())
    # A first payment inside any separate even six leaves a complete ten.
    p += Fraction(n_out,n)*Fraction(30,9*(n+4))
    return p, dict(sorted(costs.items()))


def partition_only(k):
    # A permanent part retains its two payers' six fresh names in that part.
    main = 66*k
    outside = 6*(k-2)
    n = main+outside
    return Fraction(main,n)*Fraction(30,(n+4)*(main+3)) + Fraction(outside,n)*Fraction(30,(n+4)*9)


def literal_control():
    # Use the two uniform pair types immediately after the first seed birth.
    # Build the new 16-letter table in full by existentially testing allowed fillings.
    def primitive(w):
        return w.bit_count()%2 or w in (0,255)
    old = {u+64*v for u,v in product(range(64),repeat=2)
           if not any(primitive(4*u+p) and primitive(4*v+p) for p in range(4))}
    reports = []
    for a,b in ((0,1),(0,6)):
        survivors = [i for i in range(12) if i not in (a,b)]
        new = set()
        for ext in range(1<<10):
            base = sum(((ext>>j)&1)<<i for j,i in enumerate(survivors))
            old_allowed = [p for p in range(4)
                           if base+((p&1)<<a)+((p>>1)<<b) not in old]
            for y in range(64):
                if not any(primitive(4*y+p) for p in old_allowed):
                    new.add(y+(ext<<6))
        degree = sum(any((w^1^(1<<j)) in new for w in new) for j in range(1,16))
        predicted = 5
        for h in survivors:
            masks = ((1<<a)^(1<<b),(1<<b)^(1<<h),(1<<a)^(1<<h))
            predicted += any(all((w^m) in old for m in masks) for w in old)
        assert degree==predicted
        eligible = [any(any((w^(1<<i)^(1<<j)) in new for w in new)
                        for j in range(16) if i!=j) for i in range(16)]
        assert all(eligible)
        reports.append({"initial_pair":[a,b], "fresh_degree":degree,"eligible":sum(eligible)})
    return reports


def solve(pilot):
    result = {}
    sizes = (2,) if pilot else (2,4,6)
    p_group = build(True).labels.index("A0")
    q_group = build(True).labels.index("A1")
    for k in sizes:
        facts = {}
        previous = None
        for count in range(k):
            flags = (False,)*count+(True,)*(k-count)
            degrees = first_degrees(flags)
            value,hist = chance(flags,degrees)
            facts[str(count)]={"chance":str(value), "decimal":float(value),
                               "new_name_degrees_after_main_first":hist}
            if previous:
                prior_flags,prior,prob = previous
                assert prob > value
                assert all(prior[pair]<=degrees[pair] for pair in prior)
                first = ((count-1,p_group),(k-1,p_group))
                witness = (*first,(count-1,q_group))
                assert degrees[first] > prior[first]
                assert available(flags,witness) and not available(prior_flags,witness)
                facts[str(count)]["witness_degrees_before_after"] = [prior[first],degrees[first]]
            previous=(flags,degrees,value)
        perm = (True,False)+(True,)*(k-2)
        if k>=4:
            assert chance(perm,first_degrees(perm))[0]==Fraction(facts["1"]["chance"])
        facts["partition_only"] = str(partition_only(k))
        result[str(k)] = facts
    if not pilot:
        result["literal_sixteen_letter_controls"] = literal_control()
    return result


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot",action="store_true")
    args=parser.parse_args()
    start=time.perf_counter()
    data=solve(args.pilot)
    data["seconds"]=round(time.perf_counter()-start,4)
    print(json.dumps(data,indent=2))
