"""Further numbers of turnover.md checked after the blind replay (engine C,
four_law, unless said otherwise; the composite engine where marked).

 (a) the second history: transfer, lists, parts, readings and prices, against
     the first with P and Q exchanged;
 (b) the last-birth control: copies in the order U, Q, R, P, the newest
     output read, then the two-draw record (both payers of the second of the
     next two global draws issued at the first), on both histories;
 (c) parts after each output alone is read odd;
 (d) where the permissions first differ: the menu under exchanges of two
     issues' descendants, after the transfer and after each payment of U's
     reader;
 (e) the reader on each third new issue C alone, and C of U then C of P;
 (f) the ordinary rule handed the actual parts at the cut, then the transfer;
 (g) the five-payment counterexample to the sentence on one setting of the
     companions, by the requirement moved back to the seed on single words;
 (h) for the withdrawn sentence: supplied starts with an exterior whose sign
     lists, taken over all settings, are closed under going below.
"""
import itertools
import json
import sys
import time
from fractions import Fraction
import numpy as np
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import four_histories as fh  # noqa: E402
import four_ordinary as FO  # noqa: E402
import turn_common as C  # noqa: E402
import turn_lib as T  # noqa: E402
import turn_readings as TR  # noqa: E402
import turn_transfer as TT  # noqa: E402

HERE = __file__.rsplit("/", 1)[0]


def fl_read(st, sched, six):
    """four-payment reader on four_law state (modified in place); rows"""
    x = sorted(six)
    rows = []
    born = []
    for k in range(4):
        a, b = [(x[0], x[1]), (x[2], x[3]), (x[4], None), (x[5], None)][k]
        if k == 2:
            b = born[0][0]
        if k == 3:
            b = born[1][0]
        legal, deg, e = st.menu()
        pr = st.pair_price(a, b, (legal, deg, e))
        ok, fr = st.pay(a, b)
        rows.append(dict(pair=[a, b], legal=ok, price=str(pr), e=e, deg=[deg[a], deg[b]]))
        if not ok:
            return rows, False
        sched.nxt += 6
        sched.pays.append((a, b, fr))
        born.append(fr)
    return rows, True


def build_after_transfer(history, order=("U", "P", "Q", "R")):
    st, rec, info0 = fh.build(history)
    s = C.Sched()
    info = {}
    for lab in order:
        info[lab] = s.copy_issue(C.ISSUES[lab])
    for a, b, Y in s.pays:
        ok, fr = st.pay(a, b)
        assert ok and fr == Y
    return st, rec, s, info


def part_sizes_family(st):
    comps, factors, legal, deg, e = C.fl_family_parts(st)
    return sorted((len(c) for c in comps), reverse=True)


def two_draw_record(st):
    """chance that both payers of the second draw were issued at the first"""
    legal, deg, e = st.menu()
    total = Fraction(0)
    classes = 0
    for p in st.parts:
        gs = p.gids
        for i, g in enumerate(gs):
            for h in gs[i:]:
                key = (g, h) if (g, h) in legal else (h, g)
                if not legal.get(key, False):
                    continue
                ng, nh = sorted(st.groups[g]), sorted(st.groups[h])
                if g == h:
                    if len(ng) < 2:
                        continue
                    a, b = ng[0], ng[1]
                    mult = len(ng) * (len(ng) - 1) // 2
                else:
                    a, b = ng[0], nh[0]
                    mult = len(ng) * len(nh)
                p1 = T.price(e, deg[a], deg[b])
                s2 = st.copy()
                ok, fr = s2.pay(a, b, check=False)
                assert ok
                l2, d2, e2 = s2.menu()
                p2 = Fraction(0)
                for y1, y2 in itertools.combinations(fr, 2):
                    p2 += s2.pair_price(y1, y2, (l2, d2, e2))
                total += mult * p1 * p2
                classes += 1
    return total, classes


def main():
    t0 = time.time()
    out = {}
    # (a) second history
    st1, rec1, s1, info1 = build_after_transfer(1)
    st2, rec2, s2, info2 = build_after_transfer(2)
    D = {l: info1[l]["D"] for l in C.ORDER}
    desc = {l: info1[l]["A"][1:] + info1[l]["B"][1:] + info1[l]["C"] + info1[l]["D"] for l in C.ORDER}
    sec = {}
    sec["cut lists"] = None
    sec["outputs"] = sorted(map(C.lstr, C.fl_part_lists(st2, [D[l] for l in C.ORDER])))
    sec["totals_22"] = sorted(map(C.lstr, C.fl_part_lists(st2, [desc[l] for l in C.ORDER])))
    sec["parts"] = part_sizes_family(st2)
    # transfer prices on the second history
    stc2, rc2 = fh.build(2)[:2]
    pr2 = []
    for a, b, Y in s2.pays:
        r = C.fl_step(stc2, a, b)
        pr2.append(str(r["price"]))
    stc1 = fh.build(1)[0]
    pr1 = []
    for a, b, Y in s1.pays:
        r = C.fl_step(stc1, a, b)
        pr1.append(str(r["price"]))
    sec["transfer prices equal the first's"] = pr1 == pr2
    reads = {}
    for seq in (["U"], ["P"], ["Q"], ["R"], ["U", "P"], ["U", "Q"], ["U", "R"]):
        res = {}
        for h, st, s in ((1, st1, s1), (2, st2, s2)):
            stx, sx = st.copy(), C.Sched(s.nxt)
            rows = []
            verdict = "completed"
            for lab in seq:
                r, ok = fl_read(stx, sx, D[lab])
                rows += r
                if not ok:
                    verdict = "refused at %s test payment %d" % (lab, len(r))
                    break
            res[h] = dict(verdict=verdict, pays=(verdict == "completed"), payments_tried=len(rows),
                          prices=[x["price"] for x in rows])
        reads["".join(seq)] = res
    sec["readings"] = {k: dict(first=v[1]["verdict"], second=v[2]["verdict"]) for k, v in reads.items()}
    swap = {"U": "U", "P": "Q", "Q": "P", "R": "R"}
    def key(r):
        return (r["pays"], r["payments_tried"], tuple(r["prices"]))
    sec["readings: second equals first with P and Q exchanged"] = all(
        key(reads["".join(seq)][2]) == key(reads["".join(swap[x] for x in seq)][1])
        for seq in (["U"], ["P"], ["Q"], ["R"], ["U", "P"], ["U", "Q"], ["U", "R"]))
    sec["reading prices"] = {k: {str(h): v[h]["prices"] for h in (1, 2)} for k, v in reads.items()}
    out["a_second_history"] = sec
    # (b) last-birth control
    lb = {}
    for h in (1, 2):
        st, rec, s, info = build_after_transfer(h, order=("U", "Q", "R", "P"))
        newest = info["P"]["D"]
        assert newest == list(range(579, 585))
        rows, ok = fl_read(st, s, newest)
        parts = part_sizes_family(st)
        t1 = time.time()
        chance, classes = two_draw_record(st)
        lb[h] = dict(reader=[r["price"] for r in rows], reader_pays=ok, parts_after=parts,
                     record_chance=str(chance), classes=classes, seconds=time.time() - t1)
    lb["difference"] = str(Fraction(lb[1]["record_chance"]) - Fraction(lb[2]["record_chance"]))
    out["b_last_birth"] = lb
    # (c) parts after each output alone is read odd
    pc = {}
    for lab in C.ORDER:
        stx, sx = st1.copy(), C.Sched(s1.nxt)
        r, ok = fl_read(stx, sx, D[lab])
        comps, factors, legal, deg, e = C.fl_family_parts(stx)
        pc[lab] = dict(pays=ok, parts=sorted((len(c) for c in comps), reverse=True))
    out["c_parts_after_single_readings"] = pc
    # (d) menu under exchanges of two issues' descendants
    def lineage_map(a, b):
        """name map exchanging the descendants of issues a and b (birth offsets)"""
        oa, ob = C.ORDER.index(a), C.ORDER.index(b)
        m = {}
        for x in range(489, 585):
            k = (x - 489) // 24
            if k == oa:
                m[x] = x + 24 * (ob - oa)
            elif k == ob:
                m[x] = x + 24 * (oa - ob)
        return m

    def menu_names(st):
        legal, deg, e = st.menu()
        pairs = set()
        for p in st.parts:
            for i, g in enumerate(p.gids):
                for h in p.gids[i:]:
                    key = (g, h) if (g, h) in legal else (h, g)
                    if legal.get(key, False):
                        for x in st.groups[g]:
                            for y in st.groups[h]:
                                if x != y:
                                    pairs.add(frozenset((x, y)))
        return pairs

    def invariant(pairs, m):
        return all(frozenset(m.get(x, x) for x in pr) in pairs for pr in pairs)

    inv = {"P with Q": [], "P with R": [], "Q with R": []}
    stx, sx = st1.copy(), C.Sched(s1.nxt)
    x = sorted(D["U"])
    born = []
    for k in range(5):
        pairs = menu_names(stx)
        for tag in inv:
            a, b = tag.split(" with ")
            inv[tag].append(invariant(pairs, lineage_map(a, b)))
        if k == 4:
            break
        p, q = [(x[0], x[1]), (x[2], x[3]), (x[4], None), (x[5], None)][k]
        if k == 2:
            q = born[0][0]
        if k == 3:
            q = born[1][0]
        ok, fr = stx.pay(p, q)
        born.append(fr)
    out["d_menu_invariant_after_0_to_4_payments_of_U_reader"] = inv
    # (e) readers on the third new issues C
    ce = {}
    for lab in C.ORDER:
        stx, sx = st1.copy(), C.Sched(s1.nxt)
        r, ok = fl_read(stx, sx, info1[lab]["C"])
        ce["C of %s alone" % lab] = ok
    stx, sx = st1.copy(), C.Sched(s1.nxt)
    r1, ok1 = fl_read(stx, sx, info1["U"]["C"])
    r2, ok2 = fl_read(stx, sx, info1["P"]["C"])
    prod = Fraction(1)
    for r in r1 + r2:
        prod *= Fraction(r["price"])
    ce["C of U then C of P"] = dict(pays=ok1 and ok2, named_product=str(prod))
    # composite check of the same
    sc = C.Sched(s1.nxt)
    sc.pays = list(s1.pays)
    sc.test(info1["U"]["C"])
    sc.test(info1["P"]["C"])
    ce["C of U then C of P, composite nonempty"] = C.composite(sc.pays).nonempty()
    out["e_C_readers"] = ce
    # (f) ordinary rule from the actual parts at the cut, through the transfer
    stc = fh.build(1)[0]
    parts = [set(stc.part_names(i)) for i in range(len(stc.parts))]
    ordn = FO.Ordinary(parts, stc.groups, next_name=stc.next_name, nextgid=stc.npay + 1)
    rows = []
    for a, b, Y in s1.pays:
        po = ordn.price(a, b)
        legal, deg, e = stc.menu()
        pl = stc.pair_price(a, b, (legal, deg, e))
        rows.append(dict(pair=[a, b], ordinary=str(po), law=str(pl), ordinary_parts_of_family=None))
        if po > 0:
            ordn.pay(a, b)
        stc.pay(a, b)
    out["f_ordinary_from_cut_through_transfer"] = rows
    # (g) the five-payment counterexample, by the requirement moved back to the seed
    pays = [(1, 2, list(range(9, 15))), (9, 10, list(range(15, 21))), (11, 12, list(range(21, 27))),
            (15, 21, list(range(27, 33))), (13, 14, list(range(33, 39)))]
    living = [3, 4, 5, 6, 7, 8] + list(range(16, 21)) + list(range(22, 27)) + list(range(27, 33)) + list(range(33, 39))

    def seedpred(base):
        s = sum(base[k].astype(np.int64) for k in range(1, 9))
        return (s % 2 == 0) & (s > 0) & (s < 8)
    ext = {3: 1, 4: 1, 5: 0, 6: 0, 7: 0, 8: 0}
    # Sigma at the exterior after the first payment: signs of 9-14 among missing words
    sig = set()
    for w in itertools.product((0, 1), repeat=6):
        word = dict(ext)
        word.update(dict(zip(range(9, 15), w)))
        W = np.array([[word[n] for n in [3, 4, 5, 6, 7, 8] + list(range(9, 15))]], dtype=np.uint8)
        if T.backward_missing(W, [3, 4, 5, 6, 7, 8] + list(range(9, 15)), pays[:1], list(range(1, 9)), seedpred)[0]:
            sig.add(sum(w) % 2)

    def outputs_shown(A5):
        """output parities among missing words with the first untouched five = A5,
        the second untouched five and C mixed even (kappa = 0 when A5 even)"""
        shown = set()
        for dw in itertools.product((0, 1), repeat=6):
            word = dict(ext)
            word.update(dict(zip(range(16, 21), A5)))
            word.update(dict(zip(range(22, 27), (1, 1, 0, 0, 0))))
            word.update(dict(zip(range(27, 33), (1, 1, 0, 0, 0, 0))))
            word.update(dict(zip(range(33, 39), dw)))
            W = np.array([[word[n] for n in living]], dtype=np.uint8)
            if T.backward_missing(W, living, pays, list(range(1, 9)), seedpred)[0]:
                shown.add(sum(dw) % 2)
        return sorted(shown)
    out["g_counterexample"] = dict(sigma_at_exterior=sorted(sig),
                                   outputs_with_first_five_constant=outputs_shown((0, 0, 0, 0, 0)),
                                   outputs_with_first_five_mixed_even=outputs_shown((1, 1, 0, 0, 0)))
    # (h) supplied starts with an exterior whose union of sign lists is closed
    # under going below: the union then passes through the copy unchanged
    import random
    import turn_theorem as TH
    tabs = TH.literal_lookup()
    rng = random.Random(20261216)
    cases = [{(0, 0): {(0, 0)}, (1, 1): {(1, 0)}},
             {(0, 0): {(0, 0)}, (0, 1): {(1, 0)}, (1, 0): {(0, 1)}},
             {(0, 0): {(0, 0)}, (1, 1): {(1, 0)}, (0, 1): {(0, 1)}}]
    hres = []
    for A in cases:
        union = set().union(*A.values())
        down = C.down_closure([tuple(list(x) + [0, 0])[:2] for x in union]) if False else set()
        downc = set()
        for x in union:
            for sub in itertools.product(*[(0, 1) if v else (0,) for v in x]):
                downc.add(sub)
        res = TH.run_case(2, {x: set(S) for x, S in A.items()}, ("across", "across"), True, tabs, rng)
        hres.append(dict(assignment={"".join(map(str, x)): sorted("".join(map(str, s)) for s in S) for x, S in A.items()},
                         union=sorted("".join(map(str, s)) for s in union), union_closed_below=(downc == union),
                         **res))
    out["h_closed_unions"] = hres
    out["seconds"] = time.time() - t0
    json.dump(out, open(HERE + "/turn_extra.json", "w"), indent=1, default=str)
    print(json.dumps({k: v for k, v in out.items() if k != "f_ordinary_from_cut_through_transfer"}, indent=1, default=str)[:5000])
    for r in rows:
        print(r)


if __name__ == "__main__":
    main()
