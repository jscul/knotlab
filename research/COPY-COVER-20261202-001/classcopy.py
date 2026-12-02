"""classcopy.py: the copying rule run on each class of gate-picked first covers.  COPY-COVER-20261202-001.

For each class in out/firstcover_bound_2000.json, the copying rule from the class representative (every prefix read by
the registered gate, the rule stopped at the first refusal), through ROUNDS rounds, and the readings of the last round
along the written blocks.  WHICH: `strict` takes the classes strict at height 1; `control` takes a sample of the bound
classes not strict at height 1 (seed 20261202, SAMPLE of them, drawn in proportion to their seeds); a class can be
picked by index with `one:I` (index in the class table), for the round-3 runs.
With --skip a refused birth is left out and the rule goes on; with --fixed every knot lays the first cover as written
(the repetition control), not the cover it lies in.
--fixed-last offers the laws the copy would not propose after all the others (order against feedback); --stage keeps
the final stage in the output.  WHICH may also be `refused2`: the control classes refused at round 2.
Usage: classcopy.py WHICH ROUNDS [SAMPLE] [--skip] [--fixed | --fixed-last] [--stage]"""
import sys, json, time, random, io, contextlib
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
_argv = sys.argv[:]
import copycover as CC
sys.argv = _argv

WITH_STAGE = '--stage' in sys.argv

if __name__ == '__main__':
    CC.SKIP = '--skip' in sys.argv; CC.FIXED = '--fixed' in sys.argv or '--fixed-last' in sys.argv
    CC.FIXED_LAST = '--fixed-last' in sys.argv
    sys.argv = [a for a in sys.argv if not a.startswith('--')]
    which, rounds = sys.argv[1], int(sys.argv[2])
    table = json.load(open(HERE / 'out/firstcover_bound_2000.json'))['class table']
    if which == 'strict':
        picks = [i for i, r in enumerate(table) if r['strict at height 1']]
    elif which == 'control':
        n = int(sys.argv[3]); rng = random.Random(20261202)
        pool = [i for i, r in enumerate(table) if not r['strict at height 1'] and r['laws'] < 18]
        picks = sorted(set(rng.choices(pool, weights=[table[i]['seeds'] for i in pool], k=n)))
    elif which == 'refused2':
        ctl = json.load(open(HERE / 'out/classcopy_control_r2.json'))['runs']
        picks = [r['class index'] for r in ctl if r['first refusal'] and r['first refusal'][0] == 2]
    else:
        picks = [int(which.split(':')[1])]
    t0 = time.time(); rows = []
    for i in picks:
        T = [tuple(t) for t in table[i]['class']]
        with contextlib.redirect_stdout(io.StringIO()):
            C, rr = CC.run(T, rounds, 1)
        done = len(rr) == rounds and (CC.SKIP or rr[-1]['first refusal'] is None)
        rd = CC.readings(C, rounds) if done else None
        row = {'class index': i, 'laws': len(T), 'seeds': table[i]['seeds'], 'a grown strict class': table[i]['a grown strict class'],
               'refusal-free rounds': sum(r['first refusal'] is None for r in rr),
               'rounds traversed': len(rr),
               'first refusal': next(((r['round'], r['first refusal']) for r in rr if r['first refusal'] is not None), None),
               'equals R^r': rr[-1]['equals R^r under the record'], 'knots': rr[-1]['knots'],
               'refused and skipped by round': [r['refused and skipped'] for r in rr],
               'births never legal by round': [r['births never legal'] for r in rr],
               'covers laid by round': [r.get('covers laid') for r in rr],
               'stage': sorted(C.knots) if WITH_STAGE else None,
               'distinct cover patterns read by round': [r.get('distinct cover patterns read') for r in rr],
               'strict': None if rd is None else rd['strict'], 'top bound': None if rd is None else rd['top bound'],
               'laws needed at the top': None if rd is None else rd['laws needed at the top']}
        rows.append(row); print(json.dumps(row), flush=True)
    out = {'which': which, 'rounds': rounds, 'classes': len(rows), 'seeds covered': sum(r['seeds'] for r in rows),
           'refusal-free through every round': sum(r['refusal-free rounds'] == rounds for r in rows),
           'strict at the last round': sum(bool(r['strict']) for r in rows),
           'seeds strict at the last round': sum(r['seeds'] for r in rows if r['strict']),
           'seconds': round(time.time() - t0, 1)}
    print(json.dumps(out, indent=1))
    tag = which.replace(':', '') + ('_skip' if CC.SKIP else '') + ('_fixedlast' if CC.FIXED_LAST else '_fixed' if CC.FIXED else '')
    json.dump({**out, 'skip': CC.SKIP, 'fixed': CC.FIXED, 'runs': rows}, open(HERE / f'out/classcopy_{tag}_r{rounds}.json', 'w'), indent=1)
