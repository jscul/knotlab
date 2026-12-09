"""Part 2: plant the parity stage after a launch on stored exteriors, under the walk law and law A, every write through the
archived gate on the whole stage; then read the whole stage's fixed parities, and a lower bound on the chance per launch.

Exterior: a stored history cut after B births. Launch (as SELF-LAYER-LAW's planted control): a fresh name y on the pair of the
last fresh birth (a, c), then a fresh name z on (a, y). Pattern: an attachable order of the stage from Part 1, its entrance
pair mapped to (y, z) and its other names born fresh in order. Every write must be admitted by the gate (bad fan, then the
exact word scan for an old third), pay a held pair, and under the walk law an old third must be reached from a name of its
pair by a route of partners through pattern names (the proof's hypothesis).
After the plant: the whole stage's forced exclusive-ors (the span of state differences, exact with SAT checks, by the
pinned-parity census's code with no pin), as a basis; expected exactly one vector, on the images of the four names.
Chance: for each pattern write, P(the law draws it next) = sum over its held pairs of (1/P) times (1 - b for a fresh third;
b times the chance the third is reached: under law A uniform over the present names, under the walk law the end of a walk
from a uniform name of the pair stepping to uniform partners and stopping with chance s after each step). The product over
the pattern's writes is a lower bound on the chance that, after the launch, the next accepted births are exactly the
pattern (accepted draws are a subset of all draws).
Run from the repository root:
  .venv/bin/python -B research/PARITY-ATTACH-20261209-001/plant.py LAW SEED BIRTHS ORDER.json OUT
"""
from collections import Counter, deque
from itertools import combinations
from pathlib import Path
import gzip
import json
import math
import random
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'research/SELF-LAYER-LAW-20261208-001'))
import grow_walk   # noqa: E402  (patches growth.Held with the partner map; the gate is unchanged)
growth = grow_walk.growth
sys.path.insert(0, str(ROOT / 'research/PINNED-PARITY-20261209-001'))
import pinned as PP   # noqa: E402  (its exact forced space, here with no pin)

B_OLD, STOP = 0.9, 0.5


def admitted(stage, bank, t):
    n = stage.n
    stage.add(t)
    if stage.bad_fan([t]):
        stage.undo(n); return False, 'bad_fan'
    if t[-1] >= n:
        return True, 'fresh'
    ok, _ = bank.check(stage.knots, stage.n, Counter())
    if not ok:
        stage.undo(n); return False, 'word_scan'
    return True, 'word_scan'


def route(nb, pair, third, inside):
    prev = {v: None for v in pair if v in inside}
    dq = deque(prev)
    while dq:
        v = dq.popleft()
        for w in sorted(nb.get(v, ())):
            if w == third:
                return True
            if w not in prev and w in inside:
                prev[w] = v; dq.append(w)
    return False


def walk_end(nb, start, n):
    """Distribution of the walk's end from one start name."""
    names = sorted(nb)
    idx = {v: i for i, v in enumerate(names)}
    M = np.zeros((len(names), len(names)))
    for v in names:
        ps = sorted(nb[v])
        for w in ps:
            M[idx[v], idx[w]] = 1 / len(ps)
    x = np.zeros(len(names)); x[idx[start]] = 1.0
    out = np.zeros(len(names)); keep = 1.0
    for _ in range(200):
        x = x @ M
        out += STOP * keep * x
        keep *= (1 - STOP)
        if keep < 1e-14:
            break
    return {v: out[idx[v]] for v in names}


def draw_prob(stage, t, law):
    """P(the law draws knot t next), t sorted, its new name (if any) the next fresh name."""
    P = len(stage.pairs); n = stage.n
    new = [v for v in t if v >= n]
    total = 0.0
    for p in combinations(t, 2):
        if p not in stage.fans or set(p) & set(new):
            continue
        third = next(v for v in t if v not in p)
        if new:
            total += (1 - B_OLD) / P
        elif law == 'A':
            total += B_OLD / n / P
        else:
            e = 0.5 * (walk_end(stage.nb, p[0], n).get(third, 0) + walk_end(stage.nb, p[1], n).get(third, 0))
            total += B_OLD * e / P
    return total


def main():
    law, seed, births, order_path, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], sys.argv[5]
    spec = json.loads(Path(order_path).read_text())
    y0, z0 = spec['entrance']; pattern = [tuple(k) for k in spec['order']]
    path = (ROOT / f'research/SELF-LAYER-LAW-20261208-001/histories/W0.5_c0.9_s{seed}_b1600.json.gz') if law == 'walk' else \
        (ROOT / f'research/ONE-HISTORY-DEPTH-20261207-001/histories/A_s{seed}_b3000.json.gz')
    h = json.loads(gzip.decompress(path.read_bytes()))
    knots = [tuple(sorted(k)) for k in h['start']] + [tuple(sorted(k)) for k in h['accepted'][:births]]
    stage = growth.Held(knots); bank = growth.ModelBank(304)
    seen, last_fresh = set(), None
    for k in knots:
        if any(v not in seen for v in k) and seen:
            last_fresh = k
        seen.update(k)
    a, c = sorted(v for v in last_fresh if v != max(last_fresh))
    y = stage.n; ok_y = admitted(stage, bank, (a, c, y))
    z = stage.n; ok_z = admitted(stage, bank, tuple(sorted((a, y, z))))
    names = {y0: y, z0: z}; inside = {y, z}; log = []; logp = 0.0
    for k in pattern:
        fresh = [v for v in k if v not in names]
        assert len(fresh) <= 1
        for v in fresh:
            names[v] = stage.n
        t = tuple(sorted(names[v] for v in k))
        pr = draw_prob(stage, t, law)
        rec = {'local': list(k), 'knot': list(t), 'fresh': bool(fresh), 'draw_prob': pr}
        if not fresh:
            rec['route'] = any(route(stage.nb, p, next(v for v in t if v not in p), inside) for p in combinations(t, 2) if p in stage.fans)
        ok, why = admitted(stage, bank, t)
        rec['admitted'], rec['gate'] = ok, why
        logp += math.log10(pr) if pr > 0 else -math.inf
        inside.update(t)
        log.append(rec)
        if not ok:
            stage.add(t)
    final = list(stage.knots)
    Q = PP.Pinned(final, random.Random(11))
    V = Q.forced_space([], Counter())
    basis = {}
    for v in V:
        PP.insert(v, basis)
    forced = sorted(sorted(Q.names[i] for i in range(Q.n) if v >> i & 1) for v in basis.values())
    Q.close()
    image = sorted(names[v] for v in (0, 1, 2, 3))
    res = {'law': law, 'seed': seed, 'exterior_births': births, 'launch': {'a': a, 'c': c, 'y': y, 'z': z, 'y_ok': ok_y, 'z_ok': ok_z},
           'pattern_writes': len(log), 'all_admitted': all(r_['admitted'] for r_ in log),
           'routes_ok': all(r_.get('route', True) for r_ in log), 'forced_parities': forced, 'image_of_S': image,
           'exactly_the_class': forced == [image],
           'log10_chance_lower_bound': logp, 'log': log}
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text(json.dumps(res, indent=1) + '\n')
    print(law, seed, births, {k: res[k] for k in ('all_admitted', 'routes_ok', 'exactly_the_class', 'log10_chance_lower_bound')}, 'forced', forced)


if __name__ == '__main__':
    main()
