"""The three-condition layer at scale: an exact census on the rate sample's histories, with a middle-name search.

For each history of the rate-by-size sample that holds the five-name kind at 150 names (KIND-RATE-20261209-001's stored
rows), the history is regrown with its law's grower and cut at its 150-name read. Its kind sets give the pins:
- P1: each kind's pinned pair with its sign (eq classes 0, neq 1), deduplicated;
- P2: each pair inside one of P1's kinds' triples, and each pair (p, q) with p in P1's pair and q in such a triple, both
  signs; for P1 = (a, b) the second pins (a, q) and (b, q) are one constraint, so only (a, q) is kept.
The census for each (P1, P2) is the two-pin study referee's exact method, written again here:
- the exact forced spaces under P1, under P2 and under both (states sampled under the pins, their differences reduced,
  every vector orthogonal to them proved forced by SAT with an exclusive-or chain or its witness added), with each name's
  signature over the difference basis, so a set of names is forced exactly when its signatures cancel;
- every forced four-name parity T under both pins that is forced under neither pin alone and is not inside the pins' names;
- its set S = the pins' names and T, kept when it has at least six names (five-name sets of this count are two pins forcing
  a tie, the two-pin unit form) and |S| minus the rank of its names' signatures is exactly 3 (three conditions); the four
  names of T come from four distinct classes of names tied under both pins, since a tied pair inside T would give a fourth
  condition, so T is enumerated by classes and expanded to their members;
- each kept S read exactly on the unpinned stage, word by word with an early exit: kept when it allows a word exactly when
  not "both pins hold and T takes the other value" (then every name lies in a condition, so every part with one name fewer
  is free: an implied knot of the three-condition form).
Sets are grouped into events (a pin pair and the four tie classes of the parity; one event gives a set for each choice of
names from its classes). For each event: whether its parity lies in the span of the two single-pin spaces (a sum of two
one-pin facts), and test A (the advisor's): a kind on the stage whose pinned pair the two pins tie, neither alone, and whose
four names fall in the event's four classes, so that the event is the two pins forcing a kind's pin; and, when A fails, test
B: a pair of names tied under both pins (neither alone) whose own pin forces the parity modulo the ties of both pins (the
first 400 such pairs tried, the count recorded), so that the event is a two-pin tie composed with a one-pin fact.
Each distinct form set found on a history is then searched for a middle: two five-name sets K1, K2 of the kind on the stage
whose names cover S, with the names they add to S (the middle M) lying in both. The kinds are the stage's complete list at
this read (the rate sample's exact reader), so M ranges over every name of the stage, wider than the two-pin referee's
search among knot neighbours.
Run from the repository root (one law per process):
  .venv/bin/python -B research/LAYER-SCALE-20261209-001/layer_census.py LAW SEEDS OUT.json
SEEDS is a comma-separated list of the rate sample's seeds.
"""
from collections import Counter
from itertools import combinations, product
from pathlib import Path
import json
import random
import sys
import time

from pysat.solvers import Solver

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'research/FIVE-LEAST-20261209-001'))
import kind_sat as KS   # noqa: E402

RATE = ROOT / 'research/KIND-RATE-20261209-001/out'
CLASS_WORDS = {c: set(KS.allowed_words(c)) for c in ('eq_same', 'eq_opp', 'neq')}


def lit(v, b):
    return (v + 1) if b else -(v + 1)


def pin_clauses(p, q, s):
    return [[lit(p, 0), lit(q, 1)], [lit(p, 1), lit(q, 0)]] if s == 0 else [[lit(p, 1), lit(q, 1)], [lit(p, 0), lit(q, 0)]]


def reduce(v, basis):
    while v:
        p = v.bit_length() - 1
        if p in basis:
            v ^= basis[p]
        else:
            return v
    return 0


def insert(v, basis):
    v = reduce(v, basis)
    if v:
        basis[v.bit_length() - 1] = v
        return True
    return False


def complement(rows, n):
    piv = {}
    for r in rows:
        for p, b in piv.items():
            if r >> p & 1:
                r ^= b
        if r:
            p = r.bit_length() - 1
            for q in list(piv):
                if piv[q] >> p & 1:
                    piv[q] ^= r
            piv[p] = r
    out = []
    for f in range(n):
        if f in piv:
            continue
        v = 1 << f
        for p, r in piv.items():
            if r >> f & 1:
                v |= 1 << p
        out.append(v)
    return out


class Space:
    """The exact forced space of a stage under clause pins, with each name's signature over the difference basis."""

    def __init__(self, knots, pins, rng):
        self.names = sorted({v for k in knots for v in k}); self.ix = {v: i for i, v in enumerate(self.names)}
        n = self.n = len(self.names)
        s = Solver(name='cadical153')
        for k in knots:
            s.add_clause([v + 1 for v in k]); s.add_clause([-(v + 1) for v in k])
        for p in pins:
            for c in pin_clauses(*p):
                s.add_clause(c)
        top = max(self.names) + 2
        self.empty = not s.solve()
        if self.empty:                                     # the pins contradict the stage: no state
            s.delete(); self.sig = {}; return
        first = self._vec(s.get_model()); self.first = first
        D = {}; stall = 0
        while stall < 30 and len(D) < n:
            if s.solve(assumptions=[lit(v, rng.random() < 0.5) for v in rng.sample(self.names, min(6, n))]):
                stall = 0 if insert(self._vec(s.get_model()) ^ first, D) else stall + 1
            else:
                stall += 1
        proved = {}
        while True:
            todo = [v for v in complement(list(D.values()), n) if reduce(v, proved)]
            if not todo:
                break
            v = todo[0]
            T = [self.names[i] for i in range(n) if v >> i & 1]
            c = bin(v & first).count('1') & 1
            act = top; top += 1
            prev = T[0] + 1
            for u in T[1:]:
                z = top; top += 1
                for cl in ([-z, prev, u + 1], [-z, -prev, -(u + 1)], [z, -prev, u + 1], [z, prev, -(u + 1)]):
                    s.add_clause(cl)
                prev = z
            s.add_clause([-act, prev] if c == 0 else [-act, -prev])
            if s.solve(assumptions=[act]):
                insert(self._vec(s.get_model()) ^ first, D)
            else:
                insert(v, proved)
            s.add_clause([-act])
        s.delete()
        rows = list(D.values())
        self.basis = {}
        for v in complement(rows, n):
            insert(v, self.basis)
        self.sig = {}
        for i, nm in enumerate(self.names):
            g = 0
            for j, d in enumerate(rows):
                if d >> i & 1:
                    g |= 1 << j
            self.sig[nm] = g

    def _vec(self, m):
        x = 0
        for v in self.names:
            if m[v] > 0:
                x |= 1 << self.ix[v]
        return x

    def vec(self, names):
        x = 0
        for v in names:
            x ^= 1 << self.ix[v]
        return x

    def forced(self, names):
        g = 0
        for v in names:
            g ^= self.sig[v]
        return g == 0

    def value(self, names):
        return sum(self.first >> self.ix[v] & 1 for v in names) & 1


class Reader:
    def __init__(self, knots):
        self.s = Solver(name='cadical153')
        for k in knots:
            self.s.add_clause([v + 1 for v in k]); self.s.add_clause([-(v + 1) for v in k])
        self.cache = {}

    def words(self, S):
        key = tuple(S)
        if key not in self.cache:
            self.cache[key] = frozenset(''.join(map(str, w)) for w in product((0, 1), repeat=len(S))
                                        if self.s.solve(assumptions=[lit(v, b) for v, b in zip(S, w)]))
        return self.cache[key]

    def allowed(self, S, w):
        key = (tuple(S), tuple(w))
        if len(self.cache) > 3_000_000:
            self.cache.clear()
        if key not in self.cache:
            self.cache[key] = self.s.solve(assumptions=[lit(v, b) for v, b in zip(S, w)])
        return self.cache[key]

    def is_kind(self, K):
        """K (sorted five names) reads exactly a signed class's 24 words for some ordered pin pair."""
        w = self.words(tuple(K))
        if len(w) != 24:
            return None
        for a, b in ((p, q) for p in K for q in K if p != q):
            rest = [v for v in K if v not in (a, b)]
            order = [a, b] + rest
            pos = [K.index(v) for v in order]
            w2 = {''.join(x[p] for p in pos) for x in w}
            for cls, cw in CLASS_WORDS.items():
                if w2 == cw:
                    return [cls, a, b]
        return None


def regrow(law, seed, births):
    if law == 'walk':
        sys.path.insert(0, str(ROOT / 'research/SELF-LAYER-LAW-20261208-001'))
        import grow_walk
        h = grow_walk.grow(seed, 650, 0.9, 0.5)
    else:
        sys.path.insert(0, str(ROOT / 'research/ONE-LAW-CHANCE-20261208-001'))
        import grow_chance
        h = grow_chance.grow(seed, 650, 0.9)
    st = [tuple(sorted(k)) for k in h['start']]; acc = [tuple(sorted(k)) for k in h['accepted']]
    return st + acc[:births]


def pin_pairs_from_kinds(kinds):
    """First pin: each kind's pinned pair and sign. Second pins: each pair inside that kind's triple, and each pair (a, q)
    of the first pin's first name and a triple name; both signs. Deduplicated."""
    out = set()
    for x in kinds:
        a, b = sorted(x['pair']); s1 = 1 if x['class'] == 'neq' else 0
        tri = sorted(v for v in x['set'] if v not in (a, b))
        seconds = {tuple(sorted(xy)) for xy in combinations(tri, 2)} | {tuple(sorted((a, q))) for q in tri}
        for x2, y2 in seconds:
            for s2 in (0, 1):
                out.add(((a, b, s1), (x2, y2, s2)))
    return sorted(out)


def census(knots, kinds, rng, rd, pin_pairs=None, all_kinds=None):
    """The exact three-condition census over the given pin pairs (by default those of the kinds). Each set of the form is
    recorded with its event (pin pair and the four tie classes of its parity), whether its parity lies in the span of the
    two single-pin spaces (a sum of two one-pin facts), and test A: a kind on the stage whose pinned pair the two pins tie
    (and neither alone) and whose four names' classes are the event's classes."""
    pin_pairs = pin_pairs if pin_pairs is not None else pin_pairs_from_kinds(kinds)
    all_kinds = all_kinds if all_kinds is not None else kinds
    cache = {}

    def space(P):
        if P not in cache:
            cache[P] = Space(knots, [P], rng)
        return cache[P]
    found = {}; events = {}; tally = Counter()
    for P1, P2 in pin_pairs:
        a, b = P1[0], P1[1]; x, y, s2 = P2
        tally['pin pairs'] += 1
        V1 = space(P1); V2 = space(P2)
        V12 = Space(knots, [P1, P2], rng)
        if V1.empty or V2.empty or V12.empty:
            tally['pin pairs with no state'] += 1
            continue
        pinned = {a, b, x, y}
        span12 = dict(V1.basis)
        for v in V2.basis.values():
            insert(v, span12)
        cls = {}
        for nm in V12.names:
            cls.setdefault(V12.sig[nm], []).append(nm)
        keys = sorted(cls)
        pair_by = {}
        for i, j in combinations(range(len(keys)), 2):
            pair_by.setdefault(keys[i] ^ keys[j], []).append((i, j))
        seen_classes = set()
        for key, prs in pair_by.items():
            if key == 0 or len(prs) < 2:
                continue
            for (i, j), (k, l) in combinations(prs, 2):
                quad = frozenset((i, j, k, l))
                if len(quad) < 4 or quad in seen_classes:
                    continue
                seen_classes.add(quad)
                tally['forced four-class parities'] += 1
                for T in product(*(cls[keys[q]] for q in sorted(quad))):
                    T = tuple(sorted(T))
                    if set(T) <= pinned:
                        continue
                    S = tuple(sorted(pinned | set(T)))
                    if len(S) < 6 or S in found:
                        continue
                    if V1.forced(T) or V2.forced(T):
                        continue
                    b_ = {}
                    for nm in S:
                        insert(V12.sig[nm], b_)
                    if len(S) - len(b_) != 3:
                        continue
                    tally['three-condition candidates'] += 1
                    # exact form, word by word with an early exit: S allows a word exactly when not (both pins hold
                    # and T takes the other value); every name lies in a condition, so every part is free
                    val = V12.value(T); pos = {v: q for q, v in enumerate(S)}
                    ok = True
                    for wd in product((0, 1), repeat=len(S)):
                        want = not ((wd[pos[a]] ^ wd[pos[b]]) == P1[2] and (wd[pos[x]] ^ wd[pos[y]]) == s2
                                    and (sum(wd[pos[q]] for q in T) & 1) != val)
                        if rd.allowed(S, wd) != want:
                            ok = False; break
                    if not ok:
                        continue
                    ev = (P1, P2, tuple(sorted(keys[q] for q in quad)))
                    if ev not in events:
                        in_span = reduce(V12.vec(T), dict(span12)) == 0
                        testA = None
                        evc = sorted(keys[q] for q in quad)
                        for K in all_kinds:
                            p, q2 = K['pair']
                            if not V12.forced([p, q2]) or V1.forced([p, q2]) or V2.forced([p, q2]):
                                continue
                            rest = [v for v in K['set'] if v not in (p, q2)]
                            if sorted(V12.sig[v] for v in [p] + rest) == evc:
                                testA = K['set']; break
                        testB = None; tried = 0
                        if not testA:
                            ties = {}
                            for c, ms in cls.items():
                                for mm in ms[1:]:
                                    insert(V12.vec([ms[0], mm]), ties)
                            cand_pairs = [(u, v) for c, ms in cls.items() for u, v in combinations(ms, 2)
                                          if not V1.forced([u, v]) and not V2.forced([u, v])]
                            for u, v in cand_pairs[:400]:
                                tried += 1
                                W = Space(knots, [(u, v, V12.value([u, v]))], rng)
                                if W.empty:
                                    continue
                                span = dict(W.basis)
                                for vv in ties.values():
                                    insert(vv, span)
                                if reduce(V12.vec(T), span) == 0:
                                    testB = [u, v]; break
                        events[ev] = {'P1': list(P1), 'P2': list(P2), 'sets': [], 'parity_in_span_of_single_pins': in_span,
                                      'testA_kind': testA, 'testB_pair': testB, 'testB_pairs_tried': tried,
                                      'testB_pairs_available': len(cand_pairs) if not testA else None}
                    events[ev]['sets'].append(list(S))
                    found[S] = {'set': list(S), 'size': len(S), 'P1': list(P1), 'P2': list(P2), 'parity': list(T),
                                'value': val, 'pins_share_a_name': len({a, b} & {x, y}) > 0,
                                'pinned_in_parity': len(set(T) & pinned)}
    ev_list = list(events.values())
    for S, rec in found.items():
        rec['event'] = next(n for n, e in enumerate(ev_list) if list(S) in e['sets'])
    return list(found.values()), ev_list, tally


def middle(S, kinds):
    """Two kinds in a row: two five-name sets of the kind on the stage, K1 and K2, that cover S with their extra names M
    lying in both (K1 and K2 cover S and M, M inside K1 and K2). The kinds are the stage's complete list (the exact reader's
    list at this read), so M is searched over every name of the stage, not only near S."""
    S = set(S)
    hits = []
    ks = [tuple(sorted(x['set'])) for x in kinds]
    for K1, K2 in combinations(sorted(set(ks)), 2):
        U = set(K1) | set(K2)
        if not S <= U:
            continue
        M = U - S
        if M <= set(K1) & set(K2) and len(M) >= 1:
            hits.append({'K1': list(K1), 'K2': list(K2), 'M': sorted(M)})
    return {'kinds_on_stage': len(set(ks)), 'covers': hits[:5], 'found': bool(hits)}


def main():
    law, seeds, outp = sys.argv[1], [int(x) for x in sys.argv[2].split(',')], sys.argv[3]
    rows = {}
    for f in RATE.glob(f'rate_{law}_*.json'):
        for r in json.loads(f.read_text())['rows']:
            rows[r['seed']] = r
    out = []
    for sd in seeds:
        r = rows[sd]; rd150 = r['reads']['150']
        t0 = time.time()
        knots = regrow(law, sd, rd150['births'])
        assert len({v for k in knots for v in k}) == rd150['names'] and len(knots) == rd150['knots']
        rd = Reader(knots)
        sets, events, tally = census(knots, rd150['sets'], random.Random(sd), rd)
        for x in sets:
            x['middle'] = middle(x['set'], rd150['sets'])
        pins = {(tuple(sorted(k['pair'])), k['class'] == 'neq') for k in rd150['sets']}
        out.append({'law': law, 'seed': sd, 'kinds': len(rd150['sets']), 'pinned_pairs': len(pins), 'tally': dict(tally),
                    'sets': sets, 'events': events, 'seconds': round(time.time() - t0, 1)})
        print(sd, len(rd150['sets']), len(events), len(sets), sum(bool(x['middle']['found']) for x in sets),
              sum(bool(e['testA_kind']) for e in events), out[-1]['seconds'], flush=True)
        Path(outp).write_text(json.dumps(out) + '\n')


if __name__ == '__main__':
    main()
