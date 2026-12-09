"""The least closed stage behind each native five-name parity set, and whether it attaches.

For a set S (five names) on its stage P (the history at name 200), with its eight missing words:
  - core: a deletion-minimal set of knots of P on which S still misses all eight words. Knots are dropped one at a time in a
    fixed order (forward: P's order; reverse: the opposite), keeping a knot only when dropping it restores a word;
  - closure: the core plus every knot of P whose three names the core already constrains (on a faithful P those are written
    knots, and adding them changes no state). The closed stage is faithful and still holds S's fact with every part free
    (asserted with the archived reader and the kinds tool);
  - recorded: core and closed sizes (knots, names), and, on a seeded sample of the sets, whether the closed stage is
    attachable: up to 10 of its held pairs, in a seeded order, are tried with the parity-attachment study's search, stopping
    at the first that attaches.
Run from the repository root:
  .venv/bin/python -B research/STOCK-CLOSURE-20261209-001/closure.py OUT [--attach-sample 30] [--seed 1]
"""
from collections import Counter
from itertools import combinations, product
from pathlib import Path
import argparse
import gzip
import json
import random
import sys
import time

from pysat.solvers import Cadical195

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'research/PARITY-ATTACH-20261209-001'))
import attach as AT   # noqa: E402
growth = AT.growth
H = {**{f'A_s{s}': f'research/ONE-HISTORY-DEPTH-20261207-001/histories/A_s{s}_b3000.json.gz' for s in (0, 2, 6, 8, 9, 10, 15, 16)},
     **{f'W_s{s}': f'research/SELF-LAYER-LAW-20261208-001/histories/W0.5_c0.9_s{s}_b1600.json.gz' for s in (1, 3, 4, 6, 7, 8, 9, 10)}}


def lit(v, b):
    return (v + 1) if b else -(v + 1)


def stage_at(h, read=200):
    d = json.loads(gzip.decompress((ROOT / H[h]).read_bytes()))
    kn = [tuple(sorted(k)) for k in d['start']] + [tuple(sorted(k)) for k in d['accepted']]
    cut = next(i for i, k in enumerate(kn) if max(k) >= read)
    return kn[:cut]


class Sel:
    """One solver with a selector per knot, so any subset is a set of assumptions."""
    def __init__(self, knots):
        self.k = knots; self.top = max(v for t in knots for v in t) + 2
        self.sel = [self.top + i for i in range(len(knots))]
        self.s = Cadical195()
        for t, x in zip(knots, self.sel):
            self.s.add_clause([-x] + [v + 1 for v in t]); self.s.add_clause([-x] + [-(v + 1) for v in t])

    def has(self, on, word, S):
        return self.s.solve(assumptions=[self.sel[i] for i in on] + [lit(v, int(b)) for v, b in zip(S, word)])


def core(P, S, miss, order):
    sel = Sel(P); on = set(range(len(P)))
    for i in order:
        on.discard(i)
        if any(sel.has(on, w, S) for w in miss):
            on.add(i)
    sel.s.delete()
    return sorted(on)


def words(knots, S):
    s = Cadical195()
    for t in knots:
        s.add_clause([v + 1 for v in t]); s.add_clause([-(v + 1) for v in t])
    out = [''.join(map(str, w)) for w in product((0, 1), repeat=len(S)) if not s.solve(assumptions=[lit(v, b) for v, b in zip(S, w)])]
    s.delete()
    return out


def closure(P, C):
    """Add every knot of P whose triple the core constrains."""
    s = Cadical195()
    for t in C:
        s.add_clause([v + 1 for v in t]); s.add_clause([-(v + 1) for v in t])
    names = {v for t in C for v in t}
    add = [t for t in P if t not in C and set(t) <= names and
           any(not s.solve(assumptions=[lit(v, b) for v, b in zip(t, w)]) for w in ((0, 0, 0), (1, 1, 1)))]
    s.delete()
    return sorted(set(C) | set(add))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('--attach-sample', type=int, default=30); ap.add_argument('--seed', type=int, default=1)
    a = ap.parse_args()
    t0 = time.time()
    sets = json.loads((ROOT / 'research/PINNED-PARITY-20261209-001/referee-R1/check1_sets_all.json').read_text())
    pick = set(random.Random(a.seed).sample(range(len(sets)), min(a.attach_sample, len(sets))))
    stages = {}; rows = []
    for idx, r in enumerate(sets):
        h, S, miss = r['history'], r['set'], r['missing']
        if h not in stages:
            stages[h] = stage_at(h)
        P = stages[h]
        rec = {'history': h, 'set': S, 'pin': r['pin']}
        for name, order in (('forward', list(range(len(P)))), ('reverse', list(range(len(P)))[::-1])):
            C = [P[i] for i in core(P, S, miss, order)]
            CL = closure(P, C)
            assert sorted(words(CL, S)) == sorted(miss), 'closed stage lost the fact'
            assert all(not words(CL, [v for v in S if v != u]) for u in S), 'a part constrained on the closed stage'
            fa = growth.faithful(CL)
            rec[name] = {'core_knots': len(C), 'core_names': len({v for t in C for v in t}), 'closed_knots': len(CL),
                         'closed_names': len({v for t in CL for v in t}), 'closed_faithful': fa, 'closed': [list(t) for t in CL]}
        best = min(('forward', 'reverse'), key=lambda n: (rec[n]['closed_names'], rec[n]['closed_knots']))
        rec['least'] = best
        if idx in pick:
            CL = [tuple(t) for t in rec[best]['closed']]
            names = sorted({v for t in CL for v in t})
            held = [(y, z) for y, z in combinations(names, 2) if any(y in t and z in t for t in CL)]
            tries = random.Random(a.seed + idx).sample(held, min(10, len(held)))
            att, tried = [], []
            for y, z in tries:
                tried.append([y, z])
                if AT.orders(CL, y, z):
                    att.append([y, z]); break
            rec['attachable_pairs'] = att; rec['tried_pairs'] = tried; rec['held_pairs'] = len(held)
        rows.append(rec)
        print(idx, h, S, {n: (rec[n]['closed_names'], rec[n]['closed_knots'], rec[n]['closed_faithful']) for n in ('forward', 'reverse')},
              'attach' if idx in pick else '', len(rec.get('attachable_pairs', [])) if idx in pick else '', flush=True)
    least = [r[r['least']]['closed_names'] for r in rows]
    summary = {'sets': len(rows), 'least_closed_names': dict(sorted(Counter(least).items())),
               'closed_on_14_or_fewer': sum(n <= 14 for n in least), 'closed_on_16_or_fewer': sum(n <= 16 for n in least),
               'all_closed_faithful': all(r[n]['closed_faithful'] for r in rows for n in ('forward', 'reverse')),
               'sampled': len(pick), 'sampled_attachable_on_some_pair': sum(bool(r.get('attachable_pairs')) for r in rows if 'attachable_pairs' in r),
               'seconds': round(time.time() - t0, 1)}
    Path(a.out).write_text(json.dumps({'summary': summary, 'rows': rows}, indent=1) + '\n')
    print(summary)


if __name__ == '__main__':
    main()
