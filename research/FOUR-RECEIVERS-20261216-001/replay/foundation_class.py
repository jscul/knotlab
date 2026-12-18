"""Exhaustive check over the class (ticket F, entry B543), independent code.

For every proper subspace L of the even words on m = 4, 6, 8 names that
contains the all-ones word (one representative per orbit under permutations
of the names), and for constant issue sizes q = 4 and q = 6, walk every
legal payment sequence up to a stated length. Two reductions are used, both
checked literally on the table:
  * pairs whose names lie in the same classes of literal twins (names whose
    transposition leaves the table unchanged) give images of one another;
  * two sequences reaching byte-identical tables on identical positions have
    identical futures.
At every cut record: least missing weight (predicted 2 + r), whether the
minimum-word decoder rebuilds the table exactly, the sizes of the decoder
output and of the table.

Usage: foundation_class.py <out.json> [jobs...] where a job is m:q:depth
(constant issue size) or m:q1-q2-...  (issue size of each successive payment).
Each job runs every orbit representative L on m names.
"""
import sys, json, time, hashlib
from multiprocessing import Pool
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from foundation_law import *
from foundation_subspaces import *


def run_job(args):
    m, sched, rep_index, mask = args
    depth = len(sched)
    Ls = set(from_mask(mask))
    gen = generated(mask, m)
    f = lambda x: bin(x).count('1') % 2 == 0 and x not in Ls
    st0 = seed_state(m, f)
    stats = {}   # r -> counters
    examples = []
    nongen = []
    seen = [set() for _ in range(depth + 1)]
    t0 = time.time()

    def visit(st, r, seq):
        key = hashlib.sha1(st.T.tobytes()).hexdigest()
        if key in seen[r]:
            return
        seen[r].add(key)
        s = stats.setdefault(r, dict(states=0, minw_ok=0, minw_bad=0, exact=0,
                                     inexact=0, stopped=0))
        s['states'] += 1
        mw = min_weight(st)
        if mw == 2 + r:
            s['minw_ok'] += 1
        else:
            s['minw_bad'] += 1
            examples.append(dict(kind='minw', r=r, seq=seq, minw=mw))
        out, parts = decoder(st, 2 + r)
        ex = bool(np.array_equal(out, st.T))
        if ex:
            s['exact'] += 1
        else:
            s['inexact'] += 1
            if len(examples) < 60:
                examples.append(dict(kind='inexact', r=r, seq=seq,
                                     out=int(out.sum()), missing=int(st.T.sum()),
                                     out_superset=bool(np.all(out | ~st.T))))
        if not np.all(out | ~st.T):
            s.setdefault('not_superset', 0)
            s['not_superset'] += 1
        if gen and not ex:
            examples.append(dict(kind='GENERATED-INEXACT', r=r, seq=seq))
        if not gen:
            nongen.append(dict(r=r, seq=seq, exact=ex, out=int(out.sum()),
                               missing=int(st.T.sum())))
        if r == depth:
            return
        lp = legal_pairs(st)
        if not lp:
            s['stopped'] += 1
            return
        tw = twin_classes(st)
        reps = {}
        for i, j in lp:
            key2 = (min(tw[i], tw[j]), max(tw[i], tw[j]), tw[i] == tw[j])
            reps.setdefault(key2, (i, j))
        for (i, j) in reps.values():
            a, b = st.names[i], st.names[j]
            visit(pay(st, a, b, sched[r]), r + 1, seq + [[a, b]])

    visit(st0, 0, [])
    return dict(m=m, schedule=sched, depth=depth, rep=rep_index, L=sorted(Ls),
                dimL=len(Ls).bit_length() - 1, generated=gen,
                stats={str(k): v for k, v in sorted(stats.items())},
                examples=examples, nongen_states=nongen, seconds=round(time.time() - t0, 1))


def main():
    out = sys.argv[1]
    jobs = []
    for spec in sys.argv[2:]:
        parts = spec.split(':')
        m = int(parts[0])
        if len(parts) == 3:
            sched = [int(parts[1])] * int(parts[2])
        else:
            sched = [int(x) for x in parts[1].split('-')]
        subs = all_subspaces(m)
        orb = orbits(m, subs)
        for k, o in enumerate(orb):
            jobs.append((m, sched, k, min(o)))
    res = []
    # cheap jobs first; each finished job is appended to <out>.jsonl at once
    jobs.sort(key=lambda j: (j[0] == 8, len(j[1]), sum(j[1])))
    with open(out + 'l', 'w') as fl, Pool(4) as pool:
        for r in pool.imap_unordered(run_job, jobs, chunksize=1):
            res.append(r)
            fl.write(json.dumps(r) + '\n')
            fl.flush()
            print(r['m'], r['schedule'], r['rep'], 'done', r['seconds'], flush=True)
    res.sort(key=lambda r: (r['m'], r['schedule'], r['rep']))
    json.dump(res, open(out, 'w'), indent=1)
    import os
    os.remove(out + 'l')   # the incremental copy is only a safeguard during the run
    for r in res:
        print(r['m'], r['schedule'], r['rep'], 'dim', r['dimL'], 'gen', r['generated'],
              {k: (v['states'], v['minw_bad'], v['exact'], v['inexact'], v.get('not_superset', 0))
               for k, v in r['stats'].items()}, r['seconds'])


if __name__ == '__main__':
    main()
