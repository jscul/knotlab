"""The 219 native five-name parity sets: their signed class and the birth that completes each one.

The sets are the pinned-parity census's held-by-the-whole sets at name 200 (pins on names 0 to 99), as the closure study
lists them (`STOCK-CLOSURE-20261209-001/out/<i>.json`: history, set, pin). For each set, on its history's stage at read 200:
- its signed class: which of eq_same, eq_opp, neq (with which pair as (a, b)) gives exactly its allowed words;
- its completing birth: the least number of accepted births after the start whose stage reads exactly these allowed words on
  the set (missing words only grow along a history, so a binary search finds it), with the names present then.
Run from the repository root:
  .venv/bin/python -B research/FIVE-LEAST-20261209-001/native.py OUT.json
"""
from itertools import combinations, product
from pathlib import Path
import gzip
import json
import sys

from pysat.solvers import Cadical195

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import kind_sat as KS   # noqa: E402

H = {f'A_s{s}': f'research/ONE-HISTORY-DEPTH-20261207-001/histories/A_s{s}_b3000.json.gz' for s in (0, 2, 6, 8, 9, 10, 15, 16)}
H.update({f'W_s{s}': f'research/SELF-LAYER-LAW-20261208-001/histories/W0.5_c0.9_s{s}_b1600.json.gz' for s in (1, 3, 4, 6, 7, 8, 9, 10)})


def history(name):
    h = json.loads(gzip.decompress((ROOT / H[name]).read_bytes()))
    start = [tuple(sorted(k)) for k in h['start']]
    acc = [tuple(sorted(k)) for k in h['accepted']]
    return start, acc


def allowed(knots, S):
    s = Cadical195()
    for t in knots:
        s.add_clause([v + 1 for v in t]); s.add_clause([-(v + 1) for v in t])
    out = sorted(''.join(map(str, w)) for w in product((0, 1), repeat=len(S))
                 if s.solve(assumptions=[(v + 1) if b else -(v + 1) for v, b in zip(S, w)]))
    s.delete()
    return out


def classify(words, S):
    """Every (class, a, b) whose rule, with x, y, z the other three names, gives exactly these allowed words."""
    out = []
    for a, b in ((p, q) for p in S for q in S if p != q):
        rest = [v for v in S if v not in (a, b)]
        order = [a, b] + rest
        pos = [S.index(v) for v in order]
        w2 = sorted(''.join(w[p] for p in pos) for w in words)
        for cls in ('eq_same', 'eq_opp', 'neq'):
            if w2 == sorted(KS.allowed_words(cls)) and not (cls != 'neq' and a > b):
                out.append([cls, a, b])
    return out


def main():
    recs = [json.loads(p.read_text()) for p in sorted((ROOT / 'research/STOCK-CLOSURE-20261209-001/out').glob('*.json'),
                                                       key=lambda p: int(p.stem))]
    cache = {}
    out = []
    for r in recs:
        hn = r['history']; S = list(r['set'])
        if hn not in cache:
            start, acc = history(hn)
            cut = next(i for i, k in enumerate(acc) if max(k) >= 200)
            cache[hn] = (start, acc, cut)
        start, acc, cut = cache[hn]
        final = allowed(start + acc[:cut], S)
        lo, hi = 0, cut
        while lo < hi:
            mid = (lo + hi) // 2
            if allowed(start + acc[:mid], S) == final:
                hi = mid
            else:
                lo = mid + 1
        names_then = max(max(k) for k in start + acc[:lo]) + 1
        out.append({'index': r['index'], 'history': hn, 'law': 'A' if hn.startswith('A') else 'walk', 'set': S,
                    'pin': r['pin'], 'missing': 32 - len(final), 'classes': classify(final, S),
                    'completing_birth': lo, 'names_then': names_then, 'births_to_read_200': cut})
        print(out[-1], flush=True)
    Path(sys.argv[1]).write_text(json.dumps(out, indent=1) + '\n')


if __name__ == '__main__':
    main()
