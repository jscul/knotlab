"""Variant histories (cap 3) under L1, one per choice of holder classes, lowest names; per-state measures."""
import sys, json, time, random
from collections import defaultdict
from math import comb
import numpy as np
from eng import history_system, System

CAP = 3

def children(s, pairs, menu):
    cl = s.classes()
    out = []
    for (A, B), ok in sorted(menu.items()):
        if not ok:
            continue
        if A == B:
            x, y = cl[A][0], cl[A][1]
        else:
            x, y = cl[A][0], cl[B][0]
        out.append(pairs + [(x, y)])
    return out

def measures(s, menu, ill, tot):
    rec = {}
    rec['K'] = s.K
    rec['L'] = len(s.avail)
    rec['illegal'] = ill
    rec['pairs'] = tot
    rec['complete'] = ill == 0
    rec['c'] = s.checks_dim()
    fk = s.full_knots()
    rec['full'] = len(fk)
    rec['lemA'] = len(fk) >= 2 or s.K == 1
    rec['lemB'] = s.checks_dim(s.rich()) >= 2
    # parity rule for c == 1
    if rec['c'] == 1:
        lam = s.check_basis()[0]
        par = {n: sum(lam[v] for v in s.holders[n]) % 2 for n in s.avail}
        cl = s.classes()
        bad = 0
        for (A, B), ok in menu.items():
            pa = par[cl[A][0]]; pb = par[cl[B][0]]
            if ok != (pa == pb):
                bad += 1
        rec['parity_rule_bad_classpairs'] = bad
    return rec

def L2(pairs, x, y):
    t = history_system(pairs + [(x, y)], CAP)
    R = t.reach(t.full_counts())
    return bool(np.any(R & t.missing()))

if __name__ == '__main__':
    depth = int(sys.argv[1])
    l2depth = int(sys.argv[2])  # compare L1/L2 for births from states with <= l2depth births
    outp = sys.argv[3]
    t0 = time.time()
    frontier = [[]]
    f = open(outp, 'w')
    l1l2 = defaultdict(int)
    for d in range(depth + 1):
        nxt = []
        for pairs in frontier:
            s = history_system(pairs, CAP)
            menu, ill, tot = s.menu()
            rec = measures(s, menu, ill, tot)
            rec['pairs_hist'] = pairs
            rec['nmiss'] = s.n_missing()
            rec['one_letter'] = s.one_letter()
            rec['hank1'] = repr(s.hank_key(1))
            rec['hank2'] = repr(s.hank_key(2))
            rec['table'] = s.table_key()[1].hex()
            rec['hash_table'] = hash(s.table_key())
            # class-level menu signature (for menu separations): legal name pairs set as frozenset of names pairs count
            cl = s.classes()
            msig = []
            for (A, B), ok in sorted(menu.items()):
                msig.append((tuple(cl[A]), tuple(cl[B]), ok))
            rec['menu_sig'] = repr(msig)
            if d <= l2depth and d < depth:
                for (A, B), ok in menu.items():
                    x, y = (cl[A][0], cl[A][1]) if A == B else (cl[A][0], cl[B][0])
                    hx = len(s.holders[x]); hy = len(s.holders[y])
                    spends = (hx + 1 >= CAP) + (hy + 1 >= CAP)
                    l2 = L2(pairs, x, y)
                    l1l2[(spends, ok, l2)] += 1
            del rec['table']
            f.write(json.dumps(rec) + '\n')
            if d < depth:
                nxt.extend(children(s, pairs, menu))
        print('depth', d, 'states', len(frontier), 'time', round(time.time() - t0, 1), flush=True)
        frontier = nxt
    f.close()
    print('L1/L2 (spends, L1, L2): count', {str(k): v for k, v in sorted(l1l2.items())})
