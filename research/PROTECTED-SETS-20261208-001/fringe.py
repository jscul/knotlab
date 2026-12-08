"""Protected sets on one history: sets of names tied to the rest through two names only, under the walk law and law A.

A *protected set* of a stage is a set C of names, not the largest part, that is a part of what remains when the two names
of one held pair are removed, so every knot touching C has its other names in C or in that pair (the shape the walk-law
theorem attaches at a fresh pair). Each distinct C is counted once, with its size and its old writes within (knots wholly
inside C and its pair, touching C, written with no new name). The stage is read when name W is first born (W = 250 and
500): every knot before that birth. No reader is used.
Run from the repository root:
  .venv/bin/python -B research/PROTECTED-SETS-20261208-001/fringe.py OUT.json HISTORY.json.gz [...]
"""
from collections import deque
from itertools import combinations
from pathlib import Path
import gzip
import json
import sys

WIDTHS = (250, 500)


def stage_at(h, W):
    knots = [tuple(sorted(k)) for k in h['start']] + [tuple(k) for k in h['accepted']]
    out, old, seen = [], [], set()
    for k in knots:
        if max(k) >= W:
            return out, old
        new = [v for v in k if v not in seen]
        out.append(k)
        old.append(bool(seen) and not new)
        seen.update(k)
    return None, None


def protected_sets(knots, old):
    nb = {}
    for k in knots:
        for a in k:
            nb.setdefault(a, set()).update(v for v in k if v != a)
    sets = {}
    for y, z in sorted({p for k in knots for p in combinations(k, 2)}):
        seen, comps = {y, z}, []
        for s in sorted(nb):
            if s in seen:
                continue
            comp, q = [], deque([s])
            seen.add(s)
            while q:
                v = q.popleft()
                comp.append(v)
                for w in nb[v]:
                    if w not in seen:
                        seen.add(w)
                        q.append(w)
            comps.append(comp)
        if len(comps) < 2:
            continue
        comps.sort(key=len)
        for c in comps[:-1]:
            sets.setdefault(frozenset(c), (y, z))
    rows = []
    for c, (y, z) in sets.items():
        inside = c | {y, z}
        rows.append({'size': len(c), 'pair': [y, z],
                     'old_within': sum(1 for k, o in zip(knots, old) if o and set(k) <= inside and set(k) & c)})
    return rows


def summary(knots, old, rows):
    bins = {'1': (1, 1), '2-3': (2, 3), '4-7': (4, 7), '8+': (8, 10 ** 9)}
    out = {'knots': len(knots), 'old_writes': sum(old), 'sets': len(rows),
           'largest': max((r['size'] for r in rows), default=0)}
    for name, (lo, hi) in bins.items():
        sel = [r for r in rows if lo <= r['size'] <= hi]
        out[f'size_{name}'] = len(sel)
        out[f'size_{name}_old2'] = sum(1 for r in sel if r['old_within'] >= 2)
    return out


def main():
    out_path, paths = sys.argv[1], sys.argv[2:]
    res = []
    for p in paths:
        h = json.loads(gzip.decompress(Path(p).read_bytes()))
        rec = {'history': Path(p).name, 'law': h.get('law', 'A'), 'chance': h['chance'], 'stop': h.get('stop'),
               'seed': h['seed'], 'stalled': h['stalled_after_births'] is not None}
        for W in WIDTHS:
            knots, old = stage_at(h, W)
            if knots is None:
                rec[f'W{W}'] = None
                continue
            rows = protected_sets(knots, old)
            rec[f'W{W}'] = summary(knots, old, rows)
            rec[f'W{W}_largest_sets'] = sorted(rows, key=lambda r: -r['size'])[:5]
        res.append(rec)
        print(rec['history'], {W: rec[f'W{W}'] and {k: rec[f'W{W}'][k] for k in ('knots', 'sets', 'largest', 'size_8+_old2')}
                               for W in WIDTHS}, flush=True)
    Path(out_path).write_text(json.dumps(res, indent=1) + '\n')


if __name__ == '__main__':
    main()
