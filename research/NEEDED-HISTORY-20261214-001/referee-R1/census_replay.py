"""Replay the seeded narrowing census using the earlier referee's law.

Read authored receipts as data. Compare whole event records, and separately
replay the previous referee's narrowing detector on its declared first-name
stream. An optional exhaustive scan checks the optimized candidate list.
"""

import argparse
import json
import sys
from collections import Counter
from pathlib import Path
from random import Random
from time import perf_counter


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parent.parent
UNAIDED = RESEARCH / 'UNAIDED-CONTROL-20261214-001'
sys.path.insert(0, str(UNAIDED / 'referee-R1'))
from narrowing_census import events as earlier_events
from law import State


ENDS = (200, 400, 800, 1600)


def read(path):
    return json.loads(path.read_text())


def band(t):
    return next(str(end) for end in ENDS if t <= end)


def payment(state, rng):
    sizes = [(part, len(part)) for part in state.parts]
    assert all(size >= 2 for _, size in sizes)
    rank = rng.randrange(sum(size for _, size in sizes))
    for part, size in sizes:
        if rank < size:
            names = sorted(part.names)
            x = y = names[rank]
            while y == x:
                y = names[rng.randrange(size)]
            return x, y
        rank -= size
    raise AssertionError('first-name rank out of range')


def is_narrow(state, members):
    rest = members
    while rest:
        name = (rest & -rest).bit_length() - 1
        part = state.part_of(name).name_mask
        if part & ~members:
            return False
        rest &= ~part
    return bool(members)


def replay(seed, births, exhaustive):
    state = State.seed()
    rng = Random(seed)
    contents = {}
    origins = dict.fromkeys(range(1, 9), frozenset())
    inside = Counter()
    outward = Counter()
    found = {}
    for t in range(1, births + 1):
        x, y = payment(state, rng)
        ax, ay = origins.pop(x), origins.pop(y)
        common = ax & ay
        paid_mask = (1 << x) | (1 << y)
        first = 9 + 6 * (t - 1)
        fresh = tuple(range(first, first + 6))
        fresh_mask = 63 << first
        contents[t] = fresh_mask
        origins.update(dict.fromkeys(fresh, common | {t}))
        candidates = set(ax | ay)
        for o in candidates:
            contents[o] &= ~paid_mask
        for o in common:
            contents[o] |= fresh_mask
        inside.update(common)
        outward.update(ax ^ ay)
        move = state.step(x, y, fresh)
        # Outside the acting part, spending changes no membership or part.
        # A newly narrow closure either lost a payer or contains a whole
        # successor part, and then contains that part's least name.
        for part in move.parts:
            low = part.name_mask & -part.name_mask
            candidates.update(origins[low.bit_length() - 1])
        newly = {o for o in candidates - found.keys() if is_narrow(state, contents[o])}
        if exhaustive:
            parts = tuple(part.name_mask for part in state.parts)
            scan = {o for o, members in contents.items() if o not in found and members
                    and not any((members & part) and (part & ~members) for part in parts)}
            assert newly == scan, (seed, t, newly ^ scan)
        for o in sorted(newly):
            unpaid = contents[o].bit_count()
            assert unpaid == 6 + 4 * inside[o] - outward[o], (seed, t, o)
            found[o] = (t, inside[o], outward[o], unpaid, len(move.old), len(move.parts),
                        'inside' if o in common else 'outward' if o in ax | ay else 'elsewhere')
    return found


def recorded(path, seeds, births):
    records = {}
    for first in (1, 51, 101, 151):
        for event in read(path / f'needed_{first}_{first + 50}_1600.json'):
            if event['seed'] > seeds or event['t'] > births:
                continue
            key = event['seed'], event['closure']
            assert key not in records, key
            records[key] = event
    return records


def summarize(old, current, authored, corrected):
    windows = {end: Counter() for end in map(str, ENDS)}
    for key, row in current.items():
        t, inside, outward, unpaid, _, _, role = row
        stats = windows[band(t)]
        if not inside:
            stats['no_inside'] += 1
            stats['at_issue'] += key[1] == t
        elif (inside, outward, unpaid) == (1, 6, 4):
            stats['spent_parent'] += 1
        else:
            stats['eligible'] += 1
            stats[f'eligible_{role}'] += 1
    for event in authored.values():
        stats = windows[band(event['t'])]
        if event['spent_parent']:
            stats['authored_spent_parent'] += 1
        else:
            stats['authored_eligible'] += 1
            need = event.get('needed')
            if need is None:
                stats['authored_censored'] += 1
            else:
                stats['authored_completed'] += 1
                stats['authored_tail_5'] += need >= 5
                stats['authored_births_kept'] += need
                stats['authored_largest'] = max(stats['authored_largest'], need)
                stats['authored_largest_inside'] = max(stats['authored_largest_inside'], event['inside'])

    replayed = {key:row[:4] + ((row[1], row[2], row[3]) == (1, 6, 4),)
                for key, row in current.items() if row[1]}
    expected = {key:tuple(event[f] for f in ('t', 'inside', 'outward', 'unpaid', 'spent_parent'))
                for key, event in authored.items()}
    differences = [{
        'seed': key[0], 'closure': key[1], 'authored': expected.get(key), 'replay': current.get(key),
    } for key in sorted(expected.keys() | replayed.keys()) if expected.get(key) != replayed.get(key)]
    earlier_differences = [{
        'seed': key[0], 'closure': key[1], 'previous_detector': old.get(key), 'replay': current.get(key),
    } for key in sorted(old.keys() | current.keys()) if old.get(key) != current.get(key, ())[:6]]

    return dict(windows=windows, archived_corrected_windows=corrected['windows'],
                matched_eligible_and_spent_parent_identities=len(expected) - sum(
                    (d['seed'], d['closure']) in expected for d in differences),
                authored_differences=differences, previous_detector_differences=earlier_differences)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seeds', type=int, default=200)
    parser.add_argument('--births', type=int, default=1600)
    parser.add_argument('--exhaustive-seeds', type=int, default=0)
    args = parser.parse_args()
    start = perf_counter()
    old, current = {}, {}
    for seed in range(1, args.seeds + 1):
        current.update({(seed, o): row for o, row in
                        replay(seed, args.births, seed <= args.exhaustive_seeds).items()})
        old.update({(seed, o): row for o, row in earlier_events('first', seed, args.births).items()})
    authored = recorded(HERE.parent / 'results', args.seeds, args.births)
    corrected = read(UNAIDED / 'referee-R1' / 'narrowing_first.json')
    result = summarize(old, current, authored, corrected)
    print(json.dumps(dict(seeds=args.seeds, births=args.births,
                          exhaustive_seeds=args.exhaustive_seeds,
                          current_total=len(current), previous_detector_total=len(old),
                          seconds=perf_counter() - start, **result), indent=1))


if __name__ == '__main__':
    main()
