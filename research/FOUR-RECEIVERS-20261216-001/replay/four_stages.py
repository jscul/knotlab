"""Stage-by-stage checks of statements in the collection and reading notes,
with the independent engine of four_law.py.

 1. After payment 5: W,V,S,T one part of 24; their sign lists.
 2. After payment 10: the W-test residue (26 names) one part; V,S,T one part
    of 18; their sign lists.
 3. Each pair conversion (payments 17-36, 37-56, 57-76): the relation on
    (rest, x+y) after the block equals the relation on (rest, pi(A)+pi(B))
    before it, restricted to entries where both orientations of the first
    cross survive; which entries that condition removes.
 4. The first cross of the V-derived pair (16->17 on history 1, 36->37 on
    history 2): which (rest, joint parity) entries disappear.
 5. The 448 parity vectors after payment 16, with A,B exchanged for C,D.
 6. The seed paid in four doubles: sign lists.
 7. The separate bed of the conversion identity and the V-derived bed.
 8. Products of the reading prices.
"""
import json
import sys
from fractions import Fraction
from math import prod
import numpy as np
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import four_law as L  # noqa: E402
import four_histories as fh  # noqa: E402


def par(c, n):
    return 0 if c in (L.ZERO, L.MEVEN) else (1 if c == L.MODD else n % 2)


def states(h):
    st, rec, info = fh.build(h)
    pairs = [tuple(r["pair"]) for r in rec if r["legal"]]
    s = L.State()
    out = {0: s.copy()}
    for k, (a, b) in enumerate(pairs, start=1):
        s.pay(a, b, check=False)
        out[k] = s.copy()
    return out, info


def signs_of(st, births):
    i = st.part_index_of_group(births[0])
    gids, rows = st.part_relation(i)
    idx = [gids.index(b) for b in births]
    return sorted(set(tuple(1 if r[k] == L.MODD else 0 for k in idx) for r in rows
                      if all(r[k] in (L.MEVEN, L.MODD) for k in idx))), len(st.part_names(i)), \
        [g for g in gids if g not in births]


def conversion(sb, sa, ga, gb, gx, gy):
    """sb: state before the block, ga, gb its two issues; sa: state after,
    gx, gy the survivor groups (ga, gb themselves, now singletons)."""
    i = sb.part_index_of_group(ga)
    gids, rows = sb.part_relation(i)
    sizes = {g: len(sb.groups[g]) for g in gids}
    rest = [g for g in gids if g not in (ga, gb)]
    ia, ib = gids.index(ga), gids.index(gb)
    ir = [gids.index(g) for g in rest]
    R = set(rows)
    before, kept = set(), set()
    for r in rows:
        t = (par(r[ia], 6) + par(r[ib], 6)) % 2
        key = tuple(r[k] for k in ir) + (t,)
        before.add(key)
        flip = list(r)
        flip[ia] = L.MODD if r[ia] == L.MEVEN else L.MEVEN
        flip[ib] = L.MODD if r[ib] == L.MEVEN else L.MEVEN
        if tuple(flip) in R:
            kept.add(key)
    j = sa.part_index_of_group(gx)
    gids2, rows2 = sa.part_relation(j)
    assert set(gids2) == set(rest) | {gx, gy}, (gids2, rest, gx, gy)
    ir2 = [gids2.index(g) for g in rest]
    ix, iy = gids2.index(gx), gids2.index(gy)
    after = set()
    dep_only_on_sum = True
    by = {}
    for r in rows2:
        s = (par(r[ix], 1) + par(r[iy], 1)) % 2
        key = tuple(r[k] for k in ir2) + (s,)
        after.add(key)
        by.setdefault(key, set()).add((r[ix], r[iy]))
    for key, xs in by.items():
        if len(xs) != 2:
            dep_only_on_sum = False
    removed = sorted(before - kept)
    return dict(after_equals_kept=(after == kept), after_equals_before=(after == before),
                after_depends_on_survivors_only_through_sum=dep_only_on_sum,
                removed_by_condition=[("".join({0: "0", 1: "1", 2: "E", 3: "O"}[c] for c in k[:-1]), k[-1]) for k in removed][:12],
                n_removed=len(removed), rest_groups=rest)


def main():
    out = {}
    global states_cache
    states_cache = {}
    for h in (1, 2):
        S, info = states(h)
        states_cache[h] = S
        H = {}
        # 1 and 2
        st5 = S[5]
        H["after_5_WVST"] = signs_of(st5, [2, 3, 4, 5])[:2]
        st10 = S[10]
        H["after_10_VST"] = signs_of(st10, [3, 4, 5])[:2]
        wres = st10.part_names(st10.part_index_of_group(10))
        H["after_10_W_residue"] = dict(size=len(wres), names=wres)
        # 3 conversions
        conv = {}
        for (r1, r2), kb, ka in ((("A", "B"), 16, 36), (("C", "D"), 36, 56), (("E", "F"), 56, 76)):
            ga, gb = "ABCDEF".index(r1) + 11, "ABCDEF".index(r2) + 11
            conv[r1 + r2 + "(" + info["lineage"][r1] + "," + info["lineage"][r2] + ")"] = conversion(S[kb], S[ka], ga, gb, ga, gb)
        H["conversions"] = conv
        # 4 first cross of the V-derived pair
        kb = 16 if h == 1 else 36
        ga, gb = (11, 12) if h == 1 else (13, 14)
        sb, sa = S[kb], S[kb + 1]
        i = sb.part_index_of_group(ga)
        gids, rows = sb.part_relation(i)
        rest = [g for g in gids if g not in (ga, gb)]
        ent_b = set(tuple(r[gids.index(g)] for g in rest) + ((par(r[gids.index(ga)], 6) + par(r[gids.index(gb)], 6)) % 2,) for r in rows)
        j = sa.part_index_of_group(ga)
        gids2, rows2 = sa.part_relation(j)
        newg = kb + 1
        ent_a = set()
        for r in rows2:
            t = (par(r[gids2.index(ga)], 5) + par(r[gids2.index(gb)], 5) + 1 + par(r[gids2.index(newg)], 6)) % 2
            ent_a.add(tuple(r[gids2.index(g)] for g in rest) + (t,))
        rem = sorted(ent_b - ent_a)
        H["first_cross_V_pair"] = dict(states=[kb, kb + 1], removed=len(rem), added=len(ent_a - ent_b),
                                       removed_V_remainder_classes_and_t=sorted(set(({0: "00", 1: "11", 3: "mixed"}[k[rest.index(3)]], k[-1]) for k in rem)))
        # 5 parity vectors after 16 (letters of 25, 26, parities of A-F, letters of 31,32,37,38)
        st16 = S[16]
        vecs = set()
        i = st16.part_index_of_group(3)
        gids, rows = st16.part_relation(i)
        for r in rows:
            sig = {}
            for g, c in zip(gids, r):
                sig[g] = c
            vrem = sig[3]
            letters = [(0, 0)] if vrem == L.ZERO else ([(1, 1)] if vrem == L.ONE else [(0, 1), (1, 0)])
            for lv in letters:
                for p1 in ((0, 1), (1, 0)):
                    for p2 in ((0, 1), (1, 0)):
                        vecs.add(lv + tuple(1 if sig[g] == L.MODD else 0 for g in range(11, 17)) + p1 + p2)
        # check that 31,32 and 37,38 are opposed separate pairs
        opp = []
        for g in (4, 5):
            k = st16.part_index_of_group(g)
            opp.append((st16.part_names(k), st16.part_relation(k)[1]))
        H["parity_vectors_after_16"] = len(vecs)
        H["_vecs"] = vecs
        H["opposed_pairs_after_16"] = [(n, sorted(r)) for n, r in opp]
        out["history%d" % h] = H
    v1, v2 = out["history1"].pop("_vecs"), out["history2"].pop("_vecs")
    sw = {v[:2] + v[4:6] + v[2:4] + v[6:] for v in v2}
    out["parity_vectors_448_check"] = dict(n1=len(v1), n2=len(v2), second_AB_CD_exchanged_equals_first=(sw == v1),
                                           equal_without_exchange=(v1 == v2))
    # 6 seed in four doubles
    st = L.State()
    bl = []
    for i in range(4):
        st.pay(2 * i + 1, 2 * i + 2)
        bl.append(st.npay)
    out["seed_four_doubles"] = signs_of(st, bl)[:2]
    # 7a separate bed of the conversion identity: A=3..8, B=9..14 mixed,
    #     pi(A)+pi(B)=1+z1+z2 on z=(1,2); built as a supplied table
    st = L.State.__new__(L.State)
    st.q = 6
    st.next_name = 15
    st.groups = {"z1": [1], "z2": [2], "A": list(range(3, 9)), "B": list(range(9, 15))}
    st.group_of = {n: g for g, v in st.groups.items() for n in v}
    st.birth_payers = {}
    st.npay = 100
    st.log = []
    T = np.zeros((2, 2, 2, 2), dtype=bool)   # axes z1 (0/1), z2 (0/1), A (E/O), B (E/O)
    for z1 in (0, 1):
        for z2 in (0, 1):
            for a in (0, 1):
                for b in (0, 1):
                    T[z1, z2, a, b] = ((a + b) % 2 == (1 + z1 + z2) % 2)
    st.parts = [L.Part(["z1", "z2", "A", "B"], [[L.ZERO, L.ONE], [L.ZERO, L.ONE], [L.MEVEN, L.MODD], [L.MEVEN, L.MODD]], T)]
    st.check_erasures()
    newg = []
    for a, b in ((3, 9), (4, 10), (5, 11), (6, 7), (12, 13)):
        ok, f = st.pay(a, b)
        assert ok
        newg.append(st.npay)
    # read the table: weight vectors over (3 cross issues, 2 doubles, x=8, y=14, z1, z2)
    tot = 0
    ok_formula = True
    groups = newg + ["A", "B", "z1", "z2"]
    sizes = [6, 6, 6, 6, 6, 1, 1, 1, 1]
    from itertools import product as P_
    missing_vectors = 0
    # evaluate membership by class lookup across all parts
    def missing_classes(cl):
        for p in st.parts:
            idx = []
            for g in p.gids:
                c = cl[g]
                if c not in p.cls[p.gids.index(g)]:
                    return False
                idx.append(p.cls[p.gids.index(g)].index(c))
            if not p.T[tuple(idx)]:
                return False
        return True
    for w in P_(*(range(s + 1) for s in sizes)):
        cl = {g: (L.ZERO if wi == 0 else (L.ONE if wi == s else (L.MEVEN if wi % 2 == 0 else L.MODD)))
              for g, wi, s in zip(groups, w, sizes)}
        m = missing_classes(cl)
        r = [w[k] % 2 for k in range(3)]
        mixed = all(0 < w[k] < 6 for k in range(5))
        dbl_even = w[3] % 2 == 0 and w[4] % 2 == 0
        t = (1 + w[7] + w[8]) % 2
        formula = mixed and dbl_even and (t == (w[5] + w[6] + 1 + sum(r)) % 2)
        if m != formula:
            ok_formula = False
        missing_vectors += m
    out["conversion_bed"] = dict(missing_weight_vectors=missing_vectors, formula_matches_every_vector=ok_formula)
    # 7b V-derived bed: V=3..8 mixed with pi(V)=1+z1+z2; double V twice -> A,B;
    #    convert (3 crosses, 3 five-payment tests, 2 doubles); U=(v5,v6), P=(x,y)
    def vbed(skip_first=False, no_tests=False):
        st = L.State.__new__(L.State)
        st.q = 6; st.next_name = 9; st.npay = 100; st.log = []; st.birth_payers = {}
        st.groups = {"z1": [1], "z2": [2], "V": list(range(3, 9))}
        st.group_of = {n: g for g, v in st.groups.items() for n in v}
        T = np.zeros((2, 2, 2), dtype=bool)
        for z1 in (0, 1):
            for z2 in (0, 1):
                for v in (0, 1):
                    T[z1, z2, v] = (v == (1 + z1 + z2) % 2)
        st.parts = [L.Part(["z1", "z2", "V"], [[L.ZERO, L.ONE], [L.ZERO, L.ONE], [L.MEVEN, L.MODD]], T)]
        def pay(a, b):
            ok, f = st.pay(a, b)
            if not ok:
                raise RuntimeError((a, b))
            return f
        def five(X):
            x = sorted(X)
            Y = pay(x[0], x[1]); Z = pay(x[2], x[3]); Q = pay(Y[0], Y[1]); pay(x[4], Y[2]); pay(Z[0], Q[0])
        A = pay(3, 4); B = pay(5, 6)
        ks = [pay(A[j], B[j]) for j in range(3)]
        crossg = []
        for j, z in enumerate(ks):
            if no_tests or (skip_first and j == 0):
                crossg.append(st.group_of[z[0]])
                continue
            five(z)
        pay(A[3], A[4]); pay(B[3], B[4])
        pay(7, 8); gu = st.npay
        pay(A[5], B[5]); gp = st.npay
        i = st.part_index_of_group(gu)
        gids, rows = st.part_relation(i)
        order = ["z1", "z2", gu, gp] + crossg
        lists = set()
        for r in rows:
            d = dict(zip(gids, r))
            if any(g not in d for g in order):
                continue
            if not all(d[g] in (L.MEVEN, L.MODD) for g in [gu, gp] + crossg):
                continue
            lists.add("".join(str(par(d[g], 1)) if g in ("z1", "z2") else ("1" if d[g] == L.MODD else "0") for g in order))
        return sorted(lists)
    out["V_bed_all_tests"] = vbed()
    out["V_bed_first_sign_free"] = vbed(skip_first=True)
    out["V_bed_no_tests_count"] = len(vbed(no_tests=True))
    # 8 reading price products, from the independent readings (four_readers.json):
    #   named = product of the named prices; origins = times the interchangeable
    #   pairs 15, 6, 12, 6 per reader; family = product of 2/(n_f d) with
    #   n_f = 24 + 4j the family's names before payment j and d the payers' degree
    rd = json.load(open(__file__.rsplit("/", 1)[0] + "/four_readers.json"))
    def products(steps):
        named = prod(Fraction(x["price"]) for x in steps)
        mult = [15, 6, 12, 6] * (len(steps) // 4)
        origins = named * prod(mult)
        fam = prod(Fraction(2, (24 + 4 * j) * x["deg"][0]) for j, x in enumerate(steps))
        return dict(named=str(named), origins=str(origins), family=str(fam))
    out["reading_products"] = dict(single_U=products(rd["history1"]["single_U"]),
                                   two_readers_h2_U_then_P=products(rd["history2"]["U_then_P"]["steps"]),
                                   two_readers_h1_U_then_Q=products(rd["history1"]["U_then_Q"]["steps"]))
    # 9 the eight final payers before collection: one part of 8, its missing
    #   words, and dependence on the four pair sums only
    payer8 = {}
    for h in (1, 2):
        st76 = states_cache[h][76]
        i = st76.part_index_of_group(3)
        gids, rows = st76.part_relation(i)
        words = st76.missing_count(i)
        sums = {}
        for r in rows:
            d = dict(zip(gids, r))
            sV = 1 if d[3] == L.MODD else 0
            sp = [(par(d[11 + 2 * k], 1) + par(d[12 + 2 * k], 1)) % 2 for k in range(3)]
            sums.setdefault((sV,) + tuple(sp), set()).add(tuple(d[g] for g in range(11, 17)))
        only_sums = all(len(v) == (2 ** 3) for v in sums.values())   # each sum pattern: all 8 letter choices
        payer8["history%d" % h] = dict(part_names=len(st76.part_names(i)), groups=gids, missing_words=words,
                                       sum_patterns=sorted("".join(map(str, k)) for k in sums),
                                       depends_only_on_pair_sums=only_sums)
    out["eight_payers_before_collection"] = payer8
    print(json.dumps(out, indent=1, default=str))
    json.dump(out, open(__file__.rsplit("/", 1)[0] + "/four_stages.json", "w"), indent=1, default=str)


if __name__ == "__main__":
    main()
