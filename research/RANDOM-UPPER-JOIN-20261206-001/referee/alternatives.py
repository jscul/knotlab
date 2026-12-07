"""Check all claimed same-payer old alternatives, jointly using literal complete models."""
from fractions import Fraction
from itertools import combinations
import json
from pathlib import Path
import sys
from time import perf_counter

from pysat.solvers import Cadical195
from check import C, HERE, fingerprint, good, holders, read


def verify(size, index):
    if size == 47:
        module = read(C/"module.json")["source_module"]
        base, tape = module["base"], module["physical_parent"]["moves"]
    else:
        receipt = read(HERE.parents[1]/"ALMOST-SURE-JOIN-SUPPLY-20261206-001/ambient/actual_three_full.json.gz")
        base, tape = receipt["lower"], receipt["physical_upper"]
    source = HERE.parent/"prices"/f"alternative_{size}.json"
    proofpath = source.with_name(f"alternative_witnesses_{size}.json.gz")
    data = read(source)[index]
    proof = read(proofpath)[str(data["age"])]
    rows = {tuple(sorted(row)) for row in base}
    age = data["age"]
    for pair, v, fresh in tape[:age-1]:
        rows.add(tuple(sorted((*pair,v))))
    pair, target, fresh = tape[age-1]
    p,q = pair
    assert not fresh and pair==data["designated_payer"] and target==data["intended_old_third"]
    n = max(max(row) for row in rows)+1
    held = holders(rows)
    assert sorted(held[tuple(pair)])==sorted(map(int,(k for k,v in data["syntax_excluded"].items() if v=="previously_written")))
    closed = set(data["other_legal_old_thirds"]) | {target}
    refused = {int(k):v for k,v in data["gate_refused_old_thirds"].items()}
    syntax = set(pair) | held[tuple(pair)]
    assert not (closed&refused.keys() or closed&syntax or refused.keys()&syntax)
    assert closed | refused.keys() | syntax == set(range(n))
    assert good(tuple(pair),held) and data["fresh_alternative_legal"]
    assert str(Fraction(9*(len(closed)-1),10*n*len(held)))==data["other_legal_same_payer_raw_mass"]
    assert str(Fraction(1,10*len(held)))==data["fresh_spelling_raw_mass"]

    models = [int(s,16) for s in proof["legal_old_full_states"]]
    all_bits = (1<<len(models))-1
    columns = [sum((s>>v & 1)<<i for i,s in enumerate(models)) for v in range(n)]
    differing = {(a,b):columns[a]^columns[b] for a,b in combinations(range(n),2)}
    for a,b,c in rows:
        assert differing[a,b] | differing[a,c] == all_bits
    disagree = columns[p]^columns[q]
    admissible = {z:disagree | columns[p]^columns[z] for z in closed}
    proposals = {z:tuple(sorted((*pair,z))) for z in closed}
    selective = 0
    for a,b,c in combinations(range(n),3):
        row=(a,b,c)
        ab=differing[a,b]; ac=differing[a,c]
        for i,j in ((0,0),(0,1),(1,0),(1,1)):
            if not i and not j and row in rows:
                continue
            cohort=(ab if i else all_bits^ab) & (ac if j else all_bits^ac)
            # A paid pair with opposite signs admits every third simultaneously.
            if cohort & disagree:
                continue
            selective += 1
            for z, valid in admissible.items():
                if i==j==0 and proposals[z]==row:
                    continue
                assert cohort&valid,(size,age,z,row,i,j)
    def cnf(rows):
        return [[sgn*(v+1) for v in row] for row in rows for sgn in (1,-1)]
    with Cadical195(bootstrap_with=cnf(rows)) as pre:
        for z, record in refused.items():
            trial=tuple(sorted((*pair,z)))
            ns=tuple(record["triple"]); w=record["missing_word"]
            pins=[(v+1)*(2*int(b)-1) for v,b in zip(ns,w)]
            assert (len(set(w))>1 or ns not in rows|{trial}) and pre.solve(assumptions=pins)
            with Cadical195(bootstrap_with=cnf(rows|{trial})) as after:
                assert not after.solve(assumptions=pins)
    return dict(lower=size,age=age,payer=pair,current_names=n,old_rivals=len(closed)-1,
                unacceptable_old=len(refused),syntax_exclusions=len(syntax),fresh_also_accepted=True,
                source_sha256=fingerprint(source),all_model_pool_sha256=fingerprint(proofpath),
                pool_models=len(models),literal_triples=n*(n-1)*(n-2)//6,
                cohorts_requiring_individual_third=selective)


if __name__=="__main__":
    start=perf_counter()
    if len(sys.argv)>1:
        result=verify(int(sys.argv[1]),int(sys.argv[2]))
    else:
        result=[verify(size,i) for size,number in [(47,3),(139,7)] for i in range(number)]
    print(json.dumps(result,indent=2))
    print(f"{perf_counter()-start:.3f}s",file=sys.stderr)
