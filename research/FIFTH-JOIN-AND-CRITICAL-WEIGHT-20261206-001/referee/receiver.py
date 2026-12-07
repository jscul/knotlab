"""Direct physical proof of the surviving output and its own next available fresh payer."""
from pathlib import Path
import json

from saved_fifths import D, ROOT, digest, read
from paid import canonical
from wide_paid import Cadical195, cnf, laws, literals, output, valid


def check(base,n,winner):
    p=winner['proposal'];raw=winner['raw']
    old=tuple(map(canonical,p['tape']))
    stage=base+laws(old);g=p['third'];target=p['axes'];outs=p['outputs']
    h,=set(old[-1][0])-{g};pair=tuple(sorted((g,h)))
    containing=[k for k in stage if g in k]
    assert containing==list(laws(old[-2:])) and all(h in k for k in containing)
    assert sum(set(pair)<=set(k) for k in stage)==2
    proof=winner.get('surviving_output_and_recurrence',winner.get('output_and_next_payer'))
    assert sorted(proof['held_pair_for_a_further_fresh_birth'])==list(pair)
    assert list(map(tuple,proof['both_incident_knots']))==containing
    def mates(v):return {frozenset(k)-{v} for k in stage if v in k}
    assert not mates(g)&mates(h)
    restore=[]
    for s in raw['signs']:
        word=s['word'];val=int(word[target.index(g)]);pre=int(s['before'],16)
        assert valid(pre,stage[:-1]) and output(pre,target)==word
        assert output(pre,outs)==str(val)*2 and h in outs
        twin=pre^(1<<g);assert valid(twin,stage) and pre%(1<<n)==twin%(1<<n)==int(s['original'],16)
        original_axes=[i for i in target if i<n]
        pins=literals(original_axes,(int(word[target.index(q)]) for q in original_axes))
        with Cadical195(bootstrap_with=cnf(stage)) as late:
            assert late.solve(assumptions=(*pins,*literals((g,),[1-val])))
            assert not late.solve(assumptions=(*pins,*literals((g,),[val])))
        # Every preloss assignment forces its companion to val on the designated originals.
        # The only preloss incidence of g is the preparation. Both incident rows then contain
        # g opposite h after the single-bit reversal, disposing of every full original at once.
        with Cadical195(bootstrap_with=cnf(stage[:-1])) as early:
            assert not early.solve(assumptions=(*pins,*literals((h,),[1-val])))
        restore.append({'receiving_original_sign':1-val,'excluded_grown_sign':val,'unchanged_other_variables':True})
    assert {v['receiving_original_sign'] for v in restore}=={0,1}
    return {'signed_output_and_next_payer':list(pair),'actual_rows_containing_the_output':[list(k)for k in containing],
            'outside_pair_shared_as_a_link_of_both_payers':False,'fresh_is_available_by_whole_stage_ternary_criterion':True,
            'every_preloss_state_has_a_single_output_reversal':restore,'next_write_is_only_an_available_offer':True}


def main():
    where=Path(__file__).resolve().parent.parent/'paid_cost'
    native=read(D/'growth/w100-s00-through1280.json.gz')['checkpoints']
    out={}
    for n in (640,1280):
        rs=read(where/f'W{n}_receipt.json');q=read(where/rs['proof_file'])
        assert rs['proof_sha256']==digest(where/rs['proof_file'])
        base=tuple(map(tuple,native[str(n)]['base']))
        out[f'archived_W_port_{n}']=check(base,n,q['real_width21_read'])
    for path in sorted((D/'accelerated/partial').glob('*/fourth-*.json.gz')):
        s=read(path)
        if not s['actually_paid']:continue
        entry=s['scientific_result']
        if 'previous_fully_paid_witness' in entry:entry=read(ROOT/entry['previous_fully_paid_witness'])
        out[path.parent.name+'/'+path.name]=check(tuple(map(tuple,native['640']['base'])),640,entry['verified'])|{'partial_source_sha256':digest(path)}
    return out

if __name__=='__main__':print(json.dumps(main(),indent=2))
