"""Grow one history of the near-third law L_r from the single knot: law A with the old third drawn near the paying pair.

L_r is the archived A461 draw and whole-stage gate (`growth.generate`, as in ONE-LAW-CHANCE's grower) with one change: an
old third is drawn uniformly from the names within r steps of the paying pair (a step is one shared knot; the pair's own
names excluded), not from every present name. A uniform distinct held pair is drawn; with chance b the third is such a
near name, otherwise the next fresh name; a draw with no near name, a repeated knot or a refused offer spends a raw draw.
Both of the weave's births are moves of L_r: a fresh name on a held pair, and an A454 close (an old write whose third is
one step from the pair). After 2,000 refusals in a row the stage is checked exactly: every held pair with every near
third and with a fresh name is offered to the gate, and if all are refused the history has stalled for ever.
Run from the repository root under a memory cap:
  prlimit --as=4294967296 -- .venv/bin/python -B research/SELF-LAYER-LAW-20261208-001/grow_local.py --r 4 --chance 0.9 --seed 0 --births 1200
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
R = [4]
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


def near(self, pair, r):
    """Names within r steps of either name of the pair, the pair's names excluded, in sorted order."""
    dist = {v: 0 for v in pair}
    frontier = deque(pair)
    while frontier:
        v = frontier.popleft()
        if dist[v] == r:
            continue
        for w in self.nb.get(v, ()):
            if w not in dist:
                dist[w] = dist[v] + 1
                frontier.append(w)
    return sorted(v for v in dist if v not in pair)


def local_draw(self, weighting, b_old, rng):
    """`growth.Held.draw` with the old third drawn from the names within r steps of the drawn pair."""
    assert weighting == "pair"
    members = list(rng.choice(self.pairs))
    DRAWN['pair'] = tuple(members)
    if rng.random() < b_old:
        ball = near(self, members, R[0])
        if not ball:
            return None
        members.append(rng.choice(ball))
    else:
        members.append(self.n)
    t = tuple(sorted(members))
    return None if len(set(t)) < 3 or t in self.have else t


growth.Held.add, growth.Held.undo, growth.Held.draw = add, undo, local_draw


class Stalled(Exception):
    pass


def every_offer_refused(knots):
    """Exact: True when the gate refuses every offer L_r can make at this stage."""
    stage = growth.Held(knots)
    n = stage.n
    bank = growth.ModelBank(304)
    offers = set()
    for pair in list(stage.pairs):
        for z in [*near(stage, pair, R[0]), n]:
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


def grow(seed, births, chance, r):
    R[0] = r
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
    return {'law': f'L{r}', 'r': r, 'chance': chance, 'start': [list(k) for k in START], 'seed': seed, 'births': births,
            'stalled_after_births': stalled, 'result': result,
            'offers': [[k, int(o), v] for (k, o), v in sorted(offers.items())],
            'accepted': accepted, 'payers': payers, 'seconds': round(perf_counter() - start, 2)}


def main():
    p = ArgumentParser()
    p.add_argument('--seed', type=int, required=True)
    p.add_argument('--births', type=int, default=1200)
    p.add_argument('--chance', type=float, default=0.9)
    p.add_argument('--r', type=int, default=4)
    a = p.parse_args()
    out = grow(a.seed, a.births, a.chance, a.r)
    folder = HERE / 'histories'
    folder.mkdir(exist_ok=True)
    path = folder / f'L{a.r}_c{a.chance}_s{a.seed}_b{a.births}.json.gz'
    path.write_bytes(gzip.compress(json.dumps(out).encode(), mtime=0))
    names = max(max(k) for k in (*START, *map(tuple, out['accepted']))) + 1
    print(a.seed, 'stalled' if out['stalled_after_births'] is not None else 'grown', len(out['accepted']), names,
          out['seconds'], path.name, flush=True)


if __name__ == '__main__':
    main()
