"""Referee R1: the positive control (two least stages laid in a row) with own kinds, census, tests and middle search.

The built stage is constructed with TWO-PINS's `build.py` (stages() and lay(), the study's control arguments); nothing of
LAYER-SCALE is imported. The kinds are read exhaustively (every five-name set of the stage, graded by its 32 words), the pin
pairs follow the instrument's rule (rcensus.frozen_pins), the census and tests are rcensus's, and the middle search
considers every pair of the stage's kinds.
Run from the repository root:
  prlimit --as=8589934592 .venv/bin/python -B research/LAYER-SCALE-20261209-001/referee-R1/rpositive.py OUT.json
"""
from itertools import combinations
from pathlib import Path
import json
import random
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rlib as L   # noqa: E402
import rcensus as C   # noqa: E402
sys.path.insert(0, str(L.ROOT / 'research/TWO-PINS-20261209-001'))
import build as B   # noqa: E402


def main():
    outp = sys.argv[1]
    F, G = B.stages()
    stage, why, m = B.lay(F['eq_same_10#6'][1], G['eq_same_10#6'][1], (0, 4))
    stage = [tuple(sorted(k)) for k in stage]
    names = sorted({v for k in stage for v in k})
    rd = L.Reader(stage)
    kinds = []
    for K in combinations(names, 5):
        kd = L.kind_of(K, rd.words(K))
        if kd:
            (p, q), s, t = kd
            cls = 'neq' if s == 1 else ('eq_same' if t == 1 else 'eq_opp')
            kinds.append({'set': list(K), 'class': cls, 'pair': [p, q]})
    pins = C.frozen_pins(kinds)
    rng = random.Random(5)
    hits, sets, events, tally, brute = C.census(stage, kinds, pins, rng, rd, 2000, False, True)
    evs = []
    for key, ev in events.items():
        x = {k: ev[k] for k in ('P1', 'P2', 'T', 'S', 'family')}
        x.update(C.tests(stage, kinds, ev, rng, 2000, False))
        evs.append(x)
    mids = {}
    for S in sets:
        cov = []
        for K1, K2 in combinations([tuple(K['set']) for K in kinds], 2):
            U = set(K1) | set(K2)
            M = U - set(S)
            if set(S) <= U and M and M <= set(K1) & set(K2):
                cov.append({'K1': K1, 'K2': K2, 'M': sorted(M)})
        mids[str(S)] = cov
    res = {'names': len(names), 'knots': len(stage), 'why': why, 'kinds': kinds, 'pin_pairs': len(pins), 'tally': dict(tally),
           'sets': [list(S) for S in sets], 'events': evs, 'middles': mids, 'brute6': brute}
    Path(outp).write_text(json.dumps(res, default=str, indent=1) + '\n')
    print(json.dumps({k: res[k] for k in ('names', 'knots', 'pin_pairs', 'tally', 'sets')}, default=str))
    print('kinds', [(K['set'], K['class'], K['pair']) for K in kinds])
    print('events', [{k: e[k] for k in ('P1', 'P2', 'T', 'span', 'testA', 'B_first_pass_index', 'B_union')} for e in evs])
    print('middles', mids)


if __name__ == '__main__':
    main()
