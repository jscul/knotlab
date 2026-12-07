"""Reconstruct every root matched history and directly cover every terminal ternary."""
from pathlib import Path
from time import perf_counter
from resource import RUSAGE_SELF,getrusage
from math import comb
from hashlib import sha256
import sys

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(next((ROOT/'experiments/FIFTH-JOIN-TAIL-20261206-001D').glob('*'))))
from pay_history import PUB,OUT,read,frozen,file_sha,object_sha,faithful,menus,dump
from fifth_fast_paid_job import load_gate


def audit(k):
    start=perf_counter()
    d=read(OUT/f'depth{k}/result.json'); board=read(PUB/f'depth{k}.json')
    source=ROOT/d['nodes'][-1]['path'];assert file_sha(source)==d['nodes'][-1]['sha256']
    raw=read(source)['receipt']['winner'];paid=raw['paid']
    base,tape=frozen(board['lower']),frozen(board['upper'])
    assert raw['proposal']['tape']==board['upper'] and len(base)==board['lower_knots']
    prebirth=read(OUT/f'depth{k}/native_prefixes.json.gz')
    lookup={(r['prefix_sha256'],tuple(r['physical_knot'])):r for r in prebirth['distinct_intact_cut_matched_old_births']}
    checked_old=set();known_row_hash={};cover_cache={};cohorts=[];references=[];cached_models=()
    core=load_gate();core.TRACE.clear()
    def verify_trace(before,trace):
        for row in trace:
            knot=tuple(row['knot'])
            assert all(v in set(knot) for v in row['payer']) and knot not in before
            if not row['fresh']:
                if before not in known_row_hash:known_row_hash[before]=object_sha(before)
                key=(known_row_hash[before],knot)
                if key not in checked_old:
                    receipt=lookup[key];assert set(receipt['words_and_full_states'])=={'000','111'}
                    for pattern,value in receipt['words_and_full_states'].items():
                        full=int(value,16)
                        assert faithful.realizes(before,full) and faithful.signed_word(full,knot)==pattern
                    checked_old.add(key)
            before+=(knot,)
        return before
    def check_end(stage,label):
        nonlocal cached_models
        canonical=tuple(sorted(stage));key=object_sha(canonical)
        if key not in cover_cache:
            cover,models=core.exact_gate(canonical,cached_models[:200])
            assert cover['passes'] and cover['total_ternary_projections']==comb(len({v for r in canonical for v in r}),3)
            cover_cache[key]=cover;cached_models=models
        references.append({'role':label,'sorted_laws_sha256':key})
        return key
    def check_fork(prefix,f,elements,label):
        sponsor=verify_trace(prefix,f['sponsors']);ends={}
        for name in ('true','fresh'):
            arm=f['arms'][name];stage=verify_trace(sponsor,arm['trace'])
            key=check_end(stage,(label,name))
            for lifted in arm['lifted']:
                full=int(lifted['private_full_state'],16)
                assert faithful.realizes(stage,full) and faithful.signed_word(full,f['encoded_axes'])==lifted['word']
                assert (full & ((1<<d['lower_names'])-1))==int(lifted['same_origins'],16)
            ends[name]=stage
        cohorts.append(label)
        return ends
    end=base+menus.laws(tape)
    actual=check_end(end,'actual_terminal')
    legacy, _=faithful.exact_gate(end,[int(m,16) for m in cover_cache[actual]['full_states_hex']])
    assert legacy['passes'] and legacy['literal_sat_queries']==0
    interventions=raw['raw']['interventions']
    for label,arm in paid['literal'].items():
        i,b=interventions.get(label,(None,None))
        prefix=base if i is None else base[:i]+base[i+1:]
        assert verify_trace(prefix,arm['trace'])==frozen(arm['stage'])
        check_end(frozen(arm['stage']),('literal',label))
        check_fork(frozen(arm['stage'])[:-1],paid['final_forks'][label],None,('final',label))
    for label,(low,birth) in interventions.items():
        prefix=base[:low]+base[low+1:] if low is not None else base+menus.laws(tape[:birth-1])
        endpoints=check_fork(prefix,paid['earlier_forks'][label],None,('reinstall',label))
        for arm,whole in endpoints.items():
            check_fork(whole[:-1],paid['nested_forks'][label+'_'+arm],None,('nested',label,arm))
    for arm in raw['literal_serial_orders']:
        rr=arm['whole_lower_replay']
        assert verify_trace(base,rr['trace'])==frozen(rr['stage'])
        check_end(frozen(rr['stage']),('serial',arm['serial_order']))
    assert 2*len(cohorts)==paid['decoded_comparisons']
    doc={'depth':k,'paid_gate_terminal_file':str(source.relative_to(ROOT)),'decision_sha256':d['nodes'][-1]['sha256'],
         'physical_endpoints_reconstructed':len(references),'matched_pairs':len(cohorts),'matched_decoded_arms':len(cohorts)*2,
         'signed_lifts':len(cohorts)*4,'distinct_complete_terminal_rosters':len(cover_cache),
         'distinct_observed_old_prefixes_rechecked':len(checked_old),'largest_named_set':max(v['active_names'] for v in cover_cache.values()),
         'intact_terminal_original_reader':legacy,'mathematical_scope':'Literal witnesses for every written-six and unwritten-eight ternary at every reached endpoint. Each later old write has both forbidden words feasible immediately before its birth. Restricting these states to each earlier prefix supplies the two words for every not-yet-written triple.',
         'references':references,'full_state_covers':cover_cache,'seconds':perf_counter()-start,'peak_rss_kib':getrusage(RUSAGE_SELF).ru_maxrss}
    dump(OUT/f'depth{k}/endpoint_audit.json.gz',doc);return doc


if __name__=='__main__':
    for k in (3,5):
        d=audit(k)
        print({key:d[key] for key in ('depth','physical_endpoints_reconstructed','matched_pairs','matched_decoded_arms','signed_lifts','distinct_complete_terminal_rosters','distinct_observed_old_prefixes_rechecked','seconds','peak_rss_kib')},flush=True)
