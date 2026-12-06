"""Read the physical CEGAR claims as optional omissions, check all countermodels, and replay the short unit proofs."""
from collections import Counter, defaultdict, deque
from itertools import combinations
from time import process_time
import argparse
import json

from pysat.solvers import Cadical195

from physical import HERE, ROOT, digest, nae, read, recover, source_hash


Q=next((ROOT/'proofs/LAST-TWENTY-TWO-20261206-001Q').glob('*-P001*'))/'selector-receipts.json.gz'


def proof_by_units(clauses,sequence):
    # Reverse unit propagation: assuming the negation of a derived clause must yield a contradiction.
    rows=[tuple(dict.fromkeys(c)) for c in clauses if not set(c).intersection(-x for x in c)]
    assert sequence and not sequence[-1]
    for step in sequence:
        uses=defaultdict(list); queue=deque(-v for v in step); bad=False
        for row in rows:
            if not row:bad=True;break
            if len(row)==1:queue.append(row[0])
            for v in row:uses[v].append(row)
        known=set()
        while queue and not bad:
            v=queue.popleft()
            if -v in known:bad=True;break
            if v in known:continue
            known.add(v)
            for row in uses[-v]:
                if any(l in known for l in row):continue
                left=[l for l in row if -l not in known]
                if not left:bad=True;break
                if len(left)==1:queue.append(left[0])
        assert bad,('invalid reverse unit clause',step)
        rows.append(tuple(step))


def assess(case,raw,coarse,receipt):
    ids=range(1,len(raw)+1); bits={i:sum(1<<n for n in raw[i-1]) for i in ids}
    assert receipt['rank']==case.rank and receipt['physical_rows_sha256']==digest(raw)
    assert tuple(receipt['protected'])==case.cuts and tuple(receipt['axes'])==case.measured
    E=frozenset(case.measured); P=set(case.cuts)
    # In this coding selector i being TRUE means the i-th chronological physical row is omitted.
    core=[(-k,) for k in case.cuts]
    core.extend((i,) for i in ids if E.issuperset(raw[i-1]))
    for i,j in combinations(ids,2):
        a=set(raw[i-1]);b=set(raw[j-1]);both=a&b
        if len(both)==1 and both.isdisjoint(E) and (a|b)-both<=E:
            core.append((i,j))
    for n in case.measured:
        core.append(tuple(-i for i in ids if n in raw[i-1]))
    donors=[]
    for pair in sorted({f.payer for f in case.feeds}):
        allrows={i for i in ids if set(pair)<=set(raw[i-1])}
        for c in (None,*case.cuts):
            donors.append(tuple(-i for i in sorted(allrows-{c})))
    pure=list(dict.fromkeys(core)); paid=list(dict.fromkeys(core+donors))
    assert len(paid)==receipt['basis_clause_count']
    roles=tuple(sorted({f.wrong for f in case.feeds})); mask=(1<<81)-1
    marks=[]; event_classes=Counter(); words=[]; witnesses=0
    for ev in receipt['events']:
        if 'word' in ev:
            k=ev['word']
            assert k not in words and 0<=k<1<<len(E) and k%2==0
            off=5000+120*len(words)
            words.append(k)
            formed=[]
            for i in ids:
                for polarity in (-1,1):formed.append((i,*(polarity*(off+n+1) for n in raw[i-1])))
            for g in range(27):
                z=off+82+g
                # z means majority ZERO, reversing the serialized proof's coarse bit.
                for a,b in combinations(range(3*g+off+1,3*g+off+4),2):
                    formed.extend([(-z,-a,-b),(z,a,b)])
            for row in coarse: formed.extend(nae([off+81+g for g in row]))
            formed.extend(((off+n+1)*(1 if (k>>j)&1 else -1),) for j,n in enumerate(case.measured))
            pure.extend(formed);paid.extend(formed)
            for wrong in roles:
                for flip in (0,1):
                    paid.append(tuple((off+n+1)*(1 if (v^flip)==0 else -1) for n,v in wrong))
            continue
        ct=ev['counterexample']; state=int(ct['state_hex'],16)
        assert 0<=state<=mask; failures={i for i,m in bits.items() if state&m in (0,m)}
        assert sorted(failures)==ct['retain_one']
        assert sorted(i for i,m in bits.items() if (state^mask)&m in (0,m))==ct['retain_one']
        coarse_zero={k for k,row in enumerate(coarse) if all(((state>>(3*g))&7).bit_count()<=1 for g in row)}
        coarse_one={k for k,row in enumerate(coarse) if all(((state>>(3*g))&7).bit_count()>=2 for g in row)}
        if ct['kind']=='coarse':
            assert coarse.index(tuple(ct['violation'])) in coarse_zero
        else:
            assert ct['kind']=='source'
            v=tuple(tuple(p) for p in ct['violation']); assert v in roles
            assert all((state>>n)&1==b for n,b in v) and all(((state^mask)>>n)&1==1-b for n,b in v)
        clause=tuple(-i for i in sorted(failures));paid.append(clause)
        if coarse_zero or coarse_one:pure.append(clause)
        event_classes[ct['kind']]+=1; witnesses+=1
    assert len(paid)==receipt['clause_count'] and receipt['status']=='selector_unsat'
    def native_literal(p):
        n=abs(p); sign=1 if p>0 else -1
        if n<=292:return -p
        w,v=divmod(n-293,108)
        assert w<len(words)
        return sign*(1 if v<81 else -1)*(5001+120*w+v)
    seq=[[native_literal(lit) for lit in clause] for clause in receipt['RUP_additions']]
    proof_by_units(paid,seq)
    with Cadical195(bootstrap_with=paid) as all_controls:
        assert not all_controls.solve()
    with Cadical195(bootstrap_with=pure) as originals:
        original=not originals.solve()
    return dict(rank=case.rank,physical_spellings=case.ids,original_only_inconsistent=original,
                fixed_sources_inconsistent=True,reverse_unit_additions=len(seq),measured_words=len(words),
                counterexample_assignments=witnesses,actual_failure_types=event_classes)


def run(first):
    start=process_time();raw,coarse,cases=recover();d=read(Q)
    assert list(cases)==d['full_population'] and [c['rank'] for c in d['results']]==list(cases)
    results=[assess(cases[z['rank']],raw,coarse,z) for z in d['results'][:first]]
    return dict(input_sha256=source_hash(Q),rows=results,pure=sum(r['original_only_inconsistent'] for r in results),
                fixed_sources=len(results),two_sign_countermodels=sum(r['counterexample_assignments'] for r in results),
                unit_additions=sum(r['reverse_unit_additions'] for r in results),elapsed_cpu=round(process_time()-start,3))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--first',type=int,default=22);a=p.parse_args()
    result=run(a.first)
    if a.first==22:(HERE/'retention.json').write_text(json.dumps(result,indent=2)+'\n')
    print({k:v for k,v in result.items() if k!='rows'})
