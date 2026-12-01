"""Separate checks on the ten positive pairs from the held-distinction control."""
import argparse
from collections import Counter
from contextlib import redirect_stdout
from io import StringIO
from itertools import combinations, product
import json
from pathlib import Path
import resource
import sys
import time
import networkx as nx
from pysat.solvers import Solver

from law_replay import CENSUS, ENGINE, HERE, ROOT, Setting, decode, pm_check, step, write_json
from first_layer import read_stage


def clauses(stage):
    return [tuple(s*(d+1) for d in knot) for knot in stage for s in (1,-1)]


def word_conditions(blocks,values):
    return [[(a+1)*(1 if v else -1),(b+1)*(1 if v else -1)]
            for block,v in zip(blocks,values) for a,b in combinations(block,2)]


def feasible(source,control):
    with Solver(bootstrap_with=source+control) as s:
        return s.solve()


def image(stage,blocks):
    base=clauses(stage)
    return [''.join(map(str,v)) for v in product(range(2),repeat=3)
            if feasible(base,word_conditions(blocks,v))]


def nonlocal_counts(stage,blocks):
    result=[]
    for block in blocks:
        seen=0
        with Solver(bootstrap_with=clauses(stage)+word_conditions([block],[0])) as zero, \
             Solver(bootstrap_with=clauses(stage)+word_conditions([block],[1])) as one:
            for knot in stage:
                # The two allowed states agree on every distinction of one knot.
                for signs in product((1,-1),repeat=len(knot)):
                    assignment=[s*(d+1) for s,d in zip(signs,knot)]
                    if zero.solve(assumptions=assignment) and one.solve(assumptions=assignment):
                        seen+=1
                        break
        result.append(seen)
    return result


def test_all_knot_projections(stage):
    words=0
    with Solver(bootstrap_with=clauses(stage)) as sat:
        for knot in stage:
            for values in product((0,1),repeat=len(knot)):
                given=[(d+1)*(1 if value else -1) for d,value in zip(knot,values)]
                assert sat.solve(assumptions=given)==(any(values) and not all(values))
                words+=1
    return dict(knots=len(stage), words=words, failing_knots=[])


def incidence(knots):
    graph=nx.Graph()
    for j,knot in enumerate(knots):
        graph.add_node(-1-j,role='knot')
        for d in knot:
            graph.add_node(d,role='distinction')
            graph.add_edge(-1-j,d)
    return graph


def same(a,b):
    return nx.is_isomorphic(a,b,node_match=lambda x,y:x['role']==y['role'])


def canonical(readings):
    """Run the canonical checker on the relation already projected from all selected rosters."""
    sys.path.insert(0,str(ROOT/'tools'))
    from knotlab.cli import main
    relation=['001','010','011','100','101','110']
    assert all(v['full_image']==relation for v in readings.values())
    results={}
    for contact in 'abc':
        loops=[x for x in 'abc' if x!=contact]
        buf=StringIO()
        with redirect_stdout(buf):
            assert main(['check','--cnf','a b c; ~a ~b ~c','--loops',*loops,'--contact',contact,'--json'])==0
        result=json.loads(buf.getvalue())
        assert result['is_knot'] and result['allowed']==relation
        results[contact]=result
    return results


def replay_case(case):
    sys.path.insert(0,str(ENGINE))
    import pm
    stages={}
    for release in ('RELEASE','HOLD'):
        ours=decode(json.loads(CENSUS.read_text())[case['start']])
        n=len(ours)
        history=[None]*n
        barred=set()
        recorded=pm.from_stars(ours)
        setting=Setting('BY-COUNT',0,release=release)
        law=pm.Law(take='MET',choice='BY-COUNT',ration='FLOOR0',treatment='CANCEL-OFFSHOOT',release=release)
        rounds=[]
        for t in range(1,case['round']+1):
            rec=step(ours,history,barred,setting)
            other=pm.round_step(recorded,law)
            pm_check(ours,rec,other,recorded)
            read=read_stage(ours,n)
            rounds.append(dict(round=t,stage=[list(row) for row in ours],strict_triples=len(read['hits']),
                               sign_pairs=read['sign_pairs'],kept=other['kept_by_hold'],short=rec['short']))
            if rec['stopped'] or not rec['births']:
                break
        stages[release]=rounds
    assert stages['HOLD'][-1]['stage']==case['stage']
    first_difference=next((t for t,(a,b) in enumerate(zip(stages['HOLD'],stages['RELEASE']),1)
                           if a['stage']!=b['stage']),None)
    return dict(rolls={k:[{z:v for z,v in r.items() if z!='stage'} for r in rows]
                       for k,rows in stages.items()},first_different_stage=first_difference)


def check(limit):
    case=json.loads((HERE/'law_sign.json').read_text())['cases'][0]
    catalogue=json.loads((HERE.parent/'out/carrier_kinds.json').read_text())
    refs=[(form,idx,row['starts'],incidence(row['example']['laws']))
          for form,tab in catalogue.items() for idx,row in enumerate(tab['rows'])]
    stage=case['stage']
    selected=case['pair_indices'][:limit]
    roster_ids=sorted({j for pair in selected for j in pair})
    witnesses={}
    variants={}
    representative=[]
    for idx in roster_ids:
        hit=case['hits'][idx]
        blocks=hit['blocks']
        assert len(set().union(*(set(b) for b in blocks)))==9
        assert all(len(set(k)&set(b))<=1 for k in stage for b in blocks)
        relation=image(stage,blocks)
        assert relation==['001','010','011','100','101','110']
        nonlocal_to=nonlocal_counts(stage,blocks)
        assert all(count==len(stage) for count in nonlocal_to)
        zero=word_conditions(blocks,[0,0,0])
        needed=[j for j in range(len(stage)) if feasible(clauses(stage[:j]+stage[j+1:]),zero)]
        core=[stage[j] for j in needed]
        assert needed==hit['needed'] and image(core,blocks)==relation
        key=tuple(needed)
        if key not in variants:
            graph=incidence(core)
            shape=next((n for n,c in enumerate(representative) if same(c,graph)),None)
            if shape is None:
                shape=len(representative)
                representative.append(graph)
            chain=incidence([(t-3,t-1,t) for t in range(3,3+len(needed))])
            chain_match=nx.algorithms.isomorphism.GraphMatcher(graph,chain,
                                node_match=lambda x,y:x['role']==y['role'])
            chain_renaming=next(chain_match.isomorphisms_iter(),{})
            variants[key]=dict(shape=shape,law_count=len(needed),
                               holder_count_profile=dict(sorted(Counter(Counter(d for k in core for d in k).values()).items())),
                               bare_chain_relabelling={d:x for d,x in chain_renaming.items() if d>=0},
                               archived_class_matches=[(f,n,starts) for f,n,starts,r in refs if same(graph,r)])
        witnesses[idx]=dict(blocks=blocks, needed_laws=needed, full_image=relation,
                            agree_at_knot_and_differ_on_block_counts=nonlocal_to,
                            needed_laws_alone_have_same_image=True,
                            includes_birth=any(j>=case['n_start'] for j in needed), **variants[key])
    pair_shapes=Counter()
    for p,q in selected:
        pair_shapes[tuple(sorted((witnesses[p]['law_count'],witnesses[q]['law_count'])))]+=1
    common=set.intersection(*(set(map(tuple,w['blocks'])) for w in witnesses.values()))
    return dict(start=case['start'],round=case['round'],five_start_knots=stage[:case['n_start']],
                knots=len(stage),distinctions=case['distinctions'],strict_triples=len(case['hits']),
                pairs=selected,common_block=sorted(common),unique_readings_in_pairs=len(witnesses),
                unordered_law_counts_of_pairs=[(k,v) for k,v in sorted(pair_shapes.items())],
                distinct_needed_sets=len(variants),distinct_shapes=len(representative),
                signed_readings=witnesses,canonical_projected_relation=canonical(witnesses),
                individual_knot_projections=test_all_knot_projections(stage),
                hold_and_release=replay_case(case))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pairs',type=int,default=10)
    args=parser.parse_args()
    t=time.monotonic()
    result=check(args.pairs)
    result['elapsed_seconds']=round(time.monotonic()-t,3)
    result['peak_resident_kib']=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    write_json(HERE/('law_sign_witness.json' if args.pairs==10 else 'law_sign_witness_pilot.json'),result)
    print({k:v for k,v in result.items()
           if k not in ('signed_readings','hold_and_release','five_start_knots','canonical_projected_relation')})
