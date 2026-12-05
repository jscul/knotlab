"""Read how the first repeated source was paid, and how its two old words affect birth 51."""
from itertools import product
import json
from pathlib import Path
import subprocess

from pysat.solvers import Minisat22

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
OUT=Path('artifacts')/HERE.name/(HERE.name+'-E001_free')
SEAL='55734fa180593362cf7ee8ef0c31ce4f3a72f5ad'
Q=(0,3,8,15)
TARGET=(0,3,32,15)
ORIGINALS=tuple(range(27))


def saved(kind):
    p=OUT/kind/'group-1.json'
    return json.loads(subprocess.check_output(['git','show',f'{SEAL}:{p}'],cwd=ROOT))


def pins(names,word):
    return [v+1 if b=='1' else -v-1 for v,b in zip(names,word,strict=True)]


def read(stage,names,fixed):
    clauses=[tuple(d*(v+1) for v in law) for law in stage for d in (-1,1)]
    result={}
    with Minisat22(bootstrap_with=clauses) as solver:
        for bits in product('01',repeat=len(names)):
            w=''.join(bits)
            if solver.solve(assumptions=fixed+pins(names,w)):
                state=sum(1<<(v-1) for v in solver.get_model() if v>0)
                assert all(0<sum((state>>i)&1 for i in law)<3 for law in stage)
                result[w]=hex(state)
    return result


def run():
    donor=saved('donors')
    history=saved('later')
    base=tuple(map(tuple,donor['base']))
    laws=tuple(map(tuple,history['births']))
    data={}
    for age in (16,22,30,41,51):
        ev=history['accepted_events'][age-1]
        pair=tuple(ev['held_pair'])
        prev=base+laws[:age-1]
        hits=[pos for pos,law in enumerate(prev) if set(pair)<=set(law)]
        assert hits==ev['payer_roster_indices'] and len(pair)==2
        data[age]={'knot':laws[age-1],'drawn_pair':pair,'who_held_it':[
            {'lower_index':i,'knot':prev[i]} if i<len(base) else {'birth':i-len(base)+1,'knot':prev[i]} for i in hits]}
    A,B,N=22,30,51
    d_index=5
    assert base[d_index]==(2,9,22)
    source_prefix=base[:d_index]+base[d_index+1:]+laws[:A-1]
    missing={}
    for pair in ((2,9),(2,22),(9,22)):
        missing[','.join(map(str,pair))]={
            'donors_with_lower_omitted_before_M':[k for k in source_prefix if set(pair)<=set(k)],
            'physical_draws_through_N':[e['birth'] for e in history['accepted_events'][:N] if tuple(e['held_pair'])==pair],
        }
    signed={}
    for target,old,ordinary in [('0010','0000','0010'),('1101','1111','1101')]:
        assert old in ('0000','1111') and ordinary not in ('0000','1111')
        source={}
        for age,omit in ((A,()),(B,(A,))):
            before=base+tuple(law for i,law in enumerate(laws[:age-1],1) if i not in omit)
            source[age]=read(before,laws[age-1],pins(Q,old))
            assert source[age] and set(source[age])<={'000','111'}
        ports={}
        for erased in ((),(A,),(B,),(A,B)):
            key='+'.join(map(str,erased)) or 'none'
            ports[key]={}
            before=base+tuple(law for i,law in enumerate(laws[:N-1],1) if i not in erased)
            for word in (old,ordinary):
                constraint=pins(TARGET,target)+pins(Q,word)
                pre=read(before,laws[N-1],constraint)
                post=read(before+(laws[N-1],),laws[N-1],constraint)
                assert post.keys()==(pre.keys()-{'000','111'})
                ports[key][word]={'before':pre,'after':post}
        signed[target]={'original_source_word':old,'old_allowed_source_word':ordinary,'source_operand_words':source,'birth51_operand_words':ports}
    return {'sealed_history':SEAL,'physical_payers':data,'three_lower_pairs':missing,'Q':Q,'target':TARGET,'signed':signed}


if __name__=='__main__':
    data=run()
    f=HERE/'birth51.json'
    if f.exists():
        assert json.loads(f.read_text())==json.loads(json.dumps(data))
    else:
        with f.open('x') as out:
            json.dump(data,out,indent=2);out.write('\n')
    for sign,item in data['signed'].items():
        print(sign,{w:list(row['before']) for w,row in item['birth51_operand_words']['22+30'].items()})
