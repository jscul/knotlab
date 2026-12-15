"""Compare whole primitive Boolean relations after swapping the two entire issued sixes."""

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
import gc
import json
from pathlib import Path
import sys

from odds import (RESEARCH, RESERVE, STEMS, closed_arms, factor_birth, loss, offered,
                  ordinary_older, pay, rename, seed_part, where)

sys.path.insert(0, str(RESEARCH / "SELF-ORGANIZE-20261214-001/referee-R1"))
from literal_histories import Diagram


def append(diagram, root, row, change):
    a,b = change(row.x), change(row.y)
    fresh = tuple(change(n) for n in row.fresh)
    joint = diagram.and_(root, diagram.primitive((a,b,*fresh)))
    return diagram.exists(joint, {a,b})


def witness():
    base, _ = closed_arms("01")
    ans = {}
    for j, stem in enumerate(STEMS):
        start = pay(pay(base,stem[0]),stem[1])
        watch = (6, 25 if j == 0 else 19)
        for p in ((60,64),(35,41),(35,36)):
            if offered(start,p) != "yes":
                continue
            one = pay(start,p)
            line = {"first_divides": loss(start,one,p[0]), "watch_before": offered(one,watch),
                    "six_and_37_before": offered(one,(6,37))}
            for pair in ((82,93),(27,82)):
                if offered(one,pair) == "yes":
                    two = pay(one,pair)
                    line[str(pair)] = {"divides": loss(one,two,pair[0]), "watch_after": offered(two, watch),
                                       "six_and_37_after": offered(two,(6,37)),
                                       "weight": str(Fraction(2,68*(len(where(one,pair[0]))-1)))}
            ans[str((j,p))] = line
    return ans


def check(limit):
    data=json.loads((Path(__file__).parent/"odds.json").read_text())
    base,_ = closed_arms("01")
    counts, ordinary_counts, checked, max_nodes = Counter(), Counter(), 0, 0
    for row in data["classes"]:
        for j,stem in enumerate(STEMS):
            chosen = [r for r in row["partner_rows"] if r[j+2][1] or r[j+2][2]]
            if not chosen:
                continue
            start = pay(pay(base,stem[0]),stem[1])
            one = pay(start,tuple(row["left" if j==0 else "right"]))
            factors = [seed_part()]
            for birth in one:
                factors = factor_birth(factors, (birth.x,birth.y), birth.fresh)
            by_spare = defaultdict(list)
            for r in chosen:
                z = r[0] if j == 0 else rename(r[0])
                _,fixed,ordinary,_,_ = r[j+2]
                choices = [tuple(sorted(g)) for g in ordinary_older(factors,z) if z not in g and
                           not loss(one,pay(one,(g[0],z)),z)]
                assert bool(choices) == ordinary
                if fixed:
                    assert tuple(sorted(RESERVE)) in choices
                dest = tuple(sorted(RESERVE)) if fixed else min(choices)
                by_spare[dest].append((z, fixed, ordinary))
            for dest, targets in by_spare.items():
                gc.collect()
                diagram = Diagram()
                seed = diagram.primitive(range(1,9))
                same, reflected = seed, seed
                swap = {n:m for x,y in zip(dest,range(99,105)) for n,m in ((x,y),(y,x))}
                permute = lambda n: swap.get(n,n)
                for birth in one:
                    same = append(diagram,same,birth,lambda n:n)
                    reflected = append(diagram,reflected,birth,permute)
                for z,fixed,ordinary in targets:
                    two=pay(one,(93,z))
                    a=append(diagram,same,two[-1],lambda n:n)
                    b=append(diagram,reflected,two[-1],permute)
                    assert a==b, (j,row,z,dest)
                    checked+=1
                    counts[j]+=int(fixed)
                    ordinary_counts[j]+=int(ordinary)
                    max_nodes=max(max_nodes,len(diagram.nodes))
                    if limit is not None and checked>=limit:
                        return {"pilot":True,"checked":checked,"max_nodes":max_nodes}
    return {"all_strict_classes_completely_equal_under_exchange":dict(counts),"max_nodes_in_one_arena":max_nodes,
            "all_ordinary_comparison_classes_equal_under_exchange_with_a_spare":dict(ordinary_counts),
            "named_rival_controls":witness()}


if __name__ == "__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--limit",type=int)
    print(json.dumps(check(p.parse_args().limit),indent=2))
