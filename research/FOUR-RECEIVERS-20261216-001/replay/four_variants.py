"""Variants of the schedule for the criterion on the graph of births.

A variant fixes (i) the order of the six earlier births (two V doubles,
four S,T crosses), (ii) how those six issues are paired for processing
(three crosses on the first three members, a five-payment test on each new
six, doubles of the two remaining triples), and (iii) the receivers:
U = (v5, v6) and one issue from the two survivors of each processed pair.
For each variant: the sign lists of the four receivers on their part, the
part's other groups, and the criterion "remove V from the graph of births;
the receiver left unlinked to the other two is the one excluded with U".
"""
import json
import sys
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import four_law as L  # noqa: E402


def pay(st, a, b):
    ok, f = st.pay(a, b, check=False)
    if not ok:
        raise RuntimeError("refused %s at payment %d" % ((a, b), st.npay + 1))
    return f


def five(st, X):
    x = sorted(X)
    Y = pay(st, x[0], x[1]); Z = pay(st, x[2], x[3]); Q = pay(st, Y[0], Y[1])
    pay(st, x[4], Y[2]); pay(st, Z[0], Q[0])


def run(order, pairing, receivers=None, test_W=True):
    """order: list of labels among V1,V2,ST1..ST4 (birth order);
    pairing: list of three pairs of labels (processing order)."""
    st = L.State()
    parents = {}
    I1 = pay(st, 1, 2)
    W = pay(st, 3, I1[0]); V = pay(st, 4, I1[1]); S = pay(st, 5, I1[2]); T = pay(st, 6, I1[3])
    if test_W:
        five(st, W)
    src = {"V1": (V[0], V[1]), "V2": (V[2], V[3])}
    for i in range(4):
        src["ST%d" % (i + 1)] = (S[i], T[i])
    issues = {}
    for lab in order:
        issues[lab] = pay(st, *src[lab])
    surv = {}
    for l1, l2 in pairing:
        I, J = issues[l1], issues[l2]
        X = [pay(st, I[i], J[i]) for i in range(3)]
        for Xk in X:
            five(st, Xk)
        pay(st, I[3], I[4]); pay(st, J[3], J[4])
        surv[(l1, l2)] = (I[5], J[5])
    rec = [("U", (V[4], V[5]))] + [("%s+%s" % k, surv[k]) for k in pairing]
    births = {}
    for name, (a, b) in rec:
        pay(st, a, b)
        births[name] = st.npay
    names = [n for n, _ in rec]
    return summarize(st, names, [births[n] for n in names], criterion(order, pairing),
                     dict(order=order, pairing=[list(p) for p in pairing]))


def summarize(st, names, bl, crit, extra):
    parts = {}
    for n, b in zip(names, bl):
        parts.setdefault(st.part_index_of_group(b), []).append(n)
    out = dict(extra)
    out.update(receivers=names, criterion_unlinked=crit, payments=st.npay)
    out["receiver_parts"] = []
    for i, ns in parts.items():
        gids, rows = st.part_relation(i)
        bs = [bl[names.index(n)] for n in ns]
        idx = [gids.index(b) for b in bs]
        sl = sorted(set(tuple(1 if r[k] == L.MODD else 0 for k in idx) for r in rows
                        if all(r[k] in (L.MEVEN, L.MODD) for k in idx)))
        others = [(g, len(st.groups[g])) for g in gids if g not in bs]
        out["receiver_parts"].append(dict(receivers=ns, size=len(st.part_names(i)), sign_lists=sl,
                                          other_groups=others))
    if len(parts) == 1:
        sl = out["receiver_parts"][0]["sign_lists"]
        out["never_odd_with_U"] = [names[j] for j in range(1, 4) if not any(x[0] == 1 and x[j] == 1 for x in sl)]
    return out


def criterion(order, pairing):
    """Graph of births with V removed: births are V1,V2 (payers in V),
    ST_i (payers in S and T), processed pairs (payers in both issues),
    receivers (payers in the processed pair).  S, T, the seed and the
    rest link everything outside V.  Return the receivers (among the
    three from pairs) not linked to the other two."""
    adj = {}

    def link(a, b):
        adj.setdefault(a, set()).add(b)
        adj.setdefault(b, set()).add(a)
    for lab in order:
        if lab.startswith("ST"):
            link(lab, "S"); link(lab, "T")
        else:
            adj.setdefault(lab, set())          # its only parent V is removed
    link("S", "T")                              # S and T share the seed lineage
    recs = []
    for l1, l2 in pairing:
        r = "%s+%s" % (l1, l2)
        link(r, l1); link(r, l2)
        recs.append(r)

    def comp(x):
        seen, stack = {x}, [x]
        while stack:
            y = stack.pop()
            for z in adj.get(y, ()):
                if z not in seen:
                    seen.add(z)
                    stack.append(z)
        return seen
    out = []
    for r in recs:
        c = comp(r)
        if not any(o in c for o in recs if o != r):
            out.append(r)
    return out


def two_from_v():
    """Schedule of the authors' check (reorder.py two_from_v), rebuilt here:
    two receivers from the V-doubled lineage, P from the C,D survivors."""
    st = L.State()
    I1 = pay(st, 1, 2)
    W = pay(st, 3, I1[0]); V = pay(st, 4, I1[1]); S = pay(st, 5, I1[2]); T = pay(st, 6, I1[3])
    five(st, W)
    B = [pay(st, V[0], V[1]), pay(st, V[2], V[3])] + [pay(st, S[i], T[i]) for i in range(4)]
    a, b = B[0], B[1]
    kids = [pay(st, a[j], b[j]) for j in range(2)]
    for z in kids:
        five(st, z)
    pay(st, a[3], a[4]); pay(st, b[3], b[4])
    surv = []
    for i in (1, 2):
        x, y = B[2 * i], B[2 * i + 1]
        ks = [pay(st, x[j], y[j]) for j in range(3)]
        for z in ks:
            five(st, z)
        pay(st, x[3], x[4]); pay(st, y[3], y[4])
        surv.append((x[5], y[5]))
    e = pay(st, *surv[1])
    five(st, e)
    names = ["U", "P(C,D)", "Q(A,B 3rd)", "R(A,B 6th)"]
    bl = []
    for (x, y) in ((V[4], V[5]), surv[0], (a[2], b[2]), (a[5], b[5])):
        pay(st, x, y)
        bl.append(st.npay)
    # criterion by hand: V removed -> Q, R linked through A, B; P linked to S, T only
    return summarize(st, names, bl, ["P(C,D)"], dict(name="two receivers from V's doubled lineage (authors' fifth)"))


def sixth(mode):
    """Own schedule: each V double feeds its own receiver.  A=(v1,v2), B=(v3,v4);
    in each, double the first two pairs and read each new issue with the
    five-payment test, then collect a receiver from its last pair.  C,D and E,F
    are processed as registered; the E,F survivors are paid and that issue is
    read by the five-payment test.  Receivers U=(v5,v6), P=(a5,a6), Q=(b5,b6),
    R=(c6,d6).  mode='four' reads the doubles' issues with the four-payment
    reader instead."""
    st = L.State()
    I1 = pay(st, 1, 2)
    W = pay(st, 3, I1[0]); V = pay(st, 4, I1[1]); S = pay(st, 5, I1[2]); T = pay(st, 6, I1[3])
    five(st, W)
    A = pay(st, V[0], V[1]); Bq = pay(st, V[2], V[3])
    C, D, E, F = (pay(st, S[i], T[i]) for i in range(4))
    for X in (A, Bq):
        for j in (0, 2):
            z = pay(st, X[j], X[j + 1])
            if mode == "five":
                five(st, z)
            else:
                x = sorted(z)
                y1 = pay(st, x[0], x[1]); y2 = pay(st, x[2], x[3])
                pay(st, x[4], y1[0]); pay(st, x[5], y2[0])
    surv = []
    for x, y in ((C, D), (E, F)):
        ks = [pay(st, x[j], y[j]) for j in range(3)]
        for z in ks:
            five(st, z)
        pay(st, x[3], x[4]); pay(st, y[3], y[4])
        surv.append((x[5], y[5]))
    e = pay(st, *surv[1])
    five(st, e)
    names = ["U", "P(A only)", "Q(B only)", "R(C,D)"]
    bl = []
    for (x, y) in ((V[4], V[5]), (A[4], A[5]), (Bq[4], Bq[5]), surv[0]):
        pay(st, x, y)
        bl.append(st.npay)
    # criterion by hand: V removed -> P alone with A, Q alone with B, R with S,T:
    # every receiver is unlinked to the other two
    return summarize(st, names, bl, ["P(A only)", "Q(B only)", "R(C,D)"],
                     dict(name="sixth (own): each V double feeds its own receiver, tests by %s" % mode))


def seventh():
    """Own schedule: as history 1, but the A,B and C,D crosses are paid
    first, then K = (sixth name of the first A,B cross issue, sixth name of
    the first C,D cross issue); then the five-payment tests (they use only
    names 1-5 of each cross issue) on the six cross issues and on K, the
    four doubles, the E,F block as registered, and the receivers.  In the
    graph of births with V removed, P is linked to Q through K."""
    st = L.State()
    I1 = pay(st, 1, 2)
    W = pay(st, 3, I1[0]); V = pay(st, 4, I1[1]); S = pay(st, 5, I1[2]); T = pay(st, 6, I1[3])
    five(st, W)
    A = pay(st, V[0], V[1]); B = pay(st, V[2], V[3])
    C, D, E, F = (pay(st, S[i], T[i]) for i in range(4))
    X = [pay(st, A[j], B[j]) for j in range(3)]
    Y = [pay(st, C[j], D[j]) for j in range(3)]
    K = pay(st, X[0][5], Y[0][5])
    for Z in X + Y + [K]:
        five(st, Z)
    pay(st, A[3], A[4]); pay(st, B[3], B[4]); pay(st, C[3], C[4]); pay(st, D[3], D[4])
    ks = [pay(st, E[j], F[j]) for j in range(3)]
    for z in ks:
        five(st, z)
    pay(st, E[3], E[4]); pay(st, F[3], F[4])
    names = ["U", "P(A,B)", "Q(C,D)", "R(E,F)"]
    bl = []
    for (x, y) in ((V[4], V[5]), (A[5], B[5]), (C[5], D[5]), (E[5], F[5])):
        pay(st, x, y)
        bl.append(st.npay)
    return summarize(st, names, bl, [], dict(name="seventh (own): P and Q linked through K, a tested cross of their lineages"))


def eighth(record=None):
    """Own schedule within the hypothesis (four receivers making up one part):
    U, P, Q are all doubles of V, whose payers come from two births (the
    seed and the first issue); R comes from the C,D conversion of the S,T
    crosses; the E,F survivors are paid and that issue read by the
    five-payment test.  In the graph of births with V removed, P and Q are
    isolated and R is linked to S,T: every receiver is unlinked to the other
    two."""
    st = L.State()
    log = []

    def p(a, b):
        f = pay(st, a, b)
        log.append((a, b))
        return f

    def fv(X):
        x = sorted(X)
        Y = p(x[0], x[1]); Z = p(x[2], x[3]); Q = p(Y[0], Y[1]); p(x[4], Y[2]); p(Z[0], Q[0])
    I1 = p(1, 2)
    W = p(3, I1[0]); V = p(4, I1[1]); S = p(5, I1[2]); T = p(6, I1[3])
    fv(W)
    C, D, E, F = (p(S[i], T[i]) for i in range(4))
    surv = []
    for x, y in ((C, D), (E, F)):
        ks = [p(x[j], y[j]) for j in range(3)]
        for z in ks:
            fv(z)
        p(x[3], x[4]); p(y[3], y[4])
        surv.append((x[5], y[5]))
    e = p(*surv[1])
    fv(e)
    names = ["U", "P(v1,v2)", "Q(v3,v4)", "R(C,D)"]
    bl = []
    for (x, y) in ((V[4], V[5]), (V[0], V[1]), (V[2], V[3]), surv[0]):
        p(x, y)
        bl.append(st.npay)
    if record is not None:
        record.extend(log)
    return summarize(st, names, bl, ["P(v1,v2)", "Q(v3,v4)", "R(C,D)"],
                     dict(name="eighth (own): U, P, Q all doubles of V; R from the S,T lineage"))


def main():
    V = ["V1", "V2"]
    S4 = ["ST1", "ST2", "ST3", "ST4"]
    variants = [
        ("history 1", ["V1", "V2", "ST1", "ST2", "ST3", "ST4"], [("V1", "V2"), ("ST1", "ST2"), ("ST3", "ST4")]),
        ("history 2", ["ST1", "ST2", "V1", "V2", "ST3", "ST4"], [("ST1", "ST2"), ("V1", "V2"), ("ST3", "ST4")]),
        ("V pair last", ["ST1", "ST2", "ST3", "ST4", "V1", "V2"], [("ST1", "ST2"), ("ST3", "ST4"), ("V1", "V2")]),
        ("V doubles split across pairs", ["V1", "V2", "ST1", "ST2", "ST3", "ST4"], [("V1", "ST1"), ("V2", "ST2"), ("ST3", "ST4")]),
        ("V doubles split between the first two pairs (authors' order)", ["V1", "ST1", "V2", "ST2", "ST3", "ST4"], [("V1", "ST1"), ("V2", "ST2"), ("ST3", "ST4")]),
    ]
    out = []
    for name, order, pairing in variants:
        try:
            r = run(order, pairing)
        except RuntimeError as e:
            r = dict(order=order, pairing=[list(p) for p in pairing], refused=str(e),
                     criterion_unlinked=criterion(order, pairing))
        r["name"] = name
        out.append(r)
        print(json.dumps(r), flush=True)
    for fn in (two_from_v, lambda: sixth("five"), lambda: sixth("four"), eighth):
        try:
            r = fn()
        except RuntimeError as e:
            r = dict(refused=str(e))
        out.append(r)
        print(json.dumps(r), flush=True)
    json.dump(out, open(__file__.rsplit("/", 1)[0] + "/four_variants.json", "w"), indent=1)


if __name__ == "__main__":
    main()
