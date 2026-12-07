"""Independent finite-root bookkeeping, original-state projections and signed seven-name tests."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from itertools import combinations, product
import gzip
import json
from pathlib import Path
import sys

import numpy as np
from pysat.solvers import Cadical195
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import shortest_path

from rational_tapes import ROOT,tape_seed

sys.path.insert(0,str(ROOT/'research/ROUGH-CLOSING-WEIGHTS-20261206-001/referee'))
from bond_panel import whole_binary_bonds

STUDY='FIFTH-JOIN-AND-CRITICAL-WEIGHT-20261206-001'
A=next((ROOT/'artifacts'/(STUDY+'A')).glob('*E001*'))
B=next((ROOT/'artifacts'/(STUDY+'B')).glob('*E001*'))


@lru_cache(maxsize=192)
def source(file):
    raw=(A/'prefixes'/file).read_bytes()
    data=json.loads(gzip.decompress(raw))
    assert sha256(json.dumps(data['knots'],separators=(',',':')).encode()).hexdigest()==data['knots_sha256']
    return data,sha256(raw).hexdigest()


def direct(rows,names):
    clauses=[[s*(v+1) for v in row] for row in rows for s in (-1,1)]
    with Cadical195(bootstrap_with=clauses) as board:
        words=[''.join(map(str,w)) for w in product((0,1),repeat=len(names))
               if not board.solve(assumptions=[v+1 if b else -v-1 for v,b in zip(names,w,strict=True)])]
    holes=set(words)
    assert 0<len(holes)<1<<len(names)
    assert all(w[:i]+str(int(w[i])^1)+w[i+1:] not in holes for w in holes for i in range(len(w)))
    return words


def check(entries):
    stats=Counter()
    groups=defaultdict(list)
    signed=[]
    strict_counts=Counter()
    strict_cases=Counter()
    strict_orders=Counter()
    strict_examples={}
    cap=Counter()
    for entry in entries:
        if entry.get('unread'):
            stats['unread']+=1
            continue
        p=B/'cases'/entry['file']
        raw=p.read_bytes()
        assert entry['sha256']==sha256(raw).hexdigest()
        d=json.loads(gzip.decompress(raw))
        n,w,t=d['names'],d['weight_thousandths'],d['tape']
        tape,compressed=source(d['source']['file'])
        assert d['source']['seed_integer']==tape_seed(t)
        assert compressed==d['source']['compressed_sha256'] and d['source']['knots_sha256']==tape['knots_sha256']
        last=next(i+1 for i,row in enumerate(tape['knots']) if n-1 in row)
        rows=tape['knots'][:last]
        assert last==d['knots'] and d['prefix_sha256']==sha256(json.dumps(rows,separators=(',',':')).encode()).hexdigest()
        pairs=Counter(pair for row in rows for pair in combinations(row,2))
        a,b=zip(*pairs)
        graph=csr_matrix((np.ones(len(a)),(a,b)),shape=(n,n))
        roots=d['roots']
        if n<=64:
            assert roots==list(range(n))
        else:
            rank=lambda v:sha256(f'{STUDY}B|roots|{t:02d}|{v}'.encode()).digest()
            assert roots==[0,1,2,*sorted(sorted(range(3,64),key=rank)[:5])]
        steps=shortest_path(graph,directed=False,method='D',unweighted=True,indices=roots).astype(int)
        boundary=sorted({z for edge,k in pairs.items() if k==1 for z in edge})
        rmax=d['marked_reader_radius']
        cap[n,rmax]+=1
        if n<=20:
            actual=bytes.fromhex(d['full_pair_upper_hex'])
            matrix=np.full((n,n),255,dtype=np.uint8)
            for pos,(u,v) in enumerate(combinations(range(n),2)):
                matrix[u,v]=matrix[v,u]=actual[pos]
            if n==12:
                allowed,supports=whole_binary_bonds(rows,n)
                assert allowed==d['controls']['allowed_states']
                assert Counter(map(len,supports))=={int(k):s for k,s in d['all_support_counts'].items()}
                truth=np.full((n,n),255,dtype=np.uint8)
                for set_ in sorted(supports,key=len,reverse=True):
                    for u,v in combinations(set_,2):
                        truth[u,v]=truth[v,u]=len(set_)-1
                assert np.array_equal(matrix,truth)
                stats['all_assignments_at_12']+=1<<12
                stats['all_minimal_supports_at_12']+=len(supports)
        qualifying=[]
        checked_strict={}
        for row_ix,u in enumerate(roots):
            record=d['profiles'][str(u)]
            assert np.array_equal(steps[row_ix],record['steps'])
            assert min(steps[row_ix,boundary])==record['step_to_selvage']
            witness={int(v):item for v,item in record['witnesses'].items()}
            if n<=20:
                assert {v:int(matrix[u,v]) for v in range(n) if matrix[u,v]<=rmax}=={v:item['b'] for v,item in witness.items()}
            bvalues=np.full(n,255,dtype=np.uint8)
            bvalues[u]=0
            for v,item in witness.items():
                k=item['b']
                cycle=item['cyclic_witness']
                assert len(cycle)==len(set(cycle))==k+1 and cycle[0]==u and v in cycle and k<=rmax
                assert 2*steps[row_ix,v]<=3*(k-1)
                bvalues[v]=k
                dist=int(steps[row_ix,v])
                if k<dist:
                    # The distance inequality excludes every smaller support for
                    # a strict shortcut through radius six, regardless of search.
                    assert k==1+(2*dist+2)//3
                    key=tuple(sorted(cycle))
                    if key not in checked_strict:
                        checked_strict[key]=direct(rows,key)
                        strict_orders[n,k,len(checked_strict[key])]+=1
                    strict_counts[n,k,dist]+=1
                    if (n,k) not in strict_examples:
                        strict_examples[n,k]={'names':n,'weight':w,'tape':t,'pair':[u,v],'bond':k,
                                              'steps':dist,'actual_cyclic_order':cycle,'sorted_measured':key,
                                              'whole_roster_missing_on_sorted_names':checked_strict[key]}
                if k==6:
                    qualifying.append((u,v,int(steps[row_ix,v]),cycle))
            assert sorted(np.where(bvalues<=2)[0].tolist())==sorted([u]+[v for v in range(n) if v!=u and tuple(sorted((u,v))) in pairs])
            for r in range(rmax+1):
                first=bvalues<=r
                second=steps[row_ix]<=r
                values=(int(first.sum()),int(second.sum()),int((first&~second).sum()),int((second&~first).sum()))
                assert values==tuple(record[k][r] for k in ('bond','step','bond_outside_step','step_outside_bond'))
                groups[n,r].append(values)
            stats['root_occurrences']+=1
        if n==64 and t in (0,16) and w in (1000,3740,3750,3760,8000):
            official=d['controls']['seven_name_sat']
            if qualifying:
                eligible=sorted(qualifying)
                q=next((q for q in eligible if q[2]>=6),eligible[0])
                u,v,dist,names=q
                words=direct(rows,names)
                assert official['pair']==[u,v] and official['support_order']==names
                assert words==official['projected_missing'] and 128-len(words)==official['allowed']
                signed.append({'weight':w,'tape':t,'pair':[u,v],'ordinary':dist,'support':names,'missing':words})
            else:
                signed.append({'weight':w,'tape':t,'no_eligible_returned_pair':True,'verified_through_radius':rmax})
        stats['complete_case_receipts']+=1
        if checked_strict:
            strict_cases[n]+=1
    aggregate=[{'names':n,'radius':r,'root_occurrences':len(rows),'bond_outside_step':sum(q[2] for q in rows),
                'step_outside_bond':sum(q[3] for q in rows)} for (n,r),rows in sorted(groups.items())]
    return {'statistics':dict(stats),'by_names_and_verified_radius':sorted((n,r,c) for (n,r),c in cap.items()),
            'complete_literal_seven_name_controls':signed,'all_member_set_difference_occurrences':aggregate,
            'strict_ordered_occurrences_by_names_bond_and_steps':sorted((*key,count) for key,count in strict_counts.items()),
            'cells_with_any_strict_shortcut':dict(strict_cases),
            'distinct_strict_support_projections_by_names_bond_and_number_missing':sorted((*key,count) for key,count in strict_orders.items()),
            'first_strict_physical_example_for_each_names_and_bond':list(strict_examples.values())}


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('--pilot',action='store_true')
    args=cli.parse_args()
    if args.pilot:
        paths=sorted((B/'cases').glob('*_n12.json.gz'))[:1]+sorted((B/'cases').glob('w1000_s00_n64.json.gz'))
        work=[{'file':p.name,'sha256':sha256(p.read_bytes()).hexdigest()} for p in paths]
    else:
        index=json.loads((B/'index.json').read_bytes())
        assert index['expected']==960 and len(index['cases'])+len(index['missing'])==960
        work=index['cases']
    print(json.dumps(check(work),indent=2))
