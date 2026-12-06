"""Direct small-source permutation reader; all schedules of a specified five-name-anchored marked roster."""

from collections import Counter
from functools import lru_cache
from itertools import combinations, permutations
import json
from pathlib import Path
import sys


HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/'READ-PAIRS-20261206-001/referee'))
from history import readings
from small import canonical


@lru_cache(maxsize=1)
def positive():
    legal={}
    for rows,candidates,wanted,names in readings((0,1,2),9):
        for p,z in wanted.items():
            key,maps=canonical(names,tuple(sorted(rows)),p,False)
            directive={-1 if z is None else f[z] for f in maps}
            assert len(directive)==1
            target=directive.pop()
            assert legal.setdefault(key,target)==target
    return legal


@lru_cache(maxsize=None)
def menu(pattern):
    rows=tuple(tuple(t) for t in pattern)
    ns=tuple(sorted({v for t in rows for v in t}))
    counts=Counter(p for t in rows for p in combinations(t,2))
    output={}
    for p,k in counts.items():
        if k!=1:
            continue
        key, maps=canonical(ns, rows, p,False)
        if key in positive():
            z=positive()[key]
            thirds={('fresh' if z==-1 else next(v for v in ns if f[v]==z)) for f in maps}
            assert len(thirds)==1
            output[''.join(p)]=thirds.pop()
    return output


def project(pattern):
    names=tuple(sorted(set(''.join(pattern)))); full=[]
    for state in range(1<<len(names)):
        bits={v:(state>>i)&1 for i,v in enumerate(names)}
        if all(len({bits[x] for x in t})>1 for t in pattern):
            full.append(bits)
    for t in combinations(names,3):
        words={tuple(s[x] for x in t) for s in full}
        assert len(words)==(6 if ''.join(t) in pattern else 8)
    return len(full), sorted({''.join(str(s[v]) for v in 'ABCDE') for s in full}) if set('ABCDE')<=set(names) else None


def transitions(roster,action):
    names=set(''.join(roster)); new=set(action)-names; current=menu(tuple(sorted(roster)))
    correct=[]
    for p,z in current.items():
        if set(p)<=set(action):
            w,=set(action)-set(p)
            if (z=='fresh' and new=={w}) or (z==w and not new):
                correct.append(p)
    return sorted(correct)


def check(mark, desired, opposite, read, use):
    history=[]; base=('ABC',)
    for n in range(4):
        row=mark[n]; before=tuple(sorted((*base,*mark[:n])))
        paths=transitions(before,row)
        assert paths
        history.append({'roster':before,'menu':menu(before),'new_row':row,'possible_payments':paths,
                        'binary_states':project(before)[0]})
    end=tuple(sorted((*base,*mark))); core=('ABC','ACD','BCE')
    assert menu(end).get(desired)=='fresh' and opposite not in menu(end)
    assert menu(core)[desired]==menu(core)[opposite]=='fresh'
    assert transitions(end,read)==[desired]
    later=tuple(sorted((*end,read))); use_payers=transitions(later,use)
    assert use_payers and 'H' in use and 'H' not in ''.join(end)
    all_orders=[]; dead=[]
    for order in permutations(mark):
        present=base
        for action in order:
            if not transitions(present,action):
                dead.append({'attempt':order,'first_blocked':action}); break
            present=tuple(sorted((*present,action)))
        else:
            all_orders.append(order)
    assert all_orders
    true='ACD' if desired=='BE' else 'BCE'
    false='BCE' if true=='ACD' else 'ACD'
    assert all(t.index(true)<t.index(false) for t in all_orders)
    reduced=[t for t in mark if t not in {true,false}]
    controls={}
    for remove in (reduced,[reduced[-1]]):
        roster=tuple(sorted(set(end)-set(remove)))
        controls[','.join(remove)]={'roster':roster,'menu':menu(roster),'five_words':project(roster)[1]}
    assert project(end)[1]==project(core)[1] and len(project(end)[1])==16
    return {'protected_history':history,'marked':{'roster':end,'menu':menu(end),'five_words':project(end)[1]},
            'read':read,'further_use':use,'further_payment_options':use_payers,'word_counts':
            [project(t)[0] for t in (end,later,tuple(sorted((*later,use))))], 'controls':controls,
            'all_permutations_of_the_exact_extra_and_core_rows':24,'lawful_orderings_of_those_rows':all_orders,
            'blocked_permutations':dead}


if __name__=='__main__':
    out={'early_D':check(('ACD','ABF','BFG','BCE'),'BE','AD','BEH','BGH'),
         'early_E':check(('BCE','ABF','AFG','ACD'),'AD','BE','ADH','AGH')}
    print(json.dumps(out,indent=2))
