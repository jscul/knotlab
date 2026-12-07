"""Exact signed resolution with clause subsumption on the remaining literal comparisons."""
from collections import Counter
from hashlib import sha256
from itertools import combinations
import argparse
from time import perf_counter
from matched_panels import HERE,ROOT,enrolled,first_eighty,read,save,mask,names,OriginalScreen,literal


def simplify(clauses):
    kept=[]
    for p,n in sorted(clauses,key=lambda t:((t[0]|t[1]).bit_count(),t)):
        if any((a & ~p)==0 and (b & ~n)==0 for a,b in kept):continue
        kept.append((p,n))
    return set(kept)


def eliminate(base,focus,max_pairs=100000):
    obs=mask(focus);active={(mask(t),0) for t in base}|{(0,mask(t)) for t in base}
    hidden=set(range(80))-set(focus);order=[];counts=[];offered=0
    while hidden:
        bits={v:1<<v for v in hidden}
        pos=Counter();neg=Counter()
        for p,n in active:
            pos.update(names(p&~obs));neg.update(names(n&~obs))
        v=min(hidden,key=lambda w:(pos[w]*neg[w],w));bit=bits[v];hidden.remove(v);order.append(v)
        left=[(p^bit,n) for p,n in active if p&bit];right=[(p,n^bit) for p,n in active if n&bit]
        offered+=len(left)*len(right)
        if offered>max_pairs:return {'status':'unresolved','resolution_pairs':offered,'order':order}
        keep={(p,n) for p,n in active if not (p|n)&bit}
        for pl,nl in left:
            for pr,nr in right:
                p,n=pl|pr,nl|nr
                if p&n:continue
                if not (p|n)&~obs:
                    return {'status':'missing','cause':'other_implied_original_loss','method':'subsumption_resolution',
                            'pins':[(i,(n>>i)&1) for i in names(p|n)],'resolution_pairs':offered,'order':order}
                keep.add((p,n))
        active=simplify(keep);counts.append(len(active))
        if not active:break
    assert not active
    return {'status':'full','method':'subsumption_resolution','resolution_pairs':offered,'order':order,'counts':counts}


def verify_full(base,proof):
    # A separate signed-literal implementation replays exactly the same
    # elimination order. A smaller clause implies any clause it subsumes.
    active={frozenset(sign*(v+1) for v in t) for sign in (1,-1) for t in base}
    for v,want in zip(proof['order'],proof['counts'],strict=True):
        b=v+1;left=[p-{b} for p in active if b in p];right=[p-{-b} for p in active if -b in p]
        kept={p for p in active if b not in p and -b not in p}
        for a in left:
            for z in right:
                both=a|z
                if not any(-x in both for x in both):kept.add(both)
        active={p for p in kept if not any(z<p for z in kept)}
        assert len(active)==want
    assert not active


def run(through=None):
    _,scan=enrolled();out=[];start=perf_counter()
    for tape in range(16):
        oldfile=HERE/'literal'/f'tape_{tape:02d}.json.gz';s=read(oldfile);base,_=first_eighty(tape)
        need=[(i,j) for i,j in enumerate(s['certificate_for_each_distinct_archive_panel']) if s['certificate_bank'][j]['status']=='unresolved']
        with OriginalScreen(base) as oracle:
            for idx,j in need:
                focus=scan['original_projections'][idx]['axes'];proof=eliminate(base,focus)
                if proof['status']=='full':
                    assert not set(proof['order'])&set(focus)
                    verify_full(base,proof)
                elif proof['status']=='missing':
                    for flip in (0,1):assert not oracle.referee.solve(assumptions=[literal(v,x^flip) for v,x in proof['pins']])
                out.append({'tape':tape,'original_projection_index':idx,'prior_certificate_index':j,
                            'physical_offers':scan['original_projections'][idx]['eligible_physical_pair_multiplicity'],'resolution':proof})
                if through and len(out)>=through:return out,perf_counter()-start
    return out,perf_counter()-start


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--price',type=int);args=p.parse_args()
    rows,elapsed=run(args.price);counts=Counter(r['resolution']['status'] for r in rows)
    print(len(rows),counts,round(elapsed,3))
    if not args.price:save(HERE/'literal_refinements.json.gz',{'cases':rows,'seconds':elapsed,'decisions':counts})
