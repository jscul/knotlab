"""Compare every tail row and its literal signed models to the producer and the earlier refusal."""
from collections import Counter
from functools import lru_cache
from itertools import combinations
import json

from tail import HERE, ROOT, D, Signed, digest, read


def main():
    ta=next((ROOT/'artifacts/FIFTH-JOIN-TAIL-20261206-001A').glob('*/signed.json.gz'))
    roster=read(ta);ind=read(HERE/'signed.json.gz')
    previous=read(D/'sources/w100-s00-n640-C-topology.json.gz');bank=read(ROOT/previous['original_bank']['file']); roles=bank['roles']
    model=Signed(bank,previous);base=tuple(map(tuple,bank['base']));actual=roster['tail_rows']
    bank_pairs={p for row in base for p in combinations(row,2)}
    @lru_cache(None)
    def proof_identity(index):
        fields=[]
        for role in previous['fourth_role_spellings'][index]['role_ids']:
            parents=roles[role]['proof']['parents']; pieces=[]
            for source in parents:
                named=set(source['earlier_original_footprint'])|set(dict(source['old_original_pins']))
                feeds=set()
                for c in source['first_joins']:
                    named.update(c['public'])
                    for f in c['feeds']:
                        payer=tuple(sorted([f['measured'],f['hidden']]))
                        named.update(payer);feeds.add(payer)
                repl=source['replaced_original']; donors={tuple(v for v in r if v!=repl) for r in base if repl in r}
                pieces.append((named,feeds,donors))
            fields.append((role,pieces))
        declared=set().union(*(part[0] for _,src in fields for part in src),*(set(dict(roles[r]['proof']['signed_original_pins'])) for r,_ in fields))
        fixed=[set().union(*(u[1] for u in src)) for _,src in fields];available=[set().union(*(u[1]|u[2] for u in src)) for _,src in fields]
        repeated_F=(fixed[0]&fixed[1])|set().union(*(src[0][1]&src[1][1] for _,src in fields))
        local_A={(r,p)for r,src in fields for p in src[0][2]&src[1][2]}
        other_A=((available[0]&available[1])-(fixed[0]&fixed[1]))|set().union(*((src[0][2]&src[1][1])|(src[1][2]&src[0][1]) for _,src in fields))
        return declared,fixed[0]|fixed[1],set().union(*(u[2] for _,src in fields for u in src)),repeated_F,local_A,other_A
    counts=Counter(); live=[]; common_right=set(); match_source=Counter()
    ref=next(r for r in previous['fifth_signed'] if not r['failed'])
    old_right=ref['fourth_indices'][1]; rr=previous['fourth_role_spellings'][old_right]
    assert rr['role_ids']==[3537,4064] and old_right==22603
    right_pins=model.parent(old_right)[0]; mask=(1<<bank['n'])-1
    db=roster['source_pair_flags_by_row']
    signature_fields=('position','shared','fourth_indices','pairing_order_group','original_pins','relative_parent_complement','literal_cuts','failed','failed_cuts','retained_payers_missing')
    for r,independent,fl in zip(actual,ind,db,strict=True):
        assert all(r[k]==independent[k] for k in signature_fields),r['position']
        l,h=r['fourth_indices'];x=r['shared'][0]; left,right=map(proof_identity,(l,h))
        all_cross={p for p in bank_pairs if any(a in left[0]-{x} and b in right[0]-{x} for a,b in (p,p[::-1]))}
        assert set(map(tuple,fl['declared_origins_by_side']))==set(map(tuple,[sorted(left[0]),sorted(right[0])]))
        assert all_cross=={tuple(q['pair']) for q in fl['all_cross_pairs_on_declared_origins_apart_from_x']}
        a,b=left,right
        rules=[bool(all_cross),bool(a[1]&b[1]),bool(a[3] or b[3]),bool(a[4] or b[4]),bool(a[5] or b[5]),bool(((a[1]|a[2])&(b[1]|b[2]))-(a[1]&b[1])),any(x in t for t in a[2]|b[2]),False]
        assert list(fl['flags'].values())==rules and fl['x_in_archived_fourth_introductions_by_side']==[None,None]
        key=bool(r['failed']); counts['rejected' if key else 'signed']+=1
        if r['failed']:continue
        common_right.add(h);live.append(r['position']); assert dict(r['original_pins'])[x]==r['shared'][1]==1
        assert set(right_pins)<=set(map(tuple,r['original_pins'])) and not r['relative_parent_complement']
        assert (4064,(77,92)) in right[4] and [i for i,r in enumerate(base) if {77,92}<=set(r)]==[137,141]
        oldA=model.b.pin(model.parent(l)[1],model.parent(h)[1]);cur=tuple(map(tuple,r['original_pins']))
        for label,ss,cut,extra in [('intact',r['complete_originals_hex'],None,cur),('old_A',r['A_context_originals_hex'],None,oldA),*(('cut',cell['words'],cell['index'],cur) for cell in r['lower_cut_full_originals_hex'])]:
            a,b=map(lambda code:int(code,16),ss);assert a^b==mask
            assert all(((a>>v)&1)==t for v,t in extra)
            assert model.b.faults(a)==model.b.faults(b)==(() if cut is None else (cut,))
            match_source[label]+=2
        assert [el['index']for el in r['lower_cut_full_originals_hex']]==r['literal_cuts']
    assert len(live)==68 and common_right=={old_right} and live==roster['flagged_signed_positions'] and not roster['unflagged_signed_positions']
    ref_receipt=roster['inherited_prerequisite_receipts'][0];bound=ROOT/ref_receipt['reference']['path'];assert digest(bound)==ref_receipt['reference']['sha256']=='0a91a8a370727047aafba2b5b7c37188429ce87dc1be4fc655d9cbb5ee02052c'
    old=read(bound)
    earlier=read(ROOT/'research/FIFTH-JOIN-AND-CRITICAL-WEIGHT-20261206-001/referee/shared_quota.json')
    assert old['right_fourth_index']==earlier['right_fourth_index']==old_right and old['inner_third_refused']==4064
    assert earlier['same_21_signed_right_originals']==[list(t) for t in right_pins] and earlier['paid_rank_positions']==[1,5,6,7,9,12,13,14]
    assert old['physical_lower_sha256']==previous['base_sha256'] and old['fifth_level_offer_tests']==0
    return {'external_grading_sha256':digest(ta),'independent_saved_originals_sha256':digest(HERE/'signed.json.gz'),'exact_rowwise_structural_and_signed_agreement':len(actual),
            'original_word_or_complement_models_independently_verified':match_source,'same_eight_flags_every_occurrence':len(db),'flagged_live':len(live),'unflagged_live':0,
            'ranked_right_source':old_right,'constituent_physical_eight_cause_roles':rr['role_ids'],'fixed_right_signed_context':right_pins,'fixed_right_signed_original':list(ref['shared']),
            'same_earlier_charged_refusal_sha256':digest(bound),'independent_predecessor_quota_replay_sha256':digest(ROOT/'research/FIFTH-JOIN-AND-CRITICAL-WEIGHT-20261206-001/referee/shared_quota.json'),
            'combined_before_releasing_any_top':{'prior_signed':270,'here_signed':len(live),'new_physical_rights':0,'unflagged_or_unscored_tail':0,'actual_native_top_bills':0}}

if __name__=='__main__': print(json.dumps(main(),indent=2))
