"""Recount the fixed true-role control from the deposited census and engine."""

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import random
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CENSUS = ROOT / 'research/FORBID-EDITS-20261126-001/starts.json'
CONTROL = HERE.parent / 'out/controls_true_roles_short.json'
ENGINE = (ROOT / 'experiments/PARTS-MEET-AGAIN-20261124-001A'
          / 'PARTS-MEET-AGAIN-20261124-001A-E001_meet_again/pm.py')
sys.path.insert(0, str(ENGINE.parent))
import pm


METRICS = (
    'records', 'birth_rounds', 'births', 'joins', 'offshoots',
    'short_member_rounds', 'given_distinctions', 'births_with_a_gift',
    'rule_takes', 'births_with_no_rule_take', 'births_with_gift_and_rule_take',
    'given_distinctions_with_multiple_choices', 'rule_takes_with_multiple_choices',
    'joins_with_exactly_two_short_parents', 'joins_with_at_least_two_short_parents',
    'joins_with_exactly_two_giving_parents', 'joins_with_at_least_two_giving_parents',
    'joins_with_two_or_more_givers_and_rule_take',
    'pair_joins_with_three_old_shared_distinctions', 'joins_of_three_or_more_with_rule_take',
    'givers_dealing_loose_to_same_birth', 'givers_dealing_loose_to_another_birth',
    'three_member_joins', 'three_member_joins_with_short_member',
    'three_member_joins_with_giving_member', 'three_member_joins_with_short_but_no_giving_member',
    'residual_stalls', 'residual_stalls_after_a_choice_of_gift', 'gifts_chosen_in_aborted_rounds',
    'births_with_zero_fresh', 'births_with_fresh', 'births_with_exactly_one_fresh',
    'births_with_three_or_more_inputs', 'births_with_more_than_three_places',
    'start_distinctions_with_two_holders', 'terminal_loose_distinctions',
    'terminal_distinctions_with_three_or_more_holders',
)
OUTSIDE_FLAGS = ('outside_first', 'outside_second', 'outside_given')


def start_knots(row):
    """Expand a stored start in its recorded distinction order."""
    n, shared, loose = row
    knots = [[] for _ in range(n)]
    label = 0
    for a, b, multiplicity in shared:
        labels = range(label, label + multiplicity)
        knots[a].extend(labels)
        knots[b].extend(labels)
        label += multiplicity
    for knot, count in zip(knots, loose):
        knot.extend(range(label, label + count))
        label += count
    return knots


def recorded_sampling(length):
    picker = random.Random(20261202)
    for seed in range(60):
        for floor in ('FLOOR0', 'FLOOR1'):
            yield floor, picker.randrange(length), picker.choice((3, 4, 5)), seed


def met_options(places, old_holders, parents):
    """Read eligible distinctions of a common knot outside the parents."""
    parent_places = [places[p] for p in parents]
    forbidden = set().union(*parent_places)
    return sorted({d for w, row in enumerate(places)
                   if w not in parents and all(row & p for p in parent_places)
                   for d in row if len(old_holders[d]) >= 2 and d not in forbidden})


def round_coverage(record, before, after, choices, tally, join_kinds, minimum_fresh, gift_sources):
    """Recover contributions from pre-round holders and verify their roles."""
    tally['records'] += 1
    old = before.holders
    places = [set(row) for row in before.places]
    loose_by_member = {u: {d for d in row if old[d] == [u] and not before.barred[d]}
                       for u, row in enumerate(places)}
    owe = Counter(u for group in record['groups'] for u in group)
    short = {u for u, count in owe.items() if count > len(loose_by_member[u])}
    assert short == set(record['short'])
    assert not record['cancelled']
    assert all(len(g) == len(set(g)) for g in record['groups'])
    tally['short_member_rounds'] += len(short)
    if record['residual_stall']:
        assert not record['births']
        assert before.places == after.places and before.holders == after.holders
        assert before.barred == after.barred and before.made == after.made
        assert all(key[0] == 'short' for key in choices)
        tally['residual_stalls'] += 1
        tally['residual_stalls_after_a_choice_of_gift'] += bool(choices)
        tally['gifts_chosen_in_aborted_rounds'] += len(choices)
        return

    births = record['births']
    assert [b['parents'] for b in births if b['kind'] == 'join'] == record['groups']
    tally['birth_rounds'] += bool(births)
    loose_dealt = set()
    given_by_giver = defaultdict(set)
    used_choices = set()
    for bi, b in enumerate(births):
        u = b['id']
        parents = set(b['parents'])
        assert len(parents) == len(b['parents'])
        assert all(before.made[p] == record['round'] - 1 for p in parents)
        assert all(loose_by_member[p] for p in parents)
        assert set(after.parents[u]) == parents and after.made[u] == record['round']
        loose_from = set()
        for d in b['loose']:
            assert len(old[d]) == 1 and old[d][0] in parents
            assert not before.barred[d] and d not in loose_dealt
            assert after.holders[d][:2] == [old[d][0], u]
            loose_from.add(old[d][0])
            loose_dealt.add(d)
        assert len(loose_from) == len(b['loose'])

        giving = set()
        for d in b['given_shared']:
            givers = set(old[d]) & parents
            assert len(old[d]) >= 2 and len(givers) == 1
            giver, = givers
            assert giver in short and u in after.holders[d][2:]
            eligible = [x for x in sorted(places[giver])
                        if len(old[x]) >= 2 and set(old[x]) & parents == {giver}
                        and x not in given_by_giver[giver]]
            key = 'short', bi, giver
            assert choices[key] == (eligible, d)
            used_choices.add(key)
            giving.add(giver)
            gift_sources[u, d] = giver
            given_by_giver[giver].add(d)
            tally['given_distinctions_with_multiple_choices'] += len(eligible) > 1
        assert len(giving) == len(b['given_shared'])
        tally['givers_dealing_loose_to_same_birth'] += len(loose_from & giving)
        assert not loose_from & giving and loose_from | giving == parents

        options = met_options(places, old, parents)
        if b['rule_takes']:
            d, = b['rule_takes']
            key = 'take', bi
            assert choices[key] == (options, d) and d in options
            assert u in after.holders[d][2:]
            used_choices.add(key)
            tally['rule_takes_with_multiple_choices'] += len(options) > 1
        else:
            assert not options

        inputs = b['loose'] + b['given_shared'] + b['rule_takes']
        assert set(inputs) == set(b['inputs']) and len(inputs) == len(set(inputs))
        assert set(b['shared_at_start']) == set(b['given_shared'] + b['rule_takes'])
        fresh = b['fresh']
        assert len(fresh) == max(minimum_fresh, 3 - len(inputs))
        assert all(d >= before.n_distinctions and after.holders[d] == [u] for d in fresh)
        assert set(after.places[u]) == set(inputs + fresh)
        tally['births'] += 1
        tally['given_distinctions'] += len(giving)
        tally['births_with_a_gift'] += bool(giving)
        tally['rule_takes'] += bool(b['rule_takes'])
        tally['births_with_no_rule_take'] += not b['rule_takes']
        tally['births_with_gift_and_rule_take'] += bool(giving and b['rule_takes'])
        tally['births_with_zero_fresh'] += not fresh
        tally['births_with_fresh'] += bool(fresh)
        tally['births_with_exactly_one_fresh'] += len(fresh) == 1
        tally['births_with_three_or_more_inputs'] += len(inputs) >= 3
        tally['births_with_more_than_three_places'] += len(after.places[u]) > 3
        if b['kind'] == 'offshoot':
            assert len(parents) == 1 and len(loose_from) == 1 and not giving
            tally['offshoots'] += 1
            continue

        nshort = len(parents & short)
        ngivers = len(giving)
        tally['joins'] += 1
        tally['joins_with_exactly_two_short_parents'] += nshort == 2
        tally['joins_with_at_least_two_short_parents'] += nshort >= 2
        tally['joins_with_exactly_two_giving_parents'] += ngivers == 2
        tally['joins_with_at_least_two_giving_parents'] += ngivers >= 2
        tally['joins_with_two_or_more_givers_and_rule_take'] += ngivers >= 2 and bool(b['rule_takes'])
        tally['pair_joins_with_three_old_shared_distinctions'] += len(parents) == 2 and len(b['shared_at_start']) == 3
        tally['joins_of_three_or_more_with_rule_take'] += len(parents) >= 3 and bool(b['rule_takes'])
        tally['three_member_joins'] += len(parents) == 3
        tally['three_member_joins_with_short_member'] += len(parents) == 3 and nshort > 0
        tally['three_member_joins_with_giving_member'] += len(parents) == 3 and ngivers > 0
        tally['three_member_joins_with_short_but_no_giving_member'] += len(parents) == 3 and nshort > 0 and not ngivers
        join_kinds[len(parents), nshort, ngivers, bool(b['rule_takes'])] += 1

    assert used_choices == choices.keys()
    assert loose_dealt == set().union(*loose_by_member.values())
    for giver in given_by_giver:
        assert loose_by_member[giver] and loose_by_member[giver] <= loose_dealt
    tally['givers_dealing_loose_to_another_birth'] += len(given_by_giver)


def partial_certificate(state, kept, gift_sources):
    places = {u: set(state.places[u]) for u in kept}
    distinctions = set().union(*places.values())
    return {
        'places': places,
        'rounds': {u: state.made[u] for u in kept},
        'roles': {(u, d): min(3, state.holders[d].index(u) + 1) for u in kept for d in places[u]},
        'final_loose': {d for d in distinctions if len(state.holders[d]) == 1},
        'outside_first': {d for d in distinctions if state.holders[d][0] not in kept},
        'outside_second': {d for d in distinctions if len(state.holders[d]) > 1 and state.holders[d][1] not in kept},
        'outside_given': {(u, d) for (u, d), p in gift_sources.items() if u in kept and p not in kept},
        'inside_given': {(u, d): p for (u, d), p in gift_sources.items() if u in kept and p in kept},
    }


def projected_violations(certificate, minimum_fresh):
    """Evaluate the outside-mode conditions on a fixed projected assignment."""
    places = certificate['places']
    rounds = certificate['rounds']
    roles = certificate['roles']
    loose = certificate['final_loose']
    outside_first, outside_second, outside_given = (certificate[k] for k in OUTSIDE_FLAGS)
    inside_given = certificate['inside_given']
    violations = set()
    final_round = max(rounds.values())
    participants = defaultdict(dict)
    for (u, d), role in roles.items():
        participants[d][u] = role
    holders_by_role = {(d, r): {u for u, v in participants[d].items() if v == r}
                       for d in participants for r in (1, 2, 3)}
    for d, holder_roles in participants.items():
        first, second, later = (holders_by_role[d, r] for r in (1, 2, 3))
        if len(first) + (d in outside_first) != 1:
            violations.add('first_holder_count')
        if len(second) + (d in outside_second) + (d in loose) != 1:
            violations.add('second_holder_count')
        if d in loose and (len(holder_roles) != 1 or not first or any(rounds[u] != final_round for u in first)):
            violations.add('final_loose')
        for f in first:
            for s in second:
                if (rounds[f], rounds[s]) != (0, 0) and rounds[s] != rounds[f] + 1:
                    violations.add('second_holder_round')
            if rounds[f] and d in outside_second and any(rounds[u] < rounds[f] + 2 for u in later):
                violations.add('later_holder_after_outside_second')
        if any(rounds[u] <= rounds[s] for u in later for s in second):
            violations.add('later_holder_after_second')

    seen_gifts = set()
    for u, row in places.items():
        age = rounds[u]
        fresh = {d for d in row if roles[u, d] == 1}
        loose_inputs = {d for d in row if roles[u, d] == 2}
        later = row - fresh - loose_inputs
        inside = {d: inside_given[u, d] for d in row if (u, d) in inside_given}
        outside = {d for d in row if (u, d) in outside_given}
        if set(inside) & outside or not (set(inside) | outside) <= later:
            violations.add('giver_role')
        if age == 0:
            if later:
                violations.add('start_later_holder')
            counted_loose = {d for d in fresh if any(rounds[p] > 0 for p in holders_by_role[d, 2])}
            if len(counted_loose) > 2:
                violations.add('census_loose_bound')
            continue

        receipts = Counter(inside.values())
        receipts.update(p for d in loose_inputs for p in holders_by_role[d, 1])
        if any(n > 1 for n in receipts.values()):
            violations.add('multiple_receipts_from_one_parent')
        for d, p in inside.items():
            if rounds[p] != age - 1:
                violations.add('giver_round')
            member = any(roles[p, y] == 1 and (y in outside_second or
                         any(rounds[q] > 0 for q in holders_by_role[y, 2])) for y in places[p])
            if not member:
                violations.add('giver_is_member')
            if (set(receipts) - {p}) & participants[d].keys():
                violations.add('gift_held_by_other_parent')
            if (p, d) in seen_gifts:
                violations.add('giver_reused_distinction')
            seen_gifts.add((p, d))
        if any(set(receipts) & participants[d].keys() for d in outside):
            violations.add('outside_gift_held_by_retained_parent')
        rule_takes = later - inside.keys() - outside
        if any(set(receipts) & participants[d].keys() for d in rule_takes):
            violations.add('rule_take_held_by_parent')
        if len(rule_takes) > 1:
            violations.add('too_many_rule_takes')
        nparent_inputs = len(loose_inputs) + len(inside) + len(outside)
        if nparent_inputs == 0 or (nparent_inputs == 1 and not loose_inputs):
            violations.add('parent_inputs')
        if len(fresh) != max(minimum_fresh, 3 - nparent_inputs - len(rule_takes)):
            violations.add('fresh_count')

    start = sorted(u for u, r in rounds.items() if r == 0)
    if len(start) > 5:
        violations.add('census_knot_bound')
    for i, q in enumerate(start):
        for p in start[:i]:
            shared = [d for d in places[p] & places[q] if roles[p, d] <= 2 and roles[q, d] <= 2]
            if len(shared) > 2:
                violations.add('census_shared_bound')
    return sorted(violations)


def archived_partial_collections(state, paired_births, gift_sources, minimum_fresh):
    """Keep the join and a prior knot, and test the resulting outside flags."""
    proofs = []
    for birth, rule_take in paired_births:
        givers = sorted(p for (u, _), p in gift_sources.items() if u == birth)
        assert len(givers) == 2
        met_second = state.holders[rule_take][1]
        assert met_second not in givers
        for kind, prior in [('both_givers_outside', met_second), ('one_giver_outside', givers[0])]:
            kept = {birth, prior}
            certificate = partial_certificate(state, kept, gift_sources)
            assert not projected_violations(certificate, minimum_fresh)
            tested_gifts = sorted(d for u, d in certificate['outside_given'] if u == birth)
            assert len(tested_gifts) == (2 if kind == 'both_givers_outside' else 1)
            removals = {flag: projected_violations({**certificate, flag: set()}, minimum_fresh)
                        for flag in OUTSIDE_FLAGS}
            assert 'too_many_rule_takes' in removals['outside_given']
            proofs.append({
                'cut': kind, 'selected_birth': birth, 'retained_knots': sorted(kept),
                'rounds_of_retained_knots': certificate['rounds'],
                'roles': sorted([u, d, role] for (u, d), role in certificate['roles'].items()),
                'given_by_retained_knots': sorted([u, d, p] for (u, d), p in certificate['inside_given'].items()),
                'outside_given': sorted([u, d, gift_sources[u, d]] for u, d in certificate['outside_given']),
                'outside_first': sorted([d, state.holders[d][0]] for d in certificate['outside_first']),
                'outside_second': sorted([d, state.holders[d][1]] for d in certificate['outside_second']),
                'final_loose': sorted(certificate['final_loose']), 'true_meeting_rule_take_of_selected_birth': rule_take,
                'violations_after_clearing': removals,
            })
    return proofs


def grow(census_row, floor, start, requested, seed):
    law = pm.Law(ration=floor, treatment='SHORT-TAKES', take='MET', choice='OLDEST')
    state = pm.from_stars(start_knots(census_row))
    tally = Counter(records=0, given_distinctions=0)
    join_kinds = Counter()
    gift_sources = {}
    paired_births = []
    tally['start_distinctions_with_two_holders'] = sum(len(h) == 2 for h in state.holders)
    assert all(1 <= len(h) <= 2 for h in state.holders)
    rng = random.Random(seed)
    stop = 'requested_round_limit'
    for _ in range(requested):
        choices = {}

        def choose(key, candidates):
            selected = candidates[rng.randrange(len(candidates))]
            assert key not in choices
            choices[key] = list(candidates), selected
            return selected

        before = state.copy()
        try:
            record = pm.round_step(state, law, {'chooser': choose})
        except pm.GuardStop as guard:
            stop = 'engine_guard'
            guard_details = str(guard)
            break
        round_coverage(record, before, state, choices, tally, join_kinds, int(floor == 'FLOOR1'), gift_sources)
        paired_births.extend((b['id'], b['rule_takes'][0]) for b in record['births']
                             if len(b['given_shared']) == 2 and b['rule_takes'])
        if record['residual_stall']:
            stop = 'residual_stall'
            break
        if record['stopped']:
            stop = 'no_live_knots'
            break
        if not record['births']:
            stop = 'other_empty_round'
            break

    terminal_round = max(state.made)
    for h in state.holders:
        rounds = [state.made[k] for k in h]
        if len(rounds) == 1:
            assert rounds[0] == terminal_round
        else:
            assert rounds[:2] == [0, 0] or rounds[1] == rounds[0] + 1
            assert all(r > rounds[1] for r in rounds[2:])
    tally['terminal_loose_distinctions'] = sum(len(h) == 1 for h in state.holders)
    tally['terminal_distinctions_with_three_or_more_holders'] = sum(len(h) >= 3 for h in state.holders)
    report = {'form': floor, 'start': start, 'start_knots': state.n_start, 'rounds_requested': requested,
              'choice_seed': seed, 'rounds': tally['records'], 'laws': len(state.knots()),
              'given': tally['given_distinctions'], 'stop': stop, 'metrics': dict(tally)}
    if stop == 'engine_guard':
        report['guard_details'] = guard_details
    report['included_in_study'] = 4 <= report['laws'] <= 60
    partials = archived_partial_collections(state, paired_births, gift_sources, int(floor == 'FLOOR1'))
    return report, join_kinds, partials


def summary(cases):
    stages = [case for case, _, _ in cases]
    metric_sums = {key: sum(s['metrics'].get(key, 0) for s in stages) for key in METRICS}
    metric_stages = {key: sum(s['metrics'].get(key, 0) > 0 for s in stages) for key in METRICS}
    join_kinds = sum((joins for _, joins, _ in cases), Counter())
    return {
        'stages': len(stages), 'different_census_starts': len({s['start'] for s in stages}),
        'start_knot_count': dict(Counter(s['start_knots'] for s in stages)),
        'requested_round_limit': dict(Counter(s['rounds_requested'] for s in stages)),
        'stop': dict(Counter(s['stop'] for s in stages)),
        'stages_with_no_birth': len(stages) - metric_stages['births'],
        'stages_with_no_given_distinction': len(stages) - metric_stages['given_distinctions'],
        'minimum_final_knots': min(s['laws'] for s in stages),
        'maximum_final_knots': max(s['laws'] for s in stages),
        'event_counts': metric_sums, 'stages_with_event': metric_stages,
        'join_counts_by_parent_count_short_count_giver_count_met_take': [
            [*key, count] for key, count in sorted(join_kinds.items())],
    }


def partial_summary(cases):
    certificates = [{'form': case['form'], 'start': case['start'], 'choice_seed': case['choice_seed'], **proof}
                    for case, _, proofs in cases for proof in proofs]
    counts = {}
    for kind in ('both_givers_outside', 'one_giver_outside'):
        selected = [c for c in certificates if c['cut'] == kind]
        counts[kind] = {
            'satisfying_fixed_assignments': len(selected),
            'satisfying_fixed_assignments_by_floor': dict(Counter(c['form'] for c in selected)),
            'assignments_rejected_when_flag_family_cleared': {
                flag: sum(bool(c['violations_after_clearing'][flag]) for c in selected) for flag in OUTSIDE_FLAGS},
        }
    return {'method': 'Direct evaluation of the fixed projected assignments using the outside-mode conditions.',
            'counts': counts, 'certificates': certificates}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--limit', type=int, choices=range(1, 121), default=120,
                        metavar='1..120', help='Replay only the first N sampled cases for a timing pilot.')
    args = parser.parse_args()
    census = json.loads(CENSUS.read_text())
    recorded = json.loads(CONTROL.read_text())
    cases = [grow(census[case[1]], *case) for case in list(recorded_sampling(len(census)))[:args.limit]]
    included = [result for result in cases if result[0]['included_in_study']]
    fields = ('form', 'start', 'rounds', 'laws', 'given')
    recovered = [{**{k: case[k] for k in fields}, 'mode': mode}
                 for case, _, _ in included for mode in ('whole', 'out')]
    comparison = [{k: row[k] for k in (*fields, 'mode')} for row in recorded[:len(recovered)]]
    assert recovered == comparison
    if args.limit == 120:
        assert len(recorded) == len(recovered)
    result = {
        'inputs': [str(p.relative_to(ROOT)) for p in (CENSUS, CONTROL, ENGINE)],
        'sampled_case_limit': args.limit,
        'census_start_count': len(census),
        'census_counts_by_start_knots': dict(Counter(row[0] for row in census)),
        'recorded_control_rows_reproduced': len(recovered),
        'recorded_solver_statuses': dict(Counter(row['true roles satisfy'] for row in recorded[:len(recovered)])),
        'outside_assignment': 'Every recorded outside-mode control disables all outside roles and outside givers.',
        'control_coverage': ('One seeded history per sampled start and floor, with three to five rounds requested. '
                             'Every fixed-role check uses the census constraints. Residual stalls contribute the unchanged '
                             'holdings from before the abort. The deposited control contains no genuine outside assignments.'),
        'independent_partial_collections': partial_summary(included),
        'metric_units': {
            'short_member_rounds': 'One short member in one round, including residual stalls.',
            'givers_dealing_loose_to_another_birth': 'One actual giver in one completed round, irrespective of how many births it supplies.',
            'residual_stalls': 'A final record with uncompleted births and unchanged holdings.',
            'rule_takes': 'One distinction chosen by the meeting rule.',
        },
        'summary': {},
        'included_cases': [case for case, _, _ in included],
        'excluded_cases': [case for case, _, _ in cases if not case['included_in_study']],
    }
    for label, subset in [('attempted', cases), ('included', included)]:
        result['summary'][label] = {'both_floors': summary(subset)}
        for floor in ('FLOOR0', 'FLOOR1'):
            selected = [result for result in subset if result[0]['form'] == floor]
            if selected:
                result['summary'][label][floor] = summary(selected)
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
