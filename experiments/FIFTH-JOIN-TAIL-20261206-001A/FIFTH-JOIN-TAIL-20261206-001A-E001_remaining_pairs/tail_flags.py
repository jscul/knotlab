"""Read declared original pair use without choosing a paid history."""

from collections import Counter, defaultdict
from itertools import combinations


def original_inventory(base):
    held, incident = defaultdict(list), defaultdict(list)
    for index, knot in enumerate(base):
        for pair in combinations(knot, 2):
            held[pair].append(index)
        for v in knot:
            incident[v].append((index, tuple(x for x in knot if x != v)))
    return held, incident


def brief(physical, incident):
    proof = physical['proof']
    declared = set(v for v, _ in proof['signed_original_pins'])
    inputs, candidate_outputs = [], []
    for source in proof['parents']:
        current = set()
        declared.update(source['earlier_original_footprint'])
        declared.update(v for v, _ in source['old_original_pins'])
        for join in source['first_joins']:
            declared.update(join['public'])
            for feed in join['feeds']:
                pair = tuple(sorted((feed['measured'], feed['hidden'])))
                current.add(pair)
                declared.update(pair)
        inputs.append(current)
        replaced = source['replaced_original']
        candidate_outputs.append(dict((pair, index) for index, pair in incident[replaced]) if replaced is not None else {})
    return {'declared': declared, 'fixed_feeds': inputs, 'possible_old_A_output_payers': candidate_outputs,
            'measured': set(v for v, _ in proof['signed_original_pins'])}


def entry(pair, held):
    return {'pair': pair, 'lower_knot_indices_zero_based': held[pair]}


def cross_pairs(left, right, held):
    return [entry(p, held) for p in held if ((p[0] in left and p[1] in right) or (p[1] in left and p[0] in right))]


def parent_flags(bank, ids, held, incident):
    layers = [brief(bank['roles'][i], incident) for i in ids]
    declared = set.union(*(v['declared'] for v in layers))
    fixed_set = set.union(*(set.union(*layer['fixed_feeds']) for layer in layers))
    possible_handoffs = set.union(*(set(route) for layer in layers for route in layer['possible_old_A_output_payers']))
    inner, nested_donors, nested_output_to_feeder, layer_menus = [], [], [], []
    for role_id, layer in zip(ids, layers, strict=True):
        l, r = layer['fixed_feeds']
        a, b = layer['possible_old_A_output_payers']
        inner.extend({'inner_role_id': role_id, 'lower': entry(p, held)} for p in sorted(l & r))
        nested_donors.extend({'inner_role_id': role_id, 'lower': entry(p, held), 'possible_A_donor_knots': (a[p], b[p])}
                              for p in sorted(a.keys() & b.keys()))
        nested_output_to_feeder.extend({'inner_role_id': role_id, 'output_branch': branch,
                                       'lower': entry(p, held), 'possible_A_donor_knot': donors[p]}
                                       for branch, donors, other in ((0, a, r), (1, b, l)) for p in sorted(donors.keys() & other))
        layer_menus.append(l | r | a.keys() | b.keys())
    beyond = set.union(*layers[0]['fixed_feeds']) & set.union(*layers[1]['fixed_feeds'])
    return {'declared': declared, 'fixed_set': fixed_set, 'possible_handoffs': possible_handoffs,
            'nested_fixed_reuse': inner, 'nested_possible_A_output_reuse': nested_donors,
            'nested_output_to_other_feeder': nested_output_to_feeder,
            'fixed_reuse_between_own_eight_roles': [entry(p, held) for p in sorted(beyond)],
            'possible_reuse_between_own_eight_roles': [entry(p, held) for p in sorted((layer_menus[0] & layer_menus[1]) - beyond)]}


def read_flags(base, bank, fourths, rows, archival=None):
    held, incident = original_inventory(base)
    parents = {}
    recorded = []
    archival = archival or {}
    for row in rows:
        x = row['shared'][0]
        indices = row['fourth_indices']
        for i in indices:
            if i not in parents:
                parents[i] = parent_flags(bank, fourths[i][0].identity, held, incident)
        left, right = (parents[i] for i in indices)
        measured_left, measured_right = (set(k for k in positions(fourths[i][0].measured)) - {x} for i in indices)
        assert not cross_pairs(measured_left, measured_right, held), 'a direct private measured pair cannot route through x'
        ld, rd = left['declared'], right['declared']
        exclusive = cross_pairs(ld - rd, rd - ld, held)
        any_cross = cross_pairs(ld - {x}, rd - {x}, held)
        across = [entry(p, held) for p in sorted(left['fixed_set'] & right['fixed_set'])]
        possible_both = (left['possible_handoffs'] | left['fixed_set']) & (right['possible_handoffs'] | right['fixed_set'])
        possible_across = [entry(p, held) for p in sorted(possible_both - (left['fixed_set'] & right['fixed_set']))]
        x_A = [[entry(p, held) for p in sorted(side['possible_handoffs']) if x in p] for side in (left, right)]
        x_f = [[entry(p, held) for p in sorted(side['fixed_set']) if x in p] for side in (left, right)]
        x_archived = [({**archival[i], 'x_in_output_introduction': x in archival[i]['output_intro_payer']} if i in archival else None)
                      for i in indices]
        flags = {'declared_cross_original_pair_apart_from_x': bool(any_cross),
                 'reused_fixed_feeder_pair_between_final_parents': bool(across),
                 'nested_fixed_pair_reuse': any(p['nested_fixed_reuse'] or p['fixed_reuse_between_own_eight_roles']
                                                for p in (left, right)),
                 'nested_possible_A_output_pair_reuse': any(p['nested_possible_A_output_reuse'] for p in (left, right)),
                 'other_possible_lower_pair_reuse_within_one_fourth': any(p['nested_output_to_other_feeder'] or
                                                                           p['possible_reuse_between_own_eight_roles']
                                                                           for p in (left, right)),
                 'possible_original_payer_reuse_between_final_parents': bool(possible_across),
                 'possible_x_bearing_lower_A_output_payer': any(x_A),
                 'x_in_archived_paid_introducing_output_payer': any(p is not None and p['x_in_output_introduction'] for p in x_archived)}
        detail = {'position': row['position'], 'shared_measured_original': x, 'flags': flags,
                  'declared_origins_by_side': [sorted(ld), sorted(rd)], 'also_shared_declared_originals': sorted((ld & rd) - {x}),
                  'pairs_between_exclusive_declared_origins': exclusive, 'all_cross_pairs_on_declared_origins_apart_from_x': any_cross,
                  'exact_named_feeders_used_by_both_final_parents': across,
                  'possible_A_output_or_feeder_reuse_between_final_parents': possible_across,
                  'nested_fixed_feeder_reuse_by_side': [p['nested_fixed_reuse'] for p in (left, right)],
                  'fixed_reuse_between_the_two_eight_roles_by_side': [p['fixed_reuse_between_own_eight_roles'] for p in (left, right)],
                  'nested_possible_A_output_pair_reuse_by_side': [p['nested_possible_A_output_reuse'] for p in (left, right)],
                  'nested_possible_A_output_reusing_other_side_feeder': [p['nested_output_to_other_feeder'] for p in (left, right)],
                  'possible_reuse_between_the_two_eight_roles_by_side': [p['possible_reuse_between_own_eight_roles'] for p in (left, right)],
                  'x_in_named_original_feeders_by_side': x_f, 'x_in_possible_A_lower_output_donors_by_side': x_A,
                  'x_in_archived_fourth_introductions_by_side': x_archived,
                  'x_in_fifth_introductory_output_payer': 'unknown_until_actual_parent_histories_and_fifth_spelling'}
        recorded.append(detail)
    return recorded


def positions(mask):
    while mask:
        low = mask & -mask
        yield low.bit_length() - 1
        mask ^= low


def flags_by_grade(rows, flags):
    counts = Counter()
    for row, detail in zip(rows, flags, strict=True):
        assert row['position'] == detail['position']
        labels = tuple(k for k, value in detail['flags'].items() if value)
        counts[(labels, 'signed_pass' if not row['failed'] else row['failed'][0])] += 1
    return [{'flags': key, 'first_grade': grade, 'count': value} for (key, grade), value in sorted(counts.items())]
