"""variants.py: each ingredient of the self-cover law removed, over many seeds.  SELF-COVER-20261202-001.
For VARIANT in match, roles, order and SEEDS seeds, run selfcover's law for ROUNDS rounds (recipe P6), the gate read on
every CHECK-th prefix and on each round's last; record per seed: the round reached, whether every read prefix was
faithful, whether the stage equals P6^r under the record, births that waited or were never legal, and the readings of
the last round (strict or not).
Usage: variants.py VARIANT ROUNDS SEEDS CHECK"""
import sys, json, time, io, contextlib
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
_argv = sys.argv[:]
import selfcover as SC
sys.argv = _argv

if __name__ == '__main__':
    variant, rounds, seeds, check = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    t0 = time.time(); rows = []
    for sd in range(1, seeds + 1):
        with contextlib.redirect_stdout(io.StringIO()):
            W, rr = SC.grow('P6', variant, rounds, sd, check)
        last = rr[-1]
        done = len(rr) == rounds and last['round stage faithful']
        rd = SC.readings(W, rounds) if done and rounds <= 3 else None
        rows.append({'seed': sd, 'rounds completed faithful': sum(r['round stage faithful'] for r in rr),
                     'every read prefix faithful': all(r['prefixes faithful'] == r['prefixes read'] for r in rr),
                     'equals P6^r': last['equals R^r under the record'],
                     'waited': sum(r.get('births that waited', 0) for r in rr),
                     'never legal': sum(r.get('births never legal', 0) for r in rr),
                     'strict': None if rd is None else rd['strict'],
                     'laws needed at the top': None if rd is None else rd['laws needed at the top'],
                     'knots': last['knots']})
    out = {'variant': variant, 'rounds': rounds, 'seeds': seeds,
           'reached the last round faithful': sum(r['rounds completed faithful'] == rounds for r in rows),
           'every read prefix faithful': sum(r['every read prefix faithful'] for r in rows),
           'equal to P6^r': sum(bool(r['equals P6^r']) for r in rows),
           'strict at the last round': sum(bool(r['strict']) for r in rows),
           'runs with a wait': sum(r['waited'] > 0 for r in rows), 'runs with a birth never legal': sum(r['never legal'] > 0 for r in rows),
           'seconds': round(time.time() - t0, 1)}
    print(json.dumps(out, indent=1))
    json.dump({**out, 'runs': rows}, open(HERE / f'out/variants_{variant}_r{rounds}.json', 'w'), indent=1)
