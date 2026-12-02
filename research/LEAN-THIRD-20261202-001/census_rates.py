"""census_rates.py: rates of one and two layers from the founder under the pair rule's REGISTERED census code
(GROW-COUNT-20261111-001A's census.py, rule 'free', law NAE), to its 80-knot cap.  LEAN-THIRD-20261202-001.

The growth loop is census.py's `grow` (imported World, legal, faithful; the same random calls in the same order and the
same seed formula), with the stage recorded every tenth knot and at the end.  Unlike PAIR-TOWER's rates.py, this keeps
census.py's handling of a refused fresh name (World.remove does not lower V).  Control: seeds 0-9 must reproduce the
census's recorded final stages (census.json).
Readings: one layer = a strict bound triple (wide_reader.read_stage); two layers = a crossing binding on free readings
(screen_seeded.seeded) on a stage holding at least 27 distinctions, recorded with the stage for an actual-state check.
Usage: census_rates.py BIAS FIRST_SEED RUNS"""
import sys, os, json, random, itertools, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'experiments/GROW-COUNT-20261111-001A/GROW-COUNT-20261111-001A-E001_count_from_growth'))
sys.path.insert(0, str(ROOT / 'research/EVERY-TAKE-20261201-001')); sys.path.insert(0, str(ROOT / 'research/ONE-BLOCK-20261201-001'))
_argv = sys.argv[:]
sys.argv = sys.argv[:1]
import census as C
import wide_reader as RD
import screen_seeded as SS
sys.argv = _argv

RULE, LAW = 'free', 'NAE'


def grow(bias, seed):
    """census.grow's loop verbatim in its random calls, recording stages"""
    rng = random.Random(1000 * C.RULES.index(RULE) + 100 * C.CLOSE_BIAS.index(bias) + seed + 20261115)
    w = C.World()
    tries = 0
    stages = {}
    while len(w.knots) < C.N_KNOTS and tries < C.MAX_TRIES:
        tries += 1
        pool = w.pairs()
        if not pool:
            break
        x, y = rng.choice(sorted(pool))
        if rng.random() < bias and w.V > 3:
            z = rng.randrange(w.V)
        else:
            z = w.V
        t = tuple(sorted((x, y, z)))
        if not C.legal(w, t, RULE):
            continue
        C.closings(w, t)
        w.add(t)
        if C.faithful(w, LAW):
            tries = 0
            if len(w.knots) % 10 == 0:
                stages[len(w.knots)] = sorted(w.knots)
        else:
            w.remove(t)
    stages[len(w.knots)] = sorted(w.knots)
    return stages, len(w.knots) < C.N_KNOTS


def read(st):
    rd = RD.read_stage(st, 1)
    T = list(dict.fromkeys(tuple(sorted((frozenset(b) for b in x['blocks']), key=sorted)) for x in rd['hits']))
    D = len({x for k in st for x in k})
    row = {'knots': len(st), 'distinctions': D, 'strict bound triples': len(T), 'sign pairs': rd['sign_pairs']}
    if rd['sign_pairs'] and D >= 27:
        sc = SS.seeded(T, budget=2_000_000)
        row.update({'most compatible': sc['most compatible triples'], 'free-reading binding sets': sc['any binding set'],
                    'screen finished': sc['finished']})
    return row


if __name__ == '__main__':
    bias, first, runs = float(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
    ref = {}
    cj = ROOT / 'artifacts/GROW-COUNT-20261111-001A/GROW-COUNT-20261111-001A-E001_count_from_growth/census.json'
    for r in json.load(open(cj))['runs']:
        if r['rule'] == RULE and r['law'] == LAW and r['bias'] == bias:
            ref[r['seed']] = sorted(tuple(t) for t in r['T'])
    out = []
    for seed in range(first, first + runs):
        t0 = time.time()
        stages, stalled = grow(bias, seed)
        final = stages[max(stages)]
        rows = [read(stages[k]) for k in sorted(stages)]
        rec = {'bias': bias, 'seed': seed, 'knots': max(stages), 'stalled': stalled,
               'matches census.json': (final == ref[seed]) if seed in ref else None,
               'one layer': any(r['strict bound triples'] > 0 for r in rows),
               'free-reading binding on 27+ distinctions': any(r.get('free-reading binding sets', 0) > 0 for r in rows),
               'rows': rows, 'seconds': round(time.time() - t0, 1), 'final stage': final}
        out.append(rec)
        print(json.dumps({k: v for k, v in rec.items() if k not in ('rows', 'final stage')}), flush=True)
        json.dump(out, open(HERE / ('out/census_rates_b%s_%d.json' % (bias, first)), 'w'))
