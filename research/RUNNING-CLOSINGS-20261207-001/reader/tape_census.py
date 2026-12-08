"""Read every accepted old write of one stored A461 tape with the closing reader.

Run from the repository root:
  .venv/bin/python -B research/RUNNING-CLOSINGS-20261207-001/reader/tape_census.py TAPE.json OUT.json [--births N]
TAPE.json is a run file of research/SUBSTITUTE-UPPER-THIRDS-20261206-001/dilution/sim.py (or the same shape).
"""
from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
import json
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / 'research/SUBSTITUTE-UPPER-THIRDS-20261206-001/dilution'))
from closings import Census   # noqa: E402


_R = None


def strict(C, knot, r):
    """Two tests of the archived paid standard that need no prescribed parents: the complete-original
    sibling and, for the two operands, three of their four values at a separate complete original."""
    global _R
    if _R is None:
        sys.path.insert(0, str(ROOT / 'research/RANDOM-UPPER-JOIN-20261206-001/alternatives'))
        import same_payer_replay  # noqa: F401  (loads the archived readout module)
        _R = sys.modules['readout']
    after = C.base + C.upper
    before = C.base + C.upper[:-1]
    sib = all(_R.transfer_fixed_original(C.V, before, after, tuple(r['axes']), w, r['free'])['passes']
              for w in (r['word'], r['word'].translate(str.maketrans('01', '10'))))
    p, q = r['operands']
    ftt = all(_R.four_to_three(C.V, before, after, (p, q), r['free'], int(w[-1]), {})['passes']
              for w in (r['word'], r['word'].translate(str.maketrans('01', '10'))))
    return {'sibling': bool(sib), 'four_to_three': bool(ftt)}


def main():
    p = ArgumentParser()
    p.add_argument('tape'); p.add_argument('out')
    p.add_argument('--births', type=int, default=0)
    p.add_argument('--every', type=int, default=250)
    p.add_argument('--strict-share', type=float, default=0.15, help='share of credited closings given the two strict tests')
    p.add_argument('--seed', type=int, default=20261207)
    a = p.parse_args()
    d = json.loads(Path(a.tape).read_text())
    from sim import lower
    V = d['lower']
    base = d.get('base') or lower(V)
    acc = [(tuple(t), k == 'fresh') for t, k in d['accepted']]
    if a.births:
        acc = acc[:a.births]
    import random
    rng = random.Random(a.seed)
    t0 = time.time()
    C = Census(base, V)
    rows, windows, writes = [], [], []
    win = Counter()
    for i, (knot, fresh) in enumerate(acc, 1):
        r = C.write(knot, fresh)
        if r is not None:
            win['old'] += 1
            writes.append([i, list(knot), sum(v < V for v in knot), int(r['credited']), r.get('depth', 0),
                           int(bool(r.get('held_before'))), r['candidates'], r.get('fails', {})])
            if r['credited']:
                r.update(strict(C, knot, r) if rng.random() < a.strict_share else {'sibling': None, 'four_to_three': None})
                kind = 're' if r['held_before'] else 'new'
                win[(r['depth'], kind)] += 1
                rows.append({'birth': i, 'n': C.n, **{k: r[k] for k in ('depth', 'nominal_depth', 'free', 'operands', 'held_before', 'axes', 'word', 'causes', 'width', 'sibling', 'four_to_three')}})
        if i % a.every == 0 or i == len(acc):
            have, grown = C.coverage()
            windows.append({'births': i, 'names': C.n, 'old_writes': win['old'],
                            'upper_born_with_support': have, 'upper_born': grown,
                            'credited': {f'{d_}:{k}': v for (d_, k), v in sorted((k, v) for k, v in win.items() if k != 'old')},
                            'seconds': round(time.time() - t0, 1)})
            print(json.dumps(windows[-1]), flush=True)
            win = Counter()
    Path(a.out).write_text(json.dumps({'tape': a.tape, 'lower': V, 'births': len(acc), 'windows': windows, 'closings': rows,
                                     'old_writes': writes,
                                     'old_write_fields': ['birth', 'knot', 'originals_in_knot', 'credited', 'depth',
                                                          'held_before', 'candidates', 'candidate_failures']}, indent=1) + '\n')


if __name__ == '__main__':
    main()
