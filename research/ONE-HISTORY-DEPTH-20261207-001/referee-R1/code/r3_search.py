"""Referee R1, claim 3: look for a depth-two closing the reader misses, on one stored tape, without the reader.

Stage: the prefix lower (first W names as originals) plus every birth before the write (frozen reading).
A *prime lost pair* at write t = (p, q, f), f upper-born: a word (L, f = s) on measured originals L that is allowed
before t, lost after t, with every proper projection allowed after t, on a panel L + f that is full before t and loses
exactly the word and its complement after t. Its separately necessary lower knots N are the lower knots whose omission
alone (after t) returns the word. Side split (semantic): k in Bp when, with k omitted, L and f = s no longer force
p = s in the stage before t (same for q). "Two per side" means |Bp| >= 2, |Bq| >= 2, |Bp u Bq| >= 4.

Part A (the brief's test): every old write two of whose names are each the output of an earlier credited closing of
the author's run file; each part's reading is that closing's measured word (or its complement), which forces the output;
the two readings are joined so that both outputs are forced to the same bit; every prime sub-word of the joined word
is tested (all subsets, bounded by 2^|L| <= 2^16). Upper knots each part needs are found by deletion from a core.
Part B (reader-free sampler): every old write on three upper-born names; for each choice of free name f and s = 0 (the
complement is the same pair), states of the stage before t with p = q = f = 0 are drawn with random phases, the
measured originals of each are tested for forcing, and each forcing set is cut to a minimal one by deletion. Bound:
SAMPLES states per (write, f).
Usage: r3_search.py LAW SEED W STOP SAMPLES
"""
import json
import random
import sys
import time
from itertools import combinations
from pathlib import Path

from pysat.solvers import Solver

sys.path.insert(0, str(Path(__file__).resolve().parent))
from satstage import STUDY, load, prefix_split, tape  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / 'results'
LOW, UP, NEW = 100_000, 200_000, 300_000


def lit(v, b):
    return (v + 1) if b else -(v + 1)


class Stage:
    """Lower knots and upper knots each behind a selector; the write t behind NEW."""

    def __init__(self, lower, upper, t, name='m22'):
        self.s = Solver(name=name)
        self.nl, self.nu = len(lower), len(upper)
        for j, k in enumerate(lower):
            self._add(k, LOW + j)
        for j, k in enumerate(upper):
            self._add(k, UP + j)
        self._add(t, NEW)

    def _add(self, k, g):
        a, b, c = k
        self.s.add_clause([a + 1, b + 1, c + 1, -g])
        self.s.add_clause([-(a + 1), -(b + 1), -(c + 1), -g])

    def ass(self, after=True, omit_low=(), omit_up=()):
        ol, ou = set(omit_low), set(omit_up)
        a = [(-(LOW + j) if j in ol else LOW + j) for j in range(self.nl)]
        a += [(-(UP + j) if j in ou else UP + j) for j in range(self.nu)]
        a.append(NEW if after else -NEW)
        return a

    def sat(self, lits, **kw):
        return self.s.solve(assumptions=self.ass(**kw) + list(lits))


def examine_word(st, word, p, q, s):
    """word: original literals then the f literal. Returns a record or None when not a prime lost pair."""
    w = len(word)
    if not st.sat(word, after=False) or st.sat(word):
        return {'lost_pair': False}
    prime = all(st.sat(word[:i] + word[i + 1:]) for i in range(w))
    if not prime:
        return {'lost_pair': True, 'prime': False}
    axes = [abs(x) - 1 for x in word]
    comp = [-x for x in word]
    for m in range(1 << w):
        ws = [lit(v, (m >> i) & 1) for i, v in enumerate(axes)]
        if not st.sat(ws, after=False):
            return {'lost_pair': True, 'prime': True, 'table': False}
        if st.sat(ws) == (ws == word or ws == comp):
            return {'lost_pair': True, 'prime': True, 'table': False}
    N = [k for k in range(st.nl) if st.sat(word, omit_low=(k,))]
    fp, fq = [-lit(p, s)], [-lit(q, s)]
    Bp = [k for k in N if st.sat(word + fp, after=False, omit_low=(k,))]
    Bq = [k for k in N if st.sat(word + fq, after=False, omit_low=(k,))]
    two = len(Bp) >= 2 and len(Bq) >= 2 and len(set(Bp) | set(Bq)) >= 4
    return {'lost_pair': True, 'prime': True, 'table': True, 'N': N, 'Bp': Bp, 'Bq': Bq, 'two_per_side': two,
            'width': w}


def minimal_upper(st, T, x, v):
    """A minimal set of upper knots that, with all lower knots, keeps T forcing x = v (before the write)."""
    base = T + [-lit(x, v)]
    allup = list(range(st.nu))
    assert not st.sat(base, after=False)
    keep = set(allup)
    for j in allup:
        trial = keep - {j}
        omit = [u for u in allup if u not in trial]
        if not st.sat(base, after=False, omit_up=omit):
            keep = trial
    return sorted(keep)


def prime_subwords(st, T, flit, limit=16):
    """Every minimal subset T' of T with (T', f) lost after the write (all subsets, |T| <= limit)."""
    T = sorted(set(T), key=abs)
    if len(T) > limit:
        return None
    lost = {}
    out = []
    for r in range(0, len(T) + 1):
        for sub in combinations(T, r):
            if any(set(m) <= set(sub) for m in out):
                continue
            if not st.sat(list(sub) + [flit]):
                out.append(sub)
    return [list(m) for m in out]


def main():
    law, seed, W, stop, samples = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5])
    run = load(STUDY / 'runs' / f'{law}_s{seed}_W{W}_frozen.json.gz')
    closings = run['closings']
    start, births = tape(law, seed)
    knots, first = prefix_split(start, births, W)
    lower = knots[:first]
    rng = random.Random(1207)
    n = W
    partA, partB = [], []
    t0 = time.time()
    for i in range(first, len(knots)):
        t = knots[i]
        if max(t) >= n:
            if n + 1 > stop * W:
                break
            n = max(t) + 1
            continue
        if max(t) < W:
            continue        # a late write: no upper-born free name
        ap = i - first + 1
        earlier = [c for c in closings if c['after_prefix'] < ap]
        outputs = {}
        for c in earlier:
            outputs.setdefault(c['free'], []).append(c)
        upper = knots[first:i]
        st = None
        # Part A
        for f in t:
            if f < W:
                continue
            p, q = [x for x in t if x != f]
            if p not in outputs or q not in outputs:
                continue
            st = st or Stage(lower, upper, t)
            for cp in outputs[p]:
                for cq in outputs[q]:
                    if cp is cq:
                        continue
                    Tp = [lit(v, int(b)) for v, b in zip(cp['axes'][:-1], cp['word'][:-1])]
                    vp = 1 - int(cp['word'][-1])
                    Tq = [lit(v, int(b)) for v, b in zip(cq['axes'][:-1], cq['word'][:-1])]
                    vq = 1 - int(cq['word'][-1])
                    if vq != vp:
                        Tq, vq = [-x for x in Tq], 1 - vq
                    s = vp
                    rec = {'write_after_prefix': ap, 'names': n, 'knot': t, 'f': f, 'p': p, 'q': q,
                           'closing_p': cp['after_prefix'], 'closing_q': cq['after_prefix']}
                    T = set(Tp) | set(Tq)
                    if any(-x in T for x in T):
                        rec['result'] = 'readings_clash'
                        partA.append(rec)
                        continue
                    T = sorted(T, key=abs)
                    if not st.sat(T, after=False):
                        rec['result'] = 'joined_reading_dead'
                        rec['p_reading_alive'] = st.sat(Tp, after=False)
                        rec['q_reading_alive'] = st.sat(Tq, after=False)
                        partA.append(rec)
                        continue
                    Up = minimal_upper(st, Tp, p, vp)
                    Uq = minimal_upper(st, Tq, q, vq)
                    rec['upper_disjoint'] = not (set(Up) & set(Uq))
                    subs = prime_subwords(st, T, lit(f, s))
                    rec['prime_subwords'] = None if subs is None else len(subs)
                    res = []
                    for sub in subs or []:
                        r = examine_word(st, sub + [lit(f, s)], p, q, s)
                        r['size'] = len(sub)
                        res.append(r)
                    rec['examined'] = res
                    rec['any_two_per_side'] = any(r.get('two_per_side') for r in res)
                    rec['result'] = 'tested'
                    partA.append(rec)
        # Part B: every write on three upper-born names
        if min(t) >= W and samples:
            st = st or Stage(lower, upper, t)
            for f in t:
                p, q = [x for x in t if x != f]
                found = {}
                tried = forced = 0
                for _ in range(samples):
                    tried += 1
                    st.s.set_phases([(v + 1) * (1 if rng.random() < 0.5 else -1) for v in range(n)])
                    if not st.sat([lit(p, 0), lit(q, 0), lit(f, 0)], after=False):
                        break
                    m = st.s.get_model()
                    orig = [m[v] for v in range(W)]
                    if st.sat(orig + [lit(f, 0)]):
                        continue
                    forced += 1
                    core = [x for x in (st.s.get_core() or []) if abs(x) <= W]
                    cur = list(core)
                    rng.shuffle(cur)
                    j = 0
                    while j < len(cur):
                        trial = cur[:j] + cur[j + 1:]
                        if not st.sat(trial + [lit(f, 0)]):
                            cur = trial
                        else:
                            j += 1
                    key = tuple(sorted(cur, key=abs))
                    if key not in found:
                        found[key] = examine_word(st, list(key) + [lit(f, 0)], p, q, 0)
                partB.append({'write_after_prefix': ap, 'names': n, 'knot': t, 'f': f, 'samples': tried,
                              'samples_forced': forced, 'distinct_minimal_words': len(found),
                              'prime_full_panel': sum(1 for r in found.values() if r.get('table')),
                              'two_per_side': sum(1 for r in found.values() if r.get('two_per_side')),
                              'N_sizes': sorted(len(r['N']) for r in found.values() if r.get('table')),
                              'widths': sorted(r['width'] for r in found.values() if r.get('table')),
                              'hits': [[list(k), r] for k, r in found.items() if r.get('two_per_side')]})
        if st is not None:
            st.s.delete()
            print('write', ap, 'n', n, 'A', len(partA), 'B', len(partB), round(time.time() - t0, 1), flush=True)
            (OUT / f'r3_search_{law}_s{seed}_W{W}_to{stop:g}W.partial.json').write_text(
                json.dumps({'last_write': ap, 'partA': partA, 'partB': partB}, default=list) + '\n')
    summary = {
        'A_records': len(partA),
        'A_results': {k: sum(1 for r in partA if r['result'] == k) for k in ('readings_clash', 'joined_reading_dead', 'tested')},
        'A_writes': len({r['write_after_prefix'] for r in partA}),
        'A_prime_words_tested': sum(len(r.get('examined', [])) for r in partA),
        'A_prime_full_panel': sum(1 for r in partA for x in r.get('examined', []) if x.get('table')),
        'A_two_per_side': sum(1 for r in partA for x in r.get('examined', []) if x.get('two_per_side')),
        'A_two_per_side_upper_disjoint': sum(1 for r in partA if r.get('upper_disjoint') for x in r.get('examined', []) if x.get('two_per_side')),
        'A_N_sizes': sorted(len(x['N']) for r in partA for x in r.get('examined', []) if x.get('table')),
        'B_write_orientations': len(partB),
        'B_writes': len({r['write_after_prefix'] for r in partB}),
        'B_samples_forced': sum(r['samples_forced'] for r in partB),
        'B_distinct_words': sum(r['distinct_minimal_words'] for r in partB),
        'B_prime_full_panel': sum(r['prime_full_panel'] for r in partB),
        'B_two_per_side': sum(r['two_per_side'] for r in partB),
        'B_N_size_counts': {},
        'seconds': round(time.time() - t0, 1)}
    from collections import Counter
    summary['B_N_size_counts'] = dict(Counter(x for r in partB for x in r['N_sizes']))
    summary['B_width_counts'] = dict(Counter(x for r in partB for x in r['widths']))
    res = {'law': law, 'seed': seed, 'W': W, 'stop': stop, 'samples': samples, 'summary': summary,
           'partA': partA, 'partB': partB}
    (OUT / f'r3_search_{law}_s{seed}_W{W}_to{stop:g}W.json').write_text(json.dumps(res, indent=1, default=list) + '\n')
    print(json.dumps(summary))


if __name__ == '__main__':
    main()
