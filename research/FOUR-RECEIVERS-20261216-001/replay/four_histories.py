"""Build the two histories of the frozen design from one original eight,
payment by payment, with the independent law of four_law.py.

Reading of the design used here (stated in the review note):
 1      double the seed on its first two names
 2-5    four crosses (seed remainder i-th unused, first new six i-th unused):
        W, V, S, T
 6-10   five-payment odd test on W: (x1,x2)->Y, (x3,x4)->Z, (y1,y2)->Q',
        (x5,y3), (z1,q1)
 11-16  V doubles (v1,v2),(v3,v4) and S,T crosses (s_i,t_i), i=1..4;
        history 1: V,V,ST1,ST2,ST3,ST4 ; history 2: ST1,ST2,V,V,ST3,ST4;
        birth ranks A..F in that order
 17-76  for (A,B),(C,D),(E,F) in order: crosses (a_i,b_i) i=1..3, five-payment
        test on each of the three new sixes in order, doubles (a4,a5),(b4,b5)
 77-80  U=(v5,v6), P=(a6,b6), Q=(c6,d6), R=(e6,f6)
"""
import json
import sys
from fractions import Fraction
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from four_law import State  # noqa: E402


def five_test(st, X, rec, tag):
    """X: list of the six names of an intact issue (sorted)."""
    x = sorted(X)
    Y = do(st, x[0], x[1], rec, tag + ".Y")
    Z = do(st, x[2], x[3], rec, tag + ".Z")
    Qp = do(st, Y[0], Y[1], rec, tag + ".Q")
    E4 = do(st, x[4], Y[2], rec, tag + ".x5y3")
    E5 = do(st, Z[0], Qp[0], rec, tag + ".z1q1")
    return [Y, Z, Qp, E4, E5]


def four_test(st, X, rec, tag, stop_on_refusal=True):
    x = sorted(X)
    A = do(st, x[0], x[1], rec, tag + ".A")
    B = do(st, x[2], x[3], rec, tag + ".B")
    C = do(st, x[4], A[0], rec, tag + ".C")
    D = do(st, x[5], B[0], rec, tag + ".D", allow_refusal=True)
    return A, B, C, D


def do(st, a, b, rec, label, allow_refusal=False):
    menu = st.menu()
    price = st.pair_price(a, b, menu)
    mult = st.origin_multiplicity(a, b)
    legal_, deg, e = menu
    ga, gb = st.group_of[a], st.group_of[b]
    ia, ib = st.part_index_of_group(ga), st.part_index_of_group(gb)
    csize = len(st.part_names(ia)) if ia == ib else None
    ok, fresh = st.pay(a, b)
    entry = dict(step=len([r for r in rec if r["legal"]]) + 1 if ok else None,
                 label=label, pair=[a, b], legal=ok,
                 payer_births=[ga, gb], e=e, deg=[deg[a], deg[b]],
                 part_size=csize, price=str(price), origin_mult=mult,
                 origin_price=str(price * mult),
                 fresh=fresh, parts_after=st.part_summary() if ok else None)
    rec.append(entry)
    if not ok and not allow_refusal:
        raise RuntimeError("refused: %s %s" % (label, (a, b)))
    return fresh


def build(history, stop_before_receivers=False, rec=None, receivers=True):
    st = State()
    rec = [] if rec is None else rec
    I1 = do(st, 1, 2, rec, "seed double")
    W = do(st, 3, I1[0], rec, "W")
    V = do(st, 4, I1[1], rec, "V")
    S = do(st, 5, I1[2], rec, "S")
    T = do(st, 6, I1[3], rec, "T")
    five_test(st, W, rec, "W-test")
    vd = [(V[0], V[1]), (V[2], V[3])]
    stx = [(S[i], T[i]) for i in range(4)]
    if history == 1:
        order = [("V1", vd[0]), ("V2", vd[1]), ("ST1", stx[0]), ("ST2", stx[1]), ("ST3", stx[2]), ("ST4", stx[3])]
    else:
        order = [("ST1", stx[0]), ("ST2", stx[1]), ("V1", vd[0]), ("V2", vd[1]), ("ST3", stx[2]), ("ST4", stx[3])]
    issues = {}
    lineage = {}
    for rank, (lab, (a, b)) in zip("ABCDEF", order):
        issues[rank] = do(st, a, b, rec, "%s=%s" % (rank, lab))
        lineage[rank] = lab
    survivors = {}
    for r1, r2 in (("A", "B"), ("C", "D"), ("E", "F")):
        I, J = issues[r1], issues[r2]
        X = [do(st, I[i], J[i], rec, "%s%s-cross%d" % (r1, r2, i + 1)) for i in range(3)]
        for k, Xk in enumerate(X):
            five_test(st, Xk, rec, "%s%s-test%d" % (r1, r2, k + 1))
        do(st, I[3], I[4], rec, "%s-double" % r1)
        do(st, J[3], J[4], rec, "%s-double" % r2)
        survivors[r1 + r2] = (I[5], J[5])
    if stop_before_receivers or not receivers:
        return st, rec, dict(V=V, issues=issues, lineage=lineage, survivors=survivors)
    Uu = do(st, V[4], V[5], rec, "U")
    Pp = do(st, *survivors["AB"], rec, "P")
    Qq = do(st, *survivors["CD"], rec, "Q")
    Rr = do(st, *survivors["EF"], rec, "R")
    return st, rec, dict(V=V, issues=issues, lineage=lineage, survivors=survivors,
                         U=Uu, P=Pp, Q=Qq, R=Rr)


if __name__ == "__main__":
    import time
    out = {}
    for h in (1, 2):
        t0 = time.time()
        st, rec, info = build(h)
        dt = time.time() - t0
        path_price = Fraction(1)
        origin_price = Fraction(1)
        for r in rec:
            path_price *= Fraction(r["price"])
            origin_price *= Fraction(r["origin_price"])
        out["history%d" % h] = dict(steps=rec, info={k: v for k, v in info.items()},
                                    named_path_price=str(path_price),
                                    origin_path_price=str(origin_price),
                                    final_parts=st.part_summary(), seconds=dt)
        print("history", h, "payments", st.npay, "living", len(st.living()), "time %.1fs" % dt)
        print(" final parts", st.part_summary())
        print(" named path price", path_price)
    json.dump(out, open(__file__.rsplit("/", 1)[0] + "/four_histories.json", "w"), indent=1, default=str)
