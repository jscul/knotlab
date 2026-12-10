"""Every faithful stage H on n names using every name (bitset states over 2^n assignments); three-part; W(H) faithful
by the criterion [H faithful and C(x) for every x] and, on a sample, by brute force on 2n names. Own code."""
import json, sys, random
from itertools import combinations, product
from wlib import W, faithful as faithful_bf, three_part, can_free

def masks(n):
    T = list(combinations(range(n), 3)); N = 1 << n
    nae = []; word = []
    for t in T:
        m = 0; wm = [0] * 8
        for a in range(N):
            w = (a >> t[0] & 1) | ((a >> t[1] & 1) << 1) | ((a >> t[2] & 1) << 2)
            wm[w] |= 1 << a
            if w not in (0, 7): m |= 1 << a
        nae.append(m); word.append(wm)
    return T, nae, word

def main(n, sample_bf, outf):
    T, nae, word = masks(n); NT = len(T); FULL = (1 << (1 << n)) - 1
    rows = {'n': n, 'faithful_using_every_name': 0, 'three_part': 0, 'W_faithful_criterion': 0, 'tp_and_W': 0,
            'not_tp_but_W': [], 'tp_but_not_W': [], 'bf_checked': 0, 'bf_disagree': 0}
    rng = random.Random(5)
    namesets = [frozenset(t) for t in T]
    for m in range(1, 1 << NT):
        used = set()
        ks = [i for i in range(NT) if m >> i & 1]
        for i in ks: used |= namesets[i]
        if len(used) < n: continue
        sol = FULL
        for i in ks: sol &= nae[i]
        if not sol: continue
        ok = True
        for i in range(NT):
            wm = word[i]
            for w in range(1, 7):
                if not sol & wm[w]: ok = False; break
            if not ok: break
            if not (m >> i & 1) and not (sol & wm[0]): ok = False; break
        if not ok: continue
        K = [T[i] for i in ks]
        rows['faithful_using_every_name'] += 1
        tp = three_part(K, n)
        wf = all(can_free(K, n, x) for x in range(n))
        rows['three_part'] += tp; rows['W_faithful_criterion'] += wf; rows['tp_and_W'] += tp and wf
        if wf and not tp: rows['not_tp_but_W'].append(K)
        if tp and not wf: rows['tp_but_not_W'].append(K)
        if rng.random() < sample_bf:
            WK, N = W(K, n); bf = faithful_bf(WK, N)
            rows['bf_checked'] += 1; rows['bf_disagree'] += (bf != wf)
    rows['not_tp_but_W_count'] = len(rows['not_tp_but_W']); rows['not_tp_but_W'] = rows['not_tp_but_W'][:10]
    rows['tp_but_not_W_count'] = len(rows['tp_but_not_W']); rows['tp_but_not_W'] = rows['tp_but_not_W'][:10]
    json.dump(rows, open(outf, 'w'), indent=1)
    print(json.dumps({k: v for k, v in rows.items() if not isinstance(v, list)}))

if __name__ == '__main__':
    main(int(sys.argv[1]), float(sys.argv[2]), sys.argv[3])
