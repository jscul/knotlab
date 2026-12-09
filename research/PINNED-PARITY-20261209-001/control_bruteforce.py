"""The pre-freeze check, put on record: on pins of random small not-all-equal stages (8 to 13 names), the census's forced
space equals the space computed from every state. Run from the repository root:
  .venv/bin/python -B research/PINNED-PARITY-20261209-001/control_bruteforce.py
"""
from collections import Counter
from pathlib import Path
import itertools
import json
import random
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import pinned as PP   # noqa: E402

rng = random.Random(5); found = Counter(); mism = 0; pins = 0
for trial in range(300):
    n = rng.randint(8, 13); m = rng.randint(int(1.2 * n), int(2.2 * n))
    kn = set()
    while len(kn) < m:
        kn.add(tuple(sorted(rng.sample(range(n), 3))))
    kn = sorted(kn)
    names = sorted({v for k in kn for v in k}); idx = {v: i for i, v in enumerate(names)}; N = len(names)
    states = [bits for bits in itertools.product((0, 1), repeat=N)
              if all(not (bits[idx[a]] == bits[idx[b]] == bits[idx[c]]) for a, b, c in kn)]
    if not states:
        continue
    P = PP.Pinned(kn, random.Random(1))
    for (a, b) in rng.sample(list(itertools.combinations(names, 2)), 3):
        for va, vb in ((0, 0), (0, 1)):
            S = [s for s in states if s[idx[a]] == va and s[idx[b]] == vb]
            if not S:
                continue
            pins += 1
            V = P.forced_space([PP.lit(a, va), PP.lit(b, vb)], Counter())
            f = S[0]; basis = {}
            for s in S[1:]:
                PP.insert(sum(1 << i for i in range(N) if s[i] != f[i]), basis)
            Bt = PP.complement(basis, N)
            bv = {}; [PP.insert(v, bv) for v in V]
            bb = {}; [PP.insert(v, bb) for v in Bt]
            if not (len(bv) == len(bb) and all(PP.reduce(v, bv) == 0 for v in Bt)):
                mism += 1
            found[PP.analyse(V, N)['extra']] += 1
    P.close()
res = {'pins': pins, 'mismatches': mism, 'extra_counts': dict(found)}
(HERE / 'control_bruteforce.json').write_text(json.dumps(res, indent=1) + '\n')
print(res)
