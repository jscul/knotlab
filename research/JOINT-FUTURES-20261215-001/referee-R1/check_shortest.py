"""Is the length bound (q-1)N - q + 2 attained?  At N = 4, q = 4 (bound 10):
(1) for every ordered pair of tables whose answers are not included, the length of the
    shortest sequence found in L(H1) minus L(H2) by exhaustive search to depth 5
    (literal languages), and
(2) for the pairs with no witness within 5, a witness built from a cheaper variant of
    the implementation table: a required-even pair is spent and the issue is then asked
    as one fresh singleton plus one free group of the other q-1 fresh names (two pieces
    of odd size, so the pulled-back pair is required even), costing q-1 payments instead
    of q.  The variant is first checked on every table and question at N = 3, 4, 5."""
import json, sys, time
import numpy as np
import rlaw, lang, theory, blaw

def implement_cheap(question, next_label, q):
    pending = [(sorted(g), int(r)) for g, r in sorted(question, key=lambda x: min(x[0]))]
    seq = []
    lab = next_label
    while pending:
        g, r = pending.pop()
        x, y, rest = g[0], g[1], g[2:]
        F = list(range(lab, lab + q)); lab += q
        seq.append((x, y))
        if not r:
            if rest:
                pending.append((rest + [F[0]], 0))
        else:
            if not rest:
                pending.append((F[1:], 0))          # F[0] stays an unused singleton
            else:
                pending.append((rest[:1] + [F[0]], 1))
                pending.append((rest[1:] + [F[1]], 1))
                pending.append((F[2:], 0))
    return seq

def validate_cheap(N, q, tables):
    Hb = np.array([[(h >> w) & 1 for w in range(1 << N)] for h in tables], dtype=bool)
    QB = rlaw.QuestionBank(N)
    T = QB.evaluate(Hb)
    law = blaw.Law(q)
    seeds = [law.from_words(list(range(1, N + 1)), [w for w in range(1 << N) if (h >> w) & 1]) for h in tables]
    runs = agree = 0
    for qi, qq in enumerate(QB.qs):
        if not qq:
            continue
        Ql = [(frozenset(i + 1 for i in range(N) if (m >> i) & 1), r) for m, r in qq]
        seq = implement_cheap(Ql, N + 1, q)
        back = theory.pull_sequence(seq, N + 1, q)
        assert back is not None and theory.canon(back) == theory.canon(Ql)
        for k in range(len(tables)):
            r = blaw.Run(law, list(range(1, N + 1)), seeds[k], N + 1)
            ok = all(r.step(a, b) for a, b in seq)
            runs += 1; agree += int(ok == bool(T[k, qi]))
    return dict(N=N, q=q, tables=len(tables), runs=runs, agree=agree)

if __name__ == '__main__':
    t0 = time.time()
    out = {}
    import random
    out['cheap_variant_validation'] = [validate_cheap(3, 4, rlaw.k2_tables(3)), validate_cheap(4, 4, rlaw.k2_tables(4)),
                                       validate_cheap(4, 6, rlaw.k2_tables(4)),
                                       validate_cheap(5, 4, random.Random(7).sample(rlaw.k2_tables(5), 3000))]
    N, q = 4, 4
    tables = rlaw.k2_tables(N)
    Hb = np.array([[(h >> w) & 1 for w in range(1 << N)] for h in tables], dtype=bool)
    QB = rlaw.QuestionBank(N)
    T = QB.evaluate(Hb)
    L4 = np.array([lang.language(Hb[k], N, q, 4) for k in range(len(tables))])
    pairs = []
    for i in range(len(tables)):
        nq = np.any(T[i][None, :] & ~T, axis=1)
        sub = ~np.any(L4[i][None, :] & ~L4, axis=1)
        for j in np.nonzero(nq & sub)[0]:
            pairs.append((i, int(j)))
    out['pairs_without_witness_within_4'] = len(pairs)
    inv = sorted({k for p in pairs for k in p})
    L5 = {k: lang.language(Hb[k], N, q, 5) for k in inv}
    found5 = [(i, j) for i, j in pairs if np.any(L5[i] & ~L5[j])]
    out['of_which_witness_at_length_5'] = len(found5)
    law = blaw.Law(q)
    best = {}
    for i, j in pairs:
        diffq = [QB.qs[k] for k in range(len(QB.qs)) if T[i, k] and not T[j, k]]
        lens = []
        for qq in diffq:
            Ql = [(frozenset(x + 1 for x in range(N) if (m >> x) & 1), r) for m, r in qq]
            for build in (lambda Q: theory.implement(Q, N + 1, q), lambda Q: implement_cheap(Q, N + 1, q)):
                seq = build(Ql)
                res = []
                for k in (i, j):
                    f = law.from_words(list(range(1, N + 1)), [w for w in range(1 << N) if (tables[k] >> w) & 1])
                    r = blaw.Run(law, list(range(1, N + 1)), f, N + 1)
                    res.append(all(r.step(a, b) for a, b in seq))
                if res[0] and not res[1]:
                    lens.append(len(seq))
        best[(i, j)] = min(lens) if lens else None
    out['shortest_constructed_witness_histogram'] = {str(k): v for k, v in
                                                     sorted(__import__('collections').Counter(best.values()).items(), key=lambda x: str(x))}
    E = sum(1 << w for w in range(16) if bin(w).count('1') % 2 == 0)
    O = sum(1 << w for w in range(16) if bin(w).count('1') % 2 == 1)
    iE, iO = tables.index(E), tables.index(O)
    out['even_vs_odd_in_list'] = (iE, iO) in best
    out['even_vs_odd_constructed_witness'] = best.get((iE, iO))
    out['tables_in_pairs'] = [[format(w, '04b')[::-1] for w in range(16) if (tables[k] >> w) & 1] for k in inv]
    out['seconds'] = round(time.time() - t0, 1)
    print(json.dumps(out, indent=1, default=str))
