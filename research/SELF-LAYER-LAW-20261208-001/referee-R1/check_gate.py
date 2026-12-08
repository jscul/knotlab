"""Claim 2: the archived gate admits an offer exactly when the stage with it is faithful.

The archived gate is run as a black box: `growth.Held` (REUSE-GROWN growth.py, patched by the study's grow_walk.py), the
offer added, `bad_fan`, then a fresh third accepted or `ModelBank.check` for an old third, as in `growth.generate` at
cadence one. My verdict is `rlib.faithful_bf`, a brute force over all assignments.

Stages:
  A. every stage the walk law can reach with at most NMAX names (breadth first over knot sets, children = offers my
     check admits), every offer on each (each held pair with every present third and with the fresh name);
  B. histories of my own walk-law sampler (my RNG, my gate) to NAMES names, every offer at every stage;
  C. prefixes of the study's stored walk-law histories up to NAMES names, every offer at every stage.
Run from the repository root:
  prlimit --as=8589934592 -- .venv/bin/python -B research/SELF-LAYER-LAW-20261208-001/referee-R1/check_gate.py
"""
from collections import Counter
from pathlib import Path
import gzip
import json
import random
import sys
import time

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
sys.path.insert(0, str(HERE))
import rlib  # noqa: E402

sys.path.insert(0, str(STUDY))
import grow_walk  # noqa: E402  (black box: the archived gate with the study's patch)
growth = grow_walk.growth


def archived_gate(knots, t):
    stage = growth.Held([tuple(sorted(k)) for k in knots])
    n = stage.n
    stage.add(t)
    if stage.bad_fan([t]):
        return False, 'bad_fan'
    if t[-1] >= n:
        return True, 'fresh'
    ok, _ = growth.ModelBank(304).check(stage.knots, stage.n, Counter())
    return bool(ok), 'word_scan'


def offers(knots):
    n = max(max(k) for k in knots) + 1
    have = set(knots)
    out = set()
    for p in rlib.held_pairs(knots):
        for z in [*range(n), n]:
            if z in p:
                continue
            t = tuple(sorted((*p, z)))
            if t not in have:
                out.add(t)
    return sorted(out), n


def compare_stage(knots, tally, bad):
    offs, n = offers(knots)
    admitted = []
    for t in offs:
        mine = rlib.faithful_bf(list(knots) + [t])
        arch, why = archived_gate(knots, t)
        kind = 'fresh' if t[-1] >= n else 'old'
        tally[(kind, mine, arch, why)] += 1
        if mine != arch:
            bad.append({'stage': [list(k) for k in knots], 'offer': list(t), 'mine': mine, 'archived': arch, 'why': why})
        if mine:
            admitted.append(t)
    return admitted


def part_a(nmax):
    tally, bad = Counter(), []
    start = ((0, 1, 2),)
    seen = {frozenset(start)}
    frontier = [start]
    stages = 0
    while frontier:
        nxt = []
        for st in frontier:
            stages += 1
            adm = compare_stage(list(st), tally, bad)
            for t in adm:
                if t[-1] + 1 > nmax:
                    continue
                key = frozenset(st + (t,))
                if key not in seen:
                    seen.add(key)
                    nxt.append(tuple(sorted(key)))
        frontier = nxt
    return {'nmax': nmax, 'stages': stages, 'tally': {str(k): v for k, v in tally.items()}, 'disagreements': bad}


def my_walk_history(seed, b, s, names):
    rng = random.Random(10_000_019 + seed)
    knots = [(0, 1, 2)]
    while True:
        n = max(max(k) for k in knots) + 1
        if n >= names:
            return knots
        pairs = rlib.held_pairs(knots)
        nb = rlib.partners(knots)
        for _ in range(20000):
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
        else:
            return None  # stalled


def part_b(seeds, names):
    tally, bad = Counter(), []
    stages = 0
    stalled = 0
    for seed in seeds:
        for b in (0.9, 0.5):
            h = my_walk_history(seed, b, 0.5, names)
            if h is None:
                stalled += 1
                continue
            for i in range(1, len(h) + 1):
                stages += 1
                compare_stage(h[:i], tally, bad)
    return {'seeds': len(seeds), 'names': names, 'stalled': stalled, 'stages': stages,
            'tally': {str(k): v for k, v in tally.items()}, 'disagreements': bad}


def part_c(names, limit_files):
    tally, bad = Counter(), []
    stages = 0
    files = sorted((STUDY / 'histories').glob('*.json.gz'))[:limit_files]
    for f in files:
        h = json.loads(gzip.decompress(f.read_bytes()))
        knots = [tuple(k) for k in h['start']] + [tuple(k) for k in h['accepted']]
        for i in range(1, len(knots) + 1):
            if max(max(k) for k in knots[:i]) + 1 > names:
                break
            stages += 1
            compare_stage(knots[:i], tally, bad)
    return {'files': len(files), 'names': names, 'stages': stages, 'tally': {str(k): v for k, v in tally.items()},
            'disagreements': bad}


def main_extended(which):
    """Second, larger pass: the exhaustive part to seven names, or my sampler to twelve names on 200 more seeds."""
    t0 = time.time()
    if which == 'A7':
        out = part_a(7)
    else:
        out = part_b(range(60, 260), 12)
    out['seconds'] = round(time.time() - t0, 1)
    (HERE / f'check_gate_{which}.json').write_text(json.dumps(out, indent=1) + '\n')
    print(which, out['stages'], len(out['disagreements']), out['seconds'])


def main():
    t0 = time.time()
    out = {}
    out['A_exhaustive'] = part_a(6)
    print('A', out['A_exhaustive']['stages'], len(out['A_exhaustive']['disagreements']), round(time.time() - t0), flush=True)
    out['B_my_sampler'] = part_b(range(60), 11)
    print('B', out['B_my_sampler']['stages'], len(out['B_my_sampler']['disagreements']), round(time.time() - t0), flush=True)
    out['C_study_histories'] = part_c(11, 56)
    print('C', out['C_study_histories']['stages'], len(out['C_study_histories']['disagreements']), round(time.time() - t0),
          flush=True)
    out['seconds'] = round(time.time() - t0, 1)
    (HERE / 'check_gate.json').write_text(json.dumps(out, indent=1) + '\n')


if __name__ == '__main__':
    if len(sys.argv) > 1:
        main_extended(sys.argv[1])
    else:
        main()
