"""Grow A461 upper tapes with a chosen rule for the old third, logging offers and acceptances by window.

Run from the repository root:
  prlimit --as=4294967296 -- .venv/bin/python -B research/NEIGHBOUR-THIRD-20261208-001/third_sim.py --third either --start bare --seed 1 --births 3200 OUT.json


--third uniform : the registered A428 draw (uniform present name), which reproduces the stored tapes;
--third either  : uniform among names that share a knot with either payer name;
--third both    : uniform among names that share a knot with both payer names.
The held pair is uniform, the old branch has chance 9/10, fresh 1/10, and the archived whole-stage gate decides.
Each attempted offer is logged by 250-birth window and by how many of its three names are original.
"""
from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
import json
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
GROWTH = ROOT / 'experiments/REUSE-GROWN-20261203-001/REUSE-GROWN-20261203-001-E001_free_births'
OLD = ROOT / 'research/RANDOM-UPPER-JOIN-20261206-001/alternatives'


def neighbours(stage, x):
    out = set()
    for p in stage.centres.get(x, ()):
        out.update(p)
    out.discard(x)
    return out


LAST = {}


def make_draw(rule):
    """The draw for each rule; 'uniform' repeats the archived draw call for call, so tapes reproduce."""
    def draw(self, weighting, b_old, rng):
        a, b = rng.choice(self.pairs)
        if rng.random() < b_old:
            if rule == 'uniform':
                third = rng.randrange(self.n)
            else:
                if rule == 'either':
                    menu = (neighbours(self, a) | neighbours(self, b)) - {a, b}
                else:
                    menu = (neighbours(self, a) & neighbours(self, b)) - {a, b}
                if not menu:
                    LAST.clear()
                    return None
                third = rng.choice(sorted(menu))
            na, nb = neighbours(self, a), neighbours(self, b)
            LAST.update(payer=(a, b), third=third, route=int(third in na) + int(third in nb))
        else:
            third = self.n
            LAST.update(payer=(a, b), third=third, route=-1)
        t = tuple(sorted((a, b, third)))
        return None if len(set(t)) < 3 or t in self.have else t
    return draw


def main():
    p = ArgumentParser()
    p.add_argument('--third', choices=('uniform', 'either', 'both'), required=True)
    p.add_argument('--start', choices=('bare', 'after_ten'), required=True)
    p.add_argument('--seed', type=int, required=True)
    p.add_argument('--births', type=int, required=True)
    p.add_argument('--every', type=int, default=250)
    p.add_argument('out')
    a = p.parse_args()
    sys.path.insert(0, str(OLD))
    import same_payer_replay as old
    src = old.sources()[47]
    lower = [tuple(sorted(k)) for k in src.base]
    archived = [(tuple(sorted((*pair, third))), 'fresh' if fresh else 'old') for pair, third, fresh in src.tape]
    base = lower + ([k for k, _ in archived] if a.start == 'after_ten' else [])
    sys.path.insert(0, str(GROWTH))
    import growth
    growth.Held.draw = make_draw(a.third)
    accepted, windows = [], []
    win = Counter()
    state = {'n': max(max(k) for k in base) + 1}

    def trace(batch, ok, reason):
        (t,) = batch
        kind = 'fresh' if max(t) >= state['n'] else 'old'
        payer = LAST.get('payer', ())
        win[(kind, sum(v < 47 for v in t), sum(v < 47 for v in payer), LAST.get('route', -2), int(bool(ok)))] += 1
        if ok:
            accepted.append((t, kind))
            state['n'] = max(state['n'], max(t) + 1)
            if len(accepted) % a.every == 0:
                windows.append({'births': len(accepted), 'names': state['n'],
                                'offers': [[*k, v] for k, v in sorted(win.items())]})
                win.clear()
    t0 = time.time()
    born, result = growth.generate(base, 'pair', 1, 0.9, a.seed, a.births, trace=trace)
    lead = archived if a.start == 'after_ten' else []
    out = {'offer_fields': ['kind', 'originals_in_knot', 'originals_in_payer', 'third_shares_a_knot_with_how_many_payer_names', 'accepted', 'count'],
           'lower': 47, 'base': lower, 'third': a.third, 'start': a.start, 'seed': a.seed, 'births': len(lead) + len(accepted),
           'result': result, 'windows': windows, 'accepted': [[list(k), kind] for k, kind in lead + accepted],
           'seconds': round(time.time() - t0, 1)}
    Path(a.out).write_text(json.dumps(out) + '\n')
    print(a.third, a.start, a.seed, out['seconds'], result['final_names'], result['raw_offers'])


if __name__ == '__main__':
    main()
