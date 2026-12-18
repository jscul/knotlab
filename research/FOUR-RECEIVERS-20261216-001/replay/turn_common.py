"""Common pieces for the turnover check: the cut, the schedules, the
composite engine over the family, the outside population, prices.
"""
import itertools
import sys
from fractions import Fraction
import numpy as np
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import four_histories as fh  # noqa: E402
import four_law as FL  # noqa: E402
import turn_lib as T  # noqa: E402
import turn_block as TB  # noqa: E402

ISSUES = {"U": list(range(465, 471)), "P": list(range(471, 477)),
          "Q": list(range(477, 483)), "R": list(range(483, 489))}
ORDER = ("U", "P", "Q", "R")
LCUT = [(0, 0, 0, 0), (0, 0, 1, 1), (0, 1, 0, 1), (0, 1, 1, 0), (1, 0, 0, 1), (1, 0, 1, 0)]
OUTSIDE_NAMES = 304   # every name outside the receiving part (turn_cut.json)


def lstr(t):
    return "".join(str(int(v)) for v in t)


class Sched:
    """Fresh names in order of payment, from the first unused name 489."""

    def __init__(self, nxt=489):
        self.nxt = nxt
        self.pays = []          # (a, b, Y)

    def pay(self, a, b):
        Y = list(range(self.nxt, self.nxt + 6))
        self.nxt += 6
        self.pays.append((a, b, Y))
        return Y

    def copy_issue(self, six, third="across"):
        x = sorted(six)
        A = self.pay(x[0], x[1])
        B = self.pay(x[2], x[3])
        C = self.pay(A[0], B[0]) if third == "across" else self.pay(A[0], A[1])
        D = self.pay(x[4], x[5])
        return dict(A=A, B=B, C=C, D=D, third=third)

    def test(self, six, stop_before_trial=False):
        x = sorted(six)
        A = self.pay(x[0], x[1])
        B = self.pay(x[2], x[3])
        C = self.pay(x[4], A[0])
        if stop_before_trial:
            return dict(A=A, B=B, C=C)
        D = self.pay(x[5], B[0])
        return dict(A=A, B=B, C=C, D=D)


def issue_of_payment(pays):
    """which cut issue each payment descends from (None if it joins two)"""
    anc = {}
    for lab, six in ISSUES.items():
        for x in six:
            anc[x] = {lab}
    res = []
    for a, b, Y in pays:
        s = anc[a] | anc[b]
        for y in Y:
            anc[y] = s
        res.append(s)
    return res, anc


def composite(pays, blocks_by=None, brute=False):
    """Composite engine for the family after `pays` (all within the family).
    Blocks: connected classes of issues under the payments."""
    res, anc = issue_of_payment(pays)
    # union of issues joined by payments
    parent = {l: l for l in ORDER}

    def find(x):
        while parent[x] != x:
            x = parent[x]
        return x
    for s in res:
        s = sorted(s)
        for o in s[1:]:
            ra, rb = find(s[0]), find(o)
            if ra != rb:
                parent[ra] = rb
    blocks = {}
    for l in ORDER:
        blocks.setdefault(find(l), []).append(l)
    blist = []
    for root, labs in sorted(blocks.items(), key=lambda kv: ORDER.index(kv[1][0])):
        bp = [p for p, s in zip(pays, res) if find(sorted(s)[0]) == root]
        bs = [s for p, s in zip(pays, res) if find(sorted(s)[0]) == root]
        cross = [k for k, s in enumerate(bs) if len(s) > 1]
        if brute or len(labs) == 1:
            blist.append(TB.Block([(l, ISSUES[l]) for l in labs], bp))
            continue
        a, b, N = bp[cross[0]]
        spent_later = any(x in N for p in bp for x in p[:2])
        if len(labs) == 2 and len(cross) == 1 and not spent_later:
            la, lb = labs
            if la not in anc[a]:
                a, b = b, a
            sub = []
            for l in (la, lb):
                sub.append(TB.Block([(l, ISSUES[l])], [p for p, s in zip(bp, bs) if s == {l}]))
            blist.append(TB.JoinedBlock(sub[0], sub[1], a, b, N))
        else:
            blist.append(TB.Block([(l, ISSUES[l]) for l in labs], bp))
    return TB.Composite(blist, LCUT, order=ORDER)


def comp_menu(comp):
    G, legal, deg = comp.menu()
    fam_e = sum(1 for x in deg if deg[x] > 0)
    return G, legal, deg, fam_e


def fl_cut():
    st, rec, info = fh.build(1)
    return st, rec


def fl_step(st, a, b):
    """price etc. under four_law, then pay"""
    legal, deg, e = st.menu()
    pr = st.pair_price(a, b, (legal, deg, e))
    mult = st.origin_multiplicity(a, b)
    ga, gb = st.group_of[a], st.group_of[b]
    ia, ib = st.part_index_of_group(ga), st.part_index_of_group(gb)
    same = ia == ib
    csize = len(st.part_names(ia)) if same else None
    ok, fresh = st.pay(a, b)
    return dict(pair=[a, b], legal=ok, e=e, deg=[deg[a], deg[b]], price=pr, origin=mult,
                same_part=same, part_size=csize, fresh=fresh)


def fl_family_parts(st):
    """connected sets of legal pairs among the family (names > 464 or the
    receivers' descendants) under four_law; and the product factors"""
    legal, deg, e = st.menu()
    fam = [i for i in range(len(st.parts)) if max(st.part_names(i)) > 464]
    comps = []
    for i in fam:
        p = st.parts[i]
        gs = p.gids
        parent = {g: g for g in gs}

        def find(x):
            while parent[x] != x:
                x = parent[x]
            return x
        for x in gs:
            for y in gs:
                if x == y:
                    continue
                key = (x, y) if (x, y) in legal else (y, x)
                if legal.get(key, False):
                    parent[find(x)] = find(y)
        cc = {}
        for g in gs:
            cc.setdefault(find(g), []).extend(st.groups[g])
        for c in cc.values():
            comps.append(sorted(c))
    factors = [st.part_names(i) for i in fam]
    return sorted(comps), sorted(factors), legal, deg, e


def fl_part_lists(st, groupsets):
    """parity lists over groupsets (lists of names, unions of whole living
    groups) among the missing words of the family factors of st"""
    fam = [i for i in range(len(st.parts)) if max(st.part_names(i)) > 464]
    per = []
    for i in fam:
        p = st.parts[i]
        names_in = set(st.part_names(i))
        sel = [k for k, gs in enumerate(groupsets) if set(gs) <= names_in]
        vecs = set()
        for cell in np.argwhere(p.T):
            v = []
            for k in sel:
                gs = set(groupsets[k])
                par = 0
                for j, g in enumerate(p.gids):
                    nm = set(st.groups[g])
                    if nm <= gs:
                        par ^= TB.class_parity(p.cls[j][int(cell[j])], len(nm))
                    else:
                        assert not (nm & gs)
                v.append(par)
            vecs.add(tuple(v))
        per.append((sel, vecs))
    res = set()
    for pick in itertools.product(*[v for _, v in per]):
        out = [None] * len(groupsets)
        for (sel, _), vec in zip(per, pick):
            for k, x in zip(sel, vec):
                out[k] = x
        res.add(tuple(out))
    return res


def cut_base_pred(Ld=None):
    Ls = set(LCUT if Ld is None else Ld)

    def pred(base):
        sig = []
        ok = None
        for lab in ORDER:
            s = sum(base[x].astype(np.int64) for x in ISSUES[lab])
            m = (s > 0) & (s < 6)
            ok = m if ok is None else (ok & m)
            sig.append((s % 2).astype(np.int64))
        idx = (sig[0] << 3) | (sig[1] << 2) | (sig[2] << 1) | sig[3]
        inL = np.zeros_like(ok)
        for l in Ls:
            v = (l[0] << 3) | (l[1] << 2) | (l[2] << 1) | l[3]
            inL |= (idx == v)
        return ok & inL
    return pred


def backward_family(words_dicts, pays):
    """exact test of whole-family words (dict name->bit over the living
    family names) by the requirement moved back to the cut"""
    living = sorted(words_dicts[0].keys())
    W = np.array([[d[x] for x in living] for d in words_dicts], dtype=np.uint8)
    base = [x for lab in ORDER for x in ISSUES[lab]]
    return T.backward_missing(W, living, pays, base, cut_base_pred())


def backward_family_factored(w, pays):
    """the requirement moved back to the cut for one whole-family word,
    evaluated block by block (exact: extension variables of different
    blocks are independent); used where 2^(payments) is too large"""
    comp = composite(pays)
    masks = []
    for b in comp.blocks:
        names = b.living
        W = np.array([[w[x] for x in names]], dtype=np.uint8)
        okw, mk = b._backward(W, names)
        if not okw[0]:
            return False
        masks.append(int(mk[0]))
    return comp.feasible(masks)


def family_living(pays):
    living = set(x for lab in ORDER for x in ISSUES[lab])
    for a, b, Y in pays:
        living.discard(a)
        living.discard(b)
        living.update(Y)
    return sorted(living)


def word_from_cells(comp, combo_cells):
    """combo_cells: per block, a class tuple (row of the block's tuples);
    returns dict name -> bit from canonical representatives"""
    w = {}
    for i, b in enumerate(comp.blocks):
        units, tuples, ok, mask = comp.block_masks(i)
        row = combo_cells[i]
        for (nm, op, wh), c in zip(units, row):
            rep = TB.canonical(len(nm), int(c))
            for x, v in zip(nm, rep):
                w[x] = v
    return w


def supporting_word(comp, groupsets, target):
    """a whole-family missing word whose parities on groupsets equal target"""
    per = []
    for i, b in enumerate(comp.blocks):
        units, tuples, ok, mask = comp.block_masks(i)
        per.append((units, tuples, ok, mask))
    for combo in comp.feasible_mask_combos():
        rows = []
        good = True
        for i, mk in enumerate(combo):
            units, tuples, ok, mask = per[i]
            cand = np.flatnonzero(ok & (mask == mk))
            rows.append([tuples[k] for k in cand])
        # search per block independently for the target parities on sets in it
        chosen = []
        for i, rr in enumerate(rows):
            units = per[i][0]
            names_in = set(x for u in units for x in u[0])
            sel = [k for k, gs in enumerate(groupsets) if set(gs) <= names_in]
            pick = None
            for row in rr:
                okk = True
                for k in sel:
                    gs = set(groupsets[k])
                    p = 0
                    for (nm, op, wh), c in zip(units, row):
                        if set(nm) <= gs:
                            p ^= TB.class_parity(int(c), len(nm))
                    if p != target[k]:
                        okk = False
                        break
                if okk:
                    pick = row
                    break
            if pick is None:
                good = False
                break
            chosen.append(pick)
        if good:
            return word_from_cells(comp, chosen)
    return None


def minimal_never_together(lists, K=4, labels=ORDER):
    """smallest sets S of positions such that no list has all of S odd"""
    bad = []
    for r in range(1, K + 1):
        for S in itertools.combinations(range(K), r):
            if any(set(B) <= set(S) for B in bad):
                continue
            if not any(all(l[i] == 1 for i in S) for l in lists):
                bad.append(S)
    return ["".join(labels[i] for i in S) for S in bad]


def down_closure(L):
    out = set()
    for l in L:
        for sub in itertools.product(*[(0, 1) if v else (0,) for v in l]):
            out.add(tuple(sub))
    return out
