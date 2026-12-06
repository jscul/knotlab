"""Literal feasibility and exact existential projection of small fixed NAE rosters."""

from functools import lru_cache
from itertools import combinations, product

from pysat.solvers import Cadical195


def formula(knots):
    return [tuple(s*(n+1) for n in row) for row in knots for s in (1,-1)]


def witness(knots, pins):
    with Cadical195(bootstrap_with=formula(knots)) as b:
        values=[(k+1)*(1 if int(v) else -1) for k,v in pins]
        if not b.solve(assumptions=values):
            return None
        assigned={x-1 for x in b.get_model() if x>0}
        assert all(0<sum(n in assigned for n in row)<3 for row in knots)
        assert all((n in assigned)==bool(v) for n,v in pins)
        return sorted(assigned)


def table(rows,axes):
    with Cadical195(bootstrap_with=formula(rows)) as b:
        return [cs for cs in product((0,1),repeat=len(axes)) if b.solve(assumptions=[
            (n+1)*(1 if v else -1) for n,v in zip(axes,cs,strict=True)])]


def faithful(rows):
    distinct=sorted(set(n for row in rows for n in row))
    written=set(tuple(sorted(r)) for r in rows)
    for spec in combinations(distinct,3):
        allowed=set(table(rows,spec)); expected=set(product((0,1),repeat=3))
        if spec in written:
            expected-= {(0,0,0),(1,1,1)}
        if allowed!=expected:
            return False, (spec,sorted(expected-allowed))
    return True,None


def subsume(clauses):
    result=[]
    for c in sorted(set(clauses),key=lambda a:(len(a),sorted(a))):
        if not any(d<=c for d in result):
            result.append(c)
    return set(result)


@lru_cache(maxsize=4096)
def project(rows, known):
    """Eliminate all hidden names; return an original forbidden partial word or proof of fullness."""
    formula0={frozenset(k) for k in formula(rows)}
    mixed=formula0
    obs={k+1 for k in known}
    remaining={abs(v) for c in formula0 for v in c}-obs
    steps=[]
    def unmeasured_frequency(q):
        return sum(q in c for c in mixed)*sum(-q in c for c in mixed),q
    while True:
        visible=[c for c in mixed if all(abs(i) in obs for i in c)]
        if visible:
            c=min(visible,key=lambda a:(len(a),sorted(a)))
            forbidden=tuple(sorted((abs(lit)-1,int(lit<0)) for lit in c))
            assert witness(rows,forbidden) is None
            assert witness(rows,[(v,1-b) for v,b in forbidden]) is None
            return "missing", forbidden, tuple(steps)
        if not remaining:
            assert not mixed
            return "full",(),tuple(steps)
        var=min(remaining,key=unmeasured_frequency)
        remaining.remove(var)
        left=[c-{var} for c in mixed if var in c]
        right=[c-{-var} for c in mixed if -var in c]
        keep=[c for c in mixed if var not in c and -var not in c]
        for p,n in product(left,right):
            joined=p|n
            if not any(-s in joined for s in joined):
                keep.append(joined)
        mixed=subsume(keep)
        steps.append((var-1,len(mixed)))


def two_knot_certificate(rows,known):
    """Exhaust all singleton rows contained in known and two one-hidden rows with disjoint measured pairs."""
    measured=set(known)
    one_hidden=[]
    for i,row in enumerate(rows):
        extras=set(row)-measured
        if not extras:
            return 1,(i,)
        if len(extras)==1:
            h,=extras
            one_hidden.append((i,h,set(row)-{h}))
    for jpos,(j,g,b) in enumerate(one_hidden):
        for i,h,a in one_hidden[:jpos]:
            if h==g and a.isdisjoint(b):
                return 2,(i,j)
    return 0,()
