"""Remaining numbers of turnover.md and draw.md: parity vectors of the
sixteen groups under the within choice (composite engine), the totals over
each first output's descendants after the second copy (composite), complete
menus after U's output is read odd (four_law), family prices of the second
reading of the free draw, and the parity vectors after a payment between
companions of U and P (composite, JoinedBlock): the output lists.
"""
import json
import sys
from fractions import Fraction as F
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import turn_common as C  # noqa: E402
import turn_readings as TR  # noqa: E402
import turn_transfer as TT  # noqa: E402

HERE = __file__.rsplit("/", 1)[0]


def main():
    out = {}
    # within choice: parity vectors of the sixteen groups
    pv = {}
    for X in C.ORDER:
        thirds = {l: ("within" if l == X else "across") for l in C.ORDER}
        s, info = TT.transfer_schedule(thirds)
        comp = C.composite(s.pays)
        groups = []
        for l in C.ORDER:
            I = info[l]
            if I["third"] == "across":
                groups += [I["A"][1:], I["B"][1:], I["C"], I["D"]]
            else:
                groups += [I["A"][2:], I["B"], I["C"], I["D"]]
        pv[X] = len(comp.parity_lists(groups))
    out["within: parity vectors of the sixteen groups"] = pv
    # second copy: totals over each first output's 22 descendants
    s, info = TT.transfer_schedule()
    info2 = {l: s.copy_issue(info[l]["D"]) for l in C.ORDER}
    comp = C.composite(s.pays)
    tot = comp.parity_lists([info2[l]["A"][1:] + info2[l]["B"][1:] + info2[l]["C"] + info2[l]["D"] for l in C.ORDER])
    out["second copy: totals over each first output's descendants"] = sorted(map(C.lstr, tot))
    # complete menus after U's output is read odd
    st0, rec, sched0, info0 = TR.state_after_transfer()
    rows, stU, scU, v = TR.reading(st0, sched0, ["U"], info0, "U")
    legal, deg, e = stU.menu()
    comp_ok = True
    allparts = []
    comps, factors, lg, dg, ee = C.fl_family_parts(stU)
    fam_names = set(x for c in comps for x in c)
    for i in range(len(stU.parts)):
        names = set(stU.part_names(i))
        if names & fam_names:
            continue
        allparts.append(sorted(names))
    allparts += comps
    for p in allparts:
        if any(deg[x] != len(p) - 1 for x in p):
            comp_ok = False
    out["after U read: every part a complete menu"] = comp_ok
    out["after U read: part sizes"] = sorted(len(p) for p in allparts)
    # family prices of the second reading (at the collected cut)
    R = json.load(open(HERE + "/turn_readings.json"))
    fam = {}
    for lab in ("Q", "R"):
        f = R["ix_second_at_collected_cut"]["finish"][lab]
        pf = F(1)
        for r in f["rowsU"] + f["rowsX"]:
            pf *= F(1, r["e"] - C.OUTSIDE_NAMES) * (F(1, r["deg"][0]) + F(1, r["deg"][1]))
        drawn = F(1, 24) * F(2, 23)
        fam[lab] = dict(after_the_draw=str(pf), with_one_named_pair=str(pf * drawn))
    out["draw reading 2: family prices"] = fam
    # parity vectors after the U-P companion payment
    s, info = TT.transfer_schedule()
    s.pay(490, 514)
    comp = C.composite(s.pays)
    out["after U-P companion payment: output lists (composite)"] = sorted(map(C.lstr, comp.parity_lists([info[l]["D"] for l in C.ORDER])))
    json.dump(out, open(HERE + "/turn_extra2.json", "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
