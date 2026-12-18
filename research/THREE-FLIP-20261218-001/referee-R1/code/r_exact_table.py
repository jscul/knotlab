"""Referee R1: the menus against the exact table by brute force (every word on the available names, every assignment
of the spent names), with no linear algebra, at small states.

Under the odd rule a word u on the available names is allowed when some assignment t of the spent names gives every
knot an odd number of ones.  Flipping a set S of available names keeps the table when allowed(u) = allowed(u ^ S) for
every u.  Checked against my engine's class keys:
  - every single, pair and triple S: keeps the table iff the XOR of its keys is 0;
  - F exact (pair keeps, neither single keeps) iff key(x) = key(y) != 0;
  - T exact (some third available z: the triple keeps, no nonempty proper subset keeps) iff my T partner relation.
States: after 0..2 births along tapes of FT, TF (study protocol draws, seeds 1..8) and blind (seeds 1..4), and along
four extra FT tapes to 3 births where at most 20 names are available.
Both the odd rule {1,3,5,7} and the even rule {0,2,4,6,8} (every knot holds eight names).
usage: python -B r_exact_table.py OUT.json
"""
import sys, os, json, itertools
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from r_engine import Eng, StudyProtocolDraw

MAXA = 20


def allowed_table(e, target=1):
    av = list(e.live)
    A = len(av)
    pos = {n: i for i, n in enumerate(av)}
    spent = [n for n in e.holders if n not in e.key]
    S = len(spent)
    U = np.arange(1 << A, dtype=np.int64)
    ok_any = np.zeros(1 << A, dtype=bool)
    # per-knot masks
    avm = [0] * e.K
    spm = [0] * e.K
    for n in av:
        for h in e.holders[n]:
            avm[h] |= 1 << pos[n]
    for j, n in enumerate(spent):
        for h in e.holders[n]:
            spm[h] |= 1 << j
    par = [None] * e.K
    for v in range(e.K):
        x = U & avm[v]
        p = np.zeros(1 << A, dtype=np.int64)
        while True:                      # parity of popcount
            if not x.any():
                break
            p ^= x & 1
            x = x >> 1
        par[v] = p.astype(bool)
    for t in range(1 << S):
        ok = np.ones(1 << A, dtype=bool)
        for v in range(e.K):
            tp = bin(t & spm[v]).count('1') & 1
            ok &= ((par[v] ^ bool(tp)) == bool(target))   # odd rule: parity 1; even rule: parity 0
        ok_any |= ok
    return av, pos, ok_any, U


def check_state(e, target=1):
    av, pos, G, U = allowed_table(e, target)
    A = len(av)
    keeps_cache = {}

    def keeps(names):
        m = 0
        for n in names:
            m |= 1 << pos[n]
        if m not in keeps_cache:
            keeps_cache[m] = bool(np.array_equal(G, G[U ^ m]))
        return keeps_cache[m]
    res = dict(A=A, words_allowed=int(G.sum()), bad_single=0, bad_pair=0, bad_triple=0, bad_F=0, bad_T=0, triples=0, pairs=0)
    for x in av:
        res['bad_single'] += keeps([x]) != (e.key[x] == 0)
    for x, y in itertools.combinations(av, 2):
        res['pairs'] += 1
        kp = keeps([x, y])
        res['bad_pair'] += kp != (e.key[x] == e.key[y])
        F_ex = kp and not keeps([x]) and not keeps([y])
        res['bad_F'] += F_ex != (e.key[x] == e.key[y] != 0)
        T_ex = False
        for z in av:
            if z in (x, y):
                continue
            if keeps([x, y, z]) and not any(keeps(list(s)) for r in (1, 2) for s in itertools.combinations((x, y, z), r)):
                T_ex = True
                break
        res['bad_T'] += T_ex != (y in e.partners(x, 'T'))
    for x, y, z in itertools.combinations(av, 3):
        res['triples'] += 1
        res['bad_triple'] += keeps([x, y, z]) != ((e.key[x] ^ e.key[y] ^ e.key[z]) == 0)
    return res


def main():
    out = []
    for menu, seeds, upto in (('FT', range(1, 9), 3), ('TF', range(1, 9), 3), ('blind', range(1, 5), 3)):
        for seed in seeds:
            e = Eng(3)
            dr = StudyProtocolDraw(e, menu, seed)
            for k in range(upto + 1):
                if len(e.live) <= MAXA:
                    for target, rule in ((1, 'odd'), (0, 'even')):
                        r = check_state(e, target)
                        r.update(menu=menu, seed=seed, births=k, rule=rule)
                        out.append(r)
                        print(r, flush=True)
                if k == upto:
                    break
                x, y, _ = dr.next()
                e.birth(x, y)
    tot = {k: sum(r[k] for r in out) for k in ('bad_single', 'bad_pair', 'bad_triple', 'bad_F', 'bad_T', 'triples', 'pairs')}
    tot['states'] = len(out)
    print(tot)
    json.dump(dict(states=out, totals=tot), open(sys.argv[1], 'w'), indent=1)


if __name__ == '__main__':
    main()
