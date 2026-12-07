"""Bind the prior complete eight-slot refusal to identical physical inputs in the sealed suffix."""
from physical import HERE,ROOT,SIGNED,read,canon,dump,file_sha,physical_control_inputs,third_key,fourth_key

def main():
    actual_hash=file_sha(SIGNED); assert actual_hash=='55f2ba2a25a2880ec52d340f58644f446b69aa1817fa3ef10e1abc62535d0cad'
    d=read(SIGNED);p,bank,prev=physical_control_inputs(); base=bank['base_sha256']
    assert base==d['base_sha256'] and file_sha(ROOT/d['source_bank']['path'])==d['source_bank']['sha256']
    assert file_sha(ROOT/d['previous_prefix']['path'])==d['previous_prefix']['sha256']
    old=read(HERE/'closed_controls.json');right=d['fourth_reads']['22603']
    ref=prev['fourth_signed_reads']['22603'];assert right==ref
    ids=right['ordered_role_ids'];assert ids==[3537,4064]
    proofs=[bank['roles'][i]['proof'] for i in ids];role=third_key(base,proofs[1])
    certificate=old['controls']['thirds'][role];assert certificate['role_id']==4064 and certificate['amount_paid']==8
    assert file_sha(ROOT/certificate['path'])==certificate['sha256']
    positions=tuple(r['position'] for r in d['tail_rows'] if not r['failed'])
    assert len(positions)==68 and not d['unflagged_signed_positions'] and list(positions)==d['flagged_signed_positions']
    assert all(r['fourth_indices'][1]==22603 and r['shared']==[16,1] for r in d['tail_rows'] if not r['failed'])
    output={'signed_source_sha256':actual_hash,'physical_lower_sha256':base,'common_right_index':22603,
            'all_68_original_positions':positions,'right_context_matches_original_literal_deep_equality':True,
            'ordered_two_physical_roles':ids,'complete_fourth_semantic_key':fourth_key(base,right,proofs),
            'gate_refused_third_key':role,'immutable_eight_denials':certificate,'failure_summary':old['witness_4064'],
            'grade':'named eight paid spellings of identical inner role refused on this physical lower; enclosing right fourth and 68 fifths unpaid',
            'immediate_top_payer':'unobserved at each position','additional_payments':0}
    dump(HERE/'suffix_binding.json',output)
    print('Output sha256',file_sha(HERE/'suffix_binding.json'),'rows',len(positions))

if __name__=='__main__':main()
