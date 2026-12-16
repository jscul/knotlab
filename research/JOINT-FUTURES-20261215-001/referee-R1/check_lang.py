"""Claim 2 against literal executable sequences.  For every table with full one-letter
erasures on N names, compute (a) the answers to every registered question by brute force
and (b) the set of executable named sequences of length <= d by literal payments.
Then check, over all ordered pairs of tables under the identity matching:
  equal answers      => equal sequence sets (to depth d)
  answers included   => sequence sets included (to depth d)
and record, for answers not included, whether a witness sequence already appears
within depth d, and the length of the shortest one found."""
import json, sys, time
import numpy as np
import rlaw, lang

def run(N, q, d, tables=None):
    t0 = time.time()
    if tables is None:
        tables = rlaw.k2_tables(N)
    R = len(tables)
    Hb = np.array([[(h >> w) & 1 for w in range(1 << N)] for h in tables], dtype=bool)
    QB = rlaw.QuestionBank(N)
    Q = QB.evaluate(Hb)
    IN = rlaw.incoming(q)
    off, total = lang.offsets(N, q, d)
    Ls = np.zeros((R, total), dtype=bool)
    for k in range(R):
        Ls[k] = lang.language(Hb[k], N, q, d, IN)
    t_lang = time.time() - t0
    Qp = np.packbits(Q, axis=1)
    Lp = np.packbits(Ls, axis=1)
    # classes of equal answers
    classes = {}
    for k in range(R):
        classes.setdefault(Qp[k].tobytes(), []).append(k)
    eq_viol = 0
    multi = 0
    multi_live = 0
    for key, mem in classes.items():
        if len(mem) > 1:
            multi += 1
            if Ls[mem[0], 1:].any():
                multi_live += 1
            for k in mem[1:]:
                if not np.array_equal(Lp[k], Lp[mem[0]]):
                    eq_viol += 1
    distinct_L = len({Lp[k].tobytes() for k in range(R)})
    # inclusion over all ordered pairs
    incl_viol = 0
    q_not_incl = 0
    found_within = 0
    not_found_within = 0
    shortest_hist = {}
    examples_not_found = []
    seg = [(off[k], off[k] + lang.sizes(N, q, d)[k]) for k in range(d + 1)]
    for i in range(R):
        Qsub = ~np.any(Qp[i][None, :] & ~Qp, axis=1)          # Q_i subset of Q_j
        Lsub = ~np.any(Lp[i][None, :] & ~Lp, axis=1)          # L_i subset of L_j (depth d)
        incl_viol += int(np.sum(Qsub & ~Lsub))
        nq = ~Qsub
        q_not_incl += int(nq.sum())
        found = nq & ~Lsub
        found_within += int(found.sum())
        not_found_within += int(np.sum(nq & Lsub))
        if np.any(found):
            js = np.nonzero(found)[0]
            diff = Ls[i][None, :] & ~Ls[js]
            for jj, j in enumerate(js):
                for k, (lo, hi) in enumerate(seg):
                    if diff[jj, lo:hi].any():
                        shortest_hist[k] = shortest_hist.get(k, 0) + 1
                        break
        if np.any(nq & Lsub) and len(examples_not_found) < 5:
            j = int(np.nonzero(nq & Lsub)[0][0])
            examples_not_found.append([tables[i], tables[j]])
    return dict(N=N, q=q, depth=d, tables=R, questions=len(QB.qs), sequences_of_length_at_most_d=total,
                answer_classes=len(classes), classes_with_several_tables=multi,
                such_classes_with_a_legal_first_payment=multi_live,
                distinct_sequence_sets=distinct_L,
                equal_answers_unequal_sequences=eq_viol,
                answers_included_sequences_not=incl_viol,
                ordered_pairs_answers_not_included=q_not_incl,
                of_which_witness_within_depth=found_within,
                of_which_no_witness_within_depth=not_found_within,
                shortest_witness_length_histogram={str(k): v for k, v in sorted(shortest_hist.items())},
                examples_no_witness_within_depth=examples_not_found,
                seconds_languages=round(t_lang, 1), seconds=round(time.time() - t0, 1))

if __name__ == '__main__':
    jobs = {'p': [(3, 4, 3), (4, 4, 2)],
            'a': [(3, 4, 5)], 'b': [(3, 6, 4)], 'c': [(4, 4, 4)], 'd': [(4, 6, 3)]}
    out = []
    for N, q, d in jobs[sys.argv[1]]:
        r = run(N, q, d)
        print({k: v for k, v in r.items() if k != 'examples_no_witness_within_depth'}, file=sys.stderr, flush=True)
        out.append(r)
    print(json.dumps(out, indent=1))
