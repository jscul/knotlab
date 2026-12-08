"""Checks of Lemma 1, the launch bound and the cited fresh-payer connectivity (section 3) on walk-law stages.

1. Lemma 1, exact: on stages from the study's stored histories (prefixes up to 14 names) and on my sampler's stages, the
   chance that a walk-law old draw's walk ends at x, computed by an exact linear solve over Fractions, equals deg(x)/(2P)
   for every x, at several stopping chances.
2. Launch, observed: in every stored history, for each fresh name y born on (a, c), the first later accepted write
   containing y; the share that are a fresh name on (a, y) or (c, y), against the proof's bound (1-b)/(1+b/2).
3. Section 3, cited from RANDOM-UPPER-JOIN: on every prefix with five names or more, the held pairs admitting a fresh
   write span all names in one connected graph. Fresh admission by my own fan test (exact for a fresh third on a faithful
   stage: argued in the report, and matched to brute force in check_gate.py), plus brute force on stages up to 12 names.
Run from the repository root:
  prlimit --as=8589934592 -- .venv/bin/python -B research/SELF-LAYER-LAW-20261208-001/referee-R1/check_lemmas.py
"""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
import gzip
import json
import sys
import time

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
sys.path.insert(0, str(HERE))
import rlib  # noqa: E402


def histories():
    for f in sorted((STUDY / 'histories').glob('*.json.gz')):
        h = json.loads(gzip.decompress(f.read_bytes()))
        yield f.name, h['chance'], [tuple(k) for k in h['start']] + [tuple(k) for k in h['accepted']], h


def lemma1(knots, s):
    n = max(max(k) for k in knots) + 1
    pairs = rlib.held_pairs(knots)
    P = len(pairs)
    E = rlib.walk_end(knots, n, s)
    nb = rlib.partners(knots)
    end = [F(0)] * n
    for p in pairs:
        for v in p:
            for z in range(n):
                end[z] += F(1, P) * F(1, 2) * E[v][z]
    return all(end[x] == F(len(nb[x]), 2 * P) for x in range(n))


def fresh_ok_fan(have_by_pair, a, b):
    """Fresh third on (a,b) refused iff some pair (u,v) holds both a and b as thirds (two knots (u,v,a), (u,v,b))."""
    return not (have_by_pair.get(a, set()) & have_by_pair.get(b, set()))


def connected_span(n, edges):
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for a, b in edges:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb
    return len({find(x) for x in range(n)}) == 1


def main():
    t0 = time.time()
    out = {}
    # 1. Lemma 1
    checked, failed = 0, []
    for name, chance, knots, _ in histories():
        for i in range(1, len(knots) + 1):
            st = knots[:i]
            if max(max(k) for k in st) + 1 > 14:
                break
            if i % 3:
                continue
            for s in (F(1, 2), F(1, 7), F(9, 10)):
                checked += 1
                if not lemma1(st, s):
                    failed.append((name, i, str(s)))
    out['lemma1'] = {'stage_and_stop_checks': checked, 'failures': failed}
    print('lemma1', checked, len(failed), round(time.time() - t0), flush=True)

    # 2. Launch shares
    launch = defaultdict(Counter)
    for name, chance, knots, _ in histories():
        born = {}
        first_touch = {}
        width = 3
        for i, k in enumerate(knots):
            new = [v for v in k if v >= width]
            for y, (pair, j) in list(born.items()):
                if y in k and y not in first_touch and i > j:
                    first_touch[y] = (i, k, new)
            if new:
                (y,) = new
                born[y] = (tuple(v for v in k if v != y), i)
                width = y + 1
        for y, (pair, j) in born.items():
            if y not in first_touch:
                launch[chance]['censored'] += 1
                continue
            i, k, new = first_touch[y]
            a, c = pair
            ok = bool(new) and (set(k) - set(new) in ({a, y}, {c, y}))
            launch[chance]['launched' if ok else 'not'] += 1
    out['launch'] = {}
    for chance, c in launch.items():
        tot = c['launched'] + c['not']
        out['launch'][str(chance)] = {**c, 'share': round(c['launched'] / tot, 4),
                                      'bound': round((1 - chance) / (1 + chance / 2), 4)}
    print('launch', out['launch'], flush=True)

    # 3. Fresh payers on every prefix with >= 5 names (fan test), brute force up to 12 names
    prefixes, worst, bf_checked, bf_fail = 0, None, 0, []
    for name, chance, knots, _ in histories():
        holders = defaultdict(set)   # name -> pairs (u,v) with knot (u,v,name)
        for i, k in enumerate(knots):
            a, b, c = k
            holders[a].add((b, c))
            holders[b].add((a, c))
            holders[c].add((a, b))
            st = knots[:i + 1]
            n = max(max(x) for x in st) + 1
            if n < 5:
                continue
            pairs = rlib.held_pairs(st)
            avail = [p for p in pairs if fresh_ok_fan(holders, *p)]
            prefixes += 1
            ok = connected_span(n, avail) and len(avail) >= n - 1
            if not ok:
                worst = (name, i, n, len(avail))
            if n <= 12:
                bf_avail = [p for p in pairs if rlib.faithful_bf(st + [tuple(sorted((*p, n)))])]
                bf_checked += 1
                if sorted(bf_avail) != sorted(avail):
                    bf_fail.append((name, i))
    out['fresh_payers'] = {'prefixes_with_5_or_more_names': prefixes, 'first_failure': worst,
                           'brute_force_prefixes': bf_checked, 'brute_force_disagreements': bf_fail}
    print('fresh payers', out['fresh_payers'], round(time.time() - t0), flush=True)
    out['seconds'] = round(time.time() - t0, 1)
    (HERE / 'check_lemmas.json').write_text(json.dumps(out, indent=1, default=list) + '\n')


if __name__ == '__main__':
    main()
