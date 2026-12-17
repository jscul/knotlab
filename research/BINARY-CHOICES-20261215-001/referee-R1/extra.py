"""Further checks for claims 1-3.
  profiles : every sign profile at q = 2 and q = 3 (payer-symmetric realisation), forward vs backward
  qsmall   : q = 1 and q = 0 (outside the theorem's hypothesis), legality = nonempty successor
  nok2     : an incoming rule without full one-letter erasures
  families : questions realised by all named sequences vs generated (type, size) families
  examples : the offsets example, the review's three-payment example, the smallest case needing a
             larger intermediate group (q = 3), separation lengths on exhaustive starts
Usage: python extra.py MODE"""
import sys, json, time
from itertools import combinations, permutations
from collections import defaultdict
import numpy as np
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from core import *
from check_theorem import run_rule, asym_rule
from productions import productions, saturate, min_trees, TYPES


def mode_profiles():
    out = {}
    for q, runs in ((2, [(3, 5), (4, 4)]), (3, [(3, 3), (4, 2)])):
        profs = alternating_profiles(q)
        agg = defaultdict(int)
        first = None
        t0 = time.time()
        for f in profs:
            R = rule_from_profile(f)
            assert rule_k2(R) and profile(R) == f
            for N, L in runs:
                s = run_rule(R, False, N, L)
                agg['sequences'] += s['sequences']
                agg['comparisons'] += s['comparisons']
                agg['disagreements'] += s['disagreements']
                if s['first_disagreement'] and first is None:
                    first = dict(profile=f, **s['first_disagreement'])
        out[f'q{q}'] = dict(profiles=len(profs), runs=runs, first_disagreement=first,
                            seconds=round(time.time() - t0, 1), **agg)
        print(json.dumps(out[f'q{q}']), file=sys.stderr, flush=True)
    return out


def mode_qsmall():
    out = {}
    for q in (1, 0):
        profs = alternating_profiles(q) if q else [(-1,), (0,), (1,)]
        agg = defaultdict(int)
        first = None
        for f in profs:
            R = rule_from_profile(f)
            assert rule_k2(R)
            for N, L in ((3, 2), (4, 3), (5, 2)):
                L = min(L, (N - 2) // (2 - q) if q < 2 else L)
                if L < 1:
                    continue
                s = run_rule(R, False, N, L)
                agg['sequences'] += s['sequences']
                agg['comparisons'] += s['comparisons']
                agg['disagreements'] += s['disagreements']
                if s['first_disagreement'] and first is None:
                    first = dict(profile=f, **s['first_disagreement'])
        out[f'q{q}'] = dict(profiles=len(profs), first_disagreement=first, **agg)
    # the review's q = 1 remark: three living names, whole missing parity class
    R = pure_odd_rule(1)
    H = np.zeros((1, 8), dtype=bool)
    for w in range(8):
        H[0, w] = parity(w) == 0
    names = (1, 2, 3)
    res = {}
    for a, b in combinations(names, 2):
        Hn, nn = forward(H, names, a, b, R, (9,))
        res[f'{a},{b}'] = dict(legal_nonempty=bool(Hn.any()), living_after=len(nn))
    out['q1_three_names_even_class'] = res
    return out


def mode_nok2():
    """Rule at q = 2 whose fresh word 00 allows only the payer word 00 (three payer words missing
    at one fresh word, so the rule lacks full one-letter erasures)."""
    q = 2
    missing = {(1, 0), (2, 0), (3, 0)}
    R = rule_from_missing(q, missing)
    assert not rule_k2(R)
    H0 = starts(4)
    names = (1, 2, 3, 4)
    qs = all_questions(names)
    vec = {Q: tuple(evaluate(Q, H0, names)) for Q in qs}
    vec[None] = tuple([False] * H0.shape[0])
    allv = set(vec.values())
    bad = []
    for a, b in combinations(names, 2):
        Hn, nn = forward(H0, names, a, b, R, (5, 6))
        act = tuple(Hn.any(axis=1))
        k2 = k2_ok(Hn, len(nn))
        bad.append(dict(pair=(a, b), predicate_is_a_question=act in allv, successor_k2=bool(k2)))
    return dict(pairs=bad, questions=len(qs))


def realized_questions(R, ordered, N, L):
    f = profile(R)
    q = len(f).bit_length() - 1
    names0 = tuple(range(1, N + 1))
    found = {}

    def dfs(names, nxt, seq):
        if len(seq) == L:
            return
        pairs = permutations(names, 2) if ordered else combinations(names, 2)
        fresh = tuple(range(nxt, nxt + q))
        for a, b in pairs:
            s2 = seq + [(a, b, fresh)]
            Q = frozenset()
            for (x, y, fr) in reversed(s2):
                Q = pull(Q, x, y, fr, f)
                if Q is None:
                    break
            if Q is not None and (Q not in found or found[Q] > len(s2)):
                found[Q] = len(s2)
            nn = tuple(z for z in names if z not in (a, b)) + fresh
            dfs(nn, nxt + q, s2)
    dfs(names0, 100, [])
    return found


def mode_families():
    out = {}
    cases = {'orig4': (original_rule(4), False, 4, 4), 'odd4': (pure_odd_rule(4), False, 4, 4),
             'orig6': (original_rule(6), False, 4, 3), 'asym4': (asym_rule()[0], True, 4, 3),
             'odd2': (pure_odd_rule(2), False, 4, 7), 'orig2': (original_rule(2), False, 4, 7),
             'orig3': (original_rule(3), False, 3, 4)}
    for name, (R, ordered, N, L) in cases.items():
        t0 = time.time()
        f = profile(R)
        pr = productions(f)
        att = saturate(pr, 30)
        mt = min_trees(pr, 30)
        found = realized_questions(R, ordered, N, L)
        names = tuple(range(1, N + 1))
        # necessity: every realised group has a generated type and size
        nec = all(len(g) in att[s] for Qr in found for g, s in Qr)
        # sufficiency up to the censoring length L
        gen = {}
        for Qc in all_questions(names):
            if all(len(g) in att[s] for g, s in Qc):
                cost = sum(mt[(s, len(g))] for g, s in Qc)
                gen[Qc] = cost
        within = {Qc for Qc, c in gen.items() if c <= L}
        missing = [Qc for Qc in within if Qc not in found]
        extra = [Qr for Qr in found if Qr not in gen]
        length_match = all(found[Qc] == gen[Qc] for Qc in within if Qc in found)
        out[name] = dict(N=N, L=L, realised=len(found), generated_families=len(gen),
                         generated_within_L=len(within), necessity=nec, missing_within_L=len(missing),
                         realised_not_generated=len(extra), shortest_lengths_match=length_match,
                         generated_beyond_L=len(gen) - len(within), seconds=round(time.time() - t0, 1))
        print(name, json.dumps(out[name]), file=sys.stderr, flush=True)
    return out


def mode_examples():
    out = {}
    # (a) the offsets example at q = 4
    for conflict in (0, 1):
        f = []
        for y in range(16):
            lo, x, z = y & 3, y >> 2 & 1, y >> 3 & 1
            f.append((x ^ z) if lo == 0 else ((1 ^ x ^ z) if conflict else (x ^ z)) if lo == 3 else -1)
        f = tuple(f)
        R = rule_from_profile(f)
        H0 = starts(4)
        names = (1, 2, 3, 4)
        Hn, nn = forward(H0, names, 1, 2, R, (5, 6, 7, 8))
        Qs = frozenset({(frozenset({5, 6}), 0)})
        holds = evaluate(Qs, Hn, nn)
        # each usable fresh word alone: the singleton question "y missing at some exterior" for y=00xy, 11xy
        usable_alone = {}
        for y in (0b0000, 0b0011, 0b1100, 0b1111, 0b0100, 0b0111):
            # missing (s, y) for some start and exterior s
            idx = [w for w in range(1 << 6) if (w >> 2) == y]
            usable_alone[format(y, '04b')[::-1]] = bool(Hn[:, idx].any())
        out['offsets_' + ('conflict' if conflict else 'agree')] = dict(
            even_first_pair_true_on_starts=int(holds.sum()), starts=int(H0.shape[0]),
            fresh_word_missing_somewhere=usable_alone)
    # (b) the review's example: orig q=4 on three names, (1,2),(4,5),(6,8)
    R = original_rule(4)
    ex = {}
    for lab, ws in (('even pair 000,110', ['000', '110']), ('odd pair 010,100', ['010', '100'])):
        H = np.zeros((1, 8), dtype=bool)
        for s in ws:
            H[0, int(s[::-1], 2)] = True
        names, counts = (1, 2, 3), [int(H.sum())]
        nxt = 4
        for a, b in ((1, 2), (4, 5), (6, 8)):
            H, names = forward(H, names, a, b, R, tuple(range(nxt, nxt + 4)))
            nxt += 4
            counts.append(int(H.sum()))
        ex[lab] = counts
    out['review_three_payment_example'] = ex
    # (c) smallest case needing a larger intermediate group: the original rule at q = 3
    R = original_rule(3)
    f = profile(R)
    pr = productions(f)
    out['q3_original_profile'] = f
    out['q3_even_pair_with_cap2'] = saturate(pr, 2)
    out['q3_attained_cap12'] = saturate(pr, 12)
    out['q3_min_payments'] = {f'{t}:{n}': c for (t, n), c in sorted(min_trees(pr, 12).items()) if n <= 6}
    seq = [(1, 2, (4, 5, 6)), (4, 5, (7, 8, 9)), (6, 7, (10, 11, 12))]
    Q = frozenset()
    chain = []
    for a, b, fr in reversed(seq):
        Q = pull(Q, a, b, fr, f)
        chain.append(None if Q is None else sorted((sorted(g), s) for g, s in Q))
    out['q3_sequence'] = [(a, b) for a, b, _ in seq]
    out['q3_pullback_chain_from_end'] = chain
    H0 = starts(3)
    H, names = H0, (1, 2, 3)
    for a, b, fr in seq:
        H, names = forward(H, names, a, b, R, fr)
    act = H.any(axis=1)
    pred = evaluate(frozenset({(frozenset({1, 2}), 0)}), H0, (1, 2, 3))
    out['q3_sequence_equals_even_pair_on_3name_starts'] = bool((act == pred).all())
    out['q3_even_pair_true_on'] = int(pred.sum())
    # all sequences of length <= 3 on three names realising the even pair {1,2}: largest group
    found = []
    def dfs(names, nxt, sq):
        if len(sq) == 3:
            return
        for a, b in combinations(names, 2):
            fr = tuple(range(nxt, nxt + 3))
            s2 = sq + [(a, b, fr)]
            Qc = frozenset()
            sizes = []
            for (x, y, fr2) in reversed(s2):
                sizes.append(max((len(g) for g, _ in Qc), default=0))
                Qc = pull(Qc, x, y, fr2, f)
                if Qc is None:
                    break
            if Qc == frozenset({(frozenset({1, 2}), 0)}):
                found.append(dict(seq=[(x, y) for x, y, _ in s2], largest_intermediate=max(sizes)))
            dfs(tuple(z for z in names if z not in (a, b)) + fr, nxt + 3, s2)
    dfs((1, 2, 3), 4, [])
    out['q3_even_pair_realisations_upto3'] = dict(count=len(found),
        min_largest_intermediate=min(r['largest_intermediate'] for r in found) if found else None,
        examples=found[:3])
    # (d) separation of exhaustive starts: language classes from generated families, and the
    # least number of payments separating each separated pair
    sep = {}
    for name, R, N in (('orig4', original_rule(4), 3), ('orig4', original_rule(4), 4),
                       ('orig6', original_rule(6), 4), ('odd4', pure_odd_rule(4), 4),
                       ('asym4', asym_rule()[0], 4), ('orig3', original_rule(3), 4)):
        f = profile(R)
        pr = productions(f)
        att = saturate(pr, 30)
        mt = min_trees(pr, 30)
        names = tuple(range(1, N + 1))
        H0 = starts(N)
        fams = [(Qc, sum(mt[(s, len(g))] for g, s in Qc)) for Qc in all_questions(names)
                if all(len(g) in att[s] for g, s in Qc)]
        vecs = [(c, evaluate(Qc, H0, names)) for Qc, c in fams]
        # least separating cost for every pair of starts
        B = H0.shape[0]
        best = np.full((B, B), 10 ** 6, dtype=np.int64)
        for c, v in vecs:
            diff = v[:, None] != v[None, :]
            best = np.where(diff & (c < best), c, best)
        iu = np.triu_indices(B, 1)
        vals = best[iu]
        separated = vals < 10 ** 6
        classes = len({tuple(v) for v in zip(*[vv for _, vv in vecs])})
        sep[f'{name} N={N}'] = dict(starts=B, language_classes=classes,
                                    separated_pairs=int(separated.sum()),
                                    max_least_payments=int(vals[separated].max()) if separated.any() else None,
                                    histogram={int(k): int((vals == k).sum()) for k in np.unique(vals[separated])})
    out['separation'] = sep
    return out




def mode_sampled():
    """Seeded random named sequences beyond the exhaustive lengths, original rule at q = 6."""
    import random
    rng = random.Random(20261216)
    R = original_rule(6)
    f = profile(R)
    out = {}
    for N, L, count in ((4, 3, 1000), (3, 4, 1000)):
        H0 = starts(N)
        names0 = tuple(range(1, N + 1))
        dis = 0
        comps = 0
        nonempty = 0
        for _ in range(count):
            H, names, nxt, seq = H0, names0, 100, []
            for _k in range(L):
                a, b = rng.sample(names, 2)
                fr = tuple(range(nxt, nxt + 6))
                H, names = forward(H, names, a, b, R, fr)
                seq.append((a, b, fr))
                nxt += 6
            Q = frozenset()
            for (a, b, fr) in reversed(seq):
                Q = pull(Q, a, b, fr, f)
                if Q is None:
                    break
            pred = evaluate(Q, H0, names0)
            act = H.any(axis=1)
            dis += int((pred != act).sum())
            comps += H0.shape[0]
            nonempty += int(act.sum())
        out[f'N{N}_L{L}'] = dict(sequences=count, comparisons=comps, disagreements=dis,
                                 executable_cases=nonempty, seed=20261216)
    return out


def mode_qsmall2():
    """Follow-up after the advisor: longer sequences at q = 1 and q = 0, and the constructive half
    (realised questions against generated families) outside the q >= 2 hypothesis."""
    out = {}
    for q, runs in ((1, [(3, 2), (4, 3), (5, 4)]), (0, [(4, 2), (5, 2)])):
        profs = alternating_profiles(q) if q else [(-1,), (0,), (1,)]
        agg = defaultdict(int)
        fams = {}
        for f in profs:
            R = rule_from_profile(f)
            for N, L in runs:
                s = run_rule(R, False, N, L)
                for k in ('sequences', 'comparisons', 'disagreements'):
                    agg[k] += s[k]
            pr = productions(f)
            att = saturate(pr, 12)
            mt = min_trees(pr, 12)
            N, L = runs[-1]
            found = realized_questions(R, False, N, L)
            names = tuple(range(1, N + 1))
            gen = {Qc: sum(mt[(s_, len(g))] for g, s_ in Qc) for Qc in all_questions(names)
                   if all(len(g) in att[s_] for g, s_ in Qc)}
            within = {Qc for Qc, c in gen.items() if 0 < c <= L}
            fams[str(f)] = dict(attained={str(t): v[:6] for t, v in att.items()},
                                necessity=all(len(g) in att[s_] for Qr in found for g, s_ in Qr),
                                missing_within_L=sum(Qc not in found for Qc in within),
                                realised_not_generated=sum(Qr not in gen for Qr in found),
                                N=N, L=L)
        out[f'q{q}'] = dict(runs=runs, **agg, families=fams)
    # required-type results never have a free mixed child (all profiles q = 2, 3)
    bad = 0
    total = 0
    for q in (2, 3):
        for f in alternating_profiles(q):
            for res, E, D in productions(f):
                total += 1
                if res != 2 and any(t == 2 for t, _ in D):
                    bad += 1
    out['required_result_with_free_mixed_child'] = dict(productions=total, violations=bad)
    return out


if __name__ == '__main__':
    mode = sys.argv[1]
    print(json.dumps(globals()['mode_' + mode](), indent=1, default=str))
