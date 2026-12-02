"""rates.py: how often the pair rule grows one layer and two layers from its founder, under the rule's registered
proposal process as the weighting.  PAIR-TOWER-20261202-001.

The weighting W_pair(b) is GROW-COUNT-20261111-001's registered process for rule 'free' (census.py, `grow`): from the
founder (0,1,2), each attempt picks a pair held by some knot uniformly (each pair once), then a third distinction: with
probability b an old one uniformly from all distinctions (a proposal repeating x or y is illegal), otherwise the next
new one; the knot is kept if new and the not-all-equal law reads the stage faithfully (KNOTS-ALONE's read_law_sat, the
registered gate); a run stops at the knot cap or after 400 rejected attempts in a row.  Seeds are per run.

Readings, at every seventh knot and at the end: one layer = some strict bound triple (the exact strict reader of
ONE-BLOCK/EVERY-TAKE, `wide_reader.read_stage`); two layers = a binding set of compatible crossing strict triples on
free readings (the seeded search `screen_seeded.seeded`, run only when a sign pair exists, which every binding needs).
Usage: rates.py B RUNS CAP [FIRST_SEED]"""
import sys, json, random, itertools, time
from pathlib import Path
from collections import Counter
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / 'research/EVERY-TAKE-20261201-001')); sys.path.insert(0, str(ROOT / 'research/ONE-BLOCK-20261201-001'))
_argv = sys.argv[:]
import wide_reader as RD
import screen_seeded as SS
sys.argv = _argv
import tower, knots_alone as ka


def faithful(knots, V):
    return bool(ka.read_law_sat(V, sorted(knots), ka.LAWS['NAE']).get('faithful'))


def grow(b, cap, seed):
    rng = random.Random(seed)
    knots = [(0, 1, 2)]; ks = set(knots); V = 3
    mult = Counter(itertools.combinations((0, 1, 2), 2))
    tries = 0; stages = {}
    while len(knots) < cap and tries < 400:
        tries += 1
        x, y = rng.choice(sorted(mult))
        z = rng.randrange(V) if (rng.random() < b and V > 3) else V
        t = tuple(sorted((x, y, z)))
        if len(set(t)) < 3 or t in ks:
            continue
        V2 = max(V, z + 1)
        if not faithful(knots + [t], V2):
            continue
        knots.append(t); ks.add(t); V = V2; tries = 0
        for e in itertools.combinations(t, 2):
            mult[e] += 1
        if len(knots) % 7 == 0:
            stages[len(knots)] = list(knots)
    stages[len(knots)] = list(knots)
    return stages, len(knots) < cap


def read(st):
    rd = RD.read_stage(st, 1)
    T = list(dict.fromkeys(tuple(sorted((frozenset(b) for b in x['blocks']), key=sorted)) for x in rd['hits']))
    row = {'knots': len(st), 'distinctions': len({x for k in st for x in k}), 'strict bound triples': len(T),
           'sign pairs': rd['sign_pairs']}
    if rd['sign_pairs']:
        sc = SS.seeded(T, budget=2_000_000)
        row.update({'most compatible': sc['most compatible triples'], 'binding sets': sc['any binding set'],
                    'screen finished': sc['finished']})
    return row


if __name__ == '__main__':
    b, runs, cap = float(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
    first = int(sys.argv[4]) if len(sys.argv) > 4 else 0
    out = []
    for r in range(first, first + runs):
        t0 = time.time()
        stages, stalled = grow(b, cap, 20261202 + 1000 * int(10 * b) + r)
        rows = [read(stages[k]) for k in sorted(stages)]
        rec = {'b': b, 'run': r, 'knots': max(stages), 'stalled': stalled, 'rows': rows, 'seconds': round(time.time() - t0, 1),
               'one layer': any(x['strict bound triples'] > 0 for x in rows),
               'two layers': any(x.get('binding sets', 0) > 0 for x in rows),
               'final stage': stages[max(stages)]}
        out.append(rec)
        print(json.dumps({k: v for k, v in rec.items() if k not in ('rows', 'final stage')}), flush=True)
        json.dump(out, open(HERE / ('out/rates_b%s_%d.json' % (b, first)), 'w'))
