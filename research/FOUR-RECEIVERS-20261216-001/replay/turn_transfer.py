"""(i), (ii), (iii) second half, (vii) first part: the frozen transfer on
the first history, checked by two engines and from the original eight.

Engine C: the first test's independent law module four_law.py on the whole
population (every competitor), continued from the collected cut.
Engine B: turn_block.py, the requirement moved back to the collected cut
over classes of whole births, composed through the collected lists L.
Literal: the one-issue tables of turn_onefamily.py (22 names, every word).
From the seed: the system of rules (CNF) on whole words of all 392 names.
"""
import json
import random
import sys
import time
from fractions import Fraction
import numpy as np
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import turn_lib as T  # noqa: E402
import turn_block as TB  # noqa: E402
import turn_common as C  # noqa: E402
import turn_onefamily as OF  # noqa: E402

HERE = __file__.rsplit("/", 1)[0]


def transfer_schedule(thirds=None):
    thirds = thirds or {l: "across" for l in C.ORDER}
    s = C.Sched()
    info = {}
    for lab in C.ORDER:
        info[lab] = s.copy_issue(C.ISSUES[lab], thirds[lab])
    return s, info


def run_steps(st, pays, start=0, label=None):
    """pay pays[start:] on four_law state st and with the composite engine,
    comparing legality, eligible count, degrees and price"""
    rows = []
    for k in range(start, len(pays)):
        a, b, Y = pays[k]
        comp = C.composite(pays[:k])
        after = C.composite(pays[:k + 1])
        legal_def = after.nonempty()
        r = C.fl_step(st, a, b)
        if all(len(bl.issues) == 1 or isinstance(bl, TB.JoinedBlock) for bl in comp.blocks):
            G, legal, deg, fam_e = C.comp_menu(comp)
            e_mine = C.OUTSIDE_NAMES + fam_e
            lg = comp.legal(a, b)
            pr_mine = T.price(e_mine, deg[a], deg[b]) if lg else Fraction(0)
            rows.append(dict(k=k + 1, pair=[a, b], legal=r["legal"], legal_mine_criterion=lg,
                             legal_mine_definition=legal_def,
                             e=r["e"], e_mine=e_mine, deg=r["deg"], deg_mine=[deg[a], deg[b]],
                             price=str(r["price"]), price_mine=str(pr_mine), origin=r["origin"],
                             part_size_before=r["part_size"], fresh=r["fresh"],
                             agree=(r["legal"] == lg == legal_def and r["e"] == e_mine and
                                    r["deg"] == [deg[a], deg[b]] and r["price"] == pr_mine)))
        else:
            # a payment has joined two issues' lineages: the composite engine
            # checks legality by definition only; menus and prices are four_law's
            rows.append(dict(k=k + 1, pair=[a, b], legal=r["legal"], legal_mine_definition=legal_def,
                             e=r["e"], deg=r["deg"], price=str(r["price"]), price_mine="not computed (joined lineages)",
                             origin=r["origin"], part_size_before=r["part_size"], fresh=r["fresh"],
                             agree=(r["legal"] == legal_def)))
        if not r["legal"]:
            break
    return rows


def literal_tables():
    out = {}
    for third in ("across", "within"):
        for sign in (0, 1):
            stages, legal, pays = OF.copy_stages(sign, third)
            out[(third, sign)] = stages[-1]
    return out


def literal_map(info_lab, six):
    """literal names 1..30 -> actual names"""
    x = sorted(six)
    m = {i + 1: x[i] for i in range(6)}
    for base, key in ((7, "A"), (13, "B"), (19, "C"), (25, "D")):
        for t in range(6):
            m[base + t] = info_lab[key][t]
    return m


def main():
    t0 = time.time()
    out = {}
    st, rec = C.fl_cut()
    sched, info = transfer_schedule()
    out["schedule"] = {lab: dict(pairs=[list(p[:2]) for p in sched.pays[4 * i:4 * i + 4]],
                                 A=info[lab]["A"], B=info[lab]["B"], C=info[lab]["C"], D=info[lab]["D"])
                       for i, lab in enumerate(C.ORDER)}
    rows = run_steps(st, sched.pays)
    out["payments"] = rows
    out["all_agree"] = all(r["agree"] for r in rows)
    prod = Fraction(1)
    prod_or = Fraction(1)
    for r in rows:
        prod *= Fraction(r["price"])
        prod_or *= Fraction(r["price"]) * r["origin"]
    out["transfer_named_product"] = str(prod)
    out["transfer_origin_product"] = str(prod_or)
    out["population_after"] = len(st.living())
    receivers = set(x for l in C.ORDER for x in C.ISSUES[l])
    out["all_24_spent"] = not (receivers & set(st.living()))
    comps, factors, legal, deg, e = C.fl_family_parts(st)
    out["parts_after_four_law"] = [len(c) for c in comps]
    out["factors_after_four_law"] = [len(c) for c in factors]
    out["eligible_after"] = e
    comp = C.composite(sched.pays)
    G, lg, dg, fe = C.comp_menu(comp)
    parts_mine = comp.parts(G, lg)
    out["parts_after_mine"] = [len(c) for c in parts_mine]
    out["parts_agree"] = sorted(parts_mine) == comps
    fam = C.family_living(sched.pays)
    out["family_complete_menu"] = all(dg[x] == len(fam) - 1 for x in fam)
    out["family_degrees"] = sorted(set(dg.values()))

    # ------------------------------------------------------------ (ii)
    D = {l: info[l]["D"] for l in C.ORDER}
    comp_g = {l: info[l]["A"][1:] + info[l]["B"][1:] + info[l]["C"] for l in C.ORDER}
    desc = {l: comp_g[l] + D[l] for l in C.ORDER}
    groups16 = []
    for l in C.ORDER:
        groups16 += [info[l]["A"][1:], info[l]["B"][1:], info[l]["C"], info[l]["D"]]
    outs = comp.parity_lists([D[l] for l in C.ORDER])
    compt = comp.parity_lists([comp_g[l] for l in C.ORDER])
    tot22 = comp.parity_lists([desc[l] for l in C.ORDER])
    vec16 = comp.parity_lists(groups16)
    joint = comp.parity_lists([comp_g[l] for l in C.ORDER] + [D[l] for l in C.ORDER])
    by_comp = {}
    for j in joint:
        by_comp.setdefault(C.lstr(j[:4]), set()).add(C.lstr(j[4:]))
    ii = dict(outputs=sorted(map(C.lstr, outs)), companions_totals=sorted(map(C.lstr, compt)),
              totals_22=sorted(map(C.lstr, tot22)), parity_vectors_16=len(vec16),
              outputs_by_companions_total={k: sorted(v) for k, v in sorted(by_comp.items())},
              joint_pairs=len(joint),
              never_odd_together=C.minimal_never_together(outs),
              down_closure_of_L=sorted(map(C.lstr, C.down_closure(C.LCUT))),
              outputs_equal_down_closure=(outs == C.down_closure(C.LCUT)),
              missing_words_family=comp.count_missing())
    # four_law on the same state
    ii["four_law"] = dict(
        outputs=sorted(map(C.lstr, C.fl_part_lists(st, [D[l] for l in C.ORDER]))),
        companions_totals=sorted(map(C.lstr, C.fl_part_lists(st, [comp_g[l] for l in C.ORDER]))),
        totals_22=sorted(map(C.lstr, C.fl_part_lists(st, [desc[l] for l in C.ORDER]))),
        parity_vectors_16=len(C.fl_part_lists(st, groups16)),
        joint_pairs=len(C.fl_part_lists(st, [comp_g[l] for l in C.ORDER] + [D[l] for l in C.ORDER])))
    fam_parts = [i for i in range(len(st.parts)) if max(st.part_names(i)) > 464]
    ii["four_law"]["missing_words_family"] = int(np.prod([st.missing_count(i) for i in fam_parts]))
    # literal composition: per issue the literal table at the cut sign
    LT = literal_tables()
    per_sign = {}
    for sign in (0, 1):
        Lf = LT[("across", sign)]
        comp_lit = [8, 9, 10, 11, 12, 14, 15, 16, 17, 18] + list(range(19, 25))
        per_sign[sign] = Lf.group_parity_lists([comp_lit, list(range(25, 31))])
    lit_outs = set()
    lit_joint = set()
    for l in C.LCUT:
        for pick in __import__("itertools").product(*[per_sign[v] for v in l]):
            lit_joint.add(tuple(p[0] for p in pick) + tuple(p[1] for p in pick))
            lit_outs.add(tuple(p[1] for p in pick))
    ii["literal_composition"] = dict(outputs=sorted(map(C.lstr, lit_outs)), joint_pairs=len(lit_joint),
                                     missing_words=sum(__import__("math").prod([LT[("across", v)].count() for v in l]) for l in C.LCUT))
    ii["three_methods_agree"] = (ii["outputs"] == ii["four_law"]["outputs"] == ii["literal_composition"]["outputs"]
                                 and ii["joint_pairs"] == ii["four_law"]["joint_pairs"] == ii["literal_composition"]["joint_pairs"]
                                 and ii["companions_totals"] == ii["four_law"]["companions_totals"]
                                 and ii["totals_22"] == ii["four_law"]["totals_22"]
                                 and ii["parity_vectors_16"] == ii["four_law"]["parity_vectors_16"]
                                 and ii["missing_words_family"] == ii["four_law"]["missing_words_family"] == int(ii["literal_composition"]["missing_words"]))
    # supporting words: by the backward evaluator from the cut and by CNF from the seed
    cut = json.load(open(HERE + "/turn_cut.json"))
    rest = {int(k): v for k, v in cut["rest_word"].items()}
    allpairs = [tuple(r["pair"]) for r in rec] + [tuple(p[:2]) for p in sched.pays]
    net = T.SatNet(allpairs, q=6)
    sup = {}
    allL = [tuple((s >> (3 - i)) & 1 for i in range(4)) for s in range(16)]
    for tgt in allL:
        key = C.lstr(tgt)
        if tgt in outs:
            w = C.supporting_word(comp, [D[l] for l in C.ORDER], tgt)
            back = bool(C.backward_family([w], sched.pays)[0])
            full = dict(rest)
            full.update(w)
            sat = net.missing(full)
            sig = {l: sum(w[x] for x in desc[l]) % 2 for l in C.ORDER}
            sup[key] = dict(allowed=True, word="".join(str(w[x]) for x in sorted(w)),
                            cut_signs=C.lstr([sig[l] for l in C.ORDER]),
                            backward_missing=back, cnf_missing=sat)
        else:
            S = [i for i in range(4) if tgt[i] == 1]
            reason = ("no member of L has odd signs on all of %s; an output can be odd only where "
                      "its issue's sign at the cut is odd (one-issue table, sign 0: output even on all "
                      "837,000 missing words)" % "".join(C.ORDER[i] for i in S))
            assert not any(all(l[i] == 1 for i in S) for l in C.LCUT)
            sup[key] = dict(allowed=False, reason=reason)
    ii["supporting_words"] = sup
    out["ii"] = ii

    # ------------------------------------------------------------ (iii) slices of the actual state
    slices = {}
    rng = random.Random(20261216)
    for li, lab in enumerate(C.ORDER):
        Lmap = literal_map(info[lab], C.ISSUES[lab])
        for sign in (0, 1):
            ell = [l for l in C.LCUT if l[li] == sign][0]
            w = C.supporting_word(comp, [desc[l] for l in C.ORDER], ell)
            assert bool(C.backward_family([w], sched.pays)[0])
            # other issues: reached signs and ok, from the fixed word
            other_ok = True
            other_sets = []
            for lj, l2 in enumerate(C.ORDER):
                if l2 == lab:
                    continue
                pays2 = [p for p in sched.pays if p[0] in set(C.ISSUES[l2]) | set(sum([info[l2][k] for k in "ABCD"], []))]
                blk = TB.Block([(l2, C.ISSUES[l2])], pays2)
                names = blk.living
                W = np.array([[w[x] for x in names]], dtype=np.uint8)
                okw, mk = blk._backward(W, names)
                other_ok &= bool(okw[0])
                other_sets.append((lj, TB.mask_tuples(int(mk[0]), 1)))
            pays_i = [p for p in sched.pays if p[0] in set(C.ISSUES[lab]) | set(sum([info[lab][k] for k in "ABCD"], []))]
            blk = TB.Block([(lab, C.ISSUES[lab])], pays_i)
            Lf = LT[("across", sign)]
            names_lit = Lf.names
            names_act = [Lmap[x] for x in names_lit]
            assert sorted(names_act) == sorted(blk.living)
            n = len(names_act)
            idx = np.arange(1 << n, dtype=np.int64)
            sl = np.zeros(1 << n, dtype=bool)
            CH = 1 << 17
            for c0 in range(0, 1 << n, CH):
                ii_ = idx[c0:c0 + CH]
                W = ((ii_[:, None] >> (n - 1 - np.arange(n))[None, :]) & 1).astype(np.uint8)
                okw, mk = blk._backward(W, names_act)
                good = okw.copy()
                # product of reached sets with the fixed others must lie in L
                for s_i in (0, 1):
                    has = ((mk >> s_i) & 1).astype(bool)
                    for combo in __import__("itertools").product(*[s for _, s in other_sets]):
                        full = [None] * 4
                        full[li] = s_i
                        for (lj, _), t in zip(other_sets, combo):
                            full[lj] = t[0]
                        if tuple(full) not in set(C.LCUT):
                            good &= ~has
                sl[c0:c0 + CH] = good & other_ok
            diff = int((sl != Lf.T).sum())
            # CNF samples on whole words
            miss = np.flatnonzero(sl)
            allw = np.flatnonzero(~sl)
            sample_m = rng.sample(list(miss), 40)
            near = []
            for i in rng.sample(list(miss), 40):
                j = int(i) ^ (1 << rng.randrange(n))
                near.append(j)
            sample_a = rng.sample(list(allw), 20) + near
            bad = 0
            cnt = 0
            for i in sample_m + sample_a:
                full = dict(rest)
                full.update(w)
                for k, x in enumerate(names_act):
                    full[x] = int((int(i) >> (n - 1 - k)) & 1)
                cnt += 1
                if net.missing(full) != bool(sl[int(i)]):
                    bad += 1
            slices["%s sign %d" % (lab, sign)] = dict(list_used=C.lstr(ell), slice_missing=int(sl.sum()),
                                                      literal_one_issue=Lf.count(),
                                                      disagreements_with_literal=diff,
                                                      cnf_words=cnt, cnf_disagreements=bad)
    out["iii_slices"] = slices
    out["seconds"] = time.time() - t0
    json.dump(out, open(HERE + "/turn_transfer.json", "w"), indent=1, default=str)
    print(json.dumps({k: v for k, v in out.items() if k not in ("payments",)}, indent=1, default=str)[:6000])
    for r in rows:
        print(r["k"], r["pair"], r["legal"], r["e"], r["deg"], r["price"], r["agree"])


if __name__ == "__main__":
    main()
