"""Physical component and recent-helper certificates. Input widths are unrestricted."""
from collections import Counter
from itertools import combinations, product
import argparse
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys

from pysat.solvers import Cadical195


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PREVIOUS = ROOT/'research/RANDOM-UPPER-JOIN-20261206-001'
C = next((ROOT/'artifacts/FIFTH-JOIN-TAIL-20261206-001C').glob('*E001*'))
THREE = ROOT/'research/ALMOST-SURE-JOIN-SUPPLY-20261206-001/ambient/actual_three_full.json.gz'


def read(path):
    data=path.read_bytes()
    return json.loads(gzip.decompress(data) if path.suffix=='.gz' else data)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def physical(row):
    p,z,_=row
    return tuple(sorted((*p,z)))


def cnf(rows):
    return [[sgn*(v+1) for v in t] for t in rows for sgn in (1,-1)]


def pin(v,b):
    return (v+1)*(2*int(b)-1)


def parts(upper, originals):
    groups=[]
    for row in upper:
        g=set(row)-originals
        if not g:continue
        touching=[s for s in groups if s&g]
        if touching:
            g.update(*touching)
            groups=[s for s in groups if s not in touching]
        groups.append(g)
    return sorted((sorted(g) for g in groups),key=min)


def analyse(base,tape,menu=None):
    originals={v for t in base for v in t}; names=set(originals)
    stage=list(map(tuple,base))
    births={};marks=[];rows=[];true_upper=[]
    for age,move in enumerate(tape,1):
        pair,z,f=move;p,q=pair;knot=physical(move)
        assert any(p in t and q in t for t in stage)
        assert knot not in stage and len(set(knot))==3 and (z not in names)==f
        if f:
            births[z]=age
        else:
            grouped=parts(true_upper,originals)
            paygroup=next((g for g in grouped if p in g or q in g),[])
            assert not paygroup or all(v in originals or v in paygroup for v in pair)
            last=tape[age-2] if age>=2 else None
            just=last[1] if last is not None and last[2] and last[1] in pair else None
            older=(set(pair)-{just}).pop() if just is not None else None
            prefactor=(just is not None and older in last[0])
            names_legal=(set(menu[age]['other_legal_old_thirds']) if menu is not None else names-set(pair)-{z}-
                         {next(v for v in tr if v not in pair) for tr in stage if set(pair)<=set(tr)})
            outscope=sorted(v for v in names_legal if v not in originals and v not in paygroup)
            previous_helpers={r['helper']:r['age'] for r in marks if r['helper'] is not None}
            oldrows=[r['age'] for r in marks]
            a={'age':age,'width':len(names),'payer':pair,'intended':z,'L':len(names_legal),
               'original_alternatives':len(names_legal&originals),'previous_actual_old_births':oldrows,
               'grown_components_before':grouped,'payer_component':paygroup,'other_component_old_alternatives':outscope,
               'payer_fresh_age':births.get(just),'newest_payer':just,'persistent_coholder':older,'common_helper_identity':prefactor,
               'old_helper_ages':previous_helpers,'direct_earned_payer_birth':previous_helpers.get(older)}
            if prefactor and all(m['helper'] is not None for m in marks):
                a['other_earned_helpers_on_separate_components']=(sorted(set(outscope)&previous_helpers.keys())
                                 if older in previous_helpers else [])
            rows.append(a)
            marks.append({'age':age,'helper':just if prefactor else None})
        names.add(z); stage.append(knot); true_upper.append(knot)
    return rows


def both_payers_square():
    src=read(C/'module.json')['source_module']
    base=list(map(tuple,src['base'])); tape=src['physical_parent']['moves']
    pre=base+[physical(r) for r in tape[:9]]
    pair=tape[9][0];assert pair==[49,53] and tape[8][1]==53 and tape[8][2]
    source=next((ROOT/'proofs/FIFTH-JOIN-TAIL-20261206-001P').glob('*/base_interface.json'))
    U=int(read(source)['all_four_pairs_at_one_original']['0'],16)
    bounds=[pin(v,U>>v&1) for v in range(47)]
    b=U&1;post=pre+[tuple(sorted((*pair,0)))]
    results=[]
    for rows in [pre,post]:
        with Cadical195(bootstrap_with=cnf(rows)) as solver:
            states={}
            for bits in product(range(2),repeat=2):
                if solver.solve(assumptions=bounds+[pin(v,s) for v,s in zip(pair,bits)]):
                    full=sum(1<<(q-1) for q in solver.get_model() if q>0)
                    assert all(len({full>>v&1 for v in tri})==2 for tri in rows)
                    states[''.join(map(str,bits))]=hex(full)
            results.append(states)
    assert set(results[0])-set(results[1])=={str(b)*2} and len(results[0])==4
    return {'n':47,'age':10,'payer':pair,'old_original':0,'fixed_original':hex(U),
            'before':results[0],'after':results[1],'unearned_payer_fresh_immediately_before':53}


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--input',type=Path,help='A JSON object with lower and physical_upper in the archived move format.')
    args=parser.parse_args()
    if args.input:
        r=read(args.input);payload={'gate':'syntax_only_before_full_ternary_filter','marks':analyse(r['lower'],r['physical_upper'])}
    else:
        one=read(C/'module.json')['source_module']; three=read(THREE)
        sets={47:(one['base'],one['physical_parent']['moves']),139:(three['lower'],three['physical_upper'])}
        summaries={}
        for n,(base,tape) in sets.items():
            path=PREVIOUS/'prices'/f'alternative_{n}.json'; menu={v['age']:v for v in read(path)}
            summaries[n]={'menu_sha256':digest(path),'marks':analyse(base,tape,menu)}
        payload={'registered_inputs':summaries,'role_swap_control':both_payers_square()}
    print(json.dumps(payload,indent=2))


if __name__=='__main__':
    main()
