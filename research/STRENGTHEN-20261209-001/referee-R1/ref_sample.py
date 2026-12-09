"""Referee R1: Part 3 recomputed on chosen histories with my own reader (no import of trajectory.py).

The seeded draw is replayed exactly as the instrument states it (random.Random(seed); 3,000 draws of five names from the
names below 40 present at the 100-name read), so the counts can be compared cell by cell. States are read with MiniSat
by assumptions and parts by projection. Also stored: each sampled set's exposure band at 100 names together with its
forward read at 150 (which the study's output does not keep), so the band-matched forward comparison can be made.

  .venv/bin/python -B research/STRENGTHEN-20261209-001/referee-R1/ref_sample.py LAW SEEDS OUT.json
"""
from collections import Counter
from itertools import product
from pathlib import Path
import json
import random
import sys
import time

from pysat.solvers import Solver

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ref_traj import regrow, add_knot, describe, assume  # noqa: E402  (the referee's own reader)

ROOT = Path(__file__).resolve().parents[3]
RATE = ROOT / 'research/KIND-RATE-20261209-001/out'


def words(s, S):
    return {w for w in product((0, 1), repeat=len(S)) if s.solve(assumptions=assume(S, w))}


def key_of(st):
    if st['allowed'] == 32:
        return 'free'
    if st['implied_knot']:
        return f"implied knot, {st['conditions']} conditions"
    return 'other'


def main():
    law, seeds, outp = sys.argv[1], [int(x) for x in sys.argv[2].split(',')], sys.argv[3]
    rows = {}
    for f in RATE.glob(f'rate_{law}_*.json'):
        for r in json.loads(f.read_text())['rows']:
            rows[r['seed']] = r
    out = []
    for sd in seeds:
        t0 = time.time()
        start, acc = regrow(law, sd)
        b100 = rows[sd]['reads']['100']['births']
        b150 = rows[sd]['reads']['150']['births']
        s100, s150 = Solver(name='m22'), Solver(name='m22')
        for k in start + acc[:b100]:
            add_knot(s100, k)
        for k in start + acc[:b150]:
            add_knot(s150, k)
        deg = Counter(v for k in start + acc[:b100] for v in k)
        low = sorted(v for v in deg if v < 40)
        rng = random.Random(sd)
        samp, fwd, fwd_band = Counter(), Counter(), Counter()
        for _ in range(3000):
            S = sorted(rng.sample(low, 5))
            st = describe(words(s100, S), 5)
            key = key_of(st)
            band = sum(deg[v] for v in S) // 20 * 20
            samp[f'{key}|{band}'] += 1
            if key != 'other':
                st2 = describe(words(s150, S), 5)
                end = 'unchanged' if st2['allowed'] == st['allowed'] else (
                    f"{st2['allowed']} words, implied knot" if st2['implied_knot'] else f"{st2['allowed']} words, part constrained")
                fwd[f"{st['allowed']}|{end}"] += 1
                fwd_band[f"{st['allowed']}|{band}|{'unchanged' if end == 'unchanged' else 'lost'}"] += 1
        kinds = []
        for x in rows[sd]['reads']['150']['sets']:
            S = x['set']
            if max(S) >= 40:
                continue
            st = describe(words(s100, S), 5)
            kinds.append({'set': S, 'state_100': key_of(st), 'allowed_100': st['allowed'],
                          'exposure_100': sum(deg.get(v, 0) for v in S),
                          'at_150': len(words(s150, S))})
        s100.delete(); s150.delete()
        out.append({'law': law, 'seed': sd, 'names_below_40': len(low), 'sample': dict(samp), 'forward_100_to_150': dict(fwd),
                    'forward_by_band': dict(fwd_band), 'kinds_below_40': kinds, 'seconds': round(time.time() - t0, 1)})
        print(sd, len(kinds), out[-1]['seconds'], flush=True)
        Path(outp).write_text(json.dumps(out) + '\n')


if __name__ == '__main__':
    main()
