"""Explain the two capped literal ranks with compulsory knots and checked old word supports."""

from argparse import ArgumentParser
from collections import Counter
from dataclasses import replace
from pathlib import Path
from time import perf_counter
import json

from pysat.solvers import Cadical195, Minisat22

from oracle import Oracle, ROOT, coarse_laws, ids, inputs, majority_clauses, mask, pins, raw_clauses, require
from solve import check_freeze, write_once
from verify import digest, read, spectral_formula, verify_coarse_or_source, verify_payer


RECORD=ROOT/'research'/'LAST-TWENTY-TWO-20261206-001A'


def compelled(oracle,job,maximum):
    certificates={}
    for i in ids(maximum&~job.protected_mask):
        proof=oracle.necessary(job,maximum&~mask((i,)))
        if proof:
            certificates[i]=proof
    return certificates


def verify(frame,upper,job,maximum,records):
    available=frozenset(ids(maximum))
    protected=set(job.protected)
    sources={(r.root_pair,r.requested_opposite,r.donor_positions) for r in job.conditions}
    for i,proof in records.items():
        require(i in available-protected,'Spurious compulsory identity')
        stage=available-{i}
        kind=proof['terminal']
        if kind in ('inherited_coarse_binding_released','released_frozen_feeder_implication'):
            verify_coarse_or_source(frame.raw,upper,proof,stage,sources)
        elif kind=='actual_original_payer_disappears_in_literal_control':
            verify_payer(proof,frame.raw,stage,sources,protected)
        elif kind=='original_measurement_no_longer_appears':
            require(proof['name'] in job.axes and all(proof['name'] not in frame.raw[q-1] for q in stage),
                    'A proposed absent measured name is still physically held')
        else:
            raise ValueError(kind)


def core_in_weaker(frame,upper,job,kept,words,include_sources):
    rows=raw_clauses(frame.raw[i-1] for i in sorted(kept))
    form=rows+majority_clauses()+coarse_laws(upper)
    alternate=rows+spectral_formula(upper)
    if include_sources:
        for condition in job.conditions:
            t=pins(condition.requested_opposite)
            additions=(t,tuple(-a for a in t))
            form.extend(additions)
            alternate.extend(additions)
    with Cadical195(bootstrap_with=form) as solve, Minisat22(bootstrap_with=alternate) as check:
        for values in words:
            q=pins(values)
            if not solve.solve(assumptions=q):
                require(not check.solve(assumptions=q) and not check.solve(assumptions=tuple(-v for v in q)),
                        'An independent literal solver reopened a necessary roster word')
                return values
    return None


def explain(one,frame,upper,job,maximum,producer):
    a=perf_counter()
    root_phys=compelled(one,replace(job,conditions=()),maximum)
    root_source=compelled(one,job,maximum)
    verify(frame,upper,replace(job,conditions=()),maximum,root_phys)
    verify(frame,upper,job,maximum,root_source)
    require(set(root_phys)<=set(root_source),'Adding same-source requirements removed a compulsory row')
    old=read(producer)
    words=tuple(sorted({tuple(map(tuple,n['obstruction']['signed_pins'])) for n in old['nodes']
                        if n.get('split_kind')=='longer_signed_original_word'}))
    protected=set(job.protected)
    pure_lost=core_in_weaker(frame,upper,job,protected|root_phys.keys(),words,False)
    source_lost=core_in_weaker(frame,upper,job,protected|root_source.keys(),words,True) if pure_lost is None else pure_lost
    best=None
    for i,n in enumerate(old['nodes']):
        if n.get('split_kind')!='longer_signed_original_word':
            continue
        supports=n['obstruction']['support_positions']
        alternatives=n['children']
        rejection=[(child['omit_row'],old['nodes'][child['node']]) for child in alternatives if child['node'] is not None
                   and old['nodes'][child['node']].get('terminal') in ('inherited_coarse_binding_released','released_frozen_feeder_implication',
                                                                              'actual_original_payer_disappears_in_literal_control')]
        key=(-len(rejection),len(alternatives)-len(rejection),len(supports),i)
        if best is None or key<best[0]:
            best=(key,{'node':i,'stored_omissions':n['omitted_physical_positions'],'signed_word':n['obstruction'],
                       'physical_support_rows':[(p,frame.raw[p-1]) for p in supports],
                       'directly_compulsory_in_that_maximum':rejection,'other_optional_roots':[c for c in alternatives if c['omit_row'] not in dict(rejection)]})
    return {'rank':job.rank,'raw_292_sha256':frame.raw_hash,'registered_initial_omissions':job.root_omissions,
            'raw_literal_producer_sha256':digest(producer),'forced_with_only_coarse_and_originals':root_phys,
            'forced_with_same_source':root_source,'forced_coarse_count':len(root_phys),'forced_same_source_count':len(root_source),
            'longer_signed_words_from_existing_tree':len(words),'weaker_coarse_roster_counterword':pure_lost,
            'weaker_fixed_source_roster_counterword':source_lost,'representative_locally_compulsory_word':best[1],
            'elapsed_seconds':perf_counter()-a}


def main():
    p=ArgumentParser(description=__doc__)
    p.add_argument('--release',required=True)
    p.add_argument('--rank',type=int,nargs='+',required=True)
    p.add_argument('--output',type=Path,default=RECORD/'compulsory_examples.json.gz')
    i=p.parse_args()
    release=check_freeze(i.release)
    frame,upper,jobs=inputs()
    bank={row.rank:row for row in jobs}
    result=[]
    with Oracle(frame.raw,upper) as board:
        for rank in i.rank:
            job=bank[rank]
            maximum=board.full&~mask(job.root_omissions)
            result.append(explain(board,frame,upper,job,maximum,RECORD/'certificate'/f'case-{rank}.json.gz'))
    sha=write_once(i.output,{'release':release,'examples':result})
    print(json.dumps({'sha256':sha,'rows':[{k:q[k] for k in ('rank','forced_coarse_count','forced_same_source_count',
                      'weaker_coarse_roster_counterword','weaker_fixed_source_roster_counterword','elapsed_seconds')} for q in result]}))


if __name__=='__main__':
    main()
