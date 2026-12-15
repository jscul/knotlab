"""Compare first narrow readings of every nonempty closure to the recorded census.

The old referee's state preserves the order of the menu for seeded draws. The
physical-incidence reader recomputes it from the accumulated eight-name knots.
Neither the study's narrowing detector nor its code is used here.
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
sys.path.insert(0, str(RESEARCH / 'KEPT-CHANGES-20261214-001/referee-R1'))
sys.path.insert(0, str(RESEARCH / 'SELF-ORGANIZE-20261214-001/referee-R1'))
from law import State
from sample_engine import read_menus


def choose(rng, state, draw):
    parts = [sorted(part.names) for part in state.parts]
    if draw == 'first':
        x = rng.choice([n for part in parts if len(part) >= 2 for n in part])
        part = next(p for p in parts if x in p)
        y = x
        while x == y:
            y = rng.choice(part)
        return x, y
    sizes = [len(part) * (len(part) - 1) // 2 for part in parts]
    rank = rng.randrange(sum(sizes))
    for part, size in zip(parts, sizes):
        if rank < size:
            a = rng.randrange(len(part))
            b = rng.randrange(len(part) - 1)
            return part[a], part[b + (b >= a)]
        rank -= size
    raise AssertionError('rank outside all parts')


def compare(draw, seed, steps, recorded, incidence_stride):
    rng = Random(seed)
    state = State.seed()
    tape = [tuple(range(1, 9))]
    closures = {}
    inside = Counter()
    outward = Counter()
    seen = set()
    observed = {}
    incidence_checks = 0
    for t in range(1, steps + 1):
        x, y = choose(rng, state, draw)
        before = state.part_of(x).name_mask
        xb, yb = 1 << x, 1 << y
        fresh = tuple(range(9 + 6 * (t - 1), 9 + 6 * t))
        six = 63 << fresh[0]
        for origin, members in closures.items():
            paid = (members & (xb | yb)).bit_count()
            if paid == 2:
                inside[origin] += 1
                members |= six
            elif paid == 1:
                outward[origin] += 1
            closures[origin] = members & ~(xb | yb)
        closures[t] = six
        state.step(x, y, fresh)
        tape.append((x, y, *fresh))
        parts = tuple(part.name_mask for part in state.parts)
        if t % incidence_stride == 0 or t == steps:
            assert set(read_menus(tape).values()) == set(parts), (seed, t)
            incidence_checks += 1
        for origin, members in closures.items():
            if origin in seen or not members:
                continue
            if any(part & members and part & ~members for part in parts):
                continue
            seen.add(origin)
            category = ('no inside birth' if not inside[origin] else 'spent parent' if
                        (inside[origin], outward[origin], members.bit_count()) == (1, 6, 4) else 'other inside')
            observed[origin] = dict(t=t, origin=origin, category=category,
                                    inside=inside[origin], outward=outward[origin], unpaid=members.bit_count(),
                                    born_narrow=t == origin, divided_part=before.bit_count(),
                                    splits=sum(bool(part & ((before & ~(xb | yb)) | six)) for part in parts),
                                    payers=[x, y])
    recorded = {e['origin']: e for e in recorded if e['t'] <= steps}
    missing = [obs for o, obs in observed.items() if o not in recorded or obs['t'] < recorded[o]['t']]
    early = [e for o, e in recorded.items() if o not in observed or e['t'] < observed[o]['t']]
    for o, e in recorded.items():
        if o in observed and e['t'] == observed[o]['t']:
            assert all(e[key] == observed[o][key] for key in ('inside', 'outward', 'unpaid', 'divided_part'))
    return dict(draw=draw, seed=seed, length=steps, census=len(recorded), full=len(observed),
                full_counts=dict(Counter(obs['category'] for obs in observed.values())),
                missed_or_late=missing, recorded_before_first_narrow=early, incidence_checks=incidence_checks)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--steps', type=int, required=True)
    parser.add_argument('--seeds', type=int, required=True)
    parser.add_argument('--incidence-stride', type=int, default=1)
    args = parser.parse_args()
    start = perf_counter()
    rows = []
    for draw in ('first', 'pairs'):
        records = json.loads((HERE.parent / 'results' / f'census_{draw}_1_201_1600.json').read_text())
        for run in records['runs'][:args.seeds]:
            rows.append(compare(draw, run['seed'], args.steps, run['events'], args.incidence_stride))
    print(json.dumps(dict(rows=rows, seconds=perf_counter() - start), indent=1))


if __name__ == '__main__':
    main()
