"""(iii), first half: the copy on one issue alone, on literal tables.

Start from a literal intact six (names 1-6; missing = the mixed words of
parity b) and make the four payments of the copy: (1,2) -> A = 7-12,
(3,4) -> B = 13-18, third payment -> C = 19-24, (5,6) -> D = 25-30.
Third payment: across (7, 13) as frozen, or within (7, 8), the other choice.
Every table is a literal array over all words of the living names (22 names
after the copy, 4,194,304 words).

Reports: missing words at every stage, full one-letter erasures, the
legality of each payment, the pairs (companions' total, output parity), the
parity vectors of the groups, the formula of the copy record checked on
every word, the class lemma checked on every word, the parts (connected
sets of legal pairs) of each table, which names flip between the two signs,
and the block engine (turn_block.py) against these literal tables.
"""
import json
import sys
import time
import numpy as np
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import turn_lib as T  # noqa: E402
import turn_block as TB  # noqa: E402

HERE = __file__.rsplit("/", 1)[0]
SIX = [1, 2, 3, 4, 5, 6]
A, B, C, D = list(range(7, 13)), list(range(13, 19)), list(range(19, 25)), list(range(25, 31))


def copy_stages(sign, third="across"):
    L = T.six_table(SIX, sign)
    stages = [L]
    pays = [(1, 2, A), (3, 4, B), ((7, 13) if third == "across" else (7, 8)) + (C,), (5, 6, D)]
    legal = []
    for a, b, Y in pays:
        legal.append(L.legal(a, b))
        L = L.pay(a, b, Y)
        stages.append(L)
    return stages, legal, pays


def bits_of(L):
    n = len(L.names)
    idx = np.flatnonzero(L.T)
    return idx, n


def group_cols(L, idx, names):
    n = len(L.names)
    cols = {}
    for nm in names:
        k = L.names.index(nm)
        cols[nm] = ((idx >> (n - 1 - k)) & 1).astype(np.uint8)
    return cols


def all_words(n):
    idx = np.arange(1 << n, dtype=np.int64)
    return idx


def formula_check(L, sign, third):
    """the copy record's table on every word of the 22 (or 22) names"""
    n = len(L.names)
    idx = all_words(n)
    col = lambda nm: ((idx >> (n - 1 - L.names.index(nm))) & 1).astype(np.int64)
    def grp(names):
        s = sum(col(x) for x in names)
        return s, (s > 0) & (s < len(names)), s % 2
    if third == "across":
        a5, mA, pa = grp(A[1:])
        b5, mB, pb = grp(B[1:])
        c6, mC, pc = grp(C)
        d6, mD, pd = grp(D)
        pred = mA & mB & mC & mD & ((pa + pb + pc + pd) % 2 == sign) & ((sign == 1) | (pd == 0))
    else:
        a4, mA, pa = grp(A[2:])
        b6, mB, pb = grp(B)
        c6, mC, pc = grp(C)
        d6, mD, pd = grp(D)
        pred = mB & mC & mD & ((pa + pb + pc + pd) % 2 == sign) & (mA | (pc == 0)) & \
            ((sign == 1) | (pb == 0) | (pd == 0))
    return int((pred != L.T).sum())


def class_lemma_literal(L, groups):
    """the table depends on each group only through its class"""
    n = len(L.names)
    idx = all_words(n)
    key = np.zeros(idx.size, dtype=np.int64)
    for g in groups:
        s = sum(((idx >> (n - 1 - L.names.index(x))) & 1).astype(np.int64) for x in g)
        c = np.where(s == 0, 0, np.where(s == len(g), 1, np.where(s % 2 == 0, 2, 3)))
        key = key * 4 + c
    # every key must have constant value of T
    k1 = np.unique(key[L.T])
    k0 = np.unique(key[~L.T])
    return int(np.intersect1d(k1, k0).size)


def flip_names(L0, L1):
    """names x such that some word missing in L0 has its x-flip missing in L1"""
    assert L0.names == L1.names
    n = len(L0.names)
    out = []
    for k, nm in enumerate(L0.names):
        X0 = np.moveaxis(L0.nd(), k, -1)
        X1 = np.moveaxis(L1.nd(), k, -1)
        if ((X0[..., 0] & X1[..., 1]) | (X0[..., 1] & X1[..., 0])).any():
            out.append(nm)
    return out


def main():
    t0 = time.time()
    out = {}
    tables = {}
    for third in ("across", "within"):
        for sign in (0, 1):
            stages, legal, pays = copy_stages(sign, third)
            Lf = stages[-1]
            tables[(third, sign)] = stages
            rec = dict(counts=[s.count() for s in stages], legal=legal,
                       erasures=all(s.erasures_ok() for s in stages),
                       names=len(Lf.names))
            groups = ([A[1:], B[1:], C, D] if third == "across" else [A[2:], B, C, D])
            comp = [x for g in groups[:3] for x in g]
            pairs = Lf.group_parity_lists([comp, D])
            rec["pairs_companions_total_output"] = sorted("".join(map(str, p)) for p in pairs)
            rec["group_parity_vectors"] = sorted("".join(map(str, p)) for p in Lf.group_parity_lists(groups))
            rec["total_over_22"] = sorted("".join(map(str, p)) for p in Lf.group_parity_lists([comp + D]))
            rec["formula_disagreements"] = formula_check(Lf, sign, third)
            rec["class_lemma_violations"] = class_lemma_literal(Lf, groups)
            menu = Lf.menu()
            rec["parts"] = [len(c) for c in Lf.components(menu)]
            rec["parts_names"] = Lf.components(menu)
            deg = {x: 0 for x in Lf.names}
            for (a, b), v in menu.items():
                if v:
                    deg[a] += 1
                    deg[b] += 1
            rec["degrees"] = {str(x): deg[x] for x in Lf.names}
            rec["output_parts"] = [c for c in Lf.components(menu) if 25 in c][0] == D
            out["%s sign %d" % (third, sign)] = rec
        # flips between the two signs at every stage
        fl = []
        for t in range(5):
            fl.append(flip_names(tables[(third, 0)][t], tables[(third, 1)][t]))
        out["%s flips between signs by stage" % third] = [len(x) for x in fl]
        out["%s flip names after the copy" % third] = fl[4]
    # block engine against the literal tables
    eng = {}
    for third in ("across", "within"):
        stages = tables[(third, 0)]
        pays = [(1, 2, A), (3, 4, B), ((7, 13) if third == "across" else (7, 8)) + (C,), (5, 6, D)]
        for t in range(5):
            blk = TB.Block([("X", SIX)], pays[:t])
            for sign in (0, 1):
                comp = TB.Composite([blk], [(sign,)], order=("X",))
                Lt = tables[(third, sign)][t]
                cnt = comp.count_missing()
                G, legal, deg = comp.menu()
                menuL = Lt.menu()
                degL = {x: 0 for x in Lt.names}
                for (a, b), v in menuL.items():
                    if v:
                        degL[a] += 1
                        degL[b] += 1
                eng["%s t=%d sign=%d" % (third, t, sign)] = dict(
                    count_block=cnt, count_literal=Lt.count(),
                    degrees_equal=(deg == degL))
    out["block_engine_vs_literal"] = eng
    out["block_engine_all_agree"] = all(v["count_block"] == v["count_literal"] and v["degrees_equal"] for v in eng.values())
    out["seconds"] = time.time() - t0
    json.dump(out, open(HERE + "/turn_onefamily.json", "w"), indent=1)
    for k, v in out.items():
        if isinstance(v, dict) and "counts" in v:
            print(k, {kk: vv for kk, vv in v.items() if kk not in ("degrees", "parts_names")})
        elif k != "block_engine_vs_literal":
            print(k, v)


if __name__ == "__main__":
    main()
