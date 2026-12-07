"""Read the first W names of one history as originals.

A tape is the start's knots followed by the accepted births, in order. Names are numbered by first appearance, so
the first W names are 0..W-1. Two readings of the lower:

  frozen   the stage just before name W is born; every later knot is an upper row, including late writes wholly
           on the first W names;
  growing  at each birth the lower is every present knot wholly on the first W names, so a late write joins it.

`reading(tape, W)` returns the frozen lower, the upper rows with their positions on the tape, and the positions of
the late writes, from which either reading can be rebuilt.
"""
from pathlib import Path
import gzip
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DILUTION = ROOT / 'research/SUBSTITUTE-UPPER-THIRDS-20261206-001/dilution'
STORED = {('B47', 1): 'run_47_s1_b3000.json', ('B47', 2): 'run_47_s2_b3000.json', ('B47', 3): 'run_47_s3_b3000.json',
          ('B47', 4): 'run_47_s4_b3000.json', ('B139', 1): 'run_139_s1_b2500.json'}


def stored_lower(n):
    sys.path.insert(0, str(ROOT / 'research/RANDOM-UPPER-JOIN-20261206-001/alternatives'))
    import same_payer_replay as old
    return [tuple(sorted(k)) for k in old.sources()[n].base]


def tape(law, seed, births=3000):
    """Return (start knots, accepted births) as lists of sorted triples.

    Law B is read from its replay in this folder (asserted identical to the stored tape), not through the stored lower's
    loader, whose imports clash with the runner's `job` module."""
    if law == 'A':
        data = json.loads(gzip.decompress((HERE / f'A_s{seed}_b{births}.json.gz').read_bytes()))
        assert data['stalled_after_births'] is None
        return [tuple(k) for k in data['start']], [tuple(k) for k in data['accepted']]
    (path,) = HERE.glob(f'{law}_s{seed}_b*.json.gz')
    data = json.loads(gzip.decompress(path.read_bytes()))
    return [tuple(sorted(k)) for k in data['start']], [tuple(k) for k in data['accepted']]


def reading(start, births, W):
    knots = list(start) + list(births)
    first = next((i for i, k in enumerate(knots) if max(k) >= W), None)
    if first is None:
        return None
    lower = knots[:first]
    upper = [(i, k) for i, k in enumerate(knots) if i >= first]
    late = [i for i, k in upper if max(k) < W]
    return {'W': W, 'first': first, 'lower': lower, 'upper': upper, 'late': late,
            'start_knots': len(start), 'tape_knots': len(knots)}
