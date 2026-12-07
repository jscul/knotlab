"""Authenticate the larger original payer lists and the separate W eligibility at 640."""
import json
from itertools import combinations
import numpy as np

from saved_fifths import D, ROOT, costs, digest, read

def main():
    src=D/'growth/w100-s00-through1280.json.gz';prefixes=read(src)
    plan=D/'native_1280_source_plan.json';p=read(plan)
    old=next((ROOT/'artifacts/ROUGH-CLOSING-WEIGHTS-20261206-001E').glob('*/paid_aligned/w100-n320/0009.json.gz'))
    assert p['same_native_growth_sha256']==digest(src) and p['W_sha256']==digest(old)
    w=read(old)['verified'];axes={v for v in w['proposal']['axes'] if v<320};old_cuts={lo for lo,up in w['raw']['interventions'].values() if lo is not None}
    assert axes==set(p['original_W_axes']) and len(old_cuts)==16
    def data(n):
        base=prefixes['checkpoints'][str(n)]['base'];(d,_),_=costs(base)
        pairs=sorted({p for r in base for p in combinations(sorted(r),2)})
        return d,pairs
    d,held=data(1280)
    assert p['base_sha256']==prefixes['checkpoints']['1280']['base_sha256'] and len(held)==p['total_held_pairs']
    def sortkey(a,pair):
        return max(d[a,v]+d[v,a] for v in pair),pair
    centers=[(2*s+1)*1280//64 for s in range(32)]
    broad=sorted({q for a in centers for q in sorted(held,key=lambda pair:sortkey(a,pair))[:8]})
    assert p['opened_frames'][0]['center_names']==centers and list(map(tuple,p['opened_frames'][0]['payers']))==broad
    ranked=[]
    for x in axes:
        private=np.array(sorted(axes-{x}))
        f=set(np.nonzero((d[private,:]==d[private,x,None]+d[None,x,:]).all(axis=0))[0].tolist())-set(private)
        b=set(np.nonzero((d[:,private]==d[:,x,None]+d[None,x,private]).all(axis=1))[0].tolist())-set(private)
        guys=f&b
        payers=sorted([q for q in held if set(q)<=guys],key=lambda pair:sortkey(x,pair))
        ranked.append((len(payers),x,len(guys),len(f-{x}),len(b-{x}),payers[:64]))
    ranked.sort(key=lambda b:(-b[0],b[1]))
    for ob,(size,x,allowed,forward,backward,rows) in zip(p['all_W_shared_locations'],ranked,strict=True):
        assert (size,x,allowed,forward,backward,rows)==(ob['available_original_payers'],ob['shared_with_W'],ob['eligible_original_count'],ob['private_forward'],ob['private_reverse'],list(map(tuple,ob['payers'])))
    assert p['opened_frames'][1:]==[r for r in p['all_W_shared_locations'] if r['payers']][:4]
    oldplan=read(D/'sources/w100-s00-n640-W-geometry.json')
    top640p=D/'sources/w100-s00-n640-C-topology.json.gz'
    assert oldplan['receipts']=={'growth':digest(src),'paid_W':digest(old),'fourth_Bank':digest(top640p)}
    d,_=data(640);score={'one_measured_original':0,'distinct32':0,'weak_forward':0,'weak_reverse':0,'both':0}
    for item in read(top640p)['fourth_role_spellings']:
        both=axes&set(item['axes'])
        if len(both)!=1:continue
        score['one_measured_original']+=1
        if old_cuts&set(item['actual_cut_indices']):continue
        score['distinct32']+=1
        x,=both
        a,b=np.ix_(sorted(axes-{x}),sorted(set(item['axes'])-{x}))
        f=bool((d[a,b]==d[a,x]+d[x,b]).all());r=bool((d[b,a]==d[b,x]+d[x,a]).all())
        score['weak_forward']+=f;score['weak_reverse']+=r;score['both']+=f and r
    assert score==oldplan['ledger'] and oldplan['only_a_proposed_port']
    return {'true_native_1280_plan_hash':digest(plan),'W_640_counterparts_before_any_payment':score,
            'actual_1280_held_payers':len(held),'opened_general_payer_count':len(broad),
            'opened_W_shared_points_and_counts':[[r['shared_with_W'],len(r['payers'])] for r in p['opened_frames'][1:]]}
if __name__=='__main__':print(json.dumps(main(),indent=2))
