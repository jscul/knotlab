"""Where does a fixed set's hidden information level off, and what drives the shrinking gains?

Part A1 (matched ages): the bits a fixed set of 16 names hides (the emergent-rate study's exact split by part size,
`EMERGENT-RATE-20261210-001/windows.py`) for sets starting at names 75 and 150, read at 150, 300, 600 and 1,200 names, so
that sets born at 75, 150 and 300 can be compared at the same ratio of age (read size over the starting name).
Part A2 (the writes at which words stop): for names 100 to 115 from 300 to 1,200 names (a2), and for names 150 to 165 from
600 to 1,200 names (a2b, a set holding about as many bits at 600 as names 100 to 115 at 300), every word the set takes at
the first read is followed to the last; the birth at which each stops being allowed is found by bisection on prefixes (one
solver, each knot guarded by its own literal). Every old write in between is listed with whether it holds a name of the
set, its oldest name, its bond distance from the set just before it, and how many of the set's words stop at it, so the
writes that stop words can be read against all old writes (base rates).
Run from the repository root:
  .venv/bin/python -B research/LEVEL-LOCAL-20261210-001/levels.py PART HISTORY.json.gz OUT.json     (PART: a1, a2 or a2b)
"""
from math import log2
from pathlib import Path
import gzip
import json
import sys
import time

from pysat.solvers import Solver

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'research/EMERGENT-RATE-20261210-001'))
import windows as WN   # noqa: E402

SIZES = (150, 300, 600, 1200)
A1_WINDOWS = {'from 75': list(range(75, 91)), 'from 150': list(range(150, 166))}
A2_SET = list(range(100, 116))


def part_a1(start, acc):
    out = {}
    for N in SIZES:
        kn, births = WN.prefix(start, acc, N)
        if kn is None:
            out[str(N)] = None
            continue
        names = {v for k in kn for v in k}
        r = {'births': births, 'names': len(names), 'windows': {}}
        for name, W in A1_WINDOWS.items():
            if not all(v in names for v in W):
                r['windows'][name] = None
                continue
            R = WN.words_on(kn, W)
            c = WN.closures(R, len(W))
            lr = log2(len(R))
            r['windows'][name] = {'words': int(len(R)), 'closure_sizes': c, 'three': log2(c[2]) - log2(c[3]),
                                  'four': log2(c[3]) - log2(c[4]), 'five': log2(c[4]) - log2(c[5]), 'wider': log2(c[5]) - lr,
                                  'total': len(W) - lr, 'knots_inside': sum(1 for k in kn if all(v in W for v in k))}
        out[str(N)] = r
    return out


def part_a2(start, acc, W, N0, N1, mid):
    """Follow every word W takes at the N0-name read to the N1-name read; the birth at which each stops being allowed is found
    by bisection on prefixes (one solver, each knot guarded by its own literal). The write at that birth is the write at
    which the word stops being allowed (a word's end needs many knots; the history's order books it at the last one).
    Also every old write from N0 to N1, with its bond distance from W just before it, and the same flags."""
    kn0, b0 = WN.prefix(start, acc, N0)
    kn1, b1 = WN.prefix(start, acc, N1)
    knm, bm = WN.prefix(start, acc, mid)
    if kn0 is None or kn1 is None or not all(v in {x for k in kn0 for x in k} for v in W):
        return None
    words = [int(w) for w in WN.words_on(kn0, W)]
    knots = start + acc[:b1]
    base = len(start)
    s = Solver(name='cadical153')
    sel = []
    top = max(v for k in knots for v in k) + 1
    for i, k in enumerate(knots):
        g = top + 1 + i                                  # guard literal (1-based variables: names are 1..top)
        sel.append(g)
        s.add_clause([v + 1 for v in k] + [-g]); s.add_clause([-(v + 1) for v in k] + [-g])

    def allowed(w, m):
        """Is word w on W allowed after the first m births (start knots always on)?"""
        ass = [g for g in sel[:base + m]] + [-g for g in sel[base + m:]]
        ass += [(v + 1) if (w >> j) & 1 else -(v + 1) for j, v in enumerate(W)]
        return s.solve(assumptions=ass)
    deaths = {}
    for w in words:
        if allowed(w, b1):
            continue
        L, R = b0, b1                                    # allowed at L, not at R
        while R - L > 1:
            mid_ = (L + R) // 2
            if allowed(w, mid_):
                L = mid_
            else:
                R = mid_
        deaths.setdefault(R, []).append(w)
    s.delete()
    seen = {v for k in start for v in k}
    adj = {}
    for k in start + acc[:b0]:
        for x in k:
            adj.setdefault(x, set()).update(y for y in k if y != x)
        seen |= set(k)
    old = []
    for i in range(b0 + 1, b1 + 1):
        k = acc[i - 1]
        fresh = any(v not in seen for v in k)
        if not fresh:
            d = {v: 0 for v in W}
            q = list(W)
            while q:                                     # breadth-first distance from W just before the write
                nq = []
                for u in q:
                    for x in adj.get(u, ()):
                        if x not in d:
                            d[x] = d[u] + 1; nq.append(x)
                q = nq
            old.append({'birth': i, 'half': 1 if i <= bm else 2, 'knot': list(k), 'holds_set_name': any(v in W for v in k),
                        'oldest_name': min(k), 'distance': min(d.get(v, 99) for v in k),
                        'words_removed': len(deaths.get(i, []))})
        elif deaths.get(i):
            old.append({'birth': i, 'fresh_removed': len(deaths[i])})
        seen |= set(k)
        for x in k:
            adj.setdefault(x, set()).update(y for y in k if y != x)
    return {'set': W, 'N0': N0, 'N1': N1, 'mid': mid, 'b0': b0, 'b_mid': bm, 'b1': b1, 'words_start': len(words),
            'words_mid': len(WN.words_on(knm, W)) if knm is not None else None,
            'words_end': len(words) - sum(len(ws) for ws in deaths.values()), 'old_writes': old}


def main():
    part, hp, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    h = json.loads(gzip.open(hp).read())
    start = [tuple(sorted(k)) for k in h['start']]
    acc = [tuple(sorted(k)) for k in h['accepted']]
    t0 = time.time()
    rec = {'arm': h['arm'], 'seed': h['seed'], 'part': part}
    if part == 'a1':
        rec['result'] = part_a1(start, acc)
    elif part == 'a2':                                   # names 100 to 115 from 300 to 1,200 names
        rec['result'] = part_a2(start, acc, A2_SET, 300, 1200, 600)
    else:                                                # names 150 to 165 from 600 to 1,200 (matched starting bits)
        rec['result'] = part_a2(start, acc, list(range(150, 166)), 600, 1200, 848)
    rec['seconds'] = round(time.time() - t0, 1)
    Path(outp).write_text(json.dumps(rec) + '\n')
    print(part, h['arm'], h['seed'], rec['seconds'], flush=True)


if __name__ == '__main__':
    main()
