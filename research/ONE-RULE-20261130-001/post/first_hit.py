"""post/first_hit.py OUT.json: the first bound triple with a birth needed (census start 0, round 1), replayed by full
enumeration without blocks.py, then read one round later (round 2); and the knot checker on the relation."""
import sys, json, itertools, subprocess
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path('.').resolve().parents[1] / 'research' / 'RING-BOND-20261127-001'))
import ringbond as RB
S = RB.forbid.supports_of(RB.forbid.census()[0]); sts = RB.stages(S, 'nae', 2)
B = [[0, 5, 6], [1, 9, 10], [2, 3, 4]]
def read(sup):
    names = sorted({x for k in sup for x in k}); idx = {x: i for i, x in enumerate(names)}; n = len(names)
    s = np.arange(1 << n, dtype=np.uint32); bit = lambda x, st: ((st >> np.uint32(idx[x])) & 1).astype(np.int8)
    def allowed(ks):
        m = np.ones(len(s), dtype=bool)
        for k in ks:
            c = sum(bit(x, s) for x in k); m &= (c > 0) & (c < len(k))
        return s[m]
    def words(A):
        m = [(sum(bit(x, A) for x in b) >= 2).astype(int) for b in B]
        return sorted(set((4 * m[0] + 2 * m[1] + m[2]).tolist()))
    A = allowed(sup); W = words(A)
    need = [q for q in range(len(sup)) if set(words(allowed([k for i, k in enumerate(sup) if i != q]))) & {0, 7}]
    # read at a single knot: a block majority constant on each class of allowed states agreeing on a knot's values
    read_at = []
    for b in B:
        mv = (sum(bit(x, A) for x in b) >= 2).astype(np.int64); hit = False
        for k in sup:
            key = np.zeros(len(A), dtype=np.int64)
            for j, x in enumerate(k): key |= bit(x, A).astype(np.int64) << j
            if len(np.unique(key)) == len(np.unique(key * 2 + mv)): hit = True
        read_at.append(hit)
    return {'knots': [list(k) for k in sup], 'start knots': len(S), 'states': int(len(A)), 'words': W,
            'exactly not-all-equal': W == [1, 2, 3, 4, 5, 6], 'laws needed': need,
            'births needed': [list(sup[q]) for q in need if q >= len(S)], 'read at a single knot': read_at}
out = {'round 1': read(sts[1][0]), 'round 2': read(sts[2][0]) if len(sts) > 2 else None}
r = subprocess.run([sys.executable, '-B', '-m', 'knotlab', 'check', '--cnf', 'a b c; ~a ~b ~c', '--loops', 'a', 'b', '--contact', 'c', '--json'],
                   capture_output=True, text=True, env={'PYTHONPATH': str(Path('.').resolve().parents[1] / 'tools')})
out['knot checker on not-all-equal of the three majorities'] = json.loads(r.stdout)['is_knot']
json.dump(out, open(sys.argv[1], 'w'), indent=1); print(json.dumps(out, indent=1)[:2500])
