"""Check the first depth without the rival symmetry, on actual chronological prefixes."""
from itertools import product
from pathlib import Path
import json
import sys
from pysat.solvers import Solver

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'PRODUCT-HELPER-20261211-001'))
from finite.reader import read_knots
from referee.replay import Trace, selected


def formulas(seq):
    return [tuple(sign*i for i in k) for k in seq for sign in (1,-1)]


def seen(root, r, producers):
    pending={root}
    names={root}
    written=set()
    for _ in range(r):
        more=set()
        for signal in pending:
            if signal in written or signal not in producers:
                continue
            c,u,d,a=producers[signal]
            names.update((c,u,d,a))
            more.update((c,u))
            written.add(signal)
        pending=more
    return names,written


def compare_origins(x, p, old, producers, r):
    """Verify an actual permutation of all displayed productions, not just matching sizes."""
    sx,wx=seen(x,r,producers)
    sp,wp=seen(p,r,producers)
    same=old|(sx&sp)
    mapping={s:s for s in same}
    queue=[(x,p)]
    # The two candidate productions share one signal. Below them advances
    # consume the previous and second-previous signal, in that order.
    while queue:
        left,right=queue.pop()
        if left in mapping:
            assert mapping[left]==right
            continue
        assert right not in mapping
        mapping[left]=right
        mapping[right]=left
        assert (left in wx)==(right in wp)
        if left in wx:
            l1,l2,d,a=producers[left]
            r1,r2,f,b=producers[right]
            if left==x:
                common,={l1,l2}&{r1,r2}
                l1,={l1,l2}-{common}
                r1,={r1,r2}-{common}
                l2=r2=common
            queue.extend([(l1,r1),(l2,r2),(d,f),(a,b)])
    assert set(mapping)==sx|sp|old
    assert {mapping[i] for i in sx}==sp
    assert all(mapping[mapping[i]]==i for i in mapping)
    for u in wx|wp:
        c,h,d,a=producers[u]
        v=mapping[u]
        k,j,f,b=producers[v]
        assert {mapping[c],mapping[h]}=={k,j} and mapping[d]==f and mapping[a]==b
    return mapping,sx,sp,wx|wp


def reduced_check(seq,old,names,mask,written,producers,a):
    # Delete displayed writes only for factorization. Include any internal
    # name still used outside them. At T=16 this includes the guide at 4.
    gone={i for u in written for i in (u,producers[u][2])}
    kept=[row for row in seq if row[2] not in gone]
    cross=gone.intersection(i for row in kept for i in row)
    assert cross<=mask
    frontier=sorted((names-old-gone)|cross)
    shared=[u for u in frontier if u not in mask]
    exclusive=[u for u in frontier if u in mask]
    contexts=0
    with Solver(name='glucose4',bootstrap_with=formulas(kept)) as sat:
        for signs in product((-1,1),repeat=len(old)-1):
            oldword=[-a]+[i*s for i,s in zip(sorted(old-{a}),signs,strict=True)]
            for l in product(*[(i,-i) for i in shared]):
                w=oldword+list(l)
                if not sat.solve(assumptions=w):
                    continue
                for assignment in product(*[(i,-i) for i in exclusive]):
                    assert sat.solve(assumptions=[*w,*assignment])
                contexts+=1
    assert contexts>0
    return len(exclusive),contexts,sorted(cross)


def check(core,m,reverse=False,all_prefixes=False):
    t=2**m
    tr=Trace(cyclic=core==5).line(m+1)
    s,j,xt=selected(t)
    pt=('P'+str(s),t,j)
    n=tr.name
    seq=sorted((k for k in tr.raw if max(k)<=n(pt)),key=max)
    if reverse:
        seq=seq[:-4]+seq[-2:]+seq[-4:-2]
    assert [k[2] for k in seq[-4:]]==([n(pt)-1,n(pt),n(xt)-1,n(xt)] if reverse
                                    else [n(xt)-1,n(xt),n(pt)-1,n(pt)])
    # Name order is immaterial. Check the two final blocks in both orders,
    # including their unfinished prefixes.
    for i in range(1 if all_prefixes else len(seq)-4,len(seq)):
        assert frozenset(seq[i][:2]) in read_knots(seq[:i],seed_count=core).pairs
    final=read_knots(seq,seed_count=core)
    assert len(final.assignments)==1
    x,p,h=n(xt),n(pt),n(('H',t,0))
    assert frozenset((h,x)) in final.pairs and frozenset((h,p)) not in final.pairs
    if reverse:
        return dict(T=t,core=core,offers_same_reversed=True)
    a=tr.a
    prod={n(tag):(*b.knots[0],a) for tag,b in tr.birth.items() if n(tag)<=p}
    old={a,n(('H',1,0)),h,n(('H',t//2,0))}
    for z in range(m):
        i=2**z
        e,j,guide=selected(i)
        old.add(n(guide))
        old.update(n(('R'+str(e),i+k,j//i*(i-k))) for k in (1,2) if k<i)
    critical=1+(t//4 if t<32 else t//8)
    k=critical-1
    mapping,sx,sp,written=compare_origins(x,p,old,prod,k)
    result=dict(start=core,T=t,knots=len(seq),earlier_names=len(old),all_prefixes=all_prefixes,
                offered=[h,x],refused=[h,p],last_swap=k,first_separation=critical,
                transpositions=sorted([i,j] for i,j in mapping.items() if i<j))
    left=seen(x,critical,prod)[0]
    right=seen(p,critical,prod)[0]
    if t<32:
        # Earlier context and common frontier fixed, both exclusive frontiers free.
        bits,contexts,cross=reduced_check(seq,old,sx|sp,sx^sp,written,prod,a)
        assert (left&old)=={a,n(selected(t//2)[2])} and (right&old)=={a}
        result.update(critical_reason='old X appears on just one side',exclusive_inputs=bits,internal_also_used_elsewhere=cross,
                      earlier_and_shared_frontier_per_sign=contexts,
                      reduced_allowed_per_sign=contexts*2**bits)
    else:
        q=t//4
        e,j,_=selected(q)
        g=n(('G'+str(e),q,j))
        r1=n(('R'+str(e),q+1,j//q*(q-1)))
        assert g in right-left and g not in sp
        assert r1 in old
        assert (left&old)==(right&old)=={a}
        with Solver(name='glucose4',bootstrap_with=formulas(seq)) as sat:
            oldword=[-u if u in {r1,a} else u for u in sorted(old)]
            def restricted(obs,side):
                assert sat.solve(assumptions=obs)
                return sorted(u for u in side if not all(
                    sat.solve(assumptions=obs+[v]) for v in (u,-u)))
            for w in (oldword,[-i for i in oldword]):
                assert not restricted(w,left-right)
                assert restricted(w,right-left)==[g]
                assert not restricted(w,sx^sp)
            # At the previous depth the full displayed swap preserves this
            # entire physical witness, including all displayed private names.
            assert sat.solve(assumptions=oldword)
            model={abs(i):i>0 for i in sat.get_model()}
            swapped=[v if model[u] else -v for u,v in mapping.items()]
            assert sat.solve(assumptions=swapped)
        result.update(critical_reason='one exclusive input loses a letter',
                      older_word=oldword,forced_name=g,earlier_return=r1,
                      tested_names_per_side=[len(left-right),len(right-left)])
    return result


if __name__=='__main__':
    m=int(sys.argv[1]) if len(sys.argv)>1 else 6
    start=int(sys.argv[2]) if len(sys.argv)>2 else 2
    rows=[]
    for i in range(start,m+1):
        for core in (5,6):
            item=check(core,i,all_prefixes=i<=4)
            item.update(check(core,i,True))
            rows.append(item)
    print(json.dumps(rows,indent=2))
