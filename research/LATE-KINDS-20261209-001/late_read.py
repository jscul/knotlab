"""Read one history for the late-kinds study: every kind under a held pin at four sizes, and where it sits.

At each read size N in 150, 300, 600, 1200 names (the stage just before name N + 1 is born; a size the history never
reaches is listed as short):
- **held pins (the census):** every held pair (two names sharing a knot), under both relations, read exactly by
  `pin_reader.read_pin` with x, y, z among all names. Every kind found is recorded with its pin, class and set. Late
  kinds (all five names >= N/r) and kinds on old names are separated in the analysis.
- **pins at two steps (the weighting's check):** pairs with both names >= ceil(N/16) that share no knot but share a
  partner: all of them at N = 150, a seeded uniform sample of 1,500 at 300, 600 and 1,200.
- **per pin with a forced parity:** family, names, relation, forced names, tied pairs, forced-parity events and kind
  events (by triple of classes), kind sets, the pair's knots (fan), each name's knots, the birth of the pair's first
  knot. **Every pin read** is tallied by family, relation, tier (the largest r in 2, 4, 8, 16 with both names >= N/r,
  else 0), the younger name's band (floor(log2(N / (b + 1))), capped at 6) and its fan (capped at 4), with the word
  counts of the forced-parity events that are not kinds.
- **denominators:** for each threshold N/16, N/8, N/4, N/2: held pairs above it, those of them lying in a knot with a
  name below 10, pairs at two steps, names, and knots wholly above it.
- **each kind found, read directly** (32 words by SAT): at N/2 when its names are present (new or carried), at 2N when
  reached (lasts or ends), and on the knots whose names are all no older than its oldest name (stands on its own and
  later names' knots, or not).
- **one set per pinned parity** (pin, class, family; the set whose oldest name is youngest):
  - reach back: the largest c such that the knots on names >= c still give the kind;
  - m*: the least m such that its own and later names' knots plus every knot holding a name below m give the kind
    (both are monotone, since the full stage gives exactly the kind and fewer knots only add words);
  - two deletion-minimal causes (oldest knots tried for deletion first, and youngest first): knots, names, oldest
    name, knots on names below 10, and the last knot's birth.
Run from the repository root (SIZES and TWO limit the reads and the reads of pins at two steps):
  .venv/bin/python -B research/LATE-KINDS-20261209-001/late_read.py HISTORY.json.gz OUT.json [SIZES [TWO]]
"""
from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path
import gzip
import json
import math
import random
import sys
import time

from pysat.solvers import Cadical195

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import pin_reader as PR  # noqa: E402
import kind_sat as KS  # noqa: E402  (on the path through pin_reader)

SIZES = (150, 300, 600, 1200)
TWO_STEP_SAMPLE = 1500


def prefix(start, acc, N):
    """Knots of the stage just before name N + 1 is born (None if the history never passes N names)."""
    seen = {v for k in start for v in k}
    for i, k in enumerate(acc):
        seen |= set(k)
        if len(seen) > N:
            return start + acc[:i], i
    return None, None


def words(knots, S):
    s = Cadical195()
    for k in knots:
        s.add_clause([v + 1 for v in k]); s.add_clause([-(v + 1) for v in k])
    w = frozenset(''.join(map(str, u)) for u in product((0, 1), repeat=len(S))
                  if s.solve(assumptions=[PR.lit(v, b) for v, b in zip(S, u)]))
    s.delete()
    return w


def is_kind(knots, rec):
    a, b = rec['pair']
    S = [a, b] + [v for v in rec['set'] if v not in (a, b)]
    w = words(knots, S)
    return len(w), PR.kind_of(w, S, 1 if rec['class'] == 'neq' else 0) is not None


def cause(knots, rec, order):
    """A deletion-minimal set of knots that still misses the kind's 8 words (so, with the 24 words, gives the kind):
    failed-assumption cores of the 4 missing words up to the flip, then each knot tried for deletion in `order`
    ('old first' keeps the youngest cause, 'young first' the oldest). Returns the indices of the kept knots."""
    a, b = rec['pair']
    S = [a, b] + [v for v in rec['set'] if v not in (a, b)]
    bad = KS.missing_rule(rec['class'])
    words = [w for w in product((0, 1), repeat=5) if bad(w) and w[0] == 0]
    n = max(max(k) for k in knots) + 1
    s = Cadical195()
    for i, k in enumerate(knots):
        sel = n + 1 + i
        s.add_clause([v + 1 for v in k] + [-sel]); s.add_clause([-(v + 1) for v in k] + [-sel])
    word_lits = [[PR.lit(v, bit) for v, bit in zip(S, w)] for w in words]

    def holds(active):
        sels = [n + 1 + i for i in active]
        return all(not s.solve(assumptions=sels + wl) for wl in word_lits)

    cur = set()
    for wl in word_lits:
        assert not s.solve(assumptions=[n + 1 + i for i in range(len(knots))] + wl), 'not the kind on the full stage'
        cur |= {x - n - 1 for x in s.get_core() if x > n}
    assert holds(cur)
    for i in sorted(cur, reverse=(order == 'young first')):
        if holds(cur - {i}):
            cur.discard(i)
    s.delete()
    return sorted(cur)


def describe_cause(knots, idx, N):
    names = sorted({v for i in idx for v in knots[i]})
    return {'knots': len(idx), 'names': len(names), 'oldest_name': names[0], 'name_list': names,
            'knots_on_first_ten': sum(1 for i in idx if knots[i][0] < 10),
            'last_knot': max(idx)}


def main():
    path, out = Path(sys.argv[1]), Path(sys.argv[2])
    sizes = tuple(int(x) for x in sys.argv[3].split(',')) if len(sys.argv) > 3 else SIZES
    two_sizes = tuple(int(x) for x in sys.argv[4].split(',')) if len(sys.argv) > 4 else SIZES
    h = json.loads(gzip.decompress(path.read_bytes()))
    start = [tuple(sorted(k)) for k in h['start']]
    acc = [tuple(sorted(k)) for k in h['accepted']]
    rng = random.Random(f"{h['arm']}-{h['seed']}")
    t0 = time.time()
    rec = {'arm': h['arm'], 'seed': h['seed'], 'sizes': sizes, 'two_sizes': two_sizes,
           'stalled': h['stalled_after_births'] is not None, 'births': len(acc),
           'names': max(max(k) for k in start + acc) + 1, 'reads': {}, 'short': []}
    stages = {}
    for N in sizes:
        kn, births = prefix(start, acc, N)
        if kn is None:
            rec['short'].append(N)
            continue
        stages[N] = kn
        s = math.ceil(N / 16)
        st = PR.Stage(kn, rng)
        adj = defaultdict(set)
        for k in kn:
            for u, v in combinations(k, 2):
                adj[u].add(v); adj[v].add(u)
        held = sorted({(u, v) for u in adj for v in adj[u] if u < v})
        two = sorted({(min(p, q), max(p, q)) for w_ in adj for p, q in combinations(sorted(adj[w_]), 2)}
                     - set(held))
        two_late = [p for p in two if p[0] >= s]
        two_read = [] if N not in two_sizes else two_late if N <= 150 or len(two_late) <= TWO_STEP_SAMPLE else \
            sorted(rng.sample(two_late, TWO_STEP_SAMPLE))
        hub_pairs = {(k[1], k[2]) for k in kn if k[0] < 10}
        dens = {str(r): {'held': sum(1 for p in held if p[0] >= math.ceil(N / r)),
                         'held_hub': sum(1 for p in held if p[0] >= math.ceil(N / r) and p in hub_pairs),
                         'two_step': sum(1 for p in two if p[0] >= math.ceil(N / r)),
                         'names': sum(1 for v in st.names if v >= math.ceil(N / r)),
                         'knots_inside': sum(1 for k in kn if k[0] >= math.ceil(N / r))} for r in (16, 8, 4, 2)}
        deg = defaultdict(int); fan = defaultdict(int); pair_birth = {}
        for i, k in enumerate(kn):
            for v in k:
                deg[v] += 1
            for p in combinations(k, 2):
                fan[p] += 1
                pair_birth.setdefault(p, i)
        kinds, pins, tally, words = {}, [], defaultdict(lambda: [0] * 7), defaultdict(Counter)
        for family, plist in (('held', held), ('two_step', two_read)):
            for a, b in plist:
                tier = next((r_ for r_ in (2, 4, 8, 16) if a >= math.ceil(N / r_)), 0)
                young = min(6, int(math.log2(N / (b + 1))))
                for rel in (0, 1):
                    o = PR.read_pin(st, a, b, rel, st.names)
                    key = f"{family} {rel} {tier} {young} {min(fan.get((a, b), 0), 4)}"
                    t = tally[key]
                    t[0] += 1
                    if o is None:
                        t[1] += 1; continue
                    t[2] += bool(o['events']); t[3] += o['events']; t[4] += bool(o['kind_events'])
                    t[5] += o['kind_events']; t[6] += o['forced']
                    for wc, c in o['other_words'].items():
                        words[key][wc] += c
                    if o['parities'] or o['kinds']:
                        pins.append([family, a, b, rel, o['forced'], o['tied'], o['events'], o['kind_events'],
                                     len(o['kinds']), fan.get((a, b), 0), deg[a], deg[b], pair_birth.get((a, b))])
                    for x in o['kinds']:
                        kinds.setdefault(tuple(x['set']), dict(x, family=family))
        rec['reads'][N] = {'births': births, 'knots': len(kn), 'names': st.n, 'threshold': s, 'sampled': len(st.X),
                           'held_pins': len(held), 'two_step_pins': len(two_late),
                           'two_step_read': len(two_read), 'density': dens,
                           'pin_fields': ['family', 'a', 'b', 'relation', 'forced names', 'tied pairs',
                                          'forced-parity events', 'kind events', 'kind sets', 'fan', 'knots on a',
                                          'knots on b', 'birth of the pair'],
                           'pins': pins,
                           'tally_fields': ['pin reads', 'relation not allowed', 'with a forced parity',
                                            'forced-parity events', 'with a kind', 'kind events', 'forced names'],
                           'tally': dict(tally), 'other_words': {k: dict(v) for k, v in words.items()},
                           'kinds': list(kinds.values()), 'sat_calls': st.calls,
                           'seconds': round(time.time() - t0, 1)}
        st.close()
        print(h['arm'], h['seed'], N, 'held', len(held), 'two', len(two_read), 'kinds', len(kinds),
              round(time.time() - t0, 1), flush=True)
    for N, r in rec['reads'].items():
        kn = stages[N]
        for x in r['kinds']:
            before, after = N // 2, 2 * N
            if before in stages and max(x['set']) < rec['reads'][before]['names']:
                x['words_before'], x['kind_before'] = is_kind(stages[before], x)
            if after in stages:
                x['words_after'], x['kind_after'] = is_kind(stages[after], x)
            x['words_own'], x['kind_own'] = is_kind([k for k in kn if k[0] >= min(x['set'])], x)
        # one set per pinned parity (the one whose oldest name is youngest): reach back, m*, and two least causes
        reps = {}
        for x in r['kinds']:
            key = (tuple(sorted(x['pair'])), x['class'], x['family'])
            if key not in reps or min(x['set']) > min(reps[key]['set']):
                reps[key] = x
        for x in reps.values():
            lo = min(x['set'])
            c_lo, c_hi = 0, lo   # reach back: the largest c with the knots on names >= c giving the kind
            while c_lo < c_hi:
                mid = (c_lo + c_hi + 1) // 2
                if is_kind([k for k in kn if k[0] >= mid], x)[1]:
                    c_lo = mid
                else:
                    c_hi = mid - 1
            x['reach_back'] = c_lo
            m_lo, m_hi = 0, lo   # m*: the least m with the set's own and later knots plus every knot on a name < m
            while m_lo < m_hi:
                mid = (m_lo + m_hi) // 2
                if is_kind([k for k in kn if k[0] >= lo or k[0] < mid], x)[1]:
                    m_hi = mid
                else:
                    m_lo = mid + 1
            x['m_star'] = m_lo
            x['representative'] = True
            for order in ('old first', 'young first'):
                x['cause ' + order] = describe_cause(kn, cause(kn, x, order), N)
    rec['seconds'] = round(time.time() - t0, 1)
    out.write_text(json.dumps(rec) + '\n')
    print('done', round(time.time() - t0, 1), flush=True)


if __name__ == '__main__':
    main()
