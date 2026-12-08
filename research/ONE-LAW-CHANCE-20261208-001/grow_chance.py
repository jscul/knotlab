"""Grow one law-A history at a chosen old-third chance (copy of the one-history grower with the chance as an argument).

Each accepted birth is stored with its drawn (paying) pair. The draw and gate are the archived ones (`growth.generate`): a uniform distinct held pair, then a uniform present
name with chance 9/10 or the next fresh name with 1/10; refused or repeated offers spend a raw draw. After 2,000
refusals in a row the stage is checked exactly: every held pair with every present third and with a fresh name is
offered to the same gate, and if all are refused the history has stalled for ever and is recorded as such.

Run from the repository root under a memory cap:
  prlimit --as=4294967296 -- .venv/bin/python -B research/ONE-LAW-CHANCE-20261208-001/grow_chance.py --chance 0.5 --seed 0 --births 1200
"""
from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
from time import perf_counter
import gzip
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'experiments/REUSE-GROWN-20261203-001/REUSE-GROWN-20261203-001-E001_free_births'))
import growth  # noqa: E402

START = ((0, 1, 2),)
STREAK = 2000
DRAWN = {}


def recording_draw(self, weighting, b_old, rng):
    """`growth.Held.draw` line for line, keeping the drawn pair (the paying pair) before the triple is sorted."""
    if weighting == "pair":
        members = list(rng.choice(self.pairs))
    else:
        members = [rng.randrange(self.n)]
    DRAWN['pair'] = tuple(members)
    nxt = self.n
    while len(members) < 3:
        if rng.random() < b_old:
            members.append(rng.randrange(self.n))
        else:
            members.append(nxt)
            nxt += 1
    t = tuple(sorted(members))
    return None if len(set(t)) < 3 or t in self.have else t


growth.Held.draw = recording_draw


class Stalled(Exception):
    pass


def every_offer_refused(knots):
    """Exact: True when the gate refuses every offer the law can make at this stage."""
    stage = growth.Held(knots)
    n = stage.n
    bank = growth.ModelBank(304)
    offers = set()
    for pair in list(stage.pairs):
        for z in [*range(n), n]:
            t = tuple(sorted((*pair, z)))
            if len(set(t)) == 3 and t not in stage.have:
                offers.add(t)
    for t in sorted(offers):
        stage.add(t)
        try:
            if stage.bad_fan([t]):
                continue
            if t[-1] >= n:
                return False
            if bank.check(stage.knots, stage.n, Counter())[0]:
                return False
        finally:
            stage.undo(n)
    return True


def grow(seed, births, chance=0.9):
    accepted, payers, offers, streak, width = [], [], Counter(), [0], [max(map(max, START)) + 1]
    start = perf_counter()

    def trace(batch, ok, reason):
        (t,) = batch
        offers[('fresh' if t[-1] >= width[0] else 'old', bool(ok))] += 1
        if ok:
            accepted.append(list(t))
            payers.append(list(DRAWN['pair']))
            width[0] = max(width[0], t[-1] + 1)
            streak[0] = 0
            return
        streak[0] += 1
        if streak[0] >= STREAK:
            streak[0] = 0
            if every_offer_refused(list(START) + [tuple(k) for k in accepted]):
                raise Stalled

    try:
        _, result = growth.generate(START, 'pair', 1, chance, seed, births, trace=trace)
        stalled = None
    except Stalled:
        result, stalled = None, len(accepted)
    return {'law': 'A', 'chance': chance, 'start': [list(k) for k in START], 'seed': seed, 'births': births,
            'stalled_after_births': stalled, 'result': result,
            'offers': [[k, int(o), v] for (k, o), v in sorted(offers.items())],
            'accepted': accepted, 'payers': payers, 'seconds': round(perf_counter() - start, 2)}


def main():
    p = ArgumentParser()
    p.add_argument('--seed', type=int, required=True)
    p.add_argument('--births', type=int, default=3000)
    p.add_argument('--chance', type=float, default=0.9)
    a = p.parse_args()
    out = grow(a.seed, a.births, a.chance)
    path = HERE / 'histories' / f'A_c{a.chance}_s{a.seed}_b{a.births}.json.gz'
    path.write_bytes(gzip.compress(json.dumps(out).encode(), mtime=0))
    names = max(max(k) for k in (*START, *map(tuple, out['accepted']))) + 1
    print(a.seed, 'stalled' if out['stalled_after_births'] is not None else 'grown', len(out['accepted']), names,
          out['seconds'], path.name, flush=True)


if __name__ == '__main__':
    main()
