"""Check the real feeder signature and the sharp exceptional case at a shared hidden name."""
from collections import Counter
from itertools import combinations,product
from time import process_time
import json

from pysat.solvers import Minisat22

from physical import GRECORD,HERE,check_state,nae,pin_lits,read,recover


def components(roster,r):
    sets=[set(row)-{r} for row in roster]
    pools=[]
    for row in sets:
        if not row:continue
        intersect=[k for k,g in enumerate(pools) if g&row]
        joined=row.union(*(pools[k] for k in intersect))
        pools=[g for k,g in enumerate(pools) if k not in intersect]+[joined]
    return {n:min(g) for g in pools for n in g}


def role_check(board,f,rows):
    for flip in (0,1):
        bad=pin_lits(f.wrong,flip);p=pin_lits(f.public,flip)
        t=1^flip;yes=p+pin_lits(((f.measured,t),(f.hidden,t)))
        assert board.solve(assumptions=[200+i for i in rows]+yes)
        assert not board.solve(assumptions=[200+i for i in rows]+bad)
        assert board.solve(assumptions=[200+i for i in rows if i!=f.cut]+bad)


def good_lower(roster):
    active=sorted({n for row in roster for n in row}); cases=0
    with Minisat22(bootstrap_with=tuple(c for t in roster for c in nae(t))) as s:
        for tri in combinations(active,3):
            for bits in product((0,1),repeat=3):
                val=s.solve(assumptions=pin_lits(zip(tri,bits)))
                assert val==(set(tri) not in map(set,roster) or len(set(bits))>1)
                cases+=1
    return cases


def demonstration():
    # The two marked roles have real local force, a releasing original and surviving public/feeder payers.
    # r is hidden in both of them. Their panels omit one public premise apiece in this control.
    r,p,q,s,t,a,b,x,y=range(9)
    rows=((r,p,q),(p,q,x),(r,a,b),(r,s,t),(s,t,y))
    gates=good_lower(rows)
    states=[w for w in product((0,1),repeat=9) if all(0<sum(w[n] for n in row)<3 for row in rows)]
    marked=((0,(p,q),a),(3,(s,t),b))
    details=[]
    for cut,pub,meas in marked:
        assert any(set(pub)<=set(row) for j,row in enumerate(rows) if j!=cut)
        assert any({r,meas}<=set(row) for j,row in enumerate(rows) if j!=cut)
        relaxed=[w for w in product((0,1),repeat=9) if all(j==cut or 0<sum(w[n] for n in row)<3 for j,row in enumerate(rows))]
        for f in (0,1):
            context=lambda w: all(w[n]==f for n in pub) and w[meas]==1-f
            assert {w[r] for w in states if context(w)}=={1-f}
            assert {w[r] for w in relaxed if context(w)}=={0,1}
        details.append(dict(cut_one_based=cut+1,public=pub,measured=meas,hidden=r))
    groups=components(rows,r)
    assert groups[p]!=groups[s] and groups[a]==groups[b] and groups[a] not in (groups[p],groups[s])
    census=[]
    for val in (0,1):
        words=[w for w in states if w[r]==val]
        left={tuple(w[n] for n in (p,a)) for w in words}
        right={tuple(w[n] for n in (s,b)) for w in words}
        union={tuple(w[n] for n in (p,a,s,b)) for w in words}
        assert (len(left),len(right),len(union))==(4,4,12)
        census.append(dict(shared=val,left=len(left),right=len(right),joint=len(union),
                           absent=sorted(x for x in product((0,1),repeat=4) if x not in union)))
    return dict(original_names=dict(r=r,p=p,q=q,s=s,t=t,a=a,b=b,x=x,y=y),rows=rows,role_releases=details,
                all_intact_ternary_words_checked=gates,components_after_r=groups,left_measured=(r,p,a),
                right_measured=(r,s,b),slices=census)


def archives():
    raw,_,cases=recover();g=read(GRECORD)
    snap,=[s for s in g['snapshots'] if s['target_sizes']==['thinned']]
    physical=snap['physical_name_for_original_index'];old=[tuple(physical[i] for i in row) for row in snap['roster']]
    ids={t:j for j,t in enumerate(raw,1)}; oldids=sorted(ids[t] for t in old)
    assert {n for t in old for n in t}==set(physical) and all(tuple(n//27 for n in row)==(0,1,2) for row in old)
    with Minisat22(bootstrap_with=[k for j in oldids for k in nae(raw[j-1])]) as direct:
        # Mixed triples always extend by holding two colour classes at opposite values.
        # Equal non-tripartite triples extend by setting a missing class to the opposite sign.
        one,mid,end=({n for n in physical if n//27==j} for j in range(3))
        for t in product(one,mid,end):
            assert direct.solve(assumptions=[-n-1 for n in t])==(t not in old)
        checked=set()
        for c in cases.values():
            for s in c.sides:
                if s in checked:continue
                for w in product((0,1),repeat=len(s)-1):
                    assert direct.solve(assumptions=pin_lits(zip(s,(0,*w))))
                checked.add(s)
    signed=Minisat22()
    for j in oldids:
        for k in nae(raw[j-1]):signed.add_clause([-200-j,*k])
    done=set(); stats=Counter(); checked_words=sum(1<<len(s) for s in checked)
    for c in cases.values():
        r,=set(c.sides[0])&set(c.sides[1]);comp=components(old,r)
        for E,fs in zip(c.sides,(c.feeds[:8],c.feeds[8:]),strict=True):
            E=set(E); covered=set()
            for f in fs:
                p,q=[n for n,b in f.public]; m,h=f.measured,f.hidden
                assert len({p,q,m,h})==4 and {p,q}<=E
                assert all(any(pair<=set(t) for t in old) for pair in ({p,q},{m,h}))
                if f not in done:role_check(signed,f,oldids);done.add(f)
                eligible_private={p,q,m,h}-{r}
                causecomp={comp[n] for n in raw[f.cut-1] if n!=r}
                assert {comp[n] for n in eligible_private}==causecomp and len(causecomp)==1
                covered.update(causecomp)
                stats['source_occurrences']+=1;stats['shared_is_h']+=r==h
                stats['shared_is_public']+=r in (p,q);stats['shared_is_measured_feeder']+=r==m
            assert E<=set(n for f in fs for n in (*[s for s,b in f.public],f.measured))
            assert covered=={comp[n] for n in E-{r}}
            stats['sides']+=1
    signed.delete()
    return dict(cases=len(cases),occurrences=stats,distinct_signed_releasing_feeders=len(done),
                native_ternary_equal_queries=len(one)*len(mid)*len(end),
                distinct_own_original_panels=len(checked),own_projection_words_including_complements=checked_words)


if __name__=='__main__':
    t=process_time();out={'supplied_exception':demonstration(),'actual_spelling_signatures':archives()}
    out['cpu_seconds']=round(process_time()-t,4)
    (HERE/'source_components.json').write_text(json.dumps(out,indent=2)+'\n')
    print(out['actual_spelling_signatures'])
