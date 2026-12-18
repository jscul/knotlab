"""(viii) one payment between a companion of U and a companion of P (of Q,
of R), on a fresh copy of the state after the frozen transfer, with no
output paid and no test; several choices of the two companion names.  Also,
for the explanation by the companions: one companion payment (inside one
issue, or with a companion of another issue) made first, then U's output
read and P's output read on the same copy.
First history; engines C (four_law) and B (turn_block composite) compared.
"""
import json
import sys
import time
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import turn_common as C  # noqa: E402
import turn_transfer as TT  # noqa: E402
import turn_readings as TR  # noqa: E402

HERE = __file__.rsplit("/", 1)[0]


def companions(info, l):
    I = info[l]
    return dict(A=I["A"][1:], B=I["B"][1:], C=I["C"])


def describe_parts(parts, info, newY):
    """label each part by what it contains"""
    lab = {}
    for l in C.ORDER:
        I = info[l]
        for k in "ABCD":
            for x in I[k]:
                lab[x] = "%s.%s" % (l, k)
    for x in newY:
        lab[x] = "new"
    out = []
    for p in parts:
        cnt = {}
        for x in p:
            key = lab.get(x, "other")
            cnt[key] = cnt.get(key, 0) + 1
        out.append(dict(size=len(p), contents=dict(sorted(cnt.items()))))
    return sorted(out, key=lambda d: -d["size"])


def main():
    t0 = time.time()
    out = {}
    st0, rec, sched0, info = TR.state_after_transfer()
    D = {l: info[l]["D"] for l in C.ORDER}
    cu = companions(info, "U")
    choices = []
    for X in ("P", "Q", "R"):
        cx = companions(info, X)
        for gu, gx in (("A", "A"), ("C", "C"), ("B", "C"), ("A", "B")):
            choices.append((X, gu, gx, cu[gu][0], cx[gx][0]))
    res = {}
    for X, gu, gx, a, b in choices:
        st, sc = TR.clone(st0, sched0)
        Y = list(range(sc.nxt, sc.nxt + 6))
        r = TT.run_steps(st, sc.pays + [(a, b, Y)], start=len(sc.pays))[0]
        key = "U.%s %d with %s.%s %d" % (gu, a, X, gx, b)
        if not r["legal"]:
            res[key] = dict(legal=False, row=r)
            continue
        sc.nxt += 6
        sc.pays.append((a, b, Y))
        comps, factors, legal, deg, e = C.fl_family_parts(st)
        comp = C.composite(sc.pays)
        if True:
            G, lg, dg, fe = C.comp_menu(comp)
            pm = comp.parts(G, lg)
        else:
            pm = None
        outs = comp.parity_lists([D[l] for l in C.ORDER])
        outs_fl = C.fl_part_lists(st, [D[l] for l in C.ORDER])
        res[key] = dict(legal=True, price=r["price"], agree_step=r["agree"],
                        parts_four_law=describe_parts(comps, info, Y),
                        factors_four_law=[len(f) for f in factors],
                        parts_mine=(describe_parts(pm, info, Y) if pm is not None else "not computed"),
                        parts_agree=((sorted(pm) == comps) if pm is not None else None),
                        outputs=sorted(map(C.lstr, outs)), outputs_four_law=sorted(map(C.lstr, outs_fl)),
                        never_odd_together=C.minimal_never_together(outs))
    out["viii"] = res
    # the explanation by the companions: one companion payment, then U then P
    pre = {}
    cp = companions(info, "P")
    cq = companions(info, "Q")
    for tag, a, b in (("inside U's companions (A with B)", cu["A"][0], cu["B"][0]),
                      ("inside U's companions (double in C)", cu["C"][0], cu["C"][1]),
                      ("inside P's companions (A with B)", cp["A"][0], cp["B"][0]),
                      ("inside Q's companions (A with C)", cq["A"][0], cq["C"][0]),
                      ("U companion with P companion", cu["A"][0], cp["A"][0]),
                      ("U companion with Q companion", cu["A"][0], cq["A"][0]),
                      ("P companion with Q companion", cp["A"][0], cq["A"][0]),
                      ("Q companion with R companion", cq["A"][0], companions(info, "R")["A"][0])):
        st, sc = TR.clone(st0, sched0)
        Y = list(range(sc.nxt, sc.nxt + 6))
        r = TT.run_steps(st, sc.pays + [(a, b, Y)], start=len(sc.pays))[0]
        if not r["legal"]:
            pre[tag] = dict(pair=[a, b], legal=False)
            continue
        sc.nxt += 6
        sc.pays.append((a, b, Y))
        joined = False   # the composite engine handles one joining payment (JoinedBlock)
        if not joined:
            rows, st2, sc2, verdict = TR.reading(st, sc, ["U", "P"], info, "UP")
            rowsQ, _, _, verdictQ = TR.reading(st, sc, ["U", "Q"], info, "UQ")
            rowsU, _, _, verdictU = TR.reading(st, sc, ["U"], info, "U")
            rowsPo, _, _, verdictPo = TR.reading(st, sc, ["P"], info, "P")
            pre[tag] = dict(pair=[a, b], legal=True, price=r["price"], U_alone=verdictU, P_alone=verdictPo,
                            U_then_P=verdict, U_then_Q=verdictQ, engines="both, every payment",
                            agree=all(x["agree"] for x in rows + rowsQ + rowsU + rowsPo))
        else:
            # two lineages joined: four_law at every payment; the composite
            # engine checks legality by definition at the payment where each
            # reading stops (its whole-block evaluation is slow here)
            res2 = {}
            agree = True
            for seq in (["U", "P"], ["U", "Q"], ["U"], ["P"]):
                st2, sc2 = TR.clone(st, sc)
                verdict = "completed"
                last = None
                for lab in seq:
                    x = sorted(info[lab]["D"])
                    born = []
                    for k in range(4):
                        p_, q_ = [(x[0], x[1]), (x[2], x[3]), (x[4], None), (x[5], None)][k]
                        if k == 2:
                            q_ = born[0][0]
                        if k == 3:
                            q_ = born[1][0]
                        Yk = list(range(sc2.nxt, sc2.nxt + 6))
                        okk, frr = st2.pay(p_, q_)
                        last = (p_, q_, Yk)
                        if not okk:
                            verdict = "refused at %s test payment %d" % (lab, k + 1)
                            break
                        sc2.nxt += 6
                        sc2.pays.append((p_, q_, Yk))
                        born.append(Yk)
                    if verdict != "completed":
                        break
                mine = C.composite(sc2.pays + ([last] if verdict != "completed" else [])).nonempty()
                agree &= (mine == (verdict == "completed"))
                res2[" then ".join(seq)] = verdict
            pre[tag] = dict(pair=[a, b], legal=True, price=r["price"], U_alone=res2["U"], P_alone=res2["P"],
                            U_then_P=res2["U then P"], U_then_Q=res2["U then Q"],
                            engines="four_law at every payment; composite at the last payment of each reading",
                            agree=agree)
    out["companion_first_then_readings"] = pre
    out["seconds"] = time.time() - t0
    json.dump(out, open(HERE + "/turn_companions.json", "w"), indent=1, default=str)
    for k, v in res.items():
        print(k, v.get("price"), v.get("parts_agree"), [p["size"] for p in v.get("parts_four_law", [])], v.get("outputs"), v.get("outputs") == v.get("outputs_four_law"))
    for k, v in pre.items():
        print(k, v)


if __name__ == "__main__":
    main()
