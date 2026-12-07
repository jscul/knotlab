"""Check the actual 320-name W signs under literal relabelling on the two larger lowers."""
import json
from saved_fifths import D, ROOT, digest, read
from paid import canonical, laws
from wide_paid import Cadical195, admitted, cnf, literals, output, valid


def main():
    old=next((ROOT/'artifacts/ROUGH-CLOSING-WEIGHTS-20261206-001E').glob('*/paid_aligned/w100-n320/0009.json.gz'))
    prefix=D/'growth/w100-s00-through1280.json.gz';rings=read(prefix)['checkpoints']
    source=D/'sources/W-literal-at-three-sizes.json.gz';audit=read(source)
    assert digest(old)==audit['old_W_sha256'] and digest(prefix)==audit['growth_sha256']
    oldprop=read(old)['verified']['proposal'];allchecks={}
    for n in (320,640,1280):
        def translate(v):return v if v<320 else v+n-320
        old_tape=tuple(map(canonical,oldprop['tape']))
        tape=tuple((tuple(map(translate,p)),translate(z),f) for p,z,f in old_tape)
        base=tuple(map(tuple,rings[str(n)]['base']));grown=laws(tape);after=base+grown;before=after[:-1]
        axes=tuple(map(translate,oldprop['axes']));outs=tuple(map(translate,oldprop['outputs']))
        raw=audit['signed_results'][str(n)]
        source_for={}
        parent={}
        for j,q in enumerate(oldprop['parents']):
            parent[j]=list(q['losses']),tuple(map(translate,q['axes']))
            for k in q['cuts']:
                source_for['lower_'+str(k)]=(j,base[:k]+base[k+1:]+grown,base[k])
            k=q['mark']-1;source_for['birth_'+str(k+1)]=(j,base+grown[:k]+grown[k+1:],grown[k])
        def state(code,rowset,readnames,word):
            literal=int(code,16)
            assert valid(literal,rowset) and output(literal,readnames)==word
            return literal
        def paired(doc,st,ns,target,w,sign):
            pre=state(doc['before'],before,axes,w);assert output(pre,outs)==sign*2
            resolved=state(doc['after'],st,ns,target)
            assert pre%(1<<n)==resolved%(1<<n)==int(doc['same_original'],16)
        checks=0
        for w,c in zip(oldprop['losses'],raw['raw_signed_rows'],strict=True):
            assert w==c['lost_word'] and oldprop['axes'].index(oldprop['third'])==len(axes)-1
            sign=w[-1];assert output(state(c['before'],before,axes,w),outs)==sign*2 and c['after'] is None
            with Cadical195(bootstrap_with=cnf(after)) as late:assert not admitted(late,axes,w)
            sibling=w[:-1]+str(1-int(sign))
            paired(c['same_original_sibling'],after,axes,sibling,w,sign)
            assert set(r['label'] for r in c['cuts'])==set(source_for)
            for details in c['cuts']:
                cut=details['label'];side,kept,gone=source_for[cut]
                u=state(details['crossed_full_state'],kept,axes,w)
                crossed=''.join(str(int(sign)^(k==side)) for k in (0,1))
                assert output(u,outs)==crossed and not valid(u,(gone,))
                words,paxes=parent[side]
                restored=[tuple(-s for s in literals(paxes,q)) for q in words]
                with Cadical195(bootstrap_with=cnf(kept)+restored) as pure:
                    assert not admitted(pure,axes,w) and details['source_only_bypass'] is None
                if cut.startswith('birth_'):
                    paired(details['same_original_if_upper'],kept,(*axes,*outs),w+crossed,w,sign)
                checks+=1
        assert checks==36 and raw['width']==21
        allchecks[n]={'upper_writes':len(grown),'width':len(axes),'signed_original_and_parent_returns':checks,
                      'same_original_siblings':2,'upper_omissions_on_shared_complete_originals':4}
    return {'literal_receipt_sha256':digest(source),'old_W_sha256':digest(old),'signed_upper_tests_by_nested_size':allchecks,
            'scope':'Literal signed relations on the concrete rosters. Payment and full proper projections on an extended source are separate tests.'}
if __name__=='__main__':print(json.dumps(main(),indent=2))
