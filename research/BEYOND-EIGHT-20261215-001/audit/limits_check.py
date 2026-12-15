"""Direct projection of all written primitives, followed by literal word tests."""

import argparse
from fractions import Fraction
from itertools import combinations
from time import perf_counter


def projected(seed, steps):
    size, missing_weights = seed
    live = list(range(1, size+1))
    first = size + 1
    clauses = [(live[:], missing_weights)]
    hidden = []
    for (x,y), arity, weights in steps:
        assert x != y and x in live and y in live
        issuing = list(range(first, first+arity-2))
        live = [n for n in live if n not in (x,y)] + issuing
        first += arity-2
        hidden.extend((x,y))
        clauses.append(([x,y]+issuing, weights))
    masks = []
    assignments = 1 << len(hidden)
    for cohort, weights in clauses:
        external = sum(1 << k for k,x in enumerate(live) if x in cohort)
        removed = sum(1 << k for k,x in enumerate(hidden) if x in cohort)
        fibres = []
        for count in range(external.bit_count()+1):
            fibres.append(sum(1 << u for u in range(assignments)
                              if count+(u & removed).bit_count() not in weights))
        masks.append((external, fibres))
    missing = set()
    for w in range(1 << len(live)):
        fibre = (1 << assignments)-1
        for external, values in masks:
            fibre &= values[(w & external).bit_count()]
            if not fibre:
                missing.add(w)
                break
    return live, missing


def readings(live, h):
    masks = {(x,y):(1 << i) | (1 << j) for (i,x),(j,y) in combinations(enumerate(live),2)}
    success = {pair:{w for w in h if (w ^ mask) in h} for pair,mask in masks.items()}
    s = {p for p,base in success.items() if base}
    inter = {(p,q) for p,q in combinations(masks,2)
             if any((w ^ masks[p] ^ masks[q]) not in h for w in success[p] & success[q])}
    effects = {}
    for p,mask in masks.items():
        unlike = {w for w in h if (w & mask).bit_count() == 1}
        effects[p] = 2**(len(live)-1)-len(unlike), Fraction(len(unlike-success[p]),len(h))
    return s,inter,effects


def homogeneous(q, second):
    r = q+2
    f = (0,2,q,r)
    step = [((1,2),r,f)]
    live,h = projected((r,f),step)
    s,inter,effects = readings(live,h)
    if q == 4:
        assert all(v[1] == 0 for v in effects.values()) and not inter
        return dict(q=q, missing=len(h),pure_parity=True)
    assert len(h) == 8*q and len(s) == len(effects)
    assert all(((p,q2) in inter) == bool(set(p) & set(q2)) for p,q2 in combinations(effects,2))
    assert effects[3,4] == (2**(2*q-1)-8,0)
    assert effects[3,r+1] == (2**(2*q-1)-4*q,Fraction(q-1,2*q))
    answer = dict(q=q, missing=len(h), offered=len(s), interference=len(inter))
    if second:
        for typ,p in [('within',(3,4)),('cross',(3,r+1))]:
            current, final = projected((r,f),step+[(p,r,f)])
            offered,i,hist = readings(current, final)
            new = current[-q:]
            expected = set(combinations(new,2)) if typ=='cross' else set()
            assert offered == expected
            assert all(((a,b) in i) == (a in expected and b in expected and bool(set(a) & set(b)))
                       for a,b in combinations(hist,2))
            if typ == 'cross':
                assert hist[4,5] == (2**(len(current)-1), 0)
                assert hist[4,r+2] == (2**(len(current)-1)-4*q, Fraction(q,q+1))
            answer[typ] = dict(missing=len(final), offered=len(offered), interference=len(i))
    return answer


def signs():
    save = []
    for parity in (0,1):
        seed = 4,tuple(range(parity,5,2))
        live,h = projected(seed,[((1,2),6,(2,4)),((3,5),6,(2,4))])
        values = readings(live,h)
        assert len(h)==84 and values[2][4,6] == [(88,Fraction(4,21)),(84,Fraction(1,7))][parity]
        save.append(values)
        first = [((1,2),4,(2,))]
        old,rows = projected(seed,first)
        possible = []
        for p in combinations(old,2):
            if projected(seed,first+[(p,4,(2,))])[1]:
                possible.append(p)
        assert possible == ([(3,4)] if parity==0 else [])
        print('initial missing parity',parity,'marked C,d',values[2][4,6],
              'O4 support',possible)
    assert save[0][:2] == save[1][:2]


def rule_choices():
    e4 = 4, (1,3)
    for n, f, count in [(6,(1,3,5),32), (6,(2,4),28)]:
        assert len(projected(e4, [((1,2),n,f)])[1]) == count
    for f, count in [((1,3),6), ((2,),2)]:
        first = [((1,2),4,f)]
        names, _ = projected(e4, first)
        eligible = [p for p in combinations(names,2)
                    if projected(e4, first+[(p,4,e4[1])])[1]]
        assert (5,6) in eligible and len(eligible) == count
        print('E4 first with', f, 'then with E4, menu', eligible)
    for n, marks in [(6,[(1,2),(3,4),(5,6)]), (8,[(1,2)])]:
        f = tuple(range(1,n+1,2))
        steps = [(p,n,f) for p in marks]
        names, h = projected((n,f), steps)
        assert len(names) == 12 and h == {w for w in range(1<<12) if w.bit_count()%2}
        print('even allowed', n, 'at twelve, missing odd words', len(h))


if __name__ == '__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--pilot',action='store_true')
    p.add_argument('--rule-choices',action='store_true')
    args=p.parse_args()
    if args.rule_choices:
        rule_choices()
        raise SystemExit
    start=perf_counter()
    for q in ([5] if args.pilot else [4,5,6,8]):
        print(homogeneous(q,second=q==6))
    if not args.pilot:
        signs()
    print('seconds',round(perf_counter()-start,4))
