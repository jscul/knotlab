"""Referee R1, item 4: the tree start (T) regenerated with own code and replayed through the archived gate
(growth.Held.bad_fan, the only check a fresh birth meets); the D draw's old-third law checked by simulation.
Usage (repo root): .venv/bin/python -B research/LATE-KINDS-20261209-001/referee-R1/ref_tree.py
"""
import glob, gzip, json, random, sys
from collections import Counter
sys.path.insert(0, 'experiments/REUSE-GROWN-20261203-001/REUSE-GROWN-20261203-001-E001_free_births')
import growth
D = 'research/LATE-KINDS-20261209-001'
res = {}
for p in sorted(glob.glob(f'{D}/histories/T_*.json.gz')):
    h = json.loads(gzip.decompress(open(p, 'rb').read()))
    rng = random.Random(f"tree-{h['seed']}")
    kn = [(0, 1, 2)]; held = {(0, 1), (0, 2), (1, 2)}
    for i in range(200):
        a, b = rng.choice(sorted(held)); z = 3 + i
        kn.append((a, b, z)); held |= {(a, z), (b, z)}
    same = [list(k) for k in kn] == h['start']
    st = growth.Held([(0, 1, 2)])
    refused = 0
    for t in kn[1:]:
        st.add(t)
        if st.bad_fan([t]):
            refused += 1
    # each tree birth drawn on a distinct held pair list, as law A's draw (stage.pairs is the sorted distinct list)
    res[h['seed']] = {'start equals own regeneration': same, 'tree births refused by bad_fan': refused,
                      'start names': max(map(max, kn)) + 1}
print(res)
# the D old third: uniform member of a uniform distinct held pair -> P(x) = (#distinct partners of x) / (2 P)
st = growth.Held([(0, 1, 2), (0, 1, 3), (1, 3, 4), (0, 4, 5)])
partners = Counter(v for p in st.pairs for v in p)
rng = random.Random(1); draws = Counter(rng.choice(rng.choice(st.pairs)) for _ in range(200000))
print('distinct pairs', len(st.pairs), {v: (round(draws[v] / 200000, 4), round(partners[v] / (2 * len(st.pairs)), 4)) for v in sorted(partners)})
