"""(v) the other choice of the third payment (within: the first two names of
the first new issue) in one copy at a time; (vi) the copy applied once more
to the four outputs.  First history.  Engines C (four_law) and B (turn_block
composite) are compared.
"""
import json
import sys
import time
from fractions import Fraction
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import turn_common as C  # noqa: E402
import turn_transfer as TT  # noqa: E402
import turn_readings as TR  # noqa: E402

HERE = __file__.rsplit("/", 1)[0]


def groupsets(info, l):
    I = info[l]
    if I["third"] == "across":
        comp = I["A"][1:] + I["B"][1:] + I["C"]
    else:
        comp = I["A"][2:] + I["B"] + I["C"]
    return comp, I["D"]


def main(skip_fl_second=False):
    t0 = time.time()
    out = {}
    # (v)
    var = {}
    for X in C.ORDER:
        thirds = {l: ("within" if l == X else "across") for l in C.ORDER}
        st, rec, sched, info = TR.state_after_transfer(thirds)
        comp = C.composite(sched.pays)
        cg = {l: groupsets(info, l)[0] for l in C.ORDER}
        D = {l: info[l]["D"] for l in C.ORDER}
        desc = {l: cg[l] + D[l] for l in C.ORDER}
        outs = comp.parity_lists([D[l] for l in C.ORDER])
        tot = comp.parity_lists([desc[l] for l in C.ORDER])
        outs_fl = C.fl_part_lists(st, [D[l] for l in C.ORDER])
        tot_fl = C.fl_part_lists(st, [desc[l] for l in C.ORDER])
        # legality and prices of the transfer itself in this variant
        st2, rec2 = C.fl_cut()
        trows = TT.run_steps(st2, sched.pays)
        rows, stx, scx, verdict = TR.reading(st, sched, ["U", "P"], info, "UP")
        var["%s within" % X] = dict(
            outputs=sorted(map(C.lstr, outs)), totals_22=sorted(map(C.lstr, tot)),
            never_odd_together=C.minimal_never_together(outs),
            four_law_agrees=(outs == outs_fl and tot == tot_fl),
            transfer_all_legal=all(r["legal"] for r in trows), transfer_agree=all(r["agree"] for r in trows),
            transfer_prices=[r["price"] for r in trows],
            U_then_P=verdict, U_then_P_rows=rows, U_then_P_agree=all(r["agree"] for r in rows))
    out["v_variants"] = var
    # (vi) second copy on the four outputs
    st, rec, sched, info = TR.state_after_transfer()
    D1 = {l: info[l]["D"] for l in C.ORDER}
    info2 = {}
    for l in C.ORDER:
        info2[l] = sched.copy_issue(D1[l], "across")
    # legality and prices of the 16 further payments by the composite engine
    # (every competitor: the outside population is unchanged and all eligible)
    rows = []
    for k in range(16, 32):
        a, b, Y = sched.pays[k]
        cb = C.composite(sched.pays[:k])
        G, lg, dg, fe = C.comp_menu(cb)
        e = C.OUTSIDE_NAMES + fe
        legal = cb.legal(a, b)
        legal_def = C.composite(sched.pays[:k + 1]).nonempty()
        rows.append(dict(k=k + 1, pair=[a, b], legal=legal, legal_definition=legal_def, e=e,
                         deg=[dg[a], dg[b]], price=str(C.T.price(e, dg[a], dg[b]) if legal else 0)))
    comp = C.composite(sched.pays)
    c1 = {l: groupsets(info, l)[0] for l in C.ORDER}
    c2 = {l: groupsets(info2, l)[0] for l in C.ORDER}
    D2 = {l: info2[l]["D"] for l in C.ORDER}
    outs2 = comp.parity_lists([D2[l] for l in C.ORDER])
    trip = comp.parity_lists([c1[l] for l in C.ORDER] + [c2[l] for l in C.ORDER] + [D2[l] for l in C.ORDER])
    trip_keys = set((C.lstr(t[:4]), C.lstr(t[4:8]), C.lstr(t[8:])) for t in trip)
    # supporting words of every second-output list, by the requirement moved
    # back to the cut and by the system of rules from the original eight
    cut = json.load(open(HERE + "/turn_cut.json"))
    rest = {int(k): v for k, v in cut["rest_word"].items()}
    net = C.T.SatNet([tuple(r["pair"]) for r in rec] + [tuple(p[:2]) for p in sched.pays], q=6)
    sup = {}
    for tgt in sorted(outs2):
        w = C.supporting_word(comp, [D2[l] for l in C.ORDER], tgt)
        back = C.backward_family_factored(w, sched.pays)
        full = dict(rest)
        full.update(w)
        sup[C.lstr(tgt)] = dict(backward_missing=back, cnf_missing=net.missing(full))
    sec = dict(second_outputs=sorted(map(C.lstr, outs2)),
               never_odd_together=C.minimal_never_together(outs2),
               triples=len(trip_keys),
               triples_list=sorted(trip_keys),
               first_companions_lists=sorted(set(k[0] for k in trip_keys)),
               second_companions_lists=sorted(set(k[1] for k in trip_keys)),
               payments_all_legal=all(r["legal"] and r["legal_definition"] for r in rows),
               second_copy_rows=rows, supporting_words=sup,
               family_missing_words=comp.count_missing())
    if not skip_fl_second:
        st2, rec2 = C.fl_cut()
        for a, b, Y in sched.pays:
            ok, fr = st2.pay(a, b, check=False)
            assert ok and fr == Y
        sec["four_law_second_outputs"] = sorted(map(C.lstr, C.fl_part_lists(st2, [D2[l] for l in C.ORDER])))
    out["vi_second_copy"] = sec
    out["seconds"] = time.time() - t0
    json.dump(out, open(HERE + "/turn_variants.json", "w"), indent=1, default=str)
    for k, v in out["v_variants"].items():
        print(k, v["outputs"], v["totals_22"], v["never_odd_together"], v["four_law_agrees"], v["U_then_P"], v["U_then_P_agree"])
    print({k: v for k, v in sec.items() if k != "triples_list"})


if __name__ == "__main__":
    main(skip_fl_second=("--with-fl" not in sys.argv))
