"""Referee R1: replay plants of PARITY-ATTACH with my own checks.

For each plant: rebuild the exterior from the stored history (start + first B accepted births), launch y on the pair of
the last fresh birth and z on (a, y), map the pattern (the study's order file), and for every pattern write compute
  - the gate: growth.faithful on the whole stage with the write (the archived exact reader, a different code path from
    the study's bad_fan / fresh shortcut / word scan);
  - pays: a held pair of the whole stage inside the write (not holding its fresh name);
  - the route (old writes): a name of a paid pair reaches the third by partners whose inner names are pattern names;
  - the raw draw chance under the law, by my own formula (walk end by a linear solve, not by iteration).
After the plant: my own faithfulness scan of the whole final stage, and my own forced exclusive-ors (SAT affine hull).
Usage: .venv/bin/python -B ref_plant.py PLANT_NAME [...]   (names as in out/plant/<name>.json)
"""
from collections import deque
from itertools import combinations
from pathlib import Path
import gzip
import json
import math
import sys
import time

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
ROOT = STUDY.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / 'experiments/REUSE-GROWN-20261203-001/REUSE-GROWN-20261203-001-E001_free_births'))
import growth   # noqa: E402  (only growth.faithful is used)
from ref_core import Big, walk_end   # noqa: E402

B, S = 0.9, 0.5


def partners(knots):
    nb = {}
    for k in knots:
        for v in k:
            nb.setdefault(v, set()).update(set(k) - {v})
    return nb


def held_pairs(knots):
    return {p for k in knots for p in combinations(k, 2)}


def draw_chance(knots, t, law, fresh_name):
    """Raw chance that the next draw is t (sorted)."""
    held = held_pairs(knots)
    P = len(held)
    n = len({v for k in knots for v in k})
    nb = partners(knots)
    tot = 0.0
    for p in combinations(t, 2):
        if p not in held:
            continue
        third = next(v for v in t if v not in p)
        if third == fresh_name:
            tot += (1 - B) / P
        elif law == 'A':
            tot += B / n / P
        else:
            e0 = walk_end(nb, p[0], S).get(third, 0.0)
            e1 = walk_end(nb, p[1], S).get(third, 0.0)
            tot += B * 0.5 * (e0 + e1) / P
    return tot


def route(nb, pair, third, D):
    seen = set(pair); dq = deque(pair)
    while dq:
        v = dq.popleft()
        for w in nb.get(v, ()):
            if w == third:
                return True
            if w in D and w not in seen:
                seen.add(w); dq.append(w)
    return False


def replay(name):
    their = json.loads((STUDY / f'out/plant/{name}.json').read_text())
    parts = name.split('_')
    form = '_'.join(parts[:2]); y0, z0 = int(parts[2]), int(parts[3]); law = parts[4]; seed = int(parts[5][1:]); births = int(parts[6][1:])
    order = json.loads((STUDY / f'out/plant/order_{form}_{y0}_{z0}.json').read_text())
    assert order['entrance'] == [y0, z0]
    path = (ROOT / f'research/SELF-LAYER-LAW-20261208-001/histories/W0.5_c0.9_s{seed}_b1600.json.gz') if law == 'walk' else \
        (ROOT / f'research/ONE-HISTORY-DEPTH-20261207-001/histories/A_s{seed}_b3000.json.gz')
    h = json.loads(gzip.decompress(path.read_bytes()))
    ext = [tuple(sorted(k)) for k in h['start']] + [tuple(sorted(k)) for k in h['accepted'][:births]]
    names = set()
    last_fresh = None
    for k in ext:
        if names and any(v not in names for v in k):
            last_fresh = k
        names |= set(k)
    n = len(names)
    assert names == set(range(n))
    a, c = sorted(last_fresh)[:2]
    y, z = n, n + 1
    stage = list(ext)
    launch_ok = []
    for t in [(a, c, y), tuple(sorted((a, y, z)))]:
        launch_ok.append(growth.faithful(stage + [t]))
        stage.append(t)
    # exterior incidence at (y, z): no pair of other names knotted with both
    ks = set(stage)
    inc_bad = [(i, j) for (i, j) in combinations(sorted({v for k in stage for v in k} - {y, z}), 2)
               if tuple(sorted((i, j, y))) in ks and tuple(sorted((i, j, z))) in ks] if len(stage) < 2000 else None
    mp = {y0: y, z0: z}
    D = {y, z}
    log = []
    logp = 0.0
    nxt = n + 2
    for k in order['order']:
        fresh = [v for v in k if v not in mp]
        assert len(fresh) <= 1
        fname = None
        for v in fresh:
            mp[v] = nxt; fname = nxt; nxt += 1
        t = tuple(sorted(mp[v] for v in k))
        held = held_pairs(stage)
        pays = [p for p in combinations(t, 2) if p in held and fname not in p]
        nb = partners(stage)
        rt = None if fname is not None else any(route(nb, p, next(v for v in t if v not in p), D) for p in pays)
        pr = draw_chance(stage, t, law, fname)
        gate = growth.faithful(stage + [t])
        logp += math.log10(pr) if pr > 0 else -math.inf
        log.append({'knot': list(t), 'fresh': fname is not None, 'pays': bool(pays), 'route': rt, 'gate': gate, 'p': pr})
        stage.append(t)
        D |= set(t)
    image = sorted(mp[v] for v in (0, 1, 2, 3))
    t0 = time.time()
    bg = Big(stage, seed=7)
    fa, why = bg.faithful()
    forced = bg.forced_xors()
    bg.close()
    secs = round(time.time() - t0, 1)
    # comparison with the study's record
    same_knots = [r['knot'] for r in log] == [r_['knot'] for r_ in their['log']]
    maxrel = max(abs(r['p'] - r_['draw_prob']) / r_['draw_prob'] for r, r_ in zip(log, their['log']))
    res = {'plant': name, 'law': law, 'seed': seed, 'births': births, 'names_ext': n, 'launch': (a, c, y, z), 'launch_gate': launch_ok,
           'exterior_incidence_bad': inc_bad, 'writes': len(log), 'all_gate': all(r['gate'] for r in log),
           'all_pay': all(r['pays'] for r in log), 'routes': all(r['route'] for r in log if r['route'] is not None),
           'old_writes': sum(not r['fresh'] for r in log), 'final_faithful_own': fa, 'forced_own': [list(f) for f in forced],
           'image': image, 'exactly_class': [list(f) for f in forced] == [image], 'log10_bound_own': logp,
           'log10_bound_theirs': their['log10_chance_lower_bound'], 'same_knots_as_theirs': same_knots,
           'max_rel_diff_draw_prob': maxrel, 'theirs_forced': their['forced_parities'], 'own_scan_seconds': secs,
           'xor_calls': bg.xor_calls, 'log': log}
    return res


def main():
    out = []
    for name in sys.argv[1:]:
        t0 = time.time()
        r = replay(name)
        out.append(r)
        print(name, {k: r[k] for k in ('names_ext', 'launch_gate', 'exterior_incidence_bad', 'all_gate', 'all_pay', 'routes',
                                       'old_writes', 'final_faithful_own', 'forced_own', 'exactly_class', 'log10_bound_own',
                                       'log10_bound_theirs', 'same_knots_as_theirs', 'max_rel_diff_draw_prob')},
              round(time.time() - t0, 1), 's', flush=True)
    (HERE / 'plants_ref.json').write_text(json.dumps(out, indent=1) + '\n')


if __name__ == '__main__':
    main()
