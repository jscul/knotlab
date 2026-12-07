"""Replay a stored law-B tape (A454 lower stopped at 47 or 139 names, then the A461 upper) and recover its paying pairs.

The stored tapes of the substitute study keep sorted triples only. The draw consumes the same random numbers whether or
not the pair is kept, and the gate's verdicts are exact, so the same seed gives the same accepted chain; the replay
asserts it, triple for triple.

Run from the repository root under a memory cap:
  prlimit --as=4294967296 -- .venv/bin/python -B research/ONE-HISTORY-DEPTH-20261207-001/histories/replay_B.py --lower 47 --seed 1 --births 3000
"""
from argparse import ArgumentParser
from pathlib import Path
from time import perf_counter
import gzip
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import grow  # noqa: E402  (installs the recording draw on growth.Held)
from prefix import DILUTION, STORED, stored_lower  # noqa: E402


def main():
    p = ArgumentParser()
    p.add_argument('--lower', type=int, choices=(47, 139), required=True)
    p.add_argument('--seed', type=int, required=True)
    p.add_argument('--births', type=int, required=True)
    a = p.parse_args()
    stored = json.loads((DILUTION / STORED[f'B{a.lower}', a.seed]).read_text())
    assert stored['births'] == a.births
    base = stored_lower(a.lower)
    accepted, payers = [], []

    def trace(batch, ok, reason):
        if ok:
            accepted.append(list(batch[0]))
            payers.append(list(grow.DRAWN['pair']))

    start = perf_counter()
    _, result = grow.growth.generate(base, 'pair', 1, 0.9, a.seed, a.births, trace=trace)
    assert accepted == [t for t, _ in stored['accepted']], 'replay differs from the stored tape'
    out = {'law': f'B{a.lower}', 'start': [list(k) for k in base], 'seed': a.seed, 'births': a.births,
           'stalled_after_births': None, 'result': result, 'accepted': accepted, 'payers': payers,
           'stored_tape': f'research/SUBSTITUTE-UPPER-THIRDS-20261206-001/dilution/{STORED[f"B{a.lower}", a.seed]}',
           'seconds': round(perf_counter() - start, 2)}
    path = HERE / f'B{a.lower}_s{a.seed}_b{a.births}.json.gz'
    path.write_bytes(gzip.compress(json.dumps(out).encode(), mtime=0))
    print(a.lower, a.seed, len(accepted), out['seconds'], path.name, flush=True)


if __name__ == '__main__':
    main()
