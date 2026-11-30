"""Exact seven-law one-layer control for six consecutive fresh co-knotted-pair proposals."""
import argparse
from collections import Counter
from functools import cache
from fractions import Fraction
from itertools import combinations
import json
from math import prod
from random import Random
from time import perf_counter

from growth_other import HERE, SUPPORTS, BAD_WORDS, raw_faithful
from growth_reach import co_proposal, fraction

MASK = {e:sum(1 << j for j, w in enumerate(BAD_WORDS) if len({(w >> v) & 1 for v in e})==1)
        for e in SUPPORTS}
ALL = (1 << len(BAD_WORDS))-1


@cache
def outcome(ordered):
    used = 0
    for row in ordered:
        used |= MASK[row]
    if used != ALL:
        return "equal words allowed"
    for j in range(7):
        others = 0
        for i, row in enumerate(ordered):
            if i != j:
                others |= MASK[row]
        if others == ALL:
            return "top has a dispensable law"
    # Group-constant states supply every unequal word on every listed
    # triple. Every same-group fixing of up to three places extends by
    # assigning different constants to the other two groups when needed.
    if raw_faithful(ordered, 9):
        return "unlisted constrained triple"
    return "strict, faithful, every law needed"


def classify(knots, colors):
    if any(colors.count(j) != 3 for j in range(3)):
        return "cannot partition into three strict blocks"
    permutation = {v:3*c + a for c in range(3) for a,v in enumerate(
        i for i, val in enumerate(colors) if val==c)}
    return outcome(tuple(sorted(tuple(sorted(permutation[x] for x in e)) for e in knots)))


def check_first_draws(seed):
    rng = Random(20261115+seed)
    knots = [(0,1,2)]
    colors = [0,1,2]
    for _ in range(6):
        e = co_proposal(rng,knots,0.3)
        if e[-1] != len(colors):
            return None
        colors.append(3-colors[e[0]]-colors[e[1]])
        knots.append(e)
    if classify(knots,colors) == "strict, faithful, every law needed":
        return dict(seed=seed, bias="3/10", knots=knots,
                    blocks=[[i for i,c in enumerate(colors) if c==j] for j in range(3)])
    return None


def run(pilot):
    stats = Counter()
    def branch(knots, colors, pairs):
        if len(knots) == 7:
            stats[classify(knots,colors)] += 1
            return
        if len(knots) == 2 and pilot:
            pool = pairs[:1]
        else:
            pool = pairs
        for x,y in pool:
            z = len(colors)
            assert colors[x] != colors[y]
            branch(knots+[(x,y,z)], colors+[3-colors[x]-colors[y]], pairs+[(x,z),(y,z)])
    branch([(0,1,2)], [0,1,2], list(combinations(range(3),2)))
    good = stats["strict, faithful, every law needed"]
    chances = {str(b): fraction(Fraction(good, prod(range(3,14,2))) * (1-b)**5)
               for b in [Fraction(3,10),Fraction(6,10),Fraction(9,10)]} if not pilot else {}
    if not pilot:
        assert sum(stats.values()) == prod(range(3,14,2))
    return dict(fresh_histories=sum(stats.values()), outcomes=dict(stats), actual_first_six_proposals=chances,
                first_seed_in_prefix=next((r for i in range(81) if (r:=check_first_draws(i))),None))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--pilot",action="store_true")
    args = p.parse_args()
    t = perf_counter()
    out = run(args.pilot)
    out["seconds"] = perf_counter()-t
    path = HERE / ("growth_founder_pilot.json" if args.pilot else "growth_founder.json")
    path.write_text(json.dumps(out, indent=2)+"\n")
    print(out)
