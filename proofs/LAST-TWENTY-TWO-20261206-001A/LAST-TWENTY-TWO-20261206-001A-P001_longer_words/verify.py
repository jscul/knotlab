"""Check physical branch coverage and every cited signed certificate with separate literal tests."""

from argparse import ArgumentParser
from collections import Counter
from functools import lru_cache
from gzip import decompress
from hashlib import sha256
from itertools import product
from pathlib import Path
from time import perf_counter
import json

from pysat.solvers import Minisat22

from oracle import ALL_BITS, ROOT, inputs, pins, raw_clauses, require


SCOPE='LAST-TWENTY-TWO-20261206-001A'
RECEIPTS=ROOT/'research'/SCOPE/'certificate'


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read(path):
    raw=path.read_bytes()
    return json.loads(decompress(raw) if path.suffix=='.gz' else raw)


def permits_rows(raw,available,value):
    return all(len({value>>v&1 for v in raw[i-1]})==2 for i in available)


def signed_states(observed):
    a,b=map(lambda x:int(x,16), observed)
    require(a^b==ALL_BITS and a>>81==b>>81==0,'The stored states are not literal 81-bit complements')
    return (a,b)


@lru_cache(maxsize=65536)
def forbids(raw,positions,word):
    require(positions and word,'A coherent full lower cannot exclude an empty word')
    formula=raw_clauses(raw[i-1] for i in positions)
    with Minisat22(bootstrap_with=formula) as check:
        require(not check.solve(assumptions=word) and not check.solve(assumptions=tuple(-p for p in word)),
                'Independent MiniSat permits a supposedly forbidden word')


def file_conditions(certificate,job):
    actual={(f.root_pair,f.requested_opposite,f.donor_positions) for f in job.conditions}
    issued={(tuple(f['payer']),tuple(map(tuple,f['opposite'])),tuple(f['all_raw_donors']))
            for f in certificate['physical_feeder_conditions']}
    require(actual==issued,'The physical source conditions moved')
    return actual


def spectral_formula(upper):
    """A separate local truth table encodes each actual majority, transmitting both signs."""
    coarse=[]
    for x in range(27):
        physical=(3*x+1,3*x+2,3*x+3,82+x)
        for a,b,c,t in product((0,1),repeat=4):
            if int(a+b+c>=2)!=t:
                coarse.append(tuple(-v if d else v for v,d in zip(physical,(a,b,c,t),strict=True)))
    for a,b,c in upper:
        coarse.extend(((a+82,b+82,c+82),(-a-82,-b-82,-c-82)))
    return coarse


def verify_coarse_or_source(raw,upper,issued,active,sources):
    terminal=issued['terminal']
    if terminal=='inherited_coarse_binding_released':
        row=tuple(issued['coarse_names'])
        require(upper[issued['coarse_row_zero_based']]==row,'Different physical coarse binding')
        for sign,state in enumerate(signed_states(issued['signed_states_hex'])):
            require(permits_rows(raw,active,state) and all(int(sum(state>>v&1 for v in range(3*n,3*n+3))>=2)==sign for n in row),
                    'An inherited coarse violation is not a literal state of the checked maximum')
    elif terminal=='released_frozen_feeder_implication':
        pair=tuple(issued['payer'])
        wrong=tuple(map(tuple,issued['signed_opposite_feeder_pins']))
        require(any(row[:2]==(pair,wrong) for row in sources),'The wrong-state proof names an unregistered signed source')
        for sign,state in enumerate(signed_states(issued['signed_states_hex'])):
            require(permits_rows(raw,active,state) and all(state>>n&1==b^sign for n,b in wrong),
                    'The sponsored opposite source state is invalid')
    else:
        raise ValueError(terminal)


def verify_payer(issued,raw,active,sources,protected):
    p=tuple(issued['payer'])
    require(any(s[0]==p for s in sources),'An unregistered payer was used to stop a branch')
    donor=tuple(i for i in sorted(active) if set(p)<=set(raw[i-1]))
    cut=issued['right_after_cut']
    require(tuple(issued['surviving_donor_positions'])==donor and ((cut is None and not donor) or (cut in protected and donor==(cut,))),
            'The actual nominated payer survives this branch or its written control')


def verify_weak_clause(raw,job,upper,issued,sources):
    formula=spectral_formula(upper)+raw_clauses(raw[i-1] for i in job.protected)
    if issued['terminal']=='protected_fine_rows_coarse_and_frozen_feeder_implications':
        for _,setting,_ in sources:
            clause=tuple(-s for s in pins(setting))
            formula.extend((clause,tuple(-p for p in clause)))
    word=tuple(map(tuple,issued['signed_pins']))
    require(set(n for n,_ in word)<=set(job.axes) and word,'A relaxed proof has pins outside the original reading')
    with Minisat22(bootstrap_with=formula) as other:
        arm=pins(word)
        require(not other.solve(assumptions=arm) and not other.solve(assumptions=tuple(-n for n in arm)),
                'A required-lower-law proof admits its supposedly missing word')


def verify_obstruction(raw,job,proof,active):
    support=set(proof['support_positions'])
    require(support<=active,'An obstruction uses a removed physical knot')
    kind=proof['kind']
    if kind=='required_earlier_removal_stalled':
        blocked=set(proof['stalled_active_positions'])-active
        require(blocked and {ob['row_that_cannot_be_first'] for ob in proof['no_first_omission']}==blocked,
                'Some first deletion at the claimed stall is uncovered')
        necessary=set()
        for ob in proof['no_first_omission']:
            whole=set(raw[ob['row_that_cannot_be_first']-1])
            where=tuple(sorted(ob['support_positions']))
            subset=set(where)
            terms=tuple(map(tuple,ob['signed_pins']))
            require(subset<=set(proof['stalled_active_positions'])-{ob['row_that_cannot_be_first']}
                    and {n for n,_ in terms}<=whole and len({b for _,b in terms})==1,
                    'Bad literal proof of a physically stalled word')
            forbids(raw,where,pins(terms))
            necessary.update(subset&active)
        require(necessary==support,'The double-direction physical stall is not sound on the stated support')
    else:
        observed=tuple(map(tuple,proof['signed_pins']))
        target=set(job.axes)
        if kind=='faithfulness_forces_an_omission':
            triple=tuple(proof['missing_unwritten_physical_row'])
            require(set(triple) not in [set(raw[i-1]) for i in active] and len({b for _,b in observed})==1,
                    'The projection used for the native faithfulness proof is incorrect')
            target=set(triple)
        require({n for n,_ in observed}<=target and {n for n,_ in observed}<={n for i in support for n in raw[i-1]},
                'The checked missing word includes an unrelated physical name')
        forbids(raw,tuple(sorted(support)),pins(observed))
    return support


def validate(certificate,frame,upper,job):
    raw=frame.raw
    require(certificate['rank_in_50000']==job.rank and certificate['pair_compare_rank']==job.pair_rank
            and tuple(map(tuple,certificate['physical_role_ids']))==job.physical_spelling
            and tuple(certificate['physical_original_measurements'])==job.axes
            and tuple(certificate['protected_raw_positions'])==job.protected and len(set(job.protected))==16,
            'The exact physical pair or roster of sixteen changed')
    root=frozenset(i for i,row in enumerate(raw,1) if set(row)<=set(job.axes))
    require(root==frozenset(certificate['initial_wholly_measured_omissions']),'The proof started below the true maximum roster')
    protected=set(job.protected)
    sources=file_conditions(certificate,job)
    source_dependent={'actual_original_payer_disappears_in_literal_control','released_frozen_feeder_implication',
                      'protected_fine_rows_coarse_and_frozen_feeder_implications'}
    nodes=certificate['nodes']
    require(len(nodes)==certificate['node_count'],'Wrong branch count')
    cache={}
    tallies=Counter()
    all_positions=frozenset(range(1,len(raw)+1))

    def walk(index,omitted):
        if index is None:
            return False,False
        value=nodes[index]
        require(frozenset(value['omitted_physical_positions'])==omitted,'A branch jumps over a possible roster')
        if index in cache:
            return cache[index]
        active=set(all_positions-omitted)
        terminal=value.get('terminal')
        pure=not(terminal in source_dependent)
        closed=True
        if terminal in ('inherited_coarse_binding_released','released_frozen_feeder_implication'):
            verify_coarse_or_source(raw,upper,value,active,sources)
        elif terminal=='actual_original_payer_disappears_in_literal_control':
            verify_payer(value,raw,active,sources,protected)
        elif terminal=='required_physical_row_omitted':
            require(value['row'] in protected&omitted,'A required row did not disappear')
        elif terminal=='original_measurement_no_longer_appears':
            n=value['name']
            require(n in job.axes and all(n not in raw[i-1] for i in active),'A measured name still appears')
        elif terminal in ('protected_fine_rows_and_mandatory_coarse_laws','protected_fine_rows_coarse_and_frozen_feeder_implications'):
            verify_weak_clause(raw,job,upper,value,sources)
        elif terminal=='no_permitted_omission_in_certified_support':
            require(verify_obstruction(raw,job,value['obstruction'],active)<=protected,'An optional row in an exact proof was left untried')
        elif 'children' in value:
            support=verify_obstruction(raw,job,value['obstruction'],active)
            children=value['children']
            require(tuple(c['omit_row'] for c in children)==tuple(sorted(support-protected)),
                    'At least one feasible physical omission branch is missing')
            results=[]
            for child in children:
                result=walk(child['node'],omitted|{child['omit_row']})
                require(child['proves_empty']==result[0],'Incorrect recorded child closure')
                results.append(result)
            closed=all(a for a,b in results)
            pure=all(b for a,b in results)
        elif 'stop' in value:
            closed,pure=False,False
        else:
            raise ValueError('An unrecognized branch leaf was treated as evidence')
        require(closed==value['proves_empty'],'A stopped maximum is stated as excluded')
        cache[index]=closed,pure
        tallies[terminal or value.get('split_kind','open')]+=1
        return closed,pure

    closed,pure=walk(certificate['root_node'],root)
    require(closed==certificate['closed'] and len(cache)==len(nodes),'The root certificate or a recorded node was not verified')
    return {'rank':job.rank,'verified_closed':closed,'only_protected_coarse_and_original_tests_used':pure,
            'nodes_verified':len(cache),'roles':tallies}


def main():
    args=ArgumentParser(description=__doc__)
    args.add_argument('--directory',type=Path,default=RECEIPTS)
    args.add_argument('--start',type=int,default=0)
    args.add_argument('--end',type=int,default=22)
    args.add_argument('--output',type=Path)
    options=args.parse_args()
    start=perf_counter()
    frame,upper,jobs=inputs()
    receipts=[]
    for job in jobs[options.start:options.end]:
        path=options.directory/f'case-{job.rank}.json.gz'
        item=validate(read(path),frame,upper,job)
        receipts.append(item|{'sha256':digest(path)})
    summary={'raw_292_sha256':frame.raw_hash,'count':len(receipts),'closed':sum(row['verified_closed'] for row in receipts),
             'original_only_closed_ranks':[r['rank'] for r in receipts if r['verified_closed'] and r['only_protected_coarse_and_original_tests_used']],
             'files':receipts,'distinct_fresh_solver_checks_for_words':forbids.cache_info().currsize,'elapsed_seconds':perf_counter()-start}
    if options.output:
        with options.output.open('x') as out:
            json.dump(summary,out,indent=2)
            out.write('\n')
    print(json.dumps({k:v for k,v in summary.items() if k!='files'}))


if __name__=='__main__':
    main()
