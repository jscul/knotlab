"""rates.py: how often one and two layers grow from one knot under the taking-up rule, against the refusing rule, under
one named weighting.  TAKE-UP-20261202-001.

The weighting W_pair(b) is PAIR-TOWER's (`research/PAIR-TOWER-20261202-001/rates.py`, its referee's reading): from the
founder (0,1,2), each attempt picks uniformly a pair held by some knot (each pair once), then a third distinction: with
probability b an old one, uniformly from all held distinctions, otherwise the next new one; a proposal repeating a
distinction or an existing knot is a refused attempt; a run stops after CAP births or 400 refused attempts in a row.
Seeds are PAIR-TOWER's (20261202 + 1000 * int(10 b) + run), so under the refusing rule the histories are PAIR-TOWER's
own (checked against its stored final stages), and under the other rules they agree with it up to the first birth that
forces a law.

Rules (takeup.py): refuse; take (every forced law taken up); take1 (at most one per birth).  Pairs for proposals come
from every knot, taken-up ones included ('all'), or from born knots only ('born'), a scaffold of the weighting.

Readings at every seventh birth and at the end, as PAIR-TOWER's: one layer = some strict bound triple (the exact strict
reader of ONE-BLOCK/EVERY-TAKE, `wide_reader.read_stage`); two layers = a binding set of compatible crossing strict
triples on free readings (the seeded search `screen_seeded.seeded`, run only when a sign pair exists).  The reader has
structural clauses on the raw knots (at most one member of a block per knot), so a stage with taken-up knots is read
twice: with all its knots and with its born knots only (the same allowed states).
Every uptake is checked: the taken-up triple misses 000 on the born knots alone (an independent solver), and on stages
of at most 20 distinctions the allowed states before and after the uptake are compared by brute force.
Usage: rates.py RULE PAIRS B RUNS CAP [FIRST_RUN]"""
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
import takeup as tk


def grow(rule, pairs_from, b, cap, seed):
    rng = random.Random(seed)
    knots = [(0, 1, 2)]; born = [(0, 1, 2)]; ks = set(knots); V = 3
    mult = Counter(itertools.combinations((0, 1, 2), 2))
    tries = 0; stages = {}; events = []; reasons = Counter(); checks = Counter()
    while len(born) < cap and tries < 400:
        tries += 1
        x, y = rng.choice(sorted(mult))
        z = rng.randrange(V) if (rng.random() < b and V > 3) else V
        t = tuple(sorted((x, y, z)))
        if len(set(t)) < 3 or t in ks:
            continue
        V2 = max(V, z + 1)
        kept, up, why = tk.gate(rule, V2, knots, t)
        reasons[why] += 1
        if not kept:
            continue
        before = knots + [t]
        if up:
            checks['uptake events'] += 1; checks['laws taken up'] += len(up)
            checks['implied by born knots'] += sum(tk.implied(V2, born + [t], u) for u in up)
            if V2 <= 20:
                checks['brute-force checked'] += 1
                checks['states unchanged (brute force)'] += tk.states_brute(V2, before) == tk.states_brute(V2, before + up)
        knots = before + list(up); born.append(t); ks.update([t] + list(up)); V = V2; tries = 0
        events.append(len(up))
        new_pairs = [t] + (list(up) if pairs_from == 'all' else [])
        for k in new_pairs:
            for e in itertools.combinations(k, 2):
                mult[e] += 1
        if len(born) % 7 == 0:
            stages[len(born)] = (list(knots), list(born))
    stages[len(born)] = (list(knots), list(born))
    return stages, len(born) < cap, events, reasons, checks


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
    rule, pairs_from, b, runs, cap = sys.argv[1], sys.argv[2], float(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
    first = int(sys.argv[6]) if len(sys.argv) > 6 else 0
    out = []
    name = HERE / f'out/rates_{rule}_{pairs_from}_b{b}_{first}.json'
    for r in range(first, first + runs):
        t0 = time.time()
        stages, stalled, events, reasons, checks = grow(rule, pairs_from, b, cap, 20261202 + 1000 * int(10 * b) + r)
        rows = []
        for k in sorted(stages):
            knots, born = stages[k]
            row = {'births': k, 'all knots': read(knots)}
            if len(knots) != len(born):
                row['born knots only'] = read(born)
            rows.append(row)
        def any_of(key, test):
            return any(test(x[key]) for x in rows if key in x) or any(test(x['all knots']) for x in rows)
        rec = {'rule': rule, 'pairs from': pairs_from, 'b': b, 'run': r, 'births': max(stages),
               'knots': len(stages[max(stages)][0]), 'stalled': stalled,
               'births taking up k laws': dict(Counter(events)), 'gate verdicts': dict(reasons), 'uptake checks': dict(checks),
               'one layer': any(x['all knots']['strict bound triples'] > 0 for x in rows),
               'one layer (born knots only)': any(x.get('born knots only', x['all knots'])['strict bound triples'] > 0
                                                  for x in rows),
               'free-reading binding found': any(x['all knots'].get('binding sets', 0) > 0 for x in rows),
               'free-reading binding found (born knots only)': any(
                   x.get('born knots only', x['all knots']).get('binding sets', 0) > 0 for x in rows),
               'rows': rows, 'final stage': stages[max(stages)][0], 'final born': stages[max(stages)][1],
               'seconds': round(time.time() - t0, 1)}
        out.append(rec)
        print(json.dumps({k: v for k, v in rec.items() if k not in ('rows', 'final stage', 'final born')}), flush=True)
        json.dump(out, open(name, 'w'))
