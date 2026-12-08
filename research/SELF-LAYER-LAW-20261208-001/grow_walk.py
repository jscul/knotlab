"""Grow one history of the walk law from the single knot: law A with the old third found by a walk from the paying pair.

The walk law (A477) is the archived A461 draw and whole-stage gate (`growth.generate`, as in ONE-LAW-CHANCE's grower)
with one change: an old third is the end of a walk, not a uniform present name. A uniform distinct held pair is drawn;
with chance b the walk starts at a uniform name of the pair and steps to a uniform partner (a name sharing a knot with
it), stopping after each step with chance `stop`, and the third is where it ends; otherwise the third is the next fresh
name. A walk ending on the pair, a repeated knot or a refused offer spends a raw draw. A name x ends the walk with chance
exactly deg(x)/(2P) (deg its number of partners, P the held pairs), whatever the walk's length and whatever surrounds x,
since a uniform end of a uniform held pair is the walk's resting law. Both of the weave's births are moves of the law: a
fresh name on a held pair, and an A454 close (a walk of one step from the centre). After 2,000 refusals in a row the
stage is checked exactly (every held pair with every present third, which a walk reaches with positive chance, and with
a fresh name), and if the gate refuses all, the history has stalled for ever.
Run from the repository root under a memory cap:
  prlimit --as=4294967296 -- .venv/bin/python -B research/SELF-LAYER-LAW-20261208-001/grow_walk.py --chance 0.9 --stop 0.5 --seed 0 --births 1200
"""
from argparse import ArgumentParser
from collections import Counter, deque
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
STOP = [0.5]
_add, _undo = growth.Held.add, growth.Held.undo


def add(self, t):
    nb = self.__dict__.setdefault('nb', {})
    for a in t:
        c = nb.setdefault(a, Counter())
        for b in t:
            if b != a:
                c[b] += 1
    _add(self, t)


def undo(self, old_n):
    t = self.knots[-1]
    for a in t:
        c = self.nb[a]
        for b in t:
            if b != a:
                c[b] -= 1
                if not c[b]:
                    del c[b]
    _undo(self, old_n)


def walk_draw(self, weighting, b_old, rng):
    """`growth.Held.draw` with the old third found by a walk from a uniform name of the drawn pair."""
    assert weighting == "pair"
    members = list(rng.choice(self.pairs))
    DRAWN['pair'] = tuple(members)
    if rng.random() < b_old:
        v = rng.choice(members)
        while True:
            v = rng.choice(sorted(self.nb[v]))
            if rng.random() < STOP[0]:
                break
        members.append(v)
    else:
        members.append(self.n)
    t = tuple(sorted(members))
    return None if len(set(t)) < 3 or t in self.have else t


growth.Held.add, growth.Held.undo, growth.Held.draw = add, undo, walk_draw


class Stalled(Exception):
    pass


def every_offer_refused(knots):
    """Exact: True when the gate refuses every offer the walk law can make at this stage (any present third)."""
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


def grow(seed, births, chance, stop):
    STOP[0] = stop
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
    return {'law': 'walk', 'stop': stop, 'chance': chance, 'start': [list(k) for k in START], 'seed': seed, 'births': births,
            'stalled_after_births': stalled, 'result': result,
            'offers': [[k, int(o), v] for (k, o), v in sorted(offers.items())],
            'accepted': accepted, 'payers': payers, 'seconds': round(perf_counter() - start, 2)}


def main():
    p = ArgumentParser()
    p.add_argument('--seed', type=int, required=True)
    p.add_argument('--births', type=int, default=1200)
    p.add_argument('--chance', type=float, default=0.9)
    p.add_argument('--stop', type=float, default=0.5)
    a = p.parse_args()
    out = grow(a.seed, a.births, a.chance, a.stop)
    folder = HERE / 'histories'
    folder.mkdir(exist_ok=True)
    path = folder / f'W{a.stop}_c{a.chance}_s{a.seed}_b{a.births}.json.gz'
    path.write_bytes(gzip.compress(json.dumps(out).encode(), mtime=0))
    names = max(max(k) for k in (*START, *map(tuple, out['accepted']))) + 1
    print(a.seed, 'stalled' if out['stalled_after_births'] is not None else 'grown', len(out['accepted']), names,
          out['seconds'], path.name, flush=True)


if __name__ == '__main__':
    main()
