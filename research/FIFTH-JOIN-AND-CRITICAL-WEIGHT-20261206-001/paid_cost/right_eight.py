"""Stop the original role-4064 procedure exactly when its eighth top payment is refused."""
from collections import Counter
from functools import partial
from time import perf_counter
from unittest.mock import patch
import gzip
import json

from pysat.solvers import Minisat22,Cadical195
from shared_right import fixed,object_sha,file_sha,faithful_replay,matched_width,paid_search,EarlierWords,exact_only
from fast_ternary import HERE

class AllPaidSlotsSpent(Exception):
    pass


def main():
    t0=perf_counter();bank,shared,spec,_=fixed();role=bank['roles'][4064]['proof']
    n=bank['n'];base=tuple(map(tuple,bank['base']));engine=faithful_replay.search
    traces=[];paid_rows=[];lower_winners=[];earlier=EarlierWords()
    limit=engine.BOUNDS['paid_top_per_panel'];assert limit==8
    original_raw=engine.top_raw
    admission={'bank_sha256':spec['bank']['sha256'],'source_sha256':spec['source']['sha256']}
    def track_raw(*args):
        result=original_raw(*args)
        p=args[2]
        traces.append(dict(rank=len(traces)+1,serial_order=p['serial_order'],tape_sha256=object_sha(p['tape']),
            proposal=p,passes=result['passes'],raw_passing_width_gate=result.get('width_above_both_parent_readings'),
            stage=result.get('stage'),failed_cut=result.get('failed_cut'),signed_result=result))
        return result
    original_paid=matched_width.paid_controls
    def track_payment(replay,k,lo,tape,axes,signed,cuts):
        result=original_paid(replay,k,lo,tape,axes,signed,cuts)
        if not traces or object_sha(tape)!=traces[-1]['tape_sha256']:
            assert result['passes']
            lower_winners.append({'tape':tape,'axes':axes,'signed':signed,'interventions':cuts,'paid':result})
            return result
        p=traces[-1]['proposal']
        assert traces[-1]['passes'] and traces[-1]['raw_passing_width_gate']
        assert not result['passes'] and result['stage']=='literal' and result['failed_role']=='intact'
        real=base+faithful_replay.menus.laws(tape)
        x,y=p['outputs'];z=p['third']
        deny=(77,92,z);imp=tuple(tuple(sorted(q)) for q in ((77,92,x),(77,92,y),(x,y,z)))
        assert deny not in real and all(q in real for q in imp) and real[-1]==imp[-1]
        refusal=result['literal']['intact']['first_refusal']
        assert refusal['birth']==len(tape)==24 and refusal['whole_stage']['word']=='001' and tuple(refusal['whole_stage']['triple'])==deny
        enc=lambda stage:[q for row in stage for q in ([v+1 for v in row],[-v-1 for v in row])]
        for solver in (Minisat22,Cadical195):
            for sign in (1,-1):
                pins=[-sign*(77+1),-sign*(92+1),sign*(z+1)]
                with solver(bootstrap_with=enc(imp)) as sat:assert not sat.solve(assumptions=pins)
                with solver(bootstrap_with=enc(real)) as sat:assert not sat.solve(assumptions=pins)
                with solver(bootstrap_with=enc(real[:-1])) as sat:assert sat.solve(assumptions=pins)
        paid_rows.append(dict(slot=len(paid_rows)+1,raw_rank=traces[-1]['rank'],serial_order=p['serial_order'],
               tape_sha256=object_sha(tape),axes=axes,actual_final=real[-1],unwritten_ternary=deny,
               literal_three_knot_obstruction=imp,indices=[real.index(q) for q in imp],
               absent_complementary_words=['001','110'],missing_before_last=False,
               first_refusal=refusal,paid_result=result))
        if len(paid_rows)==limit:
            raise AllPaidSlotsSpent
        return result

    with exact_only(earlier):
        physical=partial(track_payment,faithful_replay.NativeReplay(base))
        try:
            with patch.object(engine,'top_raw',track_raw):
                paid_search.older_parent(bank,role,admission,physical)
        except AllPaidSlotsSpent:
            pass
        else:
            raise AssertionError('original procedure returned before eight witnessed paid refusals')
    assert len(lower_winners)==2 and len(paid_rows)==8
    assert [r['raw_rank'] for r in paid_rows]==[q['rank'] for q in traces if q['passes'] and q['raw_passing_width_gate']]
    signed_hash=object_sha(role)
    payload={'sources':spec,'physical_lower_sha256':bank['base_sha256'],'shared_right_fourth_signed_rows':shared,
        'second_third_role':4064,'role_sha256':signed_hash,'physical_parent_winners':lower_winners,
        'registered_raw_top_cap':engine.BOUNDS['raw_top_per_panel'],'registered_paid_top_cap':limit,
        'ordered_raw_top_receipts':traces,'ordered_eight_paid_receipts':paid_rows,
        'positive_earlier_word_prefixes':list(earlier.rows.values()),'seconds':round(perf_counter()-t0,4)}
    dst=HERE/'right_eight_full.json.gz'
    dst.write_bytes(gzip.compress(json.dumps(payload,separators=(',',':'),sort_keys=True).encode(),compresslevel=3,mtime=0))
    public={'positions':[r[0] for r in shared],'right_fourth_role_ids':[3537,4064],
            'right_fourth_sha256':shared[0][1],'second_third_role':4064,'second_third_sha256':signed_hash,
            'sealed_bank_sha256':admission['bank_sha256'],'sealed_source_sha256':admission['source_sha256'],
            'physical_lower_sha256':bank['base_sha256'],'parents_earned':len(lower_winners),'paid_count':len(paid_rows),
            'tried_raw_positions':len(traces),'unpaid_raw_failures':dict(Counter(q['stage'] for q in traces if not q['passes'])),
            'paid_attempts':[{k:v for k,v in q.items() if k not in ('paid_result','first_refusal')} for q in paid_rows],
            'paid_budget':limit,'unwitnessed_later_raw_ranking':'none can enter payment after these eight',
            'ever_opened_fifth_in_this_check':False,'full_receipt':dst.name,'full_receipt_sha256':file_sha(dst),
            'seconds':payload['seconds'],'earlier_authenticated_prefixes':len(earlier.rows)}
    (HERE/'right_eight.json').write_text(json.dumps(public,indent=2)+'\n')
    print('paid ranks',[r['raw_rank'] for r in paid_rows],'last',len(traces),'seconds',payload['seconds'],flush=True)

if __name__=='__main__':main()
