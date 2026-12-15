"""Check whole-closure narrowing on the saved independent keeper tapes."""

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from resource import RUSAGE_SELF, getrusage
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
SINGLE_KEEPER = RESEARCH / 'SINGLE-KEEPER-20261214-001' / 'referee-R1'
UNAIDED_CONTROL = RESEARCH / 'UNAIDED-CONTROL-20261214-001' / 'referee-R1'
sys.path.insert(0, str(UNAIDED_CONTROL))
from replay_tapes import SEED, State, fresh, meets, read_menus
from law import IllegalMove


CASES = ((80, 188, 839), (81, 148, 1300), (80, 189, 738))


def original_closure(tape, origin):
    state = State.seed()
    unpaid, inside, outward, transitions = set(), [], 0, []
    previous = False
    for birth, row in enumerate(tape[1:], 1):
        x, y, *issued = row
        state.step(x, y, issued)
        if birth == origin or {x, y} <= unpaid:
            unpaid.update(issued)
            if birth > origin:
                inside.append(birth)
        elif x in unpaid or y in unpaid:
            outward += 1
        unpaid.difference_update((x, y))
        now = bool(unpaid) and all(state.part_of(name).names <= unpaid for name in unpaid)
        if now != previous:
            transitions.append((birth, now))
        previous = now
    return inside, outward, sorted(unpaid), transitions


def issuer_closed_sets(inside, issuers, cap, mandatory):
    def visit(index, kept):
        if index == len(inside):
            yield tuple(sorted(kept))
            return
        birth = inside[index]
        if birth not in mandatory:
            yield from visit(index + 1, kept)
        if len(kept) < cap and issuers[birth] <= kept:
            yield from visit(index + 1, kept | {birth})

    return sorted(visit(0, set()), key=lambda kept: (len(kept), kept))


def replay(tape, origin, inside, kept, losses):
    state = State.seed()
    unpaid, missing, skipped = set(), set(), []
    closure_issuers = {origin, *kept}
    withheld = set(inside) - set(kept)
    retained = [tape[0]]
    for birth, row in enumerate(tape[1:], 1):
        x, y, *issued = row
        if birth in withheld or x in missing or y in missing:
            missing.update(issued)
            skipped.append(birth)
            continue
        try:
            state.step(x, y, issued)
        except IllegalMove:
            return {'kept': kept, 'legal': False, 'first_illegal': birth}
        if birth == origin or {x, y} <= unpaid:
            assert birth in closure_issuers
            unpaid.update(issued)
        else:
            assert birth not in closure_issuers
        unpaid.difference_update((x, y))
        retained.append(row)

    assert origin not in skipped and set(kept).isdisjoint(skipped)
    menu = read_menus(retained)
    assert {part.name_mask for part in state.parts} == set(menu.values())
    assert unpaid == set(menu).intersection(name for issuer in closure_issuers for name in fresh(issuer))
    unpaid_mask = sum(1 << name for name in unpaid)
    mixed = sorted(name for name in unpaid if menu[name] & ~unpaid_mask)
    mixed_pair = None
    if mixed:
        inside_name = mixed[0]
        outsider_mask = menu[inside_name] & ~unpaid_mask
        outside_name = (outsider_mask & -outsider_mask).bit_length() - 1
        assert meets(menu, (inside_name, outside_name))
        mixed_pair = (inside_name, outside_name)
    return {'kept': kept, 'legal': True, 'narrow': bool(unpaid) and not mixed,
            'unpaid_count': len(unpaid), 'mixed_pair': mixed_pair,
            'skipped_outside_count': len(skipped) - len(withheld),
            'target_executed': len(tape) - 1 not in skipped,
            'sampled_pairs_present': [all(name in menu for name in pair) for pair in losses],
            'sampled_pairs_meet': [meets(menu, pair) for pair in losses]}


def run(seed, origin, target, controls, pilot, all_sizes):
    started = perf_counter()
    raw = (SINGLE_KEEPER / f'tape_{seed}.json').read_bytes()
    saved = json.loads(raw)
    tape = [SEED] + [(*pair, *fresh(birth)) for birth, pair in enumerate(saved['pairs'][:target], 1)]
    control, = [row for row in controls[str(seed)] if row['closure'] == origin and row['t'] == target]
    expected = tuple(control['kept'])
    inside, outward, unpaid, transitions = original_closure(tape, origin)
    assert transitions[0] == (target, True), transitions
    assert (len(inside), outward, len(unpaid)) == (control['inside'], control['outward'], control['unpaid'])
    if saved['birth'] == target:
        assert inside == saved['inside'] and (origin, target) == (saved['closure'], saved['narrowed_at'])
    losses = saved['losses'] if saved['birth'] == target else []

    issued_by = {name: birth for birth in inside for name in fresh(birth)}
    issuers = {birth: {issued_by[name] for name in tape[birth][:2] if name in issued_by} for birth in inside}
    mandatory = set()
    if target in inside:
        pending = [target]
        while pending:
            birth = pending.pop()
            if birth not in mandatory:
                pending.extend(issuers[birth])
                mandatory.add(birth)

    cap = len(inside) if all_sizes else control['needed']
    candidates = issuer_closed_sets(inside, issuers, cap, mandatory)
    assert expected in candidates
    selected = candidates
    if pilot:
        probes = min(pilot, len(candidates))
        selected = list(dict.fromkeys([expected, *(candidates[i * len(candidates) // probes] for i in range(probes))]))

    full = replay(tape, origin, inside, inside, losses)
    assert full['legal'] and full['narrow'] and full['target_executed']
    assert all(full['sampled_pairs_present']) and not any(full['sampled_pairs_meet'])
    rows = [replay(tape, origin, inside, kept, losses) for kept in selected]
    accepted = [row for row in rows if row['legal'] and row['narrow']]
    assert any(row['kept'] == expected for row in accepted)
    assert min(len(row['kept']) for row in accepted) == control['needed']
    statuses = {}
    for row in rows:
        counts = statuses.setdefault(len(row['kept']), Counter())
        counts['tested'] += 1
        if not row['legal']:
            counts['illegal'] += 1
            continue
        if not row['target_executed']:
            counts['target_skipped'] += 1
        if row['narrow']:
            counts['narrow'] += 1
        else:
            counts['not_narrow'] += 1
        if losses and all(row['sampled_pairs_present']) and not any(row['sampled_pairs_meet']):
            counts['all_three_absent'] += 1
            counts['narrow_with_all_three_absent' if row['narrow'] else 'not_narrow_with_all_three_absent'] += 1

    return {'seed': seed, 'closure': origin, 'target': target, 'tape_sha256': sha256(raw).hexdigest(),
            'first_transition': transitions[0], 'original_unpaid': unpaid, 'inside': inside,
            'original_outward': outward, 'sampled_pairs': losses, 'required_by_target': sorted(mandatory),
            'inside_issuers': {birth: sorted(earlier) for birth, earlier in issuers.items()},
            'admissible_counts': dict(sorted(Counter(map(len, candidates)).items())),
            'replay_counts': dict(sorted(statuses.items())), 'full': full, 'reported_kept': expected,
            'accepted': [row['kept'] for row in accepted], 'rows': rows,
            'seconds': round(perf_counter() - started, 3), 'peak_rss_kib': getrusage(RUSAGE_SELF).ru_maxrss}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seed', type=int, choices=(80, 81))
    parser.add_argument('--pilot', type=int)
    parser.add_argument('--all-sizes', action='store_true')
    args = parser.parse_args()
    sys.setrecursionlimit(25000)
    raw_controls = (HERE.parent / 'results' / 'needed_control.json').read_bytes()
    controls = json.loads(raw_controls)
    cases = [run(*case, controls, args.pilot, args.all_sizes) for case in CASES
             if args.seed is None or args.seed == case[0]]
    print(json.dumps({'controls_sha256': sha256(raw_controls).hexdigest(),
                      'pilot': args.pilot, 'all_sizes': args.all_sizes, 'cases': cases}, indent=2))


if __name__ == '__main__':
    main()
