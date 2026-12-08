"""Claim 3: the walk law's stall chance, by my own exact enumeration, against the advisor's closed form, my own sampler,
and the study's grower run as a black box on seeds of my choice.

Exact: from (0,1,2), the next accepted write has law proportional to the raw mass of each admitted offer (raw draws
repeat until admitted and refused draws change nothing). Masses from rlib.offer_mass (walk end by an exact linear
solve over Fractions), admission by brute-force faithfulness. Stages are expanded until they have five names (the
claim that a stage with five or more names never stalls is checked separately, in check_fresh_payers.py).
Run from the repository root:
  prlimit --as=8589934592 -- .venv/bin/python -B research/SELF-LAYER-LAW-20261208-001/referee-R1/check_stall.py
"""
from fractions import Fraction as F
from pathlib import Path
import json
import math
import random
import sys
import time

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
sys.path.insert(0, str(HERE))
import rlib  # noqa: E402


def names(knots):
    return max(max(k) for k in knots) + 1


def exact_stall(b, s):
    frontier = {((0, 1, 2),): F(1)}
    stall, done = F(0), F(0)
    stall_stages = []
    while frontier:
        nxt = {}
        for st, pr in frontier.items():
            if names(st) >= 5:
                done += pr
                continue
            mass, n = rlib.offer_mass(list(st), b, s)
            adm = {t: m for t, m in mass.items() if t not in st and rlib.faithful_bf(list(st) + [t])}
            if not adm:
                stall += pr
                stall_stages.append([list(k) for k in st])
                continue
            tot = sum(adm.values())
            for t, m in adm.items():
                key = tuple(sorted(st + (t,)))
                nxt[key] = nxt.get(key, F(0)) + pr * m / tot
        frontier = nxt
    assert stall + done == 1
    return stall, stall_stages


def closed_form(b, s):
    return (2 * b * (2 - s) / (2 * b * (2 - s) + 5 * (5 - 2 * s) * (1 - b))) * (b / (b + (4 - s) * (1 - b)))


def my_sampler_stall(seed, b, s):
    """My own walk-law sampler to five names (or a stall); a stall is the four triples on 0..3."""
    rng = random.Random(7_700_001 + 7919 * seed)
    knots = [(0, 1, 2)]
    while names(knots) < 5:
        mass_adm = None
        pairs = rlib.held_pairs(knots)
        nb = rlib.partners(knots)
        n = names(knots)
        # a stall is decided exactly (no admitted offer at all)
        if len(knots) == 4 and n == 4:
            return True
        while True:
            p = rng.choice(pairs)
            if rng.random() < b:
                v = rng.choice(p)
                while True:
                    v = rng.choice(sorted(nb[v]))
                    if rng.random() < s:
                        break
                z = v
            else:
                z = n
            t = tuple(sorted((*p, z)))
            if z in p or t in knots:
                continue
            if rlib.faithful_bf(knots + [t]):
                knots.append(t)
                break
    return False


def study_grower(seeds, chance, stop):
    sys.path.insert(0, str(STUDY))
    import grow_walk  # black box
    rows = []
    for seed in seeds:
        h = grow_walk.grow(seed, 6, chance, stop)
        acc = [tuple(k) for k in h['accepted']]
        st = h['stalled_after_births']
        if st is not None:  # check the stalled stage is the four triples on 0..3 (my reading)
            stage = sorted({(0, 1, 2), *acc})
            assert stage == [(0, 1, 2), (0, 1, 3), (0, 2, 3), (1, 2, 3)], stage
        rows.append((seed, st))
    return rows


def main():
    t0 = time.time()
    out = {}
    pts = [(F(9, 10), F(1, 2)), (F(1, 2), F(1, 2)), (F(1, 3), F(1, 5)), (F(7, 8), F(2, 3)), (F(3, 5), F(9, 10)),
           (F(1, 10), F(1, 10)), (F(99, 100), F(1, 7))]
    out['exact'] = []
    for b, s in pts:
        st, stages = exact_stall(b, s)
        cf = closed_form(b, s)
        out['exact'].append({'b': str(b), 's': str(s), 'stall': str(st), 'closed_form': str(cf), 'agree': st == cf,
                             'stall_stages': stages})
        print('exact', b, s, st, cf, st == cf, len(stages), flush=True)
    # my sampler, independent RNG
    for b in (0.9, 0.5):
        N = 20000
        k = sum(my_sampler_stall(i, b, 0.5) for i in range(N))
        p = float(closed_form(F(b).limit_denominator(100), F(1, 2)))
        out[f'my_sampler_b{b}'] = {'histories': N, 'stalled': k, 'expected': round(N * p, 1),
                                   'sd': round(math.sqrt(N * p * (1 - p)), 1)}
        print(out[f'my_sampler_b{b}'], round(time.time() - t0), flush=True)
    # the study's grower (black box) on seeds of my choice and on the study's own small seeds
    p = 486 / 1175
    for label, seeds in (('study_seeds_0_499', range(0, 500)), ('seeds_500_2499', range(500, 2500)),
                         ('seeds_5e6_5e6+1999', range(5_000_000, 5_002_000))):
        rows = study_grower(seeds, 0.9, 0.5)
        k = sum(st is not None for _, st in rows)
        where = sorted({st for _, st in rows if st is not None})
        N = len(rows)
        out[f'grower_{label}'] = {'seeds': N, 'stalled': k, 'stalled_at_births': where, 'expected': round(N * p, 1),
                                  'sd': round(math.sqrt(N * p * (1 - p)), 1),
                                  'stalled_seeds_0_35': [sd for sd, st in rows if st is not None and sd < 36]}
        print(label, out[f'grower_{label}'], round(time.time() - t0), flush=True)
    # per hundred seeds for the study's small-seed batch
    out['seconds'] = round(time.time() - t0, 1)
    (HERE / 'check_stall.json').write_text(json.dumps(out, indent=1) + '\n')


if __name__ == '__main__':
    main()
