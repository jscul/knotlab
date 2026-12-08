"""Do a survivor's two parts build on each other? An ancestry count over the exact search's survivors.

For each survivor and free name, the operands' candidate parts are earlier closes holding them; the parts are counted
separable when some pair of them, one per operand, has neither operand in the other's upper ancestry (names reached
through birth pairs) and no shared upper-born ancestor. A rough count, not a condition: D (separate.py) is the exact test.
Run from the repository root: .venv/bin/python -B research/WEAVE-PAID-SEARCH-20261208-001/ancestry.py exact
"""
import json, glob, sys
from collections import Counter
N = 60
tally = Counter(); ex = []
for path in sorted(glob.glob(str(__import__('pathlib').Path(__file__).resolve().parent / sys.argv[1] / 'log_s*_b*_w*.txt'))):
    for line in open(path):
        if not line.startswith('{"SURVIVOR"'): continue
        d = json.loads(line); seq = [tuple(k) for k in d['continuation']]; t = tuple(d['close'])
        born, closes = {}, []
        for k in seq:
            z = max(k)
            if z >= N and z not in born: born[z] = tuple(v for v in k if v != z)
            else: closes.append(k)
        def anc(v, acc=None):
            acc = set() if acc is None else acc
            if v in acc: return acc
            acc.add(v)
            if v in born:
                for u in born[v]: anc(u, acc)
            return acc
        for f in d['free']:
            p, q = [v for v in t if v != f]
            ok = False
            for kp in closes:
                if p not in kp: continue
                for kq in closes:
                    if q not in kq or kq == kp: continue
                    ap = set().union(*[anc(v) for v in kp if v != p]); aq = set().union(*[anc(v) for v in kq if v != q])
                    if q not in ap and p not in aq and not (ap & aq & set(range(N, 200))):
                        ok = True
            tally['separable' if ok else 'entangled'] += 1
            if ok and len(ex) < 3: ex.append((path, seq, t, f))
print(tally)
for e in ex: print(e)
