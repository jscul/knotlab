"""Bottom-up count of original retirements under two allowed draw modes."""

from argparse import ArgumentParser
from collections import defaultdict
from itertools import combinations_with_replacement
from math import comb


SCALE = 10**8
STARTS = (((5,), (5,6)), ((5,5), (6,)))


def menus(key, cap):
    originals,helpers = key
    # Each entry describes several equivalent whole groups. Count explicitly
    # between different occurrences, including groups in the same category.
    cats = [(r,True,n) for r,n in sorted({r: originals.count(r) for r in originals}.items())]
    cats += [(r,False,n) for r,n in sorted({r: helpers.count(r) for r in helpers}.items())]

    def successor(changes, new_helper):
        o,h = list(originals),list(helpers)
        for idx,keep_residual in changes:
            r,marked,_ = cats[idx]
            group_list = o if marked else h
            group_list.remove(r)
            if keep_residual and r >= 4:
                group_list.append(r-1)
        if new_helper:
            h.append(6)
        h = sorted(sorted(h,reverse=True)[:cap])
        return tuple(sorted(o)),tuple(h)

    outside,inside = defaultdict(int),defaultdict(int)
    dead_weight = 0
    for i,(r,marked,n) in enumerate(cats):
        outside[successor(((i,True),),True)] += r*n
        if marked:
            dead_weight += n*comb(r,2)
        else:
            inside[successor(((i,False),),False)] += n*comb(r,2)
        if n>=2:
            inside[successor(((i,True),(i,True)),True)] += comb(n,2)*r*r
        for j in range(i):
            s,_,m = cats[j]
            inside[successor(((i,True),(j,True)),True)] += n*m*r*s
    total = sum(r*n for r,_,n in cats)
    assert sum(outside.values()) == total
    assert sum(inside.values()) + dead_weight == comb(total,2)
    return (inside,comb(total,2)),(outside,total)


def solve(cap, horizon, allowed_modes=(0,1), scale=SCALE):
    original_lists = [g for k in (1,2) for g in combinations_with_replacement((3,4,5),k)]
    helper_lists = [g for k in range(cap+1) for g in combinations_with_replacement((3,4,5,6),k)]
    states = [(o,h) for o in original_lists for h in helper_lists]
    index = {state:i for i,state in enumerate(states)}

    def compile_menu(m,d):
        done = sum(w for (o,_),w in m.items() if not o)
        later = [(index[k],w) for k,w in m.items() if k[0]]
        return done*scale,later,d

    table = []
    for state in states:
        row = menus(state,cap)
        table.append(tuple(compile_menu(*row[i]) for i in allowed_modes))

    scores = [0]*len(states)
    for _ in range(horizon):
        scores = [min((immediate+sum(w*scores[i] for i,w in future))//denominator
                      for immediate,future,denominator in steps) for steps in table]
    return tuple(scores[index[o,tuple(sorted(sorted(h,reverse=True)[:cap]))]] for o,h in STARTS),len(states)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("cap",type=int)
    parser.add_argument("horizon",type=int)
    parser.add_argument("--alternative-modes",action="store_true")
    args = parser.parse_args()
    policies = [("adaptive",(0,1))]
    if args.alternative_modes:
        policies.extend([("two kept endpoints",(0,)),("one kept endpoint",(1,))])
    for label,modes in policies:
        result,n = solve(args.cap,args.horizon,modes)
        print(label,"states",n,"values",*result,"scale",SCALE)


if __name__ == "__main__":
    main()
