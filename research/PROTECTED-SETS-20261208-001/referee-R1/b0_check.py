"""Referee R1, claim 3: the b = 0 limit (my own sampler) and tiny-b histories (the authors' growers as black boxes).

Own sampler: from the knot (0,1,2), draw a uniform distinct held pair and write it with the next fresh name; no gate is
needed at b = 0 (a fresh knot loses a word only through a fan (u,v,p), (u,v,q) with (p,q) held, and names born by fresh
births alone on one pair never share a knot), and the gate's own `bad_fan` is run on every write to confirm it.
Protected sets are read with recount.read_stage at the birth of name 500 and compared with n/(m(m+1)).

  prlimit --as=8589934592 -- .venv/bin/python -B research/PROTECTED-SETS-20261208-001/referee-R1/b0_check.py own 200 OUT.json
  prlimit --as=8589934592 -- .venv/bin/python -B research/PROTECTED-SETS-20261208-001/referee-R1/b0_check.py walk 0.01 SEED OUT.json
  prlimit --as=8589934592 -- .venv/bin/python -B research/PROTECTED-SETS-20261208-001/referee-R1/b0_check.py lawA 0.01 SEED OUT.json
"""
from pathlib import Path
import json
import random
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
import recount  # noqa: E402

BINS = {'1': (1, 1), '2-3': (2, 3), '4-7': (4, 7), '8+': (8, 10 ** 9)}


def bins(rows):
    return {b: sum(1 for r in rows if lo <= r['size'] <= hi) for b, (lo, hi) in BINS.items()}


def own(seed, W=500):
    sys.path.insert(0, str(ROOT / 'experiments/REUSE-GROWN-20261203-001/REUSE-GROWN-20261203-001-E001_free_births'))
    import growth
    rng = random.Random(seed)
    knots = [(0, 1, 2)]
    pairs = [(0, 1), (0, 2), (1, 2)]
    stage = growth.Held(knots)
    n = 3
    while n < W:
        y, z = rng.choice(pairs)
        t = (y, z, n)
        stage.add(t)
        assert not stage.bad_fan([t])
        knots.append(t)
        pairs += [(y, n), (z, n)]
        n += 1
    st = recount.read_stage(knots, [False] * len(knots))
    return {'seed': seed, 'names': st['names'], 'knots': st['knots'], 'old_writes': 0, 'bins': bins(st['rows']),
            'largest': max(r['size'] for r in st['rows'])}


def main():
    mode = sys.argv[1]
    if mode == 'own':
        count, out = int(sys.argv[2]), sys.argv[3]
        res = [own(s) for s in range(count)]
    else:
        chance, seed, out = float(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
        if mode == 'walk':
            sys.path.insert(0, str(ROOT / 'research/SELF-LAYER-LAW-20261208-001'))
            import grow_walk
            h = grow_walk.grow(seed, 560, chance, 0.5)
        else:
            sys.path.insert(0, str(ROOT / 'research/ONE-LAW-CHANCE-20261208-001'))
            import grow_chance
            h = grow_chance.grow(seed, 560, chance)
        knots = [tuple(sorted(k)) for k in h['start']] + [tuple(sorted(k)) for k in h['accepted']]
        birth_index, old = recount.check_births(knots)
        st, ol = recount.stage(knots, birth_index, old, 500)
        r = recount.read_stage(st, ol)
        res = [{'mode': mode, 'chance': chance, 'seed': seed, 'stalled': h['stalled_after_births'], 'names': r['names'],
                'knots': r['knots'], 'old_writes': r['old_writes'], 'bins': bins(r['rows']),
                'largest': max(x['size'] for x in r['rows'])}]
    Path(out).write_text(json.dumps(res) + '\n')
    print(json.dumps(res[:3]))


if __name__ == '__main__':
    main()
