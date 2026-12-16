"""Claim 2, the converse half: every registered question has one prescribed sequence of
named payments, fixed before seeing the table, that can be carried out exactly when
the answer is yes.  The sequence is built by the table of products.md (theory.py) and
run literally on decision diagrams (blaw.py); the answer is brute force (rlaw.py).
Also: length of each prescribed sequence against the stated count and bound, and the
pullback of the sequence back to the question (structural)."""
import json, sys, time, random
from itertools import permutations
import numpy as np
import rlaw, theory, blaw

def to_label_q(qq, N):
    return [(frozenset(i + 1 for i in range(N) if (m >> i) & 1), r) for m, r in qq]

def executable(law, f0, N, seq):
    run = blaw.Run(law, list(range(1, N + 1)), f0, N + 1)
    for k, (a, b) in enumerate(seq):
        if not run.step(a, b):
            return False, k
    return True, len(seq)

def orbit_reps(N, tables):
    words = 1 << N
    perms = list(permutations(range(N)))
    maps = []
    for p in perms:
        m = np.zeros(words, dtype=np.int64)
        for w in range(words):
            v = 0
            for i in range(N):
                if (w >> i) & 1:
                    v |= 1 << p[i]
            m[w] = v
        maps.append(m)
    h = np.array(tables, dtype=np.uint64)
    canon = h.copy()
    for m in maps:
        g = np.zeros_like(h)
        for w in range(words):
            g |= ((h >> np.uint64(w)) & np.uint64(1)) << np.uint64(int(m[w]))
        canon = np.minimum(canon, g)
    reps = sorted(set(int(x) for x in canon))
    return reps

def run(N, q, tables, order='lifo', label=''):
    t0 = time.time()
    Hb = np.array([[(h >> w) & 1 for w in range(1 << N)] for h in tables], dtype=bool)
    QB = rlaw.QuestionBank(N)
    truth = QB.evaluate(Hb)
    bound = (q - 1) * N - q + 2
    st = dict(N=N, q=q, tables=len(tables), order=order, set=label, questions=len(QB.qs) - 1,
              runs=0, agree=0, length_matches_count=0, pullback_returns_question=0,
              max_length=0, bound=bound, disagreements=[])
    law = blaw.Law(q)
    seeds = [law.from_words(list(range(1, N + 1)), [w for w in range(1 << N) if (h >> w) & 1]) for h in tables]
    for qi, qq in enumerate(QB.qs):
        if not qq:
            continue
        Ql = to_label_q(qq, N)
        seq = theory.implement(Ql, N + 1, q, order=order)
        expect = sum(theory.cost(len(g), r, q) for g, r in Ql)
        st['length_matches_count'] += int(len(seq) == expect)
        st['max_length'] = max(st['max_length'], len(seq))
        back = theory.pull_sequence(seq, N + 1, q)
        st['pullback_returns_question'] += int(back is not None and theory.canon(back) == theory.canon(Ql))
        for k in range(len(tables)):
            ok, _ = executable(law, seeds[k], N, seq)
            st['runs'] += 1
            if ok == bool(truth[k, qi]):
                st['agree'] += 1
            elif len(st['disagreements']) < 10:
                st['disagreements'].append(dict(table=tables[k], question=[[sorted(g), r] for g, r in Ql], seq=seq))
        if len(law.B.var) > 3_000_000:
            # start a fresh diagram store to bound memory
            law = blaw.Law(q)
            seeds = [law.from_words(list(range(1, N + 1)), [w for w in range(1 << N) if (h >> w) & 1]) for h in tables]
    st['seconds'] = round(time.time() - t0, 1)
    return st

if __name__ == '__main__':
    which = sys.argv[1]
    out = []
    if which == 'pilot':
        t = rlaw.k2_tables(4)
        out.append(run(4, 4, random.Random(0).sample(t, 20), label='sample20'))
    elif which == 'n3':
        t = rlaw.k2_tables(3)
        for q in (4, 6):
            out.append(run(3, q, t, label='all'))
            out.append(run(3, q, t, order='fifo', label='all'))
    elif which == 'n4q4':
        t = rlaw.k2_tables(4)
        out.append(run(4, 4, t, label='all'))
        out.append(run(4, 4, t, order='fifo', label='all'))
    elif which == 'n4q6':
        t = rlaw.k2_tables(4)
        out.append(run(4, 6, t, label='all'))
    elif which == 'n5all':
        t = rlaw.k2_tables(5)
        q = int(sys.argv[2])
        out.append(run(5, q, t, label='all'))
    elif which == 'n5reps':
        t = rlaw.k2_tables(5)
        reps = orbit_reps(5, t)
        print('orbit representatives', len(reps), file=sys.stderr, flush=True)
        q = int(sys.argv[2])
        out.append(run(5, q, reps, label='orbit representatives under renaming'))
    for r in out:
        print({k: v for k, v in r.items() if k != 'disagreements'}, file=sys.stderr, flush=True)
    print(json.dumps(out, indent=1))
