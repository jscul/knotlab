"""Time an earlier completed bank; compare the exact sampled physical identities."""

from resource import getrusage,RUSAGE_SELF
from time import perf_counter

from source import CALIBRATION, OUT, RESULTS, Section, bound_layer, file_sha, make_sources, old, read, read_ranks, save
from fifth_merge import physical_role


def main():
    started=perf_counter()
    lower,pairs=bound_layer(CALIBRATION)
    prior=RESULTS/'sources'/(CALIBRATION+'-bank.json.gz')
    archived=read(prior)
    subset=pairs[:4]
    tick=perf_counter()
    small,small_parents,small_counts=make_sources(lower,subset)
    smaller_fast=perf_counter()-tick
    tick=perf_counter()
    with Section(lower.rows) as board:
        slow,counts=old.first_joins(board,subset)
        slow_parents,counts2=old.older_parents(board,slow)
    smaller_reference=perf_counter()-tick
    assert small==slow and small_parents==slow_parents and small_counts==(counts,counts2)
    tick=perf_counter()
    sources,parents,counts=make_sources(lower,pairs)
    parent_seconds=perf_counter()-tick
    assert counts==(archived['bounds']['earlier'],archived['bounds']['older'])
    print('matched all lower counts in',round(parent_seconds,3),'seconds',flush=True)
    tick=perf_counter()
    bank,rows=read_ranks(lower,parents,nominal=8192,per_bin=32)
    elapsed=perf_counter()-tick
    original=archived['bank']
    for k in ('exact_structural_supply','signed_public_group_sizes','known_sources','variants'):
        assert bank[k]==original[k]
    totals={(x,y):n for x,y,n in bank['signed_public_group_sizes']}
    starts,requested,first,ranks,phases=old.sampled_ranks(CALIBRATION,totals,8192,32)
    assert ranks==bank['rank_digest_little_endian_uint64_each_draw']
    expected={r['first_structural_rank']:physical_role(r) for r in archived['roles'] if r['first_structural_rank'] in requested}
    found={r['first_structural_rank']:physical_role(r) for r in rows}
    assert expected==found
    report={'engineering_only_closed_control':CALIBRATION,'prior_bank_sha256':file_sha(prior),'target_frame_opened':False,
        'small_payers':len(subset),'small_ordered_sources':len(small),'small_ordered_parents':len(small_parents),
        'small_literal_seconds':smaller_reference,'small_accelerated_seconds':smaller_fast,
        'all_reference_counts_equal':True,'reference_raw_rank_counts_equal':True,'full_reference_payers':len(pairs),
        'full_reference_sources':len(sources),'full_reference_parents':len(parents),'full_first_and_parent_seconds':parent_seconds,
        'small_rank_limits':{'nominal':8192,'per_signed_public':32},'draws_by_type':phases,
        'small_unique_ranks':len(requested),'small_rank_seconds':elapsed,'small_full_role_ids_equal':len(found),
        'some_small_full_roles':sorted(found)[:8],'small_rank_digest':ranks,'peak_kib':getrusage(RUSAGE_SELF).ru_maxrss,
        'total_seconds':perf_counter()-started}
    save(OUT/'calibration_123.json',report)
    print(report,flush=True)


if __name__=='__main__':
    main()
