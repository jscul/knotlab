"""Scan exactly the frozen new sixteen-cause pair list, pausing on each full panel."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import combinations, product
from math import comb
from pathlib import Path
from resource import RUSAGE_SELF, getrusage
from time import perf_counter
import json

from enroll_roles import ARTIFACTS, HERE, checksum, closed_roles, fingerprint, key, preceding, read, require, verified_contract, write_once
from original_projection import OriginalScreen, mask, names

BLOCKS = ('paid_old_new', 'other_old_new', 'new_new')


@dataclass(frozen=True)
class Side:
    role: dict
    identity: tuple
    observed: int
    ones: int
    old_eight_shared_name: int
    public: int
    hidden: int
    earlier_footprint: int
    cuts: tuple
    cut_mask: int
    c_reversal: tuple
    a_intact_reverse: tuple
    root_payers: tuple


def prepare(row):
    proof = row['proof']
    pins = tuple(map(tuple, proof['signed_original_pins']))
    parent_cuts, reversals, public, hidden, footprint, payers, a_reverse = [], [], set(), set(), set(), set(), []
    for part in proof['parents']:
        if part['family'] == 'A':
            replaced = part['replaced_original']
            a_reverse.append((replaced, 1 - dict(part['old_original_pins'])[replaced]))
        footprint.update(part['earlier_original_footprint'])
        for first in part['first_joins']:
            public.update(first['public'])
            for i, feed in enumerate(first['feeds']):
                parent_cuts.append(feed['lower_index'])
                payers.add(tuple(sorted((feed['measured'], feed['hidden']))))
                hidden.add(feed['hidden'])
                reversals.append(None if part['family'] == 'A' else (feed['hidden'], first['feeds'][1-i]['hidden']))
    require(len(set(parent_cuts)) == 8 and tuple(parent_cuts) == tuple(w['lower_index'] for w in proof['cut_originals_hex']),
            'The role omitted a cause or changed its cause ordering')
    return Side(row, key(proof), mask(n for n,_ in pins), mask(n for n,b in pins if b), proof['shared_public'][0],
                mask(public), mask(hidden), mask(footprint), tuple(parent_cuts), mask(parent_cuts), tuple(reversals),
                tuple(a_reverse), tuple(sorted(payers)))


def base_payers(base):
    payers = defaultdict(list)
    for index, knot in enumerate(base):
        for p in combinations(knot, 2):
            payers[tuple(sorted(p))].append(index)
    return dict(payers)


def keeper(positive, negative, pairs):
    for n,b in pairs:
        if b:
            positive |= 1 << n
        else:
            negative |= 1 << n
    return positive, negative


def signed_tests(cohorts, payers, left, right, shared, full=False):
    relative_flip = bool((left.ones ^ right.ones) & shared)
    one = left.ones | (right.ones ^ (right.observed if relative_flip else 0))
    observed = left.observed | right.observed
    zero = observed ^ one
    signed_axes = min(one, zero)
    causes = tuple((*left.cuts, *right.cuts))
    possible, absent = [], []
    intact = cohorts.intact(zero, one)
    intact_a_pins = (*left.a_intact_reverse, *((n, b ^ relative_flip) for n,b in right.a_intact_reverse))
    aug_one, aug_zero = keeper(one, zero, intact_a_pins)
    a_intact = intact and cohorts.intact(aug_zero, aug_one)
    for side, changed in [(left, False), (right, relative_flip)]:
        for cut, reversal in zip(side.cuts, side.c_reversal, strict=True):
            z, o = zero, one
            if reversal is not None:
                own, other = reversal
                o, z = keeper(o, z, ((own, int(changed)), (other, int(not changed))))
            if cohorts.release(z, o, cut):
                possible.append((cut, cohorts.model(z, o, cut) if full else None))
            else:
                absent.append(cut)
    all_payers = sorted(set(left.root_payers + right.root_payers))
    unpaid = tuple((p, payers[p][0]) for p in all_payers if len(payers[p]) == 1 and payers[p][0] in causes)
    result = {'part_outputs_aligned': not relative_flip, 'signed_original_intact': intact, 'earlier_A_intact_context': a_intact,
              'signed_lower_returns': len(possible), 'failed_starting_omissions': absent, 'unpaid_original_payers': unpaid,
              'canonical_ones_mask': hex(signed_axes)}
    if full:
        dual = (1 << max(name for row in cohorts.ref.base for name in row) + 1) - 1
        states = lambda x: (x, hex(int(x, 16)^dual)) if x else None
        result.update({'literal_cut_states_hex': [{'index': c, 'actual_originals': states(word)} for c,word in possible],
                       'nominated_original_pins': [(n, (one >> n)&1) for n in names(observed)],
                       'originals_hex': states(cohorts.model(zero, one)) if intact else None,
                       'A_context_pins': [(n, (aug_one >> n)&1) for n in names(aug_one | aug_zero)] if not aug_one&aug_zero else None,
                       'A_context_originals_hex': states(cohorts.model(aug_zero, aug_one)) if a_intact else None,
                       'specific_original_payers': [{'pair': p, 'lower_indices': payers[p]} for p in all_payers]})
    return result


def menu(paid, other, new):
    for block, iterator in zip(BLOCKS, (product(paid,new), product(other,new), combinations(new, 2)), strict=True):
        for left, right in iterator:
            yield block, left, right


def append_counts(counter, projection, shared_public, exact_shared_public, crossed):
    counter['sixteen_distinct_and_one_measured_shared'] += 1
    counter[projection.get('cause', projection['status'])] += 1
    counter['shared_public_in_ancestors'] += shared_public
    counter['shared_public_at_both_eight_joins'] += exact_shared_public
    aligned = crossed['part_outputs_aligned']
    counter['output_polarity_aligned'] += aligned
    counter['public_and_output_polarity_aligned'] += aligned and shared_public
    counter['signed_original_intact'] += crossed['signed_original_intact']
    counter['earlier_A_intact_context'] += crossed['earlier_A_intact_context']
    counter['all_16_literal_signed_returns'] += crossed['signed_lower_returns'] == 16
    counter['some_original_payer_absent_in_16_cuts'] += bool(crossed['unpaid_original_payers'])
    counter['all_crossing_necessary_conditions'] += (aligned and crossed['signed_original_intact']
          and crossed['earlier_A_intact_context'] and crossed['signed_lower_returns'] == 16 and not crossed['unpaid_original_payers'])


def representation(roles):
    return {'physical':len(roles),'unsigned_original_panels':len({s.observed for s in roles}),
            'signed_original_panels':len({(s.observed,min(s.ones,s.observed^s.ones)) for s in roles}),
            'distinct_lower_cause_sets':len({s.cut_mask for s in roles}),
            'unsigned_original_panel_and_lower_cause_sets':len({(s.observed,s.cut_mask) for s in roles})}


def setup(enrollment, digest):
    require(checksum(enrollment) == digest, 'The enrolled role rank receipt changed')
    receipt = read(enrollment)
    contract = verified_contract()
    require(receipt['contract'] == contract, 'Enrollment used a different freeze')
    original, old = closed_roles()
    lower = preceding.lower_roster(original['base'])
    require(receipt['old_roles'] == old and receipt['base_sha256'] == preceding.digest(lower)
            and lower == preceding.lower_roster(receipt['base']), 'The old identities or lower were not preserved')
    new = tuple(prepare(role) for role in receipt['new_roles'])
    old = tuple(prepare(role) for role in old)
    require(tuple(sorted({row.identity for row in new})) == tuple(row.identity for row in new)
            and not ({row.identity for row in old}&{row.identity for row in new}), 'The new block repeats earlier physical identities')
    return receipt, lower, old, new


def calibration():
    archive, old = closed_roles()
    cases = tuple(prepare(role) for role in old)
    start = perf_counter()
    counts = Counter()
    distinct = set()
    with OriginalScreen(archive['base']) as projections:
        for left, right in combinations(cases, 2):
            shared = left.observed & right.observed
            if not shared or shared & (shared - 1) or left.cut_mask & right.cut_mask:
                continue
            axes = left.observed | right.observed
            distinct.add(axes)
            projection = projections.check(axes)
            counts[projection.get('cause', projection['status'])] += 1
        control = next(s for s in cases if 'known_paid' in s.role)
        positive = projections.check(control.observed)
    require(counts == Counter(contained_original_knot=6774, opposite_demands_on_hidden_original=285),
            'The original-word check does not reproduce the registered previous census')
    require(positive['status'] == 'full', 'The referee fails on the closed individually paid positive')
    return {'old_old':dict(counts),'distinct_old_measured_unions':len(distinct),'old_full_positive':positive,
            'old_paid_control_physical_ids':control.identity,'elapsed_seconds':perf_counter()-start}


def scan(enrollment, enrollment_digest, output):
    start = perf_counter()
    receipt, lower, old, new = setup(enrollment, enrollment_digest)
    paid = tuple(role for role in old if 'known_paid' in role.role)
    other = tuple(role for role in old if 'known_paid' not in role.role)
    full_totals = dict(zip(BLOCKS, (len(paid)*len(new),len(other)*len(new),comb(len(new),2)), strict=True))
    by_block = {block:Counter() for block in BLOCKS}
    actual_payers = base_payers(lower)
    by_anchor = defaultdict(Counter)
    projection_ids = {}
    projection_rows, structural_rows = [], []
    union_counts = Counter()
    signed_unions = set()
    active = 'registered_pair_list_exhausted'
    terminal = None
    with preceding.Section(lower) as board, OriginalScreen(lower) as projections:
        cohorts = preceding.Cohorts(board)
        for rank, (block, left, right) in enumerate(menu(paid, other, new), 1):
            counts = by_block[block]
            anchor = by_anchor[(block,left.identity)]
            shared = left.observed & right.observed
            counts['physical_pairs_reached'] += 1
            anchor['physical_pairs_reached'] += 1
            if not shared or shared & (shared - 1):
                code = 'no_shared_measured_original' if not shared else 'several_shared_measured_originals'
                counts[code] += 1
                anchor[code] += 1
                continue
            counts['one_shared_measured_original'] += 1
            anchor['one_shared_measured_original'] += 1
            if left.cut_mask & right.cut_mask:
                counts['repeated_starting_cause'] += 1
                anchor['repeated_starting_cause'] += 1
                continue
            shared_name = shared.bit_length() - 1
            axes = left.observed | right.observed
            # The old-original word gate precedes any signed or payment screen.
            projection = projections.check(axes)
            union_counts[axes] += 1
            index = projection_ids.get(axes)
            if index is None:
                index = projection_ids[axes] = len(projection_rows)
                projection_rows.append(projection)
            shared_public = bool(shared & left.public & right.public)
            original_eight_shared = left.old_eight_shared_name == right.old_eight_shared_name == shared_name
            crossed = signed_tests(cohorts, actual_payers, left, right, shared, projection['status'] == 'full')
            for target in (counts, anchor):
                append_counts(target, projection, shared_public, original_eight_shared, crossed)
            signed_unions.add((axes,crossed['canonical_ones_mask']))
            flags = (shared_public,original_eight_shared,crossed['part_outputs_aligned'],crossed['signed_original_intact'],
                     crossed['earlier_A_intact_context'],bool(crossed['unpaid_original_payers']))
            structural_rows.append((rank,block,left.identity,right.identity,shared_name,index,flags,
                                    crossed['signed_lower_returns'],crossed['failed_starting_omissions'],
                                    crossed['unpaid_original_payers'],crossed['canonical_ones_mask'],
                                    (left.hidden & right.hidden).bit_count(),(left.earlier_footprint & right.earlier_footprint).bit_count()))
            if projection['status'] != 'missing':
                active = 'paused_before_later_pairs_on_' + projection['status']
                terminal = {'pair_rank': rank,'structural_rank':len(structural_rows),'block':block,
                            'order':(left.identity,right.identity),'shared_original':shared_name,'original_projection':projection,
                            'crossing':crossed,'left':left.role,'right':right.role}
                break
    reached = sum(c['physical_pairs_reached'] for c in by_block.values())
    eligible = len(structural_rows)
    counts = sum(by_block.values(), Counter())
    require(eligible == counts['sixteen_distinct_and_one_measured_shared']
            == counts['one_shared_measured_original'] - counts['repeated_starting_cause'], 'Structural denominator was lost')
    require(reached == counts['no_shared_measured_original']+counts['several_shared_measured_originals']
            +counts['one_shared_measured_original'], 'Physical pair denominator was lost')
    require(sum(union_counts.values())==eligible and len(projection_rows)==len(union_counts), 'Union multiplicity was lost')
    if terminal is None:
        require(reached == sum(full_totals.values()), 'The registered pair list was censored')
    projections_by_cause = Counter(p.get('cause',p['status']) for p in projection_rows)
    for axes,index in projection_ids.items():
        projection_rows[index]['eligible_physical_pair_multiplicity'] = union_counts[axes]
    findings = {'kind':'sixteen_cause_original_word_scan','decision':active,'new_growth_draws':0,
                'authoritative_enrollment': fingerprint(enrollment), 'contract':receipt['contract'],
                'base_sha256':receipt['base_sha256'],'terminal_candidate':terminal,'lower_original_names':receipt['n'],
                'lower_knots':len(lower),'implementation':fingerprint(HERE/'scan_pairs.py'),
                'sources':{'paid_old':representation(paid),'other_old':representation(other),'old_all':representation(old),'new_all':representation(new),
                           'new_unsigned_original_panels_absent_from_old':len({s.observed for s in new}-{s.observed for s in old})},
                'complete_list_pair_counts_before_eligibility':full_totals,'counts':dict(counts),'by_block':by_block,
                'distinct_measured_unions':len(union_counts),'distinct_signed_measured_unions':len(signed_unions),
                'unique_original_projections_by_cause':dict(projections_by_cause),'original_projections':projection_rows,
                'flags_columns':('shared_public_in_ancestors','shared_public_at_both_eight_joins','outputs_aligned',
                                 'signed_original_intact','earlier_A_intact_context','some_original_payer_absent_in_16_cuts'),
                'structural_rows_columns':('pair_rank','block','first_physical_role','second_physical_role','shared_original','projection_index',
                                           'flags','signed_lower_returns','unsuccessful_lower_cut_indices','unpaid_original_payers',
                                           'signed_panel_ones_mask','shared_hidden_count','shared_earlier_footprint_count'),
                'eligible_pairs':structural_rows,'by_first_anchor':[{'block':block,'physical_ids':index,'counts':dict(counter)}
                    for (block,index),counter in by_anchor.items()],
                'elapsed_seconds':perf_counter()-start,'peak_rss_kib':getrusage(RUSAGE_SELF).ru_maxrss}
    checksum_out = write_once(output, findings)
    short = {k:findings[k] for k in ('decision','sources','counts','by_block','distinct_measured_unions','distinct_signed_measured_unions',
                                     'unique_original_projections_by_cause','elapsed_seconds','peak_rss_kib')}
    print(json.dumps(short | {'path':str(output),'sha256':checksum_out, 'terminal_candidate_pair_rank':terminal and terminal['pair_rank']}), flush=True)
    return 0


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument('--calibration',action='store_true')
    p.add_argument('--enrollment',type=Path,default=ARTIFACTS/'enrollment.json.gz')
    p.add_argument('--enrollment-sha256')
    p.add_argument('--output',type=Path,default=ARTIFACTS/'scan.json.gz')
    args = p.parse_args()
    if args.calibration:
        print(json.dumps(calibration(),indent=2))
    else:
        if not args.enrollment_sha256:
            p.error('--enrollment-sha256 is required for production')
        scan(args.enrollment,args.enrollment_sha256,args.output)


if __name__=='__main__':
    main()
