"""THREE-FLIP-20261218-001, scaffold test of the odd rule: the exact table under the odd rule O and the even rule E.

At the states after 0 to 6 births of FT tapes 1..4 and TF tapes 1..4 (this study's evidence tapes, rejection draws), with the
referee's count engine (`referee-R1/code/engine.py`, exact for any count rule): for every triple of available holder
classes (one name each, a class used twice or three times when it has the names), flipping the three names keeps the
table exactly when their syndrome classes sum to 0; for every pair of classes, the flip menu F (double flip keeps the
table, neither single flip does) exactly when the classes are equal and nonzero; and T exactly as the syndrome rule says.
usage: python -B rule_check.py OUT.json [SEEDS, default 1,2,3,4]
"""
import sys, os, json, time
from itertools import combinations_with_replacement, product
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(HERE, '..', '..', 'FLIP-MENU-20261218-001', 'referee-R1')
sys.path.insert(0, HERE)
from engine3 import Engine, Drawer
sys.path.insert(0, os.path.join(REF, 'code'))
import engine as R

RULES = {'odd': {1, 3, 5, 7}, 'even': {0, 2, 4, 6, 8}}


def triple_keeps(t, i, j, k):
    """The referee's test (r1_probe3_check.py), copied: does flipping one name of each class i, j, k keep the table?"""
    hs = [t.av[a][2] for a in (i, j, k)]
    minus = {}
    for a in (i, j, k):
        minus[a] = minus.get(a, 0) + 1
    if any(len(t.av[a][1]) < m for a, m in minus.items()):
        return None
    tot = [sum(h[q] for h in hs) for q in range(t.K)]
    region = [t.n[q] + 1 - tot[q] for q in range(t.K)]
    P = t.achievable(minus)[tuple(slice(0, r) for r in region)]
    for bits in product((0, 1), repeat=3):
        off = [sum(b * h[q] for b, h in zip(bits, hs)) for q in range(t.K)]
        off2 = [sum((1 - b) * h[q] for b, h in zip(bits, hs)) for q in range(t.K)]
        if np.any(P & (t._view(off, region) ^ t._view(off2, region))):
            return False
    return True


def class_key(e, hs):
    # the engine's key for a holder class (all names of one holder set share a key)
    for n in e.live:
        if tuple(e.holders[n]) == tuple(hs):
            return e.key(n)
    raise KeyError(hs)


def main():
    global SEEDS
    SEEDS = [int(v) for v in sys.argv[2].split(',')] if len(sys.argv) > 2 else [1, 2, 3, 4]
    t0 = time.time()
    res = {r: dict(triples=0, triple_bad=0, pairs=0, F_bad=0, T_bad=0) for r in RULES}
    for arm in ('FT', 'TF'):
        for seed in SEEDS:
            e = Engine(3)
            dr = Drawer(e, arm, seed, mode='reject')
            s = R.St(3)
            for b in range(7):
                for rn, W in RULES.items():
                    t = R.Table(s, W)
                    keys = [class_key(e, h) for h, ns, hv in t.av]
                    for i, j, l in combinations_with_replacement(range(len(t.av)), 3):
                        r = triple_keeps(t, i, j, l)
                        if r is None:
                            continue
                        res[rn]['triples'] += 1
                        res[rn]['triple_bad'] += r != ((keys[i] ^ keys[j] ^ keys[l]) == 0)
                    fm, dep = t.flip_menu()
                    for (i, j), (f_legal, _) in fm.items():
                        res[rn]['pairs'] += 1
                        res[rn]['F_bad'] += f_legal != (keys[i] != 0 and keys[i] == keys[j])
                    # T by the exact table: classes i != j, both single flips change the table, the double flip
                    # changes it, and some third class (with a name to spare) completes a kept triple
                    for i in range(len(t.av)):
                        for j in range(i + 1, len(t.av)):
                            exact_T = False
                            if dep[i] and dep[j] and not t.pair(i, j)[0]:
                                for l in range(len(t.av)):
                                    if l in (i, j) or not dep[l]:
                                        continue
                                    if not t.pair(i, l)[0] and not t.pair(j, l)[0] and triple_keeps(t, i, j, l):
                                        exact_T = True
                                        break
                            syn_T = (keys[i] != 0 and keys[j] != 0 and keys[i] != keys[j] and
                                     any(keys[l] == keys[i] ^ keys[j] for l in range(len(t.av)) if l not in (i, j)))
                            res[rn]['T_bad'] += exact_T != syn_T
                if b == 6:
                    break
                x, y, _ = dr.next_pair()
                e.birth(x, y)
                s.birth(x, y)
            print(arm, seed, res, round(time.time() - t0, 1), flush=True)
    res['seconds'] = round(time.time() - t0, 1)
    json.dump(res, open(sys.argv[1], 'w'), indent=1)


if __name__ == '__main__':
    main()
