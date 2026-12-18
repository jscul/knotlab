"""Further checks on the two histories.

 1. Complete menus: at every state of both histories (and of the readings),
    every pair inside a part is legal and every name is eligible.
 2. A sign left free on the V-derived pair: skip one of the three
    five-payment tests in the block that processes the two issues born of
    the V doubles (A,B on history 1, C,D on history 2); then the receivers
    and the readings U then P/Q.
 3. Collect the A,B issue last (order U, then the C,D issue, the E,F issue,
    the A,B issue), read it odd with the four-payment reader, then the exact
    chance, with every competitor, that both payers of the second of the
    next two global draws were issued at the first.  Also the same with the
    V-derived issue collected last on history 2 (matched by lineage).
"""
import json
import sys
from fractions import Fraction
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import four_law as L  # noqa: E402
import four_histories as fh  # noqa: E402
from four_readers import read  # noqa: E402


def complete_menu(st):
    legal, deg, e = st.menu()
    ok = e == len(st.living())
    for i, p in enumerate(st.parts):
        c = len(st.part_names(i))
        for g in p.gids:
            for n in st.groups[g]:
                if deg[n] != c - 1:
                    ok = False
    return ok


def build_variant(history, skip=None, receiver_order=("U", "AB", "CD", "EF"), check_menus=False):
    """skip: (block, k) = skip the k-th five-payment test in that block."""
    st = L.State()
    rec = []
    menus_ok = []
    do = fh.do

    def D(a, b, label):
        if check_menus:
            menus_ok.append(complete_menu(st))
        return do(st, a, b, rec, label)
    I1 = D(1, 2, "seed double")
    W = D(3, I1[0], "W"); V = D(4, I1[1], "V"); S = D(5, I1[2], "S"); T = D(6, I1[3], "T")
    x = sorted(W)
    Y = D(x[0], x[1], "W.Y"); Z = D(x[2], x[3], "W.Z"); Qp = D(Y[0], Y[1], "W.Q")
    D(x[4], Y[2], "W.x5y3"); D(Z[0], Qp[0], "W.z1q1")
    vd = [(V[0], V[1]), (V[2], V[3])]
    stx = [(S[i], T[i]) for i in range(4)]
    order = ([("V1", vd[0]), ("V2", vd[1]), ("ST1", stx[0]), ("ST2", stx[1])] if history == 1 else
             [("ST1", stx[0]), ("ST2", stx[1]), ("V1", vd[0]), ("V2", vd[1])]) + [("ST3", stx[2]), ("ST4", stx[3])]
    issues, lineage = {}, {}
    for rank, (lab, (a, b)) in zip("ABCDEF", order):
        issues[rank] = D(a, b, rank)
        lineage[rank] = lab
    surv = {}
    for r1, r2 in (("A", "B"), ("C", "D"), ("E", "F")):
        I, J = issues[r1], issues[r2]
        X = [D(I[i], J[i], "%s%s-cross%d" % (r1, r2, i + 1)) for i in range(3)]
        for k, Xk in enumerate(X):
            if skip == (r1 + r2, k):
                continue
            xx = sorted(Xk)
            Y = D(xx[0], xx[1], "t.Y"); Z = D(xx[2], xx[3], "t.Z"); Qp = D(Y[0], Y[1], "t.Q")
            D(xx[4], Y[2], "t.x5y3"); D(Z[0], Qp[0], "t.z1q1")
        D(I[3], I[4], r1 + "-double")
        D(J[3], J[4], r2 + "-double")
        surv[r1 + r2] = (I[5], J[5])
    births = {}
    for who in receiver_order:
        if who == "U":
            D(V[4], V[5], "U")
        else:
            D(surv[who][0], surv[who][1], who)
        births[who] = st.npay
    if check_menus:
        menus_ok.append(complete_menu(st))
    return st, rec, births, lineage, menus_ok


def sign_lists(st, recv_births, extra_groups=()):
    """Sign lists of the receivers (in the given order) over the missing
    words of their part; extra groups in the same part are projected away."""
    i = st.part_index_of_group(recv_births[0])
    gids, rows = st.part_relation(i)
    idx = [gids.index(b) for b in recv_births]
    others = [g for g in gids if g not in recv_births]
    sl = sorted(set(tuple(1 if r[k] == L.MODD else 0 for k in idx) for r in rows
                    if all(r[k] in (L.MEVEN, L.MODD) for k in idx)))
    return sl, [(g, len(st.groups[g])) for g in others], len(st.part_names(i))


def two_draw_record(st):
    """Exact chance that both payers of draw two were issued at draw one."""
    legal, deg, e = st.menu()
    total = Fraction(0)
    seen = 0
    for p in st.parts:
        for i, g in enumerate(p.gids):
            for h in p.gids[i:]:
                key = (g, h)
                if not legal.get(key, False):
                    continue
                a = st.groups[g][0]
                b = st.groups[h][1] if g == h else st.groups[h][0]
                mult = st.origin_multiplicity(a, b)
                pr1 = st.pair_price(a, b, (legal, deg, e))
                s2 = st.copy()
                ok, fresh = s2.pay(a, b, check=False)
                assert ok
                m2 = s2.menu()
                pr2 = Fraction(0)
                for x in range(6):
                    for y in range(x + 1, 6):
                        pr2 += s2.pair_price(fresh[x], fresh[y], m2)
                total += mult * pr1 * pr2
                seen += mult
    return total, seen


def main():
    out = {}
    # 1. complete menus on both histories
    for h in (1, 2):
        st, rec, births, lin, menus_ok = build_variant(h, check_menus=True)
        out["complete_menus_history%d" % h] = dict(states_checked=len(menus_ok), all_complete=all(menus_ok))
        print("complete menus h%d" % h, len(menus_ok), all(menus_ok), flush=True)
    # 2. a sign left free on the V-derived pair
    out["skip"] = {}
    for h in (1, 2):
        block = "AB" if h == 1 else "CD"
        for k in range(3):
            st, rec, births, lin, _ = build_variant(h, skip=(block, k))
            rb = [births[w] for w in ("U", "AB", "CD", "EF")]
            sl, others, csize = sign_lists(st, rb)
            res = dict(sign_lists_UPQR=sl, other_groups_in_receiver_part=others, receiver_part_size=csize,
                       payments=st.npay)
            for second in ("AB", "CD"):
                s2 = st.copy()
                r = read(s2, births["U"], "U") + read(s2, births[second], second)
                res["U_then_%s" % second] = [x["legal"] for x in r]
            out["skip"]["h%d_skip_%s_test%d" % (h, block, k + 1)] = res
            print("skip", h, block, k + 1, res, flush=True)
    # 3. collect A,B last, read it odd, then the two-draw record
    out["ab_last"] = {}
    for h, order, tag in ((1, ("U", "CD", "EF", "AB"), "h1_AB_last"),
                          (2, ("U", "CD", "EF", "AB"), "h2_AB_last"),
                          (2, ("U", "AB", "EF", "CD"), "h2_CD_last(V-derived last, lineage match of h1)"),
                          (1, ("U", "AB", "EF", "CD"), "h1_CD_last(ST-derived last, lineage match of h2)")):
        st, rec, births, lin, _ = build_variant(h, receiver_order=order)
        last = order[-1]
        r = read(st, births[last], last)
        rest = [births[w] for w in order[:-1]]
        parts = sorted(len(st.part_names(st.part_index_of_group(b))) for b in set(rest))
        partsets = {}
        for b in rest:
            i = st.part_index_of_group(b)
            partsets.setdefault(i, []).append(b)
        part_sizes = sorted(len(st.part_names(i)) for i in partsets)
        rec_p, seen = two_draw_record(st)
        out["ab_last"][tag] = dict(reading=[(x["legal"], x["price"]) for x in r],
                                   remaining_three_part_sizes=part_sizes,
                                   two_draw_record=str(rec_p), first_draw_pairs_counted=seen,
                                   population=len(st.living()))
        print(tag, out["ab_last"][tag], flush=True)
    a = Fraction(out["ab_last"]["h1_AB_last"]["two_draw_record"])
    b = Fraction(out["ab_last"]["h2_AB_last"]["two_draw_record"])
    out["ab_last"]["difference_h1_minus_h2"] = str(a - b)
    print("difference", a - b)
    json.dump(out, open(__file__.rsplit("/", 1)[0] + "/four_extra.json", "w"), indent=1, default=str)


if __name__ == "__main__":
    main()
