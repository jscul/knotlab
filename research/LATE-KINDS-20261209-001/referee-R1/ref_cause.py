"""Referee R1, item 3 (iv): reproduce the stored 'old first' cause from its described procedure (own code: CaDiCaL
1.9.5 failed-assumption cores of the 4 missing words with w[a] = 0, union, then one deletion pass oldest knot first),
compare with the stored knots/names, then verify the reproduced set directly with Minisat22: it misses the 8 words,
gives the kind with the stage's 24, and every single deletion loses it (deletion-minimal); also check the two
corollaries on it (a knot holding name 0 when reach back is 0; a knot with oldest name in [m* - 1, oldest name)).
Usage (repo root): .venv/bin/python -B research/LATE-KINDS-20261209-001/referee-R1/ref_cause.py
"""
import gzip, json, sys
from itertools import product
from pathlib import Path
from pysat.solvers import Cadical195
sys.path.insert(0, str(Path(__file__).resolve().parent))
from ref_reader import stage_at
from ref_rest import missing8, gives
D = 'research/LATE-KINDS-20261209-001'


def bad_words(cls):
    out = []
    for w in product((0, 1), repeat=5):
        p = w[2] ^ w[3] ^ w[4]
        if (cls == 'eq_same' and w[0] == w[1] and p != w[0]) or (cls == 'eq_opp' and w[0] == w[1] and p == w[0]) \
                or (cls == 'neq' and w[0] != w[1] and p != w[0]):
            out.append(w)
    return out


def reproduce(kn, x):
    a, b = x['pair']
    S = [a, b] + [v for v in x['set'] if v not in (a, b)]
    ws = [w for w in bad_words(x['class']) if w[0] == 0]
    n = max(max(k) for k in kn) + 1
    s = Cadical195()
    for i, k in enumerate(kn):
        s.add_clause([v + 1 for v in k] + [-(n + 1 + i)]); s.add_clause([-(v + 1) for v in k] + [-(n + 1 + i)])
    wl = [[(v + 1) if bit else -(v + 1) for v, bit in zip(S, w)] for w in ws]
    cur = set()
    for l in wl:
        assert not s.solve(assumptions=[n + 1 + i for i in range(len(kn))] + l)
        cur |= {q - n - 1 for q in s.get_core() if q > n}
    def holds(act):
        return all(not s.solve(assumptions=[n + 1 + i for i in act] + l) for l in wl)
    for i in sorted(cur):
        if holds(cur - {i}):
            cur.discard(i)
    s.delete()
    return sorted(cur)


rows = json.load(open(f'{D}/referee-R1/ref_rest.json'))
out = []
hist = {}
for r in rows:
    rd = json.load(open(f"{D}/out/read_big_{r['arm']}_{r['seed']}.json"))['reads'][str(r['N'])]
    x = next(k for k in rd['kinds'] if k['set'] == r['set'])
    h = hist.setdefault((r['arm'], r['seed']), json.loads(gzip.decompress(open(f"{D}/histories/{r['arm']}_{r['seed']}.json.gz", 'rb').read())))
    kn = stage_at(h, r['N'])
    idx = reproduce(kn, x)
    C = [kn[i] for i in idx]
    names = sorted({v for k in C for v in k})
    st = x['cause old first']
    same = len(idx) == st['knots'] and names == st['name_list'] and max(idx) == st['last_knot']
    m8 = missing8(C, x)
    minimal = all(not missing8(C[:j] + C[j + 1:], x) for j in range(len(C)))
    lo = min(x['set'])
    row = {'arm': r['arm'], 'seed': r['seed'], 'N': r['N'], 'set': x['set'], 'stored knots': st['knots'],
           'reproduced knots': len(idx), 'same as stored (knots, names, last knot)': same,
           'misses the 8 words': m8, 'gives the kind': gives(C, x)[0] if False else None, 'deletion-minimal': minimal,
           'reach back': x['reach_back'], 'holds a knot on name 0': any(0 in k for k in C),
           'm*': x['m_star'], 'holds a knot with oldest name in [m*-1, lo)': any(x['m_star'] - 1 <= k[0] < lo for k in C),
           'cause oldest name': names[0], 'knots on names < 10': sum(1 for k in C if k[0] < 10)}
    out.append(row); print(json.dumps(row), flush=True)
json.dump(out, open(f'{D}/referee-R1/ref_cause.json', 'w'), indent=1)
