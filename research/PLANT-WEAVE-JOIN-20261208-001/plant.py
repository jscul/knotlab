"""Plant the advisor's eight A454 births on a stored A454 prefix and test the last close as a depth-two join.

On a stored weight-one A454 sample, take the prefix up to the first stage with N names (the base; its names are the
originals) and replay it under the A454 rule (`accretion.Growth`). Find stretches x0..x5 of six consecutive selvage
names (each consecutive pair held once) with x1, x4 at odd counts of three or more and x2, x3 at even counts, and plant,
with m, a, b the next three names:

  1 m fresh on (x2, x3)       2 close at x2: (x1, x2, m)     3 close at x3: (m, x3, x4)
  4 a fresh on (x1, m)        5 b fresh on (m, x4)
  6 close at x1: (x0, x1, a)  7 close at x4: (b, x4, x5)     8 close at m: (a, m, b)

Every birth must be in the A454 menu at its stage (asserted). Then, reading the base as the originals:
  * the reader (direction 1's frozen reader through `growing.Growing`) along the eight births: its credit at each;
  * the reader-free readiness test of READY-DEPTH-TWO (`probe.Probe.actual`) on birth 8, with A454's menu as the gate;
  * the archived paid checks on the reader's depth-two credit, if any: the complete-original sibling and four-to-three
    (the archived readout's `transfer_fixed_original`, `four_to_three`), the full panel and table with each cause
    returning the word (`independent`), and each part's closing (births 6 and 7) omitted, the word returning at a
    complete original shared with the stage before (`same_original`).
Optionally (`--extend`) the advisor's three further births: d fresh on (x0, a), d2 fresh on (d, a), close at a: (d2, a, b).
Run from the repository root (outside the shared runner: the archived readout loader imports a module named `job`):
  .venv/bin/python -B research/PLANT-WEAVE-JOIN-20261208-001/plant.py --seed 0 --names 100 --stretches 10
"""
from argparse import ArgumentParser
from pathlib import Path
import gzip
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'research/ROUGH-WEAVE-20261206-001A'))
sys.path.insert(0, str(ROOT / 'research/ONE-HISTORY-DEPTH-20261207-001/reader'))
sys.path.insert(0, str(ROOT / 'research/READY-DEPTH-TWO-20261208-001'))
sys.path.insert(0, str(ROOT / 'research/WEAVE-ALONE-DEPTH-20261208-001'))
sys.path.insert(0, str(ROOT / 'research/OWN-OUTPUT-JOINS-20261208-001'))
sys.path.insert(0, str(ROOT / 'research/RANDOM-UPPER-JOIN-20261206-001/alternatives'))
from accretion import Growth, pair, triple  # noqa: E402
from growing import Growing  # noqa: E402
import probe as probe_module  # noqa: E402
from probe import Probe  # noqa: E402
from weave import _NoGate  # noqa: E402
from regrade import independent  # noqa: E402
import same_payer_replay  # noqa: E402,F401  (loads the archived readout module)
R = sys.modules['readout']

SAMPLES = ROOT / 'research/ROUGH-WEAVE-20261206-001A/samples'


def sample(seed):
    data = json.loads(gzip.decompress((SAMPLES / f'seed_{seed:02d}.json.gz').read_bytes()))
    return [tuple(k) for k in data['knots']]


def prefix_at(knots, names):
    """Every knot before the first one naming `names` (so the base has exactly `names` names)."""
    for i, k in enumerate(knots):
        if max(k) >= names:
            return knots[:i]
    raise ValueError('sample too short')


def stretches(g):
    """Six consecutive selvage names with the advisor's count conditions, in a fixed order."""
    out = []
    for x2 in range(len(g.incident)):
        for x3 in sorted(g.singly[x2]):
            if x3 == x2:
                continue
            for x1 in sorted(g.singly[x2] - {x3}):
                for x4 in sorted(g.singly[x3] - {x2}):
                    for x0 in sorted(g.singly[x1] - {x2}):
                        for x5 in sorted(g.singly[x4] - {x3}):
                            xs = (x0, x1, x2, x3, x4, x5)
                            if len(set(xs)) < 6:
                                continue
                            c = g.incident
                            if c[x1] >= 3 and c[x1] % 2 and c[x4] >= 3 and c[x4] % 2 and c[x2] % 2 == 0 and c[x3] % 2 == 0:
                                out.append(xs)
    return out


def births(xs, m, extend=False):
    x0, x1, x2, x3, x4, x5 = xs
    a, b = m + 1, m + 2
    seq = [triple(x2, x3, m), triple(x1, x2, m), triple(m, x3, x4), triple(x1, m, a), triple(m, x4, b),
           triple(x0, x1, a), triple(b, x4, x5), triple(a, m, b)]
    if extend:
        d, d2 = m + 3, m + 4
        seq += [triple(x0, a, d), triple(d, a, d2), triple(d2, a, b)]
    return seq


def plant(base, xs, extend=False):
    g = Growth.replay(base)
    m = len(g.incident)
    seq = births(xs, m, extend)
    for i, t in enumerate(seq, 1):
        if t not in g.offered_knots():
            return seq, i
        g.write(t)
    return seq, None


def grade(base, W, seq):
    lower = list(base)
    reader = Growing(lower, W)
    credits = []
    for i, t in enumerate(seq, 1):
        out = reader.write(t, max(t) == reader.n)
        credits.append(None if out is None else {k: out.get(k) for k in ('credited', 'depth', 'nominal_depth', 'free',
                                                                          'operands', 'axes', 'word', 'causes')})
    probe_module.growth.ModelBank = lambda seed_: _NoGate()
    pr = Probe(lower, W)
    pr.stage = _NoGate()
    for t in seq[:7]:
        pr.advance(t)
    ready = pr.actual(seq[7])
    rec = {'credits': credits, 'readiness': ready}
    c8 = credits[7]
    if c8 and c8['credited'] and c8['depth'] == 2:
        before, after = lower + seq[:7], lower + seq[:8]
        word, comp = c8['word'], c8['word'].translate(str.maketrans('01', '10'))
        p, q = c8['operands']
        rec['independent'] = independent(before, seq[7], c8['axes'], word, c8['causes'])
        rec['sibling'] = all(R.transfer_fixed_original(W, before, after, tuple(c8['axes']), w, c8['free'])['passes'] for w in (word, comp))
        rec['four_to_three'] = all(R.four_to_three(W, before, after, (p, q), c8['free'], int(w[-1]), {})['passes'] for w in (word, comp))
        cuts = {}
        for bi in (6, 7):
            omitted = [k for i, k in enumerate(after) if i != len(lower) + bi - 1]
            cuts[bi] = {w: R.same_original(W, ((before, R.units(c8['axes'], w)), (omitted, R.units(c8['axes'], w)))) is not None
                        for w in (word, comp)}
        rec['part_cut_at_shared_original'] = cuts
        rec['paid'] = bool(rec['independent']['passes'] and rec['sibling'] and rec['four_to_three']
                           and all(all(v.values()) for v in cuts.values()))
    return rec


def main():
    p = ArgumentParser()
    p.add_argument('--seed', type=int, default=0)
    p.add_argument('--names', type=int, default=100)
    p.add_argument('--stretches', type=int, default=10)
    p.add_argument('--extend', action='store_true')
    a = p.parse_args()
    base = prefix_at(sample(a.seed), a.names)
    g = Growth.replay(base)
    found = stretches(g)
    print('stretches meeting the counts:', len(found), flush=True)
    results = []
    for xs in found[:a.stretches]:
        seq, failed = plant(base, xs, a.extend)
        row = {'stretch': xs, 'births': seq, 'illegal_birth': failed}
        if failed is None:
            row.update(grade(base, a.names, seq))
            r8 = row['readiness']
            row['summary'] = {'reader_8': row['credits'][7], 'ready': bool(r8 and r8['ready']),
                              'first_failures': r8['tally'] if r8 else None, 'paid': row.get('paid')}
        results.append(row)
        print(json.dumps({'stretch': xs, 'illegal_birth': failed, **row.get('summary', {})}, default=list), flush=True)
    out = {'seed': a.seed, 'names': a.names, 'stretches_found': len(found), 'extend': a.extend, 'results': results}
    path = HERE / f'plant_s{a.seed}_n{a.names}{"_ext" if a.extend else ""}.json'
    path.write_text(json.dumps(out, indent=1, default=list) + '\n')
    print('wrote', path.name)


if __name__ == '__main__':
    main()
