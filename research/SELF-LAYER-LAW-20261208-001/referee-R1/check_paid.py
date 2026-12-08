"""Part of the paid obligations on a walk-law exterior that grows between the pattern's writes (not computed by the study).

On the study's control exterior (seed 1, b = 9/10, 300 births, launch (11, 104)) plant the depth-three pattern; between
consecutive pattern writes add EXTRA exterior writes drawn by my own implementation of the walk law on the whole stage,
keeping only draws that do not touch the pattern's names (the protected attempt's success event) and that my
faithfulness check admits. Then on the final whole stage check, with my own SAT code:
  1. before the last write every word on the twelve archived axes has a state (4,096);
  2. after it exactly the archived lost word and its complement are missing;
  3. removing any one of the eight archived cause knots from the final stage brings the lost word back;
  4. removing either parent closing (upper births 10 and 20) brings it back.
Also every pattern write admitted by my check on the interleaved stage. Run with and without interleaving.
Run from the repository root (four threads):
  prlimit --as=8589934592 -- .venv/bin/python -B research/SELF-LAYER-LAW-20261208-001/referee-R1/check_paid.py
"""
from collections import defaultdict
from itertools import combinations
from pathlib import Path
import json
import random
import sys
import time

from pysat.solvers import Solver

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rlib  # noqa: E402
from check_planted import build_pattern, load_history  # noqa: E402

B, S = 0.9, 0.5


def sat_with(knots, pins):
    s = Solver(name='m22')
    for a, b, c in knots:
        s.add_clause([a + 1, b + 1, c + 1])
        s.add_clause([-(a + 1), -(b + 1), -(c + 1)])
    try:
        return s.solve(assumptions=pins)
    finally:
        s.delete()


def words_present(knots, axes):
    s = Solver(name='m22')
    for a, b, c in knots:
        s.add_clause([a + 1, b + 1, c + 1])
        s.add_clause([-(a + 1), -(b + 1), -(c + 1)])
    missing = []
    try:
        for m in range(1 << len(axes)):
            bits = [(m >> (len(axes) - 1 - i)) & 1 for i in range(len(axes))]
            if not s.solve(assumptions=[(v + 1) if bit else -(v + 1) for v, bit in zip(axes, bits)]):
                missing.append(''.join(map(str, bits)))
    finally:
        s.delete()
    return missing


def pins_of(axes, word):
    return [(v + 1) if c == '1' else -(v + 1) for v, c in zip(axes, word)]


def exterior_write(stage, n, D, faith, states, rng, tries=4000):
    """One walk-law draw at a time on the whole stage until one not touching D is admitted by my check."""
    pairs = rlib.held_pairs(stage)
    nb = rlib.partners(stage)
    have = set(stage)
    holders = defaultdict(set)
    for u, v, w in stage:
        holders[u].add((v, w)); holders[v].add((u, w)); holders[w].add((u, v))
    for _ in range(tries):
        p = rng.choice(pairs)
        if rng.random() < B:
            v = rng.choice(p)
            while True:
                v = rng.choice(sorted(nb[v]))
                if rng.random() < S:
                    break
            z = v
        else:
            z = n
        t = tuple(sorted((*p, z)))
        if z in p or t in have or set(t) & D:
            continue
        if z == n:
            if holders[p[0]] & holders[p[1]]:
                continue
            ok, st, _ = faith.check(stage + [t], n + 1, states=states, want_states=True)
            assert ok  # the fan test is exact for a fresh third on a faithful stage
            return t, n + 1, st
        ok, st, _ = faith.check(stage + [t], n, states=states, want_states=True)
        if ok:
            return t, n, st
    return None, n, states


def run(extra, seed):
    rng = random.Random(seed)
    faith = rlib.Faith(seed=seed, start_states=200)
    d, seq, upper, _, _ = build_pattern('depth3.json')
    stage = [tuple(sorted(k)) for k in load_history('W0.5_c0.9_s1_b1600.json.gz', 300)]
    n = max(max(k) for k in stage) + 1
    a, c = 11, 104
    y, z = n, n + 1
    stage += [tuple(sorted((a, c, y))), tuple(sorted((a, y, z)))]
    n += 2
    ok, states, _ = faith.check(stage, n, want_states=True)
    assert ok
    names = {4: y, 33: z}
    D = {y, z}
    where = {}
    ext_added, not_admitted = 0, []
    for idx, k in enumerate(seq + upper):
        for _ in range(extra):
            t, n, states = exterior_write(stage, n, D, faith, states, rng)
            if t is not None:
                stage.append(t)
                ext_added += 1
        for v in k:
            if v not in names:
                names[v] = n
                n += 1
        t = tuple(sorted(names[v] for v in k))
        ok, states, _ = faith.check(stage + [t], n, states=states, want_states=True)
        if not ok:
            not_admitted.append(idx)
        where[idx] = len(stage)
        stage.append(t)
        D.update(t)
    axes = [names[v] for v in d['axes']]
    lost = d['lost_words']
    last = where[len(seq) + 21]
    before = stage[:last] + stage[last + 1:]   # the stage without the last pattern write (exterior writes kept)
    miss_before = words_present(before, axes)
    miss_after = words_present(stage, axes)
    causes = [tuple(sorted(names[v] for v in d['lower'][i])) for i in d['cause_indices']]
    cause_returns = [sat_with([k for k in stage if k != ck], pins_of(axes, lost[0])) for ck in causes]
    parents = [stage[where[len(seq) + i]] for i in (9, 19)]
    parent_returns = [sat_with([k for k in stage if k != pk], pins_of(axes, lost[0])) for pk in parents]
    return {'extra_per_write': extra, 'exterior_writes_added': ext_added, 'final_names': n, 'final_knots': len(stage),
            'pattern_writes_not_admitted': not_admitted, 'missing_before_last': miss_before,
            'missing_after_last': miss_after, 'archived_lost_words': lost,
            'cause_knots_present': all(ck in stage for ck in causes), 'cause_returns': cause_returns,
            'parent_returns': parent_returns}


def main():
    t0 = time.time()
    out = {}
    for extra, seed in ((0, 1), (1, 2)):
        out[f'extra_{extra}'] = run(extra, seed)
        print(out[f'extra_{extra}'], round(time.time() - t0), flush=True)
    out['seconds'] = round(time.time() - t0, 1)
    (HERE / 'check_paid.json').write_text(json.dumps(out, indent=1, default=list) + '\n')


if __name__ == '__main__':
    main()
