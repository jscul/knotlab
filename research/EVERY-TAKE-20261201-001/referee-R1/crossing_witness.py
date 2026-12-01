"""Resolve a named departure and verify three strict triples carrying two signs."""

import argparse
import gzip
import json
from pathlib import Path
from time import monotonic

from pysat.solvers import Solver

from crossing import stage_crossings
from replay_growth import census_stars, iter_saved, replay
from top_images import bitmask, checked_witness, law_clauses, majority_rows


def certify(laws, example):
    blocks = sorted({b for t in example['triples'] for b in t})
    names = sorted({x for law in laws for x in law})
    n = max(names)+1
    outputs = {b:n+1+i for i,b in enumerate(blocks)}
    maxv = n+len(blocks)
    clauses = law_clauses(laws)
    for b,t in outputs.items():
        clauses.extend(majority_rows([x+1 for x in b],t))
    full = bitmask(names)
    masks = [bitmask(law) for law in laws]
    triple_checks = []
    ambiguity_checks = []
    with Solver(bootstrap_with=clauses) as sat:
        for triple in example['triples']:
            words = {}
            for k in range(8):
                assumptions = [outputs[b] if k & (1<<i) else -outputs[b] for i,b in enumerate(triple)]
                if sat.solve(assumptions=assumptions):
                    raw = checked_witness(sat,full,masks)
                    literal = sum(((raw & bitmask(b)).bit_count()>=2) << i for i,b in enumerate(triple))
                    assert literal==k
                    words[''.join(str((k>>i)&1) for i in range(3))] = hex(raw)
            assert len(words)==6 and '000' not in words and '111' not in words
            triple_checks.append(words)
    duplicate = [[(v+maxv) if v>0 else (v-maxv) for v in row] for row in clauses]
    equalities = []
    for i,law in enumerate(laws):
        selector = 2*maxv+i+1
        for x in law:
            v=x+1
            equalities.extend(([-selector,-v,v+maxv],[-selector,v,-v-maxv]))
    with Solver(bootstrap_with=clauses+duplicate+equalities) as sat:
        for b,t in outputs.items():
            assert all(len(set(b)&set(law))<=1 for law in laws)
            witnesses = []
            for j,law in enumerate(laws):
                assert sat.solve(assumptions=[t,-(t+maxv),2*maxv+j+1])
                solution = set(sat.get_model())
                raw0 = bitmask(x for x in names if x+1 in solution)
                raw1 = bitmask(x for x in names if x+1+maxv in solution)
                assert not ((raw0^raw1) & masks[j])
                assert all(0 < (raw & m) < m for raw in (raw0,raw1) for m in masks)
                assert (raw0 & bitmask(b)).bit_count()>=2 and (raw1 & bitmask(b)).bit_count()<2
                witnesses.append([hex(raw0),hex(raw1)])
            ambiguity_checks.append(dict(block=b,law_order_witnesses=witnesses))
    return triple_checks,ambiguity_checks


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('inventory',type=Path)
    p.add_argument('detail',type=Path)
    p.add_argument('--output',type=Path,required=True)
    args=p.parse_args()
    begin=monotonic()
    with gzip.open(args.detail,'rt') as f:
        refs = sorted(tuple(key) for line in f for row in [json.loads(line)]
                      if row['by_size_with_two_realized_sign_blocks'] for key in row['refs'])
    ref = refs[0]
    with gzip.open(args.inventory,'rt') as f:
        stage = next(r for line in f for r in [json.loads(line)] if list(ref) in r['refs'])
    raw = next(r for r in iter_saved(('DEV',)) if (r['mode'],r['start'],r['history'])==ref[:3])
    growth = replay(raw)
    laws = [list(law) for law in growth.stages[ref[3]].rows]
    assert laws == stage['stage']
    i,alternate = raw['deviation']
    take = growth.takes[i]
    assert take.chosen == alternate and take.distinction != max(take.candidates)
    example = {}
    counts = stage_crossings(stage['triples'],joint_example=example)
    assert len(example['triples'])==3 and len({s['shared_block'] for s in example['signs']})>=2
    col_for = {b:g for g,group in enumerate(example['groups']) for b in group}
    assert all(sorted(col_for[b] for b in t)==[0,1,2] for t in example['triples'])
    words,states = certify(laws,example)
    result = dict(ref=ref, stage_hash=growth.stages[ref[3]].stage_hash, census_start=census_stars(ref[1]),
                  raw_laws=laws, take=dict(index_zero_based=i,round=take.round,
                      birth_index_in_round_zero_based=take.birth_index, parent_names=take.parents,
                      birth_kind=take.kind,candidates=take.candidates,chosen=take.distinction,
                      newest_available=max(take.candidates)),
                  stage_counts=counts, witness=example, six_word_raw_witnesses=words,
                  single_law_ambiguity_raw_witnesses=states, seconds=monotonic()-begin)
    args.output.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(ref=ref,take=result['take'],witness=example,seconds=result['seconds'])))


if __name__=='__main__':
    main()
