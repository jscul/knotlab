"""Claim 4 (transmission.md, entrances.md), recomputed.  The single intact issue at a fixed
exterior holds all mixed even words (even entrance) or all odd words (odd entrance) on
its q names; only it and its descendants pay.
(1) Entrance questions at q = 4, 6, 8: answers at both entrances, inclusion, and the
    one-group odd strengthening.
(2) Internal sequences, one representative per renaming inside each origin (names used
    in order within each origin; start and law are symmetric inside each origin), all
    lengths up to D: executable at even => executable at odd; response (an odd word
    missing on the latest birth) never yes at even and no at odd; the latest birth's
    projection contains every mixed even word, and is either exactly those or all
    mixed words.
(3) The readers: (1,2),(3,4),(5,7),(6,13) at q = 6, and the width-q reader."""
import json, sys, time
from collections import Counter
from itertools import product
import numpy as np
import rlaw, blaw

def popc(x):
    return bin(x).count('1')

def entrance_tables(q):
    full = (1 << q) - 1
    E = [w for w in range(1 << q) if popc(w) % 2 == 0 and w not in (0, full)]
    O = [w for w in range(1 << q) if popc(w) % 2 == 1]
    return E, O

def witness_sigs(Hset, n, fam):
    """Set of sign vectors s (one parity per group) such that at some setting of the
    ungrouped names every word with those group parities is missing."""
    union = 0
    for g in fam:
        union |= g
    need = 1
    for g in fam:
        need *= 1 << (popc(g) - 1)
    cnt = Counter()
    for w in Hset:
        cnt[(w & ~union, tuple(popc(w & g) & 1 for g in fam))] += 1
    return {sig for (o, sig), c in cnt.items() if c == need}

def entrance_questions(q):
    E, O = entrance_tables(q)
    tabs = [set(E), set(O)]
    st = dict(q=q, families=0, questions=0, yes_even=0, yes_odd=0, only_odd=0, even_not_odd=0,
              strengthened_checked_even=0, strengthened_checked_odd=0, strengthening_failures=0)
    for fam in rlaw.families(q):
        st['families'] += 1
        sigs = [witness_sigs(t, q, fam) for t in tabs]
        opts = [((0, 1) if popc(g) % 2 == 0 else (0,)) for g in fam]
        for forced in product(*opts):
            st['questions'] += 1
            fits = [{s for s in S if all(not f or not x for f, x in zip(forced, s))} for S in sigs]
            ye, yo = bool(fits[0]), bool(fits[1])
            st['yes_even'] += ye; st['yes_odd'] += yo
            st['only_odd'] += (yo and not ye); st['even_not_odd'] += (ye and not yo)
            for b, t in enumerate(fits):
                if not t:
                    continue
                for i, g in enumerate(fam):
                    if popc(g) % 2 == 0 and not forced[i]:
                        st['strengthened_checked_even' if b == 0 else 'strengthened_checked_odd'] += 1
                        if not any(s[i] == 1 for s in t):
                            st['strengthening_failures'] += 1
    return st

def internal(q, D, split=3):
    ctx = {}
    names0 = list(range(1, q + 1))
    E, O = entrance_tables(q)
    def fresh_law():
        law = blaw.Law(q)
        ctx['law'] = law; ctx['B'] = law.B
        ctx['ent'] = [law.from_words(names0, E), law.from_words(names0, O)]
    fresh_law()
    full = (1 << q) - 1
    mixed_even_count = (1 << (q - 1)) - 2
    st = dict(q=q, depth=D, sequences=0, legal_even=0, legal_odd=0, even_not_odd=0,
              maps=Counter(), refused_even_legal_odd=0, projection_missing_mixed_even=0,
              projection_sets=Counter(), inversions=0)
    def proj(f, names, B):
        last = names[-q:]
        others = names[:-q]
        p = B.exists(f, others)
        cnt = B.count(p, last)
        odd = B.AND(p, B.parity(last, 1)) != 0
        # all mixed even words present?
        mixed = B.NOT(B.OR(B.constant(last, 0), B.constant(last, 1)))
        me = B.AND(mixed, B.parity(last, 0))
        has_all_me = B.AND(me, B.NOT(p)) == 0
        return cnt, odd, has_all_me
    def replay(tape):
        fresh_law()
        runs = {}
        for v in (0, 1):
            r = blaw.Run(ctx['law'], names0, ctx['ent'][v], q + 1)
            ok = True
            for t in tape:
                if not r.step(*t):
                    ok = False; break
            runs[v] = r if ok else None
        return runs
    def rec(used, k, runs, tape=()):
        if k == split and D > split:
            runs = replay(tape)
        if k > 0:
            st['sequences'] += 1
            le, lo = runs[0] is not None, runs[1] is not None
            st['legal_even'] += le; st['legal_odd'] += lo
            if le and not lo:
                st['even_not_odd'] += 1
            if lo and not le:
                st['refused_even_legal_odd'] += 1
            resp = []
            for v in (0, 1):
                r = runs[v]
                if r is None:
                    resp.append(None); continue
                cnt, odd, allme = proj(r.f, r.names, r.law.B)
                st['projection_sets'][cnt] += 1
                if not allme:
                    st['projection_missing_mixed_even'] += 1
                resp.append(odd)
            if le and lo:
                st['maps'][str((resp[0], resp[1]))] += 1
                if resp[0] and not resp[1]:
                    st['inversions'] += 1
        if k == D:
            return
        n_or = len(used)
        for i in range(n_or):
            for j in range(i, n_or):
                a, b = q - used[i], q - used[j]
                if (a < 2) if i == j else (a < 1 or b < 1):
                    continue
                t = (q * i + used[i] + 1, q * j + used[j] + 1 + (i == j))
                new = used + [0]
                new[i] += 1; new[j] += 1
                nr = {}
                for v in (0, 1):
                    r = runs[v]
                    if r is None:
                        nr[v] = None
                    else:
                        r2 = r.copy()
                        nr[v] = r2 if r2.step(*t) else None
                if nr[0] is None and nr[1] is None:
                    st['sequences'] += 1   # refused at both: counted, nothing below
                    continue
                rec(new, k + 1, nr, tape + (t,))
    rec([0], 0, {0: blaw.Run(ctx['law'], names0, ctx['ent'][0], q + 1), 1: blaw.Run(ctx['law'], names0, ctx['ent'][1], q + 1)})
    st['maps'] = dict(st['maps'])
    st['projection_sets'] = {str(k): v for k, v in sorted(st['projection_sets'].items())}
    return st

def readers():
    out = {}
    for q, seq in ((6, [(1, 2), (3, 4), (5, 7), (6, 13)]),
                   (4, [(1, 2), (5, 3)]),
                   (6, [(1, 2), (7, 3), (13, 4), (19, 5)]),
                   (8, [(1, 2), (9, 3), (17, 4), (25, 5), (33, 6), (41, 7)])):
        law = blaw.Law(q)
        names0 = list(range(1, q + 1))
        E, O = entrance_tables(q)
        row = {}
        for v, W in ((0, E), (1, O)):
            r = blaw.Run(law, names0, law.from_words(names0, W), q + 1)
            steps = []
            for p in seq:
                steps.append(r.step(*p))
                if not steps[-1]:
                    break
            row['even' if v == 0 else 'odd'] = steps
        out[f'q{q}:{seq}'] = row
    # width four: missing words after the first payment
    law = blaw.Law(4)
    E, O = entrance_tables(4)
    for v, W in ((0, E), (1, O)):
        r = blaw.Run(law, [1, 2, 3, 4], law.from_words([1, 2, 3, 4], W), 5)
        r.step(1, 2)
        out[f'q4_after_first_payment_missing_{"even" if v == 0 else "odd"}'] = law.B.count(r.f, sorted(r.names))
    return out

if __name__ == '__main__':
    t0 = time.time()
    D = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    out = dict(entrance_questions=[entrance_questions(q) for q in (4, 6, 8)], readers=readers())
    out['internal'] = []
    for q in (4, 6):
        tq = time.time()
        r = internal(q, D)
        r['seconds'] = round(time.time() - tq, 1)
        print(r, file=sys.stderr, flush=True)
        out['internal'].append(r)
    out['seconds'] = round(time.time() - t0, 1)
    print(json.dumps(out, indent=1, default=str))
