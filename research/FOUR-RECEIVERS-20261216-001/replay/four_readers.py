"""Readings on U, P, Q, R with every competitor, on both histories.

Four-payment reader on an intact six x1..x6: (x1,x2)->A, (x3,x4)->B,
(x5,a1)->C, (x6,b1)->D.  Each reader works on a separate copy of the state
at collection.  Prices are the named-pair chances under the weighting of
free growth (uniform eligible first name, uniform legal partner), with every
part of the whole population competing.  Also: the first menu difference
between the histories under naming by birth rank, and with P and Q
exchanged; the double prices after U is read odd; the paid last trial.
"""
import json
import sys
from fractions import Fraction
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import four_histories as fh  # noqa: E402

RECV = {"U": 77, "P": 78, "Q": 79, "R": 80}


def menu_signature(st, swap=None):
    """Canonical menu: parts as frozensets of groups with group sizes, and
    the set of legal group pairs.  swap maps gids (for exchanging P and Q)."""
    legal, deg, e = st.menu()
    sw = (lambda g: swap.get(g, g)) if swap else (lambda g: g)
    parts = frozenset(frozenset((sw(g), len(st.groups[g])) for g in p.gids) for p in st.parts)
    lp = frozenset(frozenset((sw(a), sw(b))) for (a, b), v in legal.items() if v)
    return parts, lp, e


def read(st, X, label):
    """Run the four-payment reader on the names of birth X; return records."""
    x = sorted(st.groups[X])
    recs = []
    plan = [(x[0], x[1]), (x[2], x[3]), None, None]
    born = []
    for k in range(4):
        if k == 0 or k == 1:
            a, b = plan[k]
        elif k == 2:
            a, b = x[4], born[0][0]
        else:
            a, b = x[5], born[1][0]
        m = st.menu()
        price = st.pair_price(a, b, m)
        ga, gb = st.group_of[a], st.group_of[b]
        ia = st.part_index_of_group(ga)
        ib = st.part_index_of_group(gb)
        ok, fresh = st.pay(a, b)
        recs.append(dict(label="%s.%d" % (label, k + 1), pair=[a, b], legal=ok, price=str(price),
                         e=m[2], deg=[m[1][a], m[1][b]],
                         same_part=(ia == ib),
                         parts_after=st.part_summary() if ok else None))
        if not ok:
            break
        born.append(fresh)
    return recs


def main():
    out = {}
    finals = {}
    for h in (1, 2):
        st, rec, info = fh.build(h)
        finals[h] = st
    swapPQ = {78: 79, 79: 78}
    for h in (1, 2):
        st0 = finals[h]
        H = {}
        # individual readers
        for nm, g in RECV.items():
            st = st0.copy()
            H["single_" + nm] = read(st, g, nm)
        # U then X
        for nm in ("P", "Q", "R"):
            st = st0.copy()
            r1 = read(st, RECV["U"], "U")
            # double prices after U read odd
            m = st.menu()
            dbl = {}
            for k2, g2 in RECV.items():
                if k2 == "U":
                    continue
                a, b = sorted(st.groups[g2])[:2]
                ip = st.part_index_of_group(g2)
                dbl[k2] = dict(price=str(st.pair_price(a, b, m)), part_size=len(st.part_names(ip)))
            r2 = read(st, RECV[nm], nm)
            path = Fraction(1)
            for r in r1 + r2:
                path *= Fraction(r["price"])
            H["U_then_" + nm] = dict(steps=r1 + r2, double_prices_after_U=dbl,
                                     second_reader_completes=(len(r2) == 4 and r2[-1]["legal"]),
                                     named_price_of_all_eight=str(path),
                                     last_trial_price=r2[-1]["price"] if len(r2) == 4 else None)
        out["history%d" % h] = H
        print("history", h)
        for k, v in H.items():
            if k.startswith("single"):
                print(" ", k, [(r["legal"], r["price"]) for r in v])
            else:
                print(" ", k, [(r["legal"], r["price"]) for r in v["steps"]], "after U:", v["double_prices_after_U"])
    # first menu difference along U then P (rank naming, and with P,Q exchanged)
    diffs = {}
    for seq in ("P", "Q", "R"):
        s1, s2 = finals[1].copy(), finals[2].copy()
        first_plain, first_swapped = None, None
        steps = [("collection", None)]
        names = []
        # menus before reading
        sig1 = menu_signature(s1)
        sig2 = menu_signature(s2)
        sig2s = menu_signature(s2, swapPQ)
        if sig1 != sig2 and first_plain is None:
            first_plain = "at collection"
        if sig1 != sig2s and first_swapped is None:
            first_swapped = "at collection"
        for who in ("U", seq):
            x1 = sorted(s1.groups[RECV[who]])
            x2 = sorted(s2.groups[RECV[who]])
            assert x1 == x2
            born1, born2 = [], []
            for k in range(4):
                if k < 2:
                    a, b = x1[2 * k], x1[2 * k + 1]
                else:
                    a, b = x1[k + 2], born1[k - 2][0]
                ok1, f1 = s1.pay(a, b)
                ok2, f2 = s2.pay(a, b)
                lab = "%s.%d" % (who, k + 1)
                if ok1 != ok2:
                    if first_plain is None:
                        first_plain = "legality of %s differs (h1 %s, h2 %s)" % (lab, ok1, ok2)
                    break
                born1.append(f1)
                born2.append(f2)
                sig1 = menu_signature(s1)
                sig2 = menu_signature(s2)
                if sig1 != sig2 and first_plain is None:
                    first_plain = "menu after %s" % lab
                # exchanged comparison: same reading of the same lineage is U then (P on h1, Q on h2);
                # here we compare the plain sequences with P,Q names exchanged on h2
                sig2s = menu_signature(s2, swapPQ)
                if sig1 != sig2s and first_swapped is None:
                    first_swapped = "menu after %s" % lab
            else:
                continue
            break
        diffs["U_then_" + seq] = dict(first_difference_rank_naming=first_plain,
                                      first_difference_with_P_Q_exchanged_on_history2=first_swapped)
    out["menu_differences"] = diffs
    print(json.dumps(diffs, indent=1))
    # lineage-matched comparison: U then P on h1 against U then Q on h2, every step's price and menu
    s1, s2 = finals[1].copy(), finals[2].copy()
    r1 = read(s1, 77, "U") + read(s1, 78, "P")
    r2 = read(s2, 77, "U") + read(s2, 79, "Q")
    out["lineage_matched_U_then_partner"] = dict(
        history1_U_then_P=[(r["legal"], r["price"]) for r in r1],
        history2_U_then_Q=[(r["legal"], r["price"]) for r in r2],
        equal=[(r["legal"], r["price"]) for r in r1] == [(r["legal"], r["price"]) for r in r2])
    print(out["lineage_matched_U_then_partner"])
    json.dump(out, open(__file__.rsplit("/", 1)[0] + "/four_readers.json", "w"), indent=1, default=str)


if __name__ == "__main__":
    main()
