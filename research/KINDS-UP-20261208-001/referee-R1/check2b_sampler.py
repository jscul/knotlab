"""Item 2, provenance: the referee's own sampler, written from the instrument's three steps (uniform name; uniform size 3..10
and uniform names from the three-step ball; uniform word; shrink in random order), with the RNG draws in the order the
instrument states them, seeded 1000 + the stage's index in the registered order. If the stored rows came from the frozen
code on these seeds, the found sets of four names or more and their hit counts reproduce exactly.

Also runs the same sampler on the controls (J lower, founder fixture, bare 94 lower) to see whether the probe finds them.
Run from the repository root:
  prlimit --as=8589934592 -- .venv/bin/python -B research/KINDS-UP-20261208-001/referee-R1/check2b_sampler.py
"""
from collections import Counter
from pathlib import Path
import json
import random
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import reflib as R   # noqa: E402


def neighbours(knots):
    nb = {}
    for k in knots:
        for v in k:
            nb.setdefault(v, set()).update(set(k) - {v})
    return nb


def ball(nb, v, r):
    seen, front = {v}, {v}
    for _ in range(r):
        front = {u for x in front for u in nb[x]} - seen
        seen |= front
    return sorted(seen)


def probe_sets(knots, probes, seed, M=10, Rr=3, restrict=None):
    """restrict: optional predicate on names; when given, the start name and the probe's names are drawn only from
    names satisfying it (a referee extension used in item 4, not the registered sampler)."""
    B = R.Board(knots)
    nb = neighbours(knots)
    names = sorted(nb)
    if restrict is not None:
        names = [v for v in names if restrict(v)]
    rng = random.Random(seed)
    hits = Counter()
    for _ in range(probes):
        v = rng.choice(names)
        bl = ball(nb, v, Rr)
        if restrict is not None:
            bl = [u for u in bl if restrict(u)]
        if len(bl) < 3:
            # the registered code draws m before this test; with restrict the ball can be small, so skip without a draw
            if restrict is None:
                rng.randint(3, min(M, len(bl)))
            continue
        m = rng.randint(3, min(M, len(bl)))
        S = rng.sample(bl, m)
        word = {x: rng.randint(0, 1) for x in S}
        if B.sat(word):
            continue
        order = list(S)
        rng.shuffle(order)
        core = dict(word)
        for x in order:
            trial = {k: b for k, b in core.items() if k != x}
            if trial and not B.sat(trial):
                core = trial
        hits[frozenset(core)] += 1
    found = {}
    for S in hits:
        found[S] = R.read_set(B, sorted(S))
    B.close()
    return found, hits


def main():
    rows = json.loads((HERE.parent / 'implied_knots.json').read_text())
    specs = R.stage_specs()
    out = {}
    for idx in (12, 15, 24, 33):   # l94_closed_s15, l94_open_s16, A_c0.9_s0, A_c0.5_s1
        arm, name, spec = specs[idx]
        t0 = time.time()
        V, base, stage, _ = R.load_spec(spec)
        found, hits = probe_sets(stage, 20000, 1000 + idx)
        mine = {tuple(sorted(S)): (k['kind'], k['pairs'], hits[S]) for S, k in found.items() if k and k['size'] >= 4}
        theirs = {tuple(r['set']): (r['kind'], r['pairs'], r['hits']) for r in rows if r['stage'] == name}
        out[name] = {'index': idx, 'mine': len(mine), 'theirs': len(theirs), 'identical': mine == theirs,
                     'only_mine': len(set(mine) - set(theirs)), 'only_theirs': len(set(theirs) - set(mine)),
                     'hit_mismatch': sum(1 for s in set(mine) & set(theirs) if mine[s] != theirs[s]),
                     'seconds': round(time.time() - t0, 1)}
        print(name, out[name], flush=True)
    # controls under the same sampler
    j = json.loads((R.ROOT / 'artifacts/GROWN-RECURSION-20261205-001J/GROWN-RECURSION-20261205-001J-E001_unselected/donors/group-0.json').read_text())
    jk = [tuple(k) for k in j['attempts'][0]['record']['knots list']]
    found, hits = probe_sets(jk, 20000, 1)
    js = frozenset([0, 2, 6, 12, 13, 15, 20, 22])
    multi = Counter((k['size'], k['pairs'], k['kind']) for S, k in found.items() if k and k['size'] >= 4 and k['pairs'] >= 2)
    out['J_lower_sampler'] = {'J_set_found': js in found, 'J_set_hits': hits.get(js, 0),
                              'implied_knots_4_plus': sum(1 for k in found.values() if k and k['size'] >= 4),
                              'multi_pair_by_size_pairs_kind': sorted(([*k, c] for k, c in multi.items())),
                              'four_pair_sets': [sorted(S) for S, k in found.items() if k and k['pairs'] >= 4]}
    print('J', out['J_lower_sampler'], flush=True)
    V, base, _, _ = R.load_tape('research/MISSING-CELLS-20261208-001/tapes/l94_closed_s9.json', 0)
    found, hits = probe_sets(base, 20000, 2)
    s = frozenset([0, 2, 3, 5])
    out['bare_94_lower_sampler'] = {'0235_found': s in found, 'hits': hits.get(s, 0),
                                    'implied_knots_4_plus': sum(1 for k in found.values() if k and k['size'] >= 4),
                                    'by_size_pairs_kind': sorted([*k, c] for k, c in Counter((k['size'], k['pairs'], k['kind']) for k in found.values() if k and k['size'] >= 4).items())}
    print('bare lower', out['bare_94_lower_sampler'], flush=True)
    (HERE / 'check2b_sampler.json').write_text(json.dumps(out, indent=1, default=str) + '\n')


if __name__ == '__main__':
    main()
