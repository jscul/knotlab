"""Literal fifth-level audit on the two explicitly supplied fourth parents, both complete originals."""
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'research/ROUGH-CLOSING-WEIGHTS-20261206-001/referee'))
from wide_paid import Cadical195, canonical, check, cnf, four_supplied_copies, laws, literals, output, read, valid


def per_unit_controls(base,w,sides,n):
    top=w['proposal']
    outputs=tuple(top['outputs'])
    aged=tuple(map(canonical,top['tape']))
    ids=range(n)
    reached=[]
    pairs=[''.join(p) for p in product('01',repeat=2)]
    for record in w['same_complete_inputs_on_both_parents']:
        u=int(record['fixed_original'],16)
        complement=tuple((u>>v)&1 for v in ids)
        pins=literals(ids,complement)
        value=record['word'][top['axes'].index(top['third'])]
        assert record['word'] in top['losses']
        for i,(separate,entry) in enumerate(zip(sides,record['individual'],strict=True)):
            tape,out=separate
            stage=base+laws(tape)
            with Cadical195(bootstrap_with=cnf(stage)) as solve:
                assert entry['output']==out and int(value)==entry['allowed_value']
                assert solve.solve(assumptions=(*pins,*literals((out,),value)))
                assert not solve.solve(assumptions=(*pins,*literals((out,),str(1-int(value)))))
            state=int(entry['full_state'],16)
            assert state%(1<<n)==u and valid(state,stage) and output(state,(out,))==value
        assert {tuple(rec['order']) for rec in record['serial_orders']}=={(0,1),(1,0)}
        for serial in record['serial_orders']:
            previous=0
            tape=[]
            chosen={}
            for j in serial['order']:
                component,out=sides[j]
                def shift(k): return k+previous if k>=n else k
                tape.extend((tuple(shift(v) for v in p),shift(z),f) for p,z,f in component)
                chosen[j]=shift(out)
                previous+=sum(f for p,z,f in component)
            outs=tuple(chosen[j] for j in range(2))
            assert list(outs)==serial['outputs']
            stage=base+laws(tuple(tape))
            with Cadical195(bootstrap_with=cnf(stage)) as solve:
                for pair in pairs:
                    asserted=serial['pair_words'][pair]
                    assert solve.solve(assumptions=(*pins,*literals(outs,pair)))==(asserted is not None)==(pair==value*2)
                    if asserted is not None:
                        state=int(asserted,16)
                        assert state%(1<<n)==u and valid(state,stage) and output(state,outs)==pair
        with Cadical195(bootstrap_with=cnf(base+laws(aged[:-1]))) as solve:
            for pair in pairs:
                assert solve.solve(assumptions=(*pins,*literals(outputs,pair)))==(pair==value*2)
        reached.append({'assigned_original':hex(u),'forced_pair_at_two_orders_and_after_prep':value*2})
    return reached


def main():
    archive=next((ROOT/'artifacts/ROUGH-CLOSING-WEIGHTS-20261206-001E').glob('*/calibration/supplied_fourth.json.gz'))
    new=next((ROOT/'artifacts/FIFTH-JOIN-AND-CRITICAL-WEIGHT-20261206-001D').glob('*/calibration/fourth_and_synthetic_fifth.json.gz'))
    old=read(archive)['supplied']
    evidence=read(new)['supplied_fifth']
    assert sha256(archive.read_bytes()).hexdigest()==evidence['source_sha256']
    four=four_supplied_copies(old)
    n=old['real_original_count']; nn=evidence['n']
    assert nn==2*n-1 and evidence['artificial_shared_original'][0]==11
    prior=old['proposal']
    w=evidence['same_paid_route_control']['first_witness']
    physical=w['proposal']; whole=tuple(map(canonical,physical['tape']))
    assert physical['serial_order']==[0,1]
    parts=[]; lows=[]
    for j,(start,mark) in enumerate(((0,46),(46,92))):
        lower=tuple(map(tuple,evidence['base'][j*124:(j+1)*124])); lows.append(lower)
        left=sorted({v for row in lower for v in row}-{11})
        m={11:11}|dict(zip((v for v in range(n) if v!=11),left,strict=True))
        def rename(v): return m[v] if v<n else v-n+nn
        def copy(o):
            p,z,f=canonical(o)
            return tuple(sorted(rename(v) for v in p)),rename(z),f
        assert lower==tuple(tuple(sorted(rename(v) for v in row)) for row in old['base'])
        component=tuple(map(copy,prior['tape']))
        if j==0: assert whole[start:mark]==component
        else:
            offset=sum(f for p,z,f in parts[0][0])
            def lift(v): return v+offset if v>=nn else v
            assert whole[start:mark]==tuple((tuple(lift(v) for v in p),lift(z),f) for p,z,f in component)
        parts.append((component,rename(prior['third'])))
    base=lows[0]+lows[1]
    assert {v for r in lows[0] for v in r}&{v for r in lows[1] for v in r}=={11}
    common=per_unit_controls(base,w,parts,nn)
    return {'supplied_fifth_receipt_sha256':sha256(new.read_bytes()).hexdigest(),
            'check_of_fourth_copy_source':four,'identical_supplied_fourth_parent_histories':len(parts),
            'physically_shared_originals':[11],'separate_signed_whole_original_tests':common,
            'joint_paid_audit':check(base,nn,w,32)}
if __name__=='__main__':
    print(json.dumps(main(),indent=2))
