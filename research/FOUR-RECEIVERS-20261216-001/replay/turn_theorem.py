"""Trying to break the composition (Theorem 5 of turnover.md) at the
smallest sizes, on every set of sign lists a state can have.

States.  Supplied starts (a scaffold): k intact sixes, optionally with an
exterior of two names z1 z2; the missing words are exactly: every six mixed
and the list of the sixes' parities in Sigma(x), x the exterior setting.
Such a table has full one-letter erasures exactly when no two members of one
Sigma(x) differ at exactly one issue and Sigma(x), Sigma(x') are disjoint
whenever x, x' differ at one exterior letter (checked on every start).  For
k = 2 and 3 every nonempty Sigma with that property is run (7 - 1 and 35 - 1
sets); with an exterior, every valid assignment for k = 2 and a sample of
them for k = 3 (generator seed 20261216).

Exact table.  A single whole-state evaluation by the requirement moved
backwards over every class tuple of the living groups and every exterior
setting (no composition is assumed: all issues form one block and the base
predicate is the supplied table itself).  The class lemma is checked on
random representatives.

Prediction.  The composition: a word is missing exactly when, at its
exterior x, some sigma in Sigma(x) has every issue's descendants in the
literal one-issue table of sign sigma_i (turn_onefamily.py) for the copy
applied to it, and every untouched six mixed of parity sigma_i.

Also: legality of every payment; the lists the outputs allow against the
lists below a member of Sigma(x) (across copy); the totals over the
descendants against Sigma(x).
"""
import itertools
import json
import random
import sys
import time
import numpy as np
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import turn_block as TB  # noqa: E402
import turn_onefamily as OF  # noqa: E402

HERE = __file__.rsplit("/", 1)[0]


def independent_sets(k):
    verts = list(itertools.product((0, 1), repeat=k))
    out = []
    for r in range(1, len(verts) + 1):
        for S in itertools.combinations(verts, r):
            if all(sum(a != b for a, b in zip(s, t)) != 1 for s, t in itertools.combinations(S, 2)):
                out.append(frozenset(S))
    return out


class Sched:
    def __init__(self, nxt):
        self.nxt = nxt
        self.pays = []

    def pay(self, a, b):
        Y = list(range(self.nxt, self.nxt + 6))
        self.nxt += 6
        self.pays.append((a, b, Y))
        return Y


def general_eval(issues, exterior, payments, base_pred, rng=None):
    """issues: list of six-name lists; exterior: names; returns units,
    tuples, ok (exact table over class tuples)"""
    living = [x for six in issues for x in six] + list(exterior)
    birth = {}
    for i, six in enumerate(issues):
        for x in six:
            birth[x] = ("cut", i)
    for x in exterior:
        birth[x] = ("ext", x)
    full = set(tuple(sorted(s)) for s in issues)
    for k, (a, b, Y) in enumerate(payments):
        living.remove(a)
        living.remove(b)
        for y in Y:
            living.append(y)
            birth[y] = ("pay", k)
        full.add(tuple(sorted(Y)))
    groups = {}
    for x in living:
        groups.setdefault(birth[x], []).append(x)
    units = []
    for key, g in sorted(groups.items(), key=lambda kv: min(kv[1])):
        g = sorted(g)
        if key[0] == "ext":
            units.append((g, [TB.ZERO, TB.ONE]))
        elif tuple(g) in full:
            units.append((g, [TB.MEVEN, TB.MODD]))
        else:
            units.append((g, TB.realizable(len(g))))
    tuples = np.array(list(itertools.product(*[u[1] for u in units])), dtype=np.int8)
    names = [x for u in units for x in u[0]]
    col = {x: k for k, x in enumerate(names)}
    m = tuples.shape[0]
    words = np.zeros((m, len(names)), dtype=np.uint8)
    for j, (nm, op) in enumerate(units):
        for c in op:
            sel = np.flatnonzero(tuples[:, j] == c)
            for i in sel:
                rep = TB.canonical(len(nm), c) if rng is None else TB.random_rep(rng, len(nm), c)
                for t, x in enumerate(nm):
                    words[i, col[x]] = rep[t]
    n = len(payments)
    F = 1 << n
    f = ((np.arange(F)[None, :] >> np.arange(n)[:, None]) & 1).astype(np.uint8)
    ok = np.zeros(m, dtype=bool)
    CH = max(1, (1 << 21) // F)
    for c0 in range(0, m, CH):
        W = words[c0:c0 + CH]
        mm = W.shape[0]
        letters = {x: np.broadcast_to(W[:, col[x]:col[x] + 1], (mm, F)) for x in names}
        okk = np.ones((mm, F), dtype=bool)
        for k in range(n - 1, -1, -1):
            a, b, Y = payments[k]
            par = np.zeros((mm, F), dtype=np.uint8)
            allz = np.ones((mm, F), dtype=bool)
            allo = np.ones((mm, F), dtype=bool)
            for y in Y:
                v = letters.pop(y)
                par = par ^ v
                allz &= v == 0
                allo &= v == 1
            okk &= ~(allz | allo)
            fa = np.broadcast_to(f[k][None, :], (mm, F))
            letters[a] = fa
            letters[b] = fa ^ 1 ^ par
        okk &= base_pred(letters)
        ok[c0:c0 + CH] = okk.all(axis=1)
    return units, tuples, ok, words, names


def make_base(issues, exterior, Sigma):
    """Sigma: dict exterior tuple -> set of sign tuples"""
    def pred(letters):
        some = next(iter(letters.values()))
        res = np.ones(some.shape, dtype=bool)
        sig = []
        for six in issues:
            s = sum(letters[x].astype(np.int64) for x in six)
            res &= (s > 0) & (s < 6)
            sig.append(s % 2)
        xs = [letters[z].astype(np.int64) for z in exterior]
        good = np.zeros(some.shape, dtype=bool)
        for x, S in Sigma.items():
            mx = np.ones(some.shape, dtype=bool)
            for z, v in zip(xs, x):
                mx &= z == v
            for s in S:
                ms = mx.copy()
                for sg, v in zip(sig, s):
                    ms &= sg == v
                good |= ms
        return res & good
    return pred


def literal_lookup():
    tabs = {}
    for third in ("across", "within"):
        for sign in (0, 1):
            stages, legal, pays = OF.copy_stages(sign, third)
            tabs[(third, sign)] = stages[-1]
    return tabs


def lit_index(L, mapping, word):
    """index of the literal word for the actual letters"""
    n = len(L.names)
    idx = 0
    for k, nm in enumerate(L.names):
        idx = (idx << 1) | int(word[mapping[nm]])
    return idx


def run_case(k, Sigma, copies, exterior, tabs, rng, lemma=False):
    issues = [list(range(1 + 6 * i, 7 + 6 * i)) for i in range(k)]
    ext = list(range(6 * k + 1, 6 * k + 3)) if exterior else []
    s = Sched(6 * k + len(ext) + 1)
    info = []
    for i in range(k):
        if copies[i] is None:
            info.append(None)
            continue
        x = issues[i]
        A = s.pay(x[0], x[1])
        B = s.pay(x[2], x[3])
        C = s.pay(A[0], B[0]) if copies[i] == "across" else s.pay(A[0], A[1])
        D = s.pay(x[4], x[5])
        info.append(dict(A=A, B=B, C=C, D=D, third=copies[i]))
    base = make_base(issues, ext, Sigma)
    units, tuples, ok, words, names = general_eval(issues, ext, s.pays, base)
    col = {x: j for j, x in enumerate(names)}
    # legality of every payment: a nonempty final table pulls back through
    # every payment, so every prefix is legal (review/internal.md, "Commutation")
    legal = [bool(ok.any())]
    # prediction
    pred = np.zeros(ok.shape, dtype=bool)
    maps = []
    for i in range(k):
        if info[i] is None:
            maps.append(None)
            continue
        m = {j + 1: issues[i][j] for j in range(6)}
        for basen, key in ((7, "A"), (13, "B"), (19, "C"), (25, "D")):
            for t in range(6):
                m[basen + t] = info[i][key][t]
        maps.append(m)
    xs = [words[:, col[z]].astype(np.int64) for z in ext]
    issue_ok = []
    for i in range(k):
        per = {}
        if info[i] is None:
            sm = sum(words[:, col[y]].astype(np.int64) for y in issues[i])
            for sgn in (0, 1):
                per[sgn] = (sm > 0) & (sm < 6) & (sm % 2 == sgn)
        else:
            L0 = tabs[(info[i]["third"], 0)]
            idx = np.zeros(len(ok), dtype=np.int64)
            for nm in L0.names:
                idx = (idx << 1) | words[:, col[maps[i][nm]]].astype(np.int64)
            for sgn in (0, 1):
                Lt = tabs[(info[i]["third"], sgn)]
                assert Lt.names == L0.names
                per[sgn] = Lt.T[idx]
        issue_ok.append(per)
    for x, S in Sigma.items():
        mx = np.ones(len(ok), dtype=bool)
        for z, v in zip(xs, x):
            mx &= z == v
        for sg in S:
            m = mx.copy()
            for i in range(k):
                m &= issue_ok[i][sg[i]]
            pred |= m
    res = dict(disagreements=int((pred != ok).sum()), cells=int(len(ok)), missing_cells=int(ok.sum()),
               all_legal=all(legal))
    # outputs' lists and totals per exterior (across copies only)
    if all(c is not None for c in copies):
        outl = {}
        totl = {}
        rows = np.flatnonzero(ok)
        W = words[rows]
        xcol = [W[:, col[z]] for z in ext]
        dpar = [sum(W[:, col[y]].astype(np.int64) for y in info[i]["D"]) % 2 for i in range(k)]
        tpar = [sum(W[:, col[y]].astype(np.int64) for key in "ABCD" for y in info[i][key] if y in col) % 2
                for i in range(k)]
        keyx = np.stack(xcol, axis=1) if xcol else np.zeros((len(rows), 0), dtype=np.int64)
        D = np.concatenate([keyx, np.stack(dpar, axis=1)], axis=1)
        Tt = np.concatenate([keyx, np.stack(tpar, axis=1)], axis=1)
        for row in np.unique(D, axis=0):
            outl.setdefault(tuple(int(v) for v in row[:len(ext)]), set()).add(tuple(int(v) for v in row[len(ext):]))
        for row in np.unique(Tt, axis=0):
            totl.setdefault(tuple(int(v) for v in row[:len(ext)]), set()).add(tuple(int(v) for v in row[len(ext):]))
        okd = True
        okt = True
        for x, S in Sigma.items():
            if not S:
                continue
            down = set()
            for sg in S:
                for sub in itertools.product(*[(0, 1) if (v or copies[i] == "within") else (0,) for i, v in enumerate(sg)]):
                    down.add(sub)
            okd &= outl.get(x, set()) == down
            okt &= totl.get(x, set()) == set(S)
        res["outputs_equal_lists_below"] = okd
        res["totals_equal_sigma"] = okt
    if lemma:
        u3, t3, ok3, w3, n3 = general_eval(issues, ext, s.pays, base, rng=rng)
        res["class_lemma_violations"] = int((ok3 != ok).sum())
    return res


def valid_exterior_assignments(k, sets, rng, sample=None):
    xs = list(itertools.product((0, 1), repeat=2))
    choices = [frozenset()] + sets
    out = []
    if sample is None:
        for combo in itertools.product(choices, repeat=4):
            A = dict(zip(xs, combo))
            if all(not (A[x] & A[y]) for x in xs for y in xs if sum(a != b for a, b in zip(x, y)) == 1) and any(A.values()):
                out.append(A)
        return out
    while len(out) < sample:
        combo = [rng.choice(choices) for _ in xs]
        A = dict(zip(xs, combo))
        if all(not (A[x] & A[y]) for x in xs for y in xs if sum(a != b for a, b in zip(x, y)) == 1) and any(A.values()):
            out.append(A)
    return out


def main(part):
    t0 = time.time()
    rng = random.Random(20261216)
    tabs = literal_lookup()
    out = {}
    sets2 = independent_sets(2)
    if part == "b":
        return main_b(tabs, rng, t0)
    # k = 2: every Sigma, every combination of copies (across, within, none)
    r2 = []
    for S in sets2:
        for copies in itertools.product(("across", "within", None), repeat=2):
            if copies == (None, None):
                continue
            res = run_case(2, {(): set(S)}, copies, None, tabs, rng, lemma=(copies == ("across", "across")))
            r2.append(dict(sigma=sorted("".join(map(str, s)) for s in S), copies=list(copies), **res))
    out["k2_no_exterior"] = r2
    # k = 2 with an exterior of two names: every valid assignment, across copies
    ass = valid_exterior_assignments(2, sets2, rng)
    r2e = []
    for A in ass:
        res = run_case(2, {x: set(S) for x, S in A.items()}, ("across", "across"), True, tabs, rng)
        r2e.append(dict(assignment={"".join(map(str, x)): sorted("".join(map(str, s)) for s in S) for x, S in A.items()}, **res))
    out["k2_exterior_count"] = len(r2e)
    out["k2_exterior_disagreements"] = sum(r["disagreements"] for r in r2e)
    out["k2_exterior_all_legal_or_empty"] = all(r["all_legal"] for r in r2e)
    out["k2_exterior_outputs_ok"] = all(r["outputs_equal_lists_below"] and r["totals_equal_sigma"] for r in r2e)
    # k = 3: every Sigma, copies on the first two issues (third untouched), and
    # all three copied (across) on one Sigma of each kind up to symmetry
    sets3 = independent_sets(3)
    r3 = []
    for S in sets3:
        for copies in (("across", "across", None), ("across", "within", None)):
            res = run_case(3, {(): set(S)}, copies, None, tabs, rng)
            r3.append(dict(sigma=sorted("".join(map(str, s)) for s in S), copies=list(copies), **res))
    out["k3_two_copied"] = r3
    r3a = []
    out["summary"] = dict(
        cases=len(r2) + len(r2e) + len(r3) + len(r3a),
        disagreements=sum(r["disagreements"] for r in r2 + r2e + r3 + r3a),
        all_payments_legal=all(r["all_legal"] for r in r2 + r2e + r3 + r3a),
        outputs_and_totals_ok=all(r.get("outputs_equal_lists_below", True) and r.get("totals_equal_sigma", True) for r in r2 + r2e + r3 + r3a),
        class_lemma_violations=sum(r.get("class_lemma_violations", 0) for r in r2))
    out["seconds"] = time.time() - t0
    json.dump(out, open(HERE + "/turn_theorem_a.json", "w"), indent=1)
    print(json.dumps(out["summary"], indent=1), out["seconds"])


def main_b(tabs, rng, t0):
    """k = 3, all three sixes copied (across), one Sigma of each kind up to
    exchanges of issues and the sign symmetry"""
    kinds = [{(0, 0, 0)}, {(0, 0, 0), (0, 1, 1)}, {(0, 0, 0), (1, 1, 1)}, {(0, 0, 0), (0, 1, 1), (1, 0, 1)},
             {(0, 0, 0), (0, 1, 1), (1, 0, 1), (1, 1, 0)}, {(1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 1)}]
    sel = [int(a) for a in sys.argv[2:]] if len(sys.argv) > 2 else range(len(kinds))
    out = {}
    try:
        out = json.load(open(HERE + "/turn_theorem_b.json"))
    except Exception:
        out = {"k3_all_copied": {}}
    for j in sel:
        S = kinds[j]
        t1 = time.time()
        res = run_case(3, {(): S}, ("across", "across", "across"), None, tabs, rng)
        res["seconds"] = time.time() - t1
        out["k3_all_copied"]["".join(sorted("".join(map(str, s)) for s in S))] = res
        json.dump(out, open(HERE + "/turn_theorem_b.json", "w"), indent=1)
        print(sorted(S), res, flush=True)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "a")
