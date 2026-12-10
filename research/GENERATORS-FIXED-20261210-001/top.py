"""Read a three-part stage one layer up: each state's part statuses (all 0, all 1, mixed), and the words three part
readings take at the top: majority (odd parts; ties counted apart), parity, and the busiest name of each part."""
import json, sys, collections
import numpy as np
from making import states_sat

def read(K, n, split):
    S, capped = states_sat([tuple(k) for k in K], n)
    S = np.concatenate([S, S ^ ((1 << n) - 1)])
    bits = ((S[:, None] >> np.arange(n)) & 1).astype(np.int8)
    parts = [np.array([v for v in range(n) if split[v] == c]) for c in range(3)]
    status = []
    for P in parts:
        s = bits[:, P].sum(1)
        status.append(np.where(s == 0, 0, np.where(s == len(P), 1, 2)))
    status = np.stack(status, 1)
    unif = (status < 2).sum(1)
    two_diff = np.array([sorted(set(r[r < 2])) == [0, 1] for r in status])
    out = {'n': n, 'states': int(len(S)), 'sizes': [len(P) for P in parts],
           'two_uniform_differ': round(float(two_diff.mean()), 3),
           'uniform_parts_hist': {str(k): int(v) for k, v in zip(*np.unique(unif, return_counts=True))}}
    # majority words
    w = collections.Counter(); ties = 0
    for P in parts:
        pass
    maj = []
    for P in parts:
        s = bits[:, P].sum(1); maj.append(np.where(2 * s > len(P), 1, np.where(2 * s < len(P), 0, -1)))
    maj = np.stack(maj, 1)
    ok = (maj >= 0).all(1)
    mw = collections.Counter(''.join(map(str, r)) for r in maj[ok])
    out['majority_words'] = len(mw); out['majority_one_colour_share'] = round((mw['000'] + mw['111']) / max(1, ok.sum()), 4)
    par = np.stack([bits[:, P].sum(1) % 2 for P in parts], 1)
    pw = collections.Counter(''.join(map(str, r)) for r in par)
    out['parity_words'] = sorted(pw)
    deg = collections.Counter(v for k in K for v in k)
    rep = [max(P, key=lambda v: deg[v]) for P in parts]
    rw = collections.Counter(''.join(str(bits[i, v]) for v in rep) for i in range(len(S)))
    out['busiest_words'] = len(rw)
    return out

if __name__ == '__main__':
    d = json.load(open(sys.argv[1])); sp = json.load(open(sys.argv[2]))['splits']; n = d['n']
    for j, K in enumerate(d['stages']):
        if sp[j]['missing_knots'] != 0: continue
        print(json.dumps(read(K, n, sp[j]['split'])), flush=True)
