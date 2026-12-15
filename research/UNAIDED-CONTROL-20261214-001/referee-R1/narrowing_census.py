"""Check first narrow readings including payments that spend the last mixed member.

An unchanged part retains its names. In a changed part, either a surviving
member is in a pure successor (so every name in that successor belongs), or
all members there were paid. These conditions exhaust nonempty closures that
can first become narrow. The full-predicate checker is in narrowing.py.
"""
import argparse
import json
from collections import Counter, defaultdict
from time import perf_counter
from narrowing import HERE, Random, State


def first_name(part):
    mask = part.name_mask
    return (mask & -mask).bit_length() - 1


def draw_pair(rng, state, draw, step):
    parts = list(state.parts)
    if draw == 'first':
        pos = rng.randrange(8 + 4 * (step - 1))
        for part in parts:
            if pos < len(part):
                names = sorted(part.names)
                x = names[pos]
                y = x
                while y == x:
                    y = rng.choice(names)
                return x, y
            pos -= len(part)
    else:
        sizes = [len(p) * (len(p)-1) // 2 for p in parts]
        pos = rng.randrange(sum(sizes))
        for part, size in zip(parts, sizes):
            if pos < size:
                names = sorted(part.names)
                i = rng.randrange(len(names))
                j = rng.randrange(len(names) - 1)
                return names[i], names[j + (j >= i)]
            pos -= size
    raise AssertionError('rank outside all parts')


def narrow(state, members):
    rest = members
    while rest:
        n = (rest & -rest).bit_length() - 1
        part = state.part_of(n).name_mask
        if part & ~members:
            return False
        rest ^= part
    return bool(members)


def events(draw, seed, steps):
    state = State.seed()
    rng = Random(seed)
    contents = {}
    origins = {n: frozenset() for n in range(1, 9)}
    inside = Counter()
    outward = Counter()
    found = {}
    for t in range(1, steps + 1):
        x, y = draw_pair(rng, state, draw, t)
        anc_x = origins.pop(x)
        anc_y = origins.pop(y)
        common = anc_x & anc_y
        spent = (1 << x) | (1 << y)
        first = 9 + 6 * (t - 1)
        fresh = range(first, first + 6)
        new_names = 63 << first
        contents[t] = new_names
        for o in anc_x | anc_y:
            contents[o] &= ~spent
        for o in common:
            contents[o] |= new_names
            inside[o] += 1
        outward.update(anc_x ^ anc_y)
        origins.update(dict.fromkeys(fresh, common | {t}))
        move = state.step(x, y, fresh)
        candidates = set(anc_x | anc_y)
        for part in move.parts:
            # If the division leaves any member in the acting part, narrow
            # implies at least one successor of that part is wholly inside.
            # With no division only the new origin can first gain this way.
            if len(move.parts) == 1:
                if len(part) == 6:
                    candidates.add(t)
            else:
                candidates.update(origins[first_name(part)])
        for o in candidates - found.keys():
            members = contents[o]
            if narrow(state, members):
                found[o] = (t, inside[o], outward[o], members.bit_count(), len(move.old), len(move.parts))
    return found


def category(row):
    t, inside, outward, unpaid, *_ = row
    if not inside:
        return 'no inside birth'
    return 'spent parent' if (inside, outward, unpaid) == (1, 6, 4) else 'other inside'


def band(t):
    return next(n for n in (200, 400, 800, 1600) if t <= n)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--draw', choices=['first', 'pairs'], required=True)
    ap.add_argument('--seeds', type=int, required=True)
    ap.add_argument('--steps', type=int, default=1600)
    args = ap.parse_args()
    start = perf_counter()
    runs = json.loads((HERE.parent / 'results' / f'census_{args.draw}_1_201_1600.json').read_text())['runs']
    direct = json.loads((HERE / 'narrowing_prefix.json').read_text())['rows']
    prefix = {r['seed']:r for r in direct if r['draw'] == args.draw}
    stats, diffs = defaultdict(Counter), Counter()
    confirmed = 0
    sample = []
    for run in runs[:args.seeds]:
        seed = run['seed']
        computed = events(args.draw, seed, args.steps)
        authored = {e['origin']:e for e in run['events'] if e['t'] <= args.steps}
        for o,e in authored.items():
            assert o in computed and computed[o][0] <= e['t'], (seed,o,e,computed.get(o))
            if computed[o][0] == e['t']:
                assert computed[o][:5] == (e['t'],e['inside'],e['outward'],e['unpaid'],e['divided_part'])
            else:
                diffs['record later'] += 1
        for o,row in computed.items():
            t, inside, outward, unpaid, part_size, split = row
            cat = category(row)
            stats[band(t)][cat] += 1
            if o == t:
                stats[band(t)]['narrow at issue'] += 1
            if o not in authored or t != authored[o]['t']:
                diffs[f'{cat}, {"at issue" if t==o else "after issue"}'] += 1
                if cat == 'other inside':
                    stats[band(t)]['missing or late other inside'] += 1
                    if len(sample) < 8:
                        sample.append(dict(seed=seed,origin=o,birth=t,inside=inside,outward=outward,
                                           unpaid=unpaid,part_size=part_size,successor_parts=split))
        if seed in prefix and args.steps >= prefix[seed]['length']:
            p = prefix[seed]
            missed = {obs['origin']:obs['t'] for obs in p['missed_or_late']}
            expected = {o:e['t'] for o,e in authored.items() if e['t']<=p['length']}
            expected.update(missed)
            assert expected == {o:row[0] for o,row in computed.items() if row[0] <= p['length']}
            confirmed += 1
    print(json.dumps(dict(draw=args.draw,steps=args.steps,seeds=args.seeds,windows=stats,differences=diffs,
                          first_examples=sample,full_predicate_prefixes_verified=confirmed,
                          seconds=perf_counter()-start), indent=1))


if __name__ == '__main__':
    main()
