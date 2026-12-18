"""(iv) the readings, (vii) parts and two pairs after U's output is read odd,
(ix) the free draw in two readings.  Each reading starts from a fresh copy
of the state after the sixteen payments of the frozen transfer (first
history).  Every price counts every competitor in the whole population.
Engine C (four_law) and engine B (turn_block composite) are compared at
every payment.
"""
import itertools
import json
import sys
import time
from fractions import Fraction
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import turn_lib as T  # noqa: E402
import turn_common as C  # noqa: E402
import turn_transfer as TT  # noqa: E402

HERE = __file__.rsplit("/", 1)[0]


def state_after_transfer(thirds=None):
    st, rec = C.fl_cut()
    sched, info = TT.transfer_schedule(thirds)
    for a, b, Y in sched.pays:
        ok, fr = st.pay(a, b)
        assert ok and fr == Y
    return st, rec, sched, info


def clone(st, sched):
    s2 = C.Sched(sched.nxt)
    s2.pays = list(sched.pays)
    return st.copy(), s2


def reading(st, sched, outs_seq, info, label):
    """read the outputs in outs_seq in order on one copy; stop at a refusal"""
    st, sched = clone(st, sched)
    rows = []
    for lab in outs_seq:
        six = info[lab]["D"]
        x = sorted(six)
        born = []
        for k in range(4):
            if k == 0:
                a, b = x[0], x[1]
            elif k == 1:
                a, b = x[2], x[3]
            elif k == 2:
                a, b = x[4], born[0][0]
            else:
                a, b = x[5], born[1][0]
            Y = list(range(sched.nxt, sched.nxt + 6))
            r = TT.run_steps(st, sched.pays + [(a, b, Y)], start=len(sched.pays))[0]
            r["label"] = "%s test %d" % (lab, k + 1)
            rows.append(r)
            if not r["legal"]:
                return rows, st, sched, ("refused at %s test payment %d" % (lab, k + 1))
            sched.nxt += 6
            sched.pays.append((a, b, Y))
            born.append(Y)
    return rows, st, sched, "completed"


def menu_info(st, sched):
    comps, factors, legal, deg, e = C.fl_family_parts(st)
    comp = C.composite(sched.pays)
    G, lg, dg, fe = C.comp_menu(comp)
    pm = comp.parts(G, lg)
    return dict(parts=[len(c) for c in comps], factors=[len(c) for c in factors],
                parts_mine=[len(c) for c in pm], agree=(sorted(pm) == comps),
                e=e, e_mine=C.OUTSIDE_NAMES + fe), comps, comp, legal, deg, e


def all_legal_pairs(st):
    """every legal pair of the whole population under four_law, with price"""
    legal, deg, e = st.menu()
    pairs = []
    for p in st.parts:
        gs = p.gids
        for i, g in enumerate(gs):
            for h in gs[i:]:
                key = (g, h) if (g, h) in legal else (h, g)
                if not legal.get(key, False):
                    continue
                ng, nh = sorted(st.groups[g]), sorted(st.groups[h])
                if g == h:
                    for a, b in itertools.combinations(ng, 2):
                        pairs.append((a, b))
                else:
                    for a in ng:
                        for b in nh:
                            pairs.append((a, b))
    return pairs, deg, e


def classify(a, b, info, fam_desc):
    D = {l: set(info[l]["D"]) for l in C.ORDER}
    for l in ("U", "P", "Q", "R"):
        if a in D[l] and b in D[l]:
            return "both in %s's output" % l
    da = [l for l in C.ORDER if a in D[l]]
    db = [l for l in C.ORDER if b in D[l]]
    if da and db:
        return "one in each of the outputs of %s and %s" % tuple(sorted(da + db, key=C.ORDER.index))
    ia = [l for l in C.ORDER if a in fam_desc[l]]
    ib = [l for l in C.ORDER if b in fam_desc[l]]
    if ia and ib:
        if ia == ib:
            return "among the other descendants of %s" % ia[0]
        return "descendants of two issues (%s, %s), not both outputs" % tuple(sorted(ia + ib, key=C.ORDER.index))
    if not ia and not ib:
        return "rest of the population"
    return "family with rest (never legal)"


def descendants(sched):
    res, anc = C.issue_of_payment(sched.pays)
    fam = {l: set() for l in C.ORDER}
    for x, s in anc.items():
        if len(s) == 1:
            fam[next(iter(s))].add(x)
    return fam


def finish_test(st, sched, six, drawn):
    """the drawn pair (two names of an intact six) is taken as the test's
    first double; finish the four-payment test; return verdict, price"""
    st, sched = clone(st, sched)
    a, b = drawn
    Y0 = list(range(sched.nxt, sched.nxt + 6))
    ok, fr = st.pay(a, b)
    assert ok and fr == Y0
    sched.nxt += 6
    sched.pays.append((a, b, Y0))
    rest = [x for x in sorted(six) if x not in drawn]
    plan = [(rest[0], rest[1]), None, None]
    born = [Y0]
    price = Fraction(1)
    rows = []
    for k in range(3):
        if k == 0:
            p, q = plan[0]
        elif k == 1:
            p, q = rest[2], born[0][0]
        else:
            p, q = rest[3], born[1][0]
        Y = list(range(sched.nxt, sched.nxt + 6))
        r = TT.run_steps(st, sched.pays + [(p, q, Y)], start=len(sched.pays))[0]
        rows.append(r)
        if not r["legal"]:
            return "refused at test payment %d" % (k + 2), Fraction(0), rows
        price *= Fraction(r["price"])
        sched.nxt += 6
        sched.pays.append((p, q, Y))
        born.append(Y)
    return "completed", price, rows


def free_draw_classes(st, sched, info):
    pairs, deg, e = all_legal_pairs(st)
    fam = descendants(sched)
    cls = {}
    tot = Fraction(0)
    for a, b in pairs:
        pr = T.price(e, deg[a], deg[b])
        c = classify(a, b, info, fam)
        d = cls.setdefault(c, dict(pairs=0, chance=Fraction(0)))
        d["pairs"] += 1
        d["chance"] += pr
        tot += pr
    return cls, tot, len(pairs)


def main():
    t0 = time.time()
    out = {}
    st0, rec, sched0, info = state_after_transfer()
    D = {l: info[l]["D"] for l in C.ORDER}
    out["outputs"] = D
    # (iv) single readings
    singles = {}
    for lab in C.ORDER:
        rows, st, sc, verdict = reading(st0, sched0, [lab], info, lab)
        singles[lab] = dict(verdict=verdict, rows=rows,
                            product=str(__import__("math").prod([Fraction(r["price"]) for r in rows])))
    out["iv_single"] = singles
    seqs = {}
    for seq in (["U", "P"], ["U", "Q"], ["U", "R"], ["U", "Q", "R"], ["U", "P", "R"], ["U", "R", "Q"]):
        rows, st, sc, verdict = reading(st0, sched0, seq, info, "".join(seq))
        prod = Fraction(1)
        for r in rows:
            prod *= Fraction(r["price"])
        seqs[" then ".join(seq)] = dict(verdict=verdict, rows=rows, product=str(prod if verdict == "completed" else 0))
    out["iv_sequences"] = seqs
    out["iv_all_agree"] = all(r["agree"] for v in list(singles.values()) + list(seqs.values()) for r in v["rows"])

    # (vii) parts after transfer and after U's output read odd
    mi0, comps0, comp0, legal0, deg0, e0 = menu_info(st0, sched0)
    out["vii_parts_after_transfer"] = mi0
    rows, stU, scU, verdict = reading(st0, sched0, ["U"], info, "U")
    assert verdict == "completed"
    miU, compsU, compU, legalU, degU, eU = menu_info(stU, scU)
    out["vii_parts_after_U_read"] = miU
    out["vii_parts_after_U_read_names"] = [[min(c), max(c), len(c)] for c in compsU]
    lp = {}
    for (x, y, tag) in ((D["P"][0], D["R"][0], "P output with R output"),
                        (D["Q"][0], D["R"][0], "Q output with R output"),
                        (D["P"][0], D["Q"][0], "P output with Q output")):
        lg_fl = stU.pair_price(x, y) > 0
        lg_mine = compU.legal(x, y)
        lp[tag] = dict(pair=[x, y], legal=lg_fl, legal_mine=lg_mine)
    out["vii_pairs"] = lp
    legal, deg, e = stU.menu()
    out["vii_named_pair_inside_P_output"] = dict(pair=D["P"][:2], price=str(stU.pair_price(D["P"][0], D["P"][1])),
                                                 deg=deg[D["P"][0]], e=e)
    out["vii_named_pair_inside_Q_output"] = dict(pair=D["Q"][:2], price=str(stU.pair_price(D["Q"][0], D["Q"][1])),
                                                 deg=deg[D["Q"][0]], e=e)
    out["vii_named_pair_inside_R_output"] = dict(pair=D["R"][:2], price=str(stU.pair_price(D["R"][0], D["R"][1])),
                                                 deg=deg[D["R"][0]], e=e)
    # (ix) first reading: after transfer and U's output read odd
    cls, tot, npairs = free_draw_classes(stU, scU, info)
    fin = {}
    for lab in ("P", "Q", "R"):
        verdict, price, frows = finish_test(stU, scU, D[lab], (D[lab][0], D[lab][1]))
        c = cls["both in %s's output" % lab]
        fin[lab] = dict(verdict=verdict, finishing_price=str(price), class_chance=str(c["chance"]),
                        record=str(c["chance"] * price), rows=frows)
    out["ix_first"] = dict(classes={k: dict(pairs=v["pairs"], chance=str(v["chance"])) for k, v in sorted(cls.items())},
                           total=str(tot), legal_pairs=npairs, finish=fin)
    # (ix) second reading, A: at the collected cut (payment 80), before the transfer
    stc, recc = C.fl_cut()
    sc = C.Sched()
    pairs, degc, ec = all_legal_pairs(stc)
    clsA = {}
    totA = Fraction(0)
    for a, b in pairs:
        pr = T.price(ec, degc[a], degc[b])
        lab = None
        for l in C.ORDER:
            if a in C.ISSUES[l] and b in C.ISSUES[l]:
                lab = l
        if lab is None:
            ia = [l for l in C.ORDER if a in C.ISSUES[l]]
            ib = [l for l in C.ORDER if b in C.ISSUES[l]]
            key = "across two receiving issues" if (ia and ib) else "rest of the population"
        else:
            key = "both in %s" % lab
        d = clsA.setdefault(key, dict(pairs=0, chance=Fraction(0)))
        d["pairs"] += 1
        d["chance"] += pr
        totA += pr
    finA = {}
    for lab in ("P", "Q", "R"):
        st2 = stc.copy()
        s2 = C.Sched()
        six = C.ISSUES[lab]
        a, b = six[0], six[1]
        Y0 = s2.pay(a, b)
        ok, fr = st2.pay(a, b)
        assert ok and fr == Y0
        # read U odd (four-payment test on U at the cut)
        xs = C.ISSUES["U"]
        rowsU = []
        born = []
        okU = True
        for k in range(4):
            if k == 0:
                p, q = xs[0], xs[1]
            elif k == 1:
                p, q = xs[2], xs[3]
            elif k == 2:
                p, q = xs[4], born[0][0]
            else:
                p, q = xs[5], born[1][0]
            Y = list(range(s2.nxt, s2.nxt + 6))
            r = TT.run_steps(st2, s2.pays + [(p, q, Y)], start=len(s2.pays))[0]
            rowsU.append(r)
            if not r["legal"]:
                okU = False
                break
            s2.nxt += 6
            s2.pays.append((p, q, Y))
            born.append(Y)
        priceU = __import__("math").prod([Fraction(r["price"]) for r in rowsU])
        rest = [x for x in six if x not in (a, b)]
        born2 = [Y0]
        rowsX = []
        verdict = "completed"
        for k in range(3):
            if k == 0:
                p, q = rest[0], rest[1]
            elif k == 1:
                p, q = rest[2], born2[0][0]
            else:
                p, q = rest[3], born2[1][0]
            Y = list(range(s2.nxt, s2.nxt + 6))
            r = TT.run_steps(st2, s2.pays + [(p, q, Y)], start=len(s2.pays))[0]
            rowsX.append(r)
            if not r["legal"]:
                verdict = "refused at test payment %d" % (k + 2)
                break
            s2.nxt += 6
            s2.pays.append((p, q, Y))
            born2.append(Y)
        priceX = __import__("math").prod([Fraction(r["price"]) for r in rowsX]) if verdict == "completed" else Fraction(0)
        cc = clsA["both in %s" % lab]["chance"]
        finA[lab] = dict(U_read=okU, U_price=str(priceU), verdict=verdict, finishing_price=str(priceX),
                         class_chance=str(cc), record=str(cc * priceU * priceX), rowsU=rowsU, rowsX=rowsX)
    out["ix_second_at_collected_cut"] = dict(classes={k: dict(pairs=v["pairs"], chance=str(v["chance"])) for k, v in sorted(clsA.items())},
                                             total=str(totA), finish=finA)
    # (ix) second reading, B: at the cut after the transfer, before any reading
    pairs, degt, et = all_legal_pairs(st0)
    fam = descendants(sched0)
    clsB = {}
    totB = Fraction(0)
    for a, b in pairs:
        pr = T.price(et, degt[a], degt[b])
        c = classify(a, b, info, fam)
        d = clsB.setdefault(c, dict(pairs=0, chance=Fraction(0)))
        d["pairs"] += 1
        d["chance"] += pr
        totB += pr
    finB = {}
    for lab in ("P", "Q", "R"):
        st2, s2 = clone(st0, sched0)
        a, b = D[lab][0], D[lab][1]
        Y0 = s2.pay(a, b)
        ok, fr = st2.pay(a, b)
        assert ok and fr == Y0
        rowsU, st3, s3, vU = reading(st2, s2, ["U"], info, "U")
        priceU = __import__("math").prod([Fraction(r["price"]) for r in rowsU])
        rest = [x for x in D[lab] if x not in (a, b)]
        born2 = [Y0]
        rowsX = []
        verdict = "completed"
        for k in range(3):
            if k == 0:
                p, q = rest[0], rest[1]
            elif k == 1:
                p, q = rest[2], born2[0][0]
            else:
                p, q = rest[3], born2[1][0]
            Y = list(range(s3.nxt, s3.nxt + 6))
            r = TT.run_steps(st3, s3.pays + [(p, q, Y)], start=len(s3.pays))[0]
            rowsX.append(r)
            if not r["legal"]:
                verdict = "refused at test payment %d" % (k + 2)
                break
            s3.nxt += 6
            s3.pays.append((p, q, Y))
            born2.append(Y)
        priceX = __import__("math").prod([Fraction(r["price"]) for r in rowsX]) if verdict == "completed" else Fraction(0)
        cc = clsB["both in %s's output" % lab]["chance"]
        finB[lab] = dict(U_read=vU, U_price=str(priceU), verdict=verdict, finishing_price=str(priceX),
                         class_chance=str(cc), record=str(cc * priceU * priceX), rowsU=rowsU, rowsX=rowsX)
    out["ix_second_after_transfer"] = dict(classes={k: dict(pairs=v["pairs"], chance=str(v["chance"])) for k, v in sorted(clsB.items())},
                                           total=str(totB), finish=finB)
    # price of the preparation (80 payments) for whole-record prices
    prep = Fraction(1)
    for r in rec:
        prep *= Fraction(r["price"])
    out["preparation_named_price"] = str(prep)
    tr = json.load(open(HERE + "/turn_transfer.json"))
    out["transfer_named_price"] = tr["transfer_named_product"]
    out["seconds"] = time.time() - t0
    json.dump(out, open(HERE + "/turn_readings.json", "w"), indent=1, default=str)


if __name__ == "__main__":
    main()
