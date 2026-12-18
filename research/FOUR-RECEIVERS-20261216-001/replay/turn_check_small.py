"""Small-size checks before any import is relied on.

(a) The literal engine on the seed and its first two payments (126, 1,920,
    27,900 missing words; full one-letter erasures; legality by definition
    equals the two-words criterion for every pair).
(b) The first test's independent law module (replay/four_law.py), which this
    check imports later to build the collected cut, against the literal
    engine on random legal schedules from the original eight (q = 6 up to 20
    names, q = 4 up to 20 names): number of missing words, every pair's
    legality, every name's number of legal partners, the eligible count and
    the parts (connected sets of legal pairs).  Seed of the generator fixed.
(c) The backward evaluator and the CNF system of rules against the literal
    engine on the same schedules, on every word (backward) and on sampled
    words (CNF).
"""
import json
import random
import sys
import time
import numpy as np
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import turn_lib as T  # noqa: E402
import four_law as FL  # noqa: E402

OUT = {}


def lit_state_menu(L):
    legal = L.menu()
    deg = {x: 0 for x in L.names}
    for (a, b), v in legal.items():
        if v:
            deg[a] += 1
            deg[b] += 1
    e = sum(1 for x in deg if deg[x] > 0)
    return legal, deg, e


def part_a():
    L = T.seed_table()
    res = {"seed": L.count(), "erasures_seed": L.erasures_ok()}
    agree = all(L.legal(a, b) == L.legal_by_pairs(a, b) for a in L.names for b in L.names if a < b)
    L1 = L.pay(1, 2, list(range(9, 15)))
    res["after (1,2)"] = L1.count()
    res["erasures_1"] = L1.erasures_ok()
    agree &= all(L1.legal(a, b) == L1.legal_by_pairs(a, b) for a in L1.names for b in L1.names if a < b)
    L2 = L1.pay(3, 9, list(range(15, 21)))
    res["after (3,9)"] = L2.count()
    res["erasures_2"] = L2.erasures_ok()
    agree &= all(L2.legal(a, b) == L2.legal_by_pairs(a, b) for a in L2.names for b in L2.names if a < b)
    res["legal_by_definition_equals_two_word_criterion"] = agree
    res["legal pairs 28/66/120"] = [sum(L.menu().values()), sum(L1.menu().values()), sum(L2.menu().values())]
    return res


def random_schedule(rng, q, max_names):
    L = T.seed_table()
    st = FL.State(seed_size=8, q=q)
    nxt = 9
    steps = []
    while len(L.names) - 2 + q <= max_names:
        legal = [(a, b) for (a, b), v in L.menu().items() if v]
        if not legal:
            break
        a, b = rng.choice(legal)
        fresh = list(range(nxt, nxt + q))
        nxt += q
        L = L.pay(a, b, fresh)
        ok, fr = st.pay(a, b)
        assert ok and fr == fresh
        steps.append((a, b))
        # compare
        cnt_fl = sum(st.missing_count(i) for i in range(len(st.parts))) if len(st.parts) == 1 else None
        # whole-table count = product of part counts
        prod = 1
        for i in range(len(st.parts)):
            prod *= st.missing_count(i)
        legalL, degL, eL = lit_state_menu(L)
        legalF, degF, eF = st.menu()
        # legality per name pair from four_law (pairs in different parts are illegal)
        mism = 0
        for (x, y), v in legalL.items():
            gx, gy = st.group_of[x], st.group_of[y]
            key = (gx, gy) if (gx, gy) in legalF else (gy, gx)
            vF = legalF.get(key, False)
            if vF != v:
                mism += 1
        partsL = L.components(legalL)
        partsF = sorted((sorted(st.part_names(i)) for i in range(len(st.parts))), key=lambda c: c[0])
        # four_law's parts are product factors; the connected sets of legal pairs may be finer
        compF = T.components(L.names, {(x, y): (legalF.get((st.group_of[x], st.group_of[y]), False) or legalF.get((st.group_of[y], st.group_of[x]), False)) for (x, y) in legalL})
        rec = dict(step=len(steps), pair=[a, b], names=len(L.names), count_lit=L.count(), count_fl=prod,
                   legal_mismatch=mism, deg_equal=(degL == degF), e=[eL, eF],
                   components_equal=(partsL == compF), factors_equal_components=(partsF == partsL),
                   erasures=L.erasures_ok())
        yield L, st, rec


def part_bc():
    rng = random.Random(20261216)
    out = []
    back_checks = 0
    back_bad = 0
    sat_checks = 0
    sat_bad = 0
    for q, max_names in ((6, 20), (4, 20), (6, 20), (4, 20), (4, 18), (6, 20)):
        for run in range(4):
            recs = []
            pays = []
            Lfinal = None
            for L, st, rec in random_schedule(rng, q, max_names):
                recs.append(rec)
                Lfinal = L
                pays.append(rec["pair"])
            out.append(dict(q=q, run=run, steps=recs))
            if Lfinal is None:
                continue
            # (c) backward from the seed on every word of the final table
            payments = []
            nxt = 9
            for a, b in pays:
                payments.append((a, b, list(range(nxt, nxt + q))))
                nxt += q
            n = len(Lfinal.names)
            idx = np.arange(1 << n, dtype=np.int64)
            words = ((idx[:, None] >> (n - 1 - np.arange(n))[None, :]) & 1).astype(np.uint8)

            def seedpred(base):
                s = sum(base[k].astype(np.int64) for k in range(1, 9))
                return (s % 2 == 0) & (s > 0) & (s < 8)
            res = np.zeros(1 << n, dtype=bool)
            CH = 1 << 14
            for c0 in range(0, 1 << n, CH):
                res[c0:c0 + CH] = T.backward_missing(words[c0:c0 + CH], Lfinal.names, payments, list(range(1, 9)), seedpred)
            back_checks += 1 << n
            back_bad += int((res != Lfinal.T).sum())
            # CNF on sampled words: 40 missing, 40 allowed
            net = T.SatNet([(a, b) for a, b, _ in payments], q=q)
            miss = np.flatnonzero(Lfinal.T)
            allw = np.flatnonzero(~Lfinal.T)
            sample = list(rng.sample(list(miss), min(40, miss.size))) + list(rng.sample(list(allw), min(40, allw.size)))
            for i in sample:
                wd = {nm: int(words[i, k]) for k, nm in enumerate(Lfinal.names)}
                sat_checks += 1
                if net.missing(wd) != bool(Lfinal.T[i]):
                    sat_bad += 1
    return out, dict(backward_words=back_checks, backward_disagreements=back_bad,
                     cnf_words=sat_checks, cnf_disagreements=sat_bad)


if __name__ == "__main__":
    t0 = time.time()
    OUT["a_literal_seed"] = part_a()
    runs, summ = part_bc()
    OUT["b_four_law_vs_literal"] = runs
    flat = [r for run in runs for r in run["steps"]]
    OUT["b_summary"] = dict(states=len(flat),
                            count_equal=all(r["count_lit"] == r["count_fl"] for r in flat),
                            legal_mismatches=sum(r["legal_mismatch"] for r in flat),
                            degrees_equal=all(r["deg_equal"] for r in flat),
                            eligible_equal=all(r["e"][0] == r["e"][1] for r in flat),
                            components_equal=all(r["components_equal"] for r in flat),
                            factors_equal_components=sum(1 for r in flat if r["factors_equal_components"]),
                            erasures=all(r["erasures"] for r in flat))
    OUT["c_backward_and_cnf"] = summ
    OUT["seconds"] = time.time() - t0
    print(json.dumps({k: v for k, v in OUT.items() if k != "b_four_law_vs_literal"}, indent=1))
    json.dump(OUT, open(__file__.rsplit("/", 1)[0] + "/turn_check_small.json", "w"), indent=1)
