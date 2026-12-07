"""Census the two route conditions on the measured panels and score a fixed docket."""

from collections import Counter, defaultdict
from hashlib import sha256
from itertools import islice, zip_longest
from time import perf_counter

from earlier import Cohorts, Limits, OriginalScreen, Section, TICKET, base_payers, names, prepare, signed_tests


OUTER_SLOTS = 512
PAID_SLOTS = 8
STRATA = ('every_cheapest_both_ways', 'some_cheapest_both_ways_only', 'neither_two_way_condition')


def directed_masks(geometry, x, axes):
    d = geometry.distances
    dom = geometry.calculate_dominators()
    through = 1 << x
    masks = {}
    for u in axes:
        left = right = strong_left = strong_right = 0
        for v in axes:
            bit = 1 << v
            if d[u, v] == d[u, x] + d[x, v]:
                left |= bit
            if d[v, u] == d[v, x] + d[x, u]:
                right |= bit
            if dom[u][v] & through:
                strong_left |= bit
            if dom[v][u] & through:
                strong_right |= bit
        assert strong_left & ~left == strong_right & ~right == 0
        masks[u] = (left, right, strong_left, strong_right)
    return masks


def candidates_at(geometry, x, indexed, limit):
    measured, assigned = defaultdict(int), defaultdict(int)
    local_masks = []
    for k, (_, side) in enumerate(indexed):
        private = side.observed ^ (1 << x)
        local_masks.append(private)
        for v in names(private):
            measured[v] |= 1 << k
        for cut in side.cuts:
            assigned[cut] |= 1 << k
    allowed = directed_masks(geometry, x, tuple(sorted(measured)))
    pool = sum(1 << v for v in measured)
    all_rows = (1 << len(indexed)) - 1
    directions = {}
    for v, filters in allowed.items():
        refused = []
        for legal in filters:
            result = 0
            for j in names(pool & ~legal):
                result |= measured[j]
            refused.append(result)
        directions[v] = tuple(refused)
    totals, first = Counter(), tuple([] for _ in STRATA)
    eligibility_cache, route_cache = {}, {}
    for i, ((idx, side), own) in enumerate(zip(indexed, local_masks, strict=True)):
        available = all_rows ^ ((1 << (i + 1)) - 1)
        denied = eligibility_cache.get(own)
        if denied is None:
            denied = 0
            for v in names(own):
                denied |= measured[v]
            eligibility_cache[own] = denied
        available &= ~denied
        totals['one_measurement_shared'] += available.bit_count()
        for cut in side.cuts:
            available &= ~assigned[cut]
        if not available:
            continue
        refused = route_cache.get(own)
        if refused is None:
            refused = [0, 0, 0, 0]
            for v in names(own):
                for q, invalid in enumerate(directions[v]):
                    refused[q] |= invalid
            route_cache[own] = refused
        l, r, ls, rs = (available & ~bits for bits in refused)
        some, strict = l & r, ls & rs
        assert strict & ~some == 0
        totals['one_shared_sixteen_distinct'] += available.bit_count()
        totals['some_L_to_R'] += l.bit_count()
        totals['some_R_to_L'] += r.bit_count()
        totals['every_L_to_R'] += ls.bit_count()
        totals['every_R_to_L'] += rs.bit_count()
        for chosen, stratum, rows in zip((strict, some ^ strict, available ^ some), STRATA, first, strict=True):
            totals[stratum] += chosen.bit_count()
            rows.extend((x, idx, indexed[j][0]) for j in islice(names(chosen), limit - len(rows)))
    return totals, first


def structurally_matched(geometry, lower, roles, *, limit=OUTER_SLOTS):
    sides = tuple(prepare(row) for row in roles)
    participants = defaultdict(list)
    for i, side in enumerate(sides):
        for x in names(side.observed):
            participants[x].append((i, side))
    per_x, local = {}, {}
    for x, rows in participants.items():
        if len(rows) > 1:
            per_x[x], local[x] = candidates_at(geometry, x, rows, limit)
    x_order = sorted(local, key=lambda x: (sha256(f'{TICKET}|outer-shared|{lower.name}|{x}'.encode('ascii')).digest(), x))
    docket = []
    for place, stratum in enumerate(STRATA):
        visits = (row for batch in zip_longest(*(local[x][place] for x in x_order)) for row in batch if row is not None)
        docket.extend((stratum, x, i, j) for x, i, j in islice(visits, limit))
    totals = sum(per_x.values(), Counter())
    assert totals['one_shared_sixteen_distinct'] == sum(totals[k] for k in STRATA)
    return sides, totals, per_x, docket


def score_pairs(geometry, lower, roles, *, structural_limit=OUTER_SLOTS, paid_limit=PAID_SLOTS):
    t = perf_counter()
    sides, totals, per_x, docket = structurally_matched(geometry, lower, roles, limit=structural_limit)
    outcomes, rows, paid = defaultdict(Counter), [], []
    payers = base_payers(lower.rows)
    limits = Limits(first_words=32, resolution_pairs=30_000, resolution_clauses=15_000, exact_words=4_096)
    with Section(lower.rows) as original, OriginalScreen(lower.rows, limits) as exact:
        cohorts = Cohorts(original)
        for number, (kind, x, i, j) in enumerate(docket, 1):
            a, b = sides[i], sides[j]
            assert a.observed & b.observed == 1 << x and not a.cut_mask & b.cut_mask
            if kind == STRATA[2]:
                reading = exact.check(a.observed | b.observed)
            else:
                check = geometry.score(x, tuple(names(a.observed)), tuple(names(b.observed)))
                assert check['all_cross_pairs_some_cheapest_through_x']
                assert check['all_cross_pairs_every_cheapest_through_x'] == (kind == STRATA[0])
                # Individually full panels glue along x by the directed height inequalities.
                reading = {'status': 'full', 'method': 'two_way_height_extension_gluing', 'route_checks': check,
                           'axes': tuple(names(a.observed | b.observed))}
            outcome = reading['status']
            outcomes[kind][f'joint_original_{outcome}'] += 1
            main = {'position': number, 'stratum': kind, 'shared': x, 'ordered_role_ids': [i, j],
                    'left_physical': a.identity, 'right_physical': b.identity, 'originals': reading}
            if outcome == 'full':
                legs = signed_tests(cohorts, payers, a, b, a.observed & b.observed, full=True)
                failures = []
                for field in ('part_outputs_aligned', 'signed_original_intact', 'earlier_A_intact_context'):
                    if not legs[field]:
                        failures.append(field)
                if legs['signed_lower_returns'] != 16:
                    failures.append('sixteen_literal_signed_lower_returns')
                if legs['unpaid_original_payers']:
                    failures.append('every_actual_original_payer_on_all_cuts')
                main['signed'], main['failed_pre_top_criteria'] = legs, failures
                if not failures:
                    outcomes[kind]['all_signed_and_payers'] += 1
                    if outcomes[kind]['all_signed_and_payers'] <= paid_limit:
                        paid.append(number)
                    else:
                        outcomes[kind]['outside_fixed_paid_quota'] += 1
            rows.append(main)
    reached = Counter(row['stratum'] for row in rows)
    return {'all_discovered_individually_free_roles': len(roles), 'exact_within_bank_structural_count': dict(totals),
            'exact_within_bank_count_by_shared_original': dict(per_x), 'fixed_reached_by_stratum': dict(reached),
            'outside_fixed_outer_docket': {k: totals[k]-reached[k] for k in STRATA},
            'distinct_joint_original_axes_in_docket': len({sides[i].observed | sides[j].observed for _, _, i, j in docket}),
            'outcomes': outcomes, 'docket': rows, 'fixed_upper_search_positions': paid,
            'seconds': perf_counter() - t}
