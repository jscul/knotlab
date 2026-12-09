"""Do newborns keep producing the kind? A newborn on a held pair names a relation its parents already carried.

A fresh birth writes the knot (p, q, n) with n a new name, so the only constraint on n is that it is not equal to both
p and q. On a set S = O + {n}, the birth therefore removes exactly the words (o, c) for which every allowed state with
O = o has p = q = c: the newborn names the event "the pair goes together" on the old names O, and nothing on old names
changes. Write f(m, O, p, q) for the words O + {new name} would have if a newborn were born on (p, q) after the first m
births: it is read from the words on O + {p, q} alone.

Part 1: every kind at 150 names on the rate sample's holding histories (both laws) whose first change is the birth of one
of its names n: its pair, the parents' sets O + {p} and O + {q} and O + {p, q} before the birth, copies and twins, the
check words(S) = f at the birth, whether S is still f at 150 names and 650 births, every later newborn on the pair with
the pair's compensator; for every kind at 150 names, whether it survives deleting its first-change write.
Part 2: standing offers (S's words equal f(S - x, p, q) for a follower x of a held pair (p, q)) for every kind at 150
names and at 650 births, with the gate's refusals, the compensators, and the twins that came.
Part 3: every kind at 650 births (`read_kind_fast`); the ones new since the 150-name read traced from the single knot and
classed by their first change.
Part 4 (`arm`): histories at another old-third chance or law, without selection, every kind at 650 births classed the same.
The gate (`growth.Held.bad_fan`) refuses a fresh offer on (p, q) exactly when p and q are both followers of one held pair
(knots (a, b, p) and (a, b, q) held): a co-follower pair. Knots are never removed, so the refusal is permanent.
Run from the repository root (one law per process):
  .venv/bin/python -B research/NEWBORN-FACTS-20261209-001/newborns.py LAW SEEDS OUT.json
  .venv/bin/python -B research/NEWBORN-FACTS-20261209-001/newborns.py arm CHANCE|wCHANCE SEEDS OUT.json
"""
from collections import OrderedDict
from itertools import combinations, product
from pathlib import Path
import json
import random
import sys
import time

from pysat.solvers import Solver

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'research/STRENGTHEN-20261209-001'))
sys.path.insert(0, str(ROOT / 'research/KIND-RATE-20261209-001'))
import trajectory as TJ   # noqa: E402
import rate_by_size as RB   # noqa: E402
growth = TJ.growth
RATE = ROOT / 'research/KIND-RATE-20261209-001/out'
STORED = ROOT / 'research/STRENGTHEN-20261209-001/out'
CENSUS = True
TRI = {}


def lit(v, b):
    return (v + 1) if b else -(v + 1)


class Stage:
    """Allowed words on a list of names after the first m births, with a few solvers kept."""

    def __init__(self, start, acc):
        self.start, self.acc = start, acc
        self.solvers = OrderedDict()
        self.names_at = []
        seen = {v for k in start for v in k}
        for k in acc:
            seen |= set(k)
            self.names_at.append(len(seen))
        self.born = {}                                    # name -> the birth that brought it
        seen = {v for k in start for v in k}
        for i, k in enumerate(acc, 1):
            for v in k:
                if v not in seen:
                    self.born[v] = i
                    seen.add(v)

    def solver(self, m):
        if m in self.solvers:
            self.solvers.move_to_end(m)
            return self.solvers[m]
        s = Solver(name='cadical153')
        for k in self.start + self.acc[:m]:
            s.add_clause([v + 1 for v in k]); s.add_clause([-(v + 1) for v in k])
        self.solvers[m] = s
        while len(self.solvers) > 6:
            self.solvers.popitem(last=False)[1].delete()
        return s

    def present(self, m, v):
        return v in (0, 1, 2) or self.born.get(v, 10 ** 9) <= m

    def words(self, m, S):
        s = self.solver(m)
        return frozenset(w for w in product((0, 1), repeat=len(S))
                         if s.solve(assumptions=[lit(v, b) for v, b in zip(S, w) if self.present(m, v)]))

    def state(self, m, S):
        w = self.words(m, S)
        n = len(S)
        free = all(len(self.words(m, [u for u in S if u != v])) == 2 ** (n - 1) for v in S) if len(w) < 2 ** n else True
        aff = TJ.affine_conditions({''.join(map(str, x)) for x in w}, n)
        return {'allowed': len(w), 'implied_knot': free and len(w) < 2 ** n, 'conditions': aff,
                'kind': free and n == 5 and aff == 2}


def grade5(S, ws):
    """The kind test without a pin: exactly 24 words, every part with one name fewer free, and the missed words where two
    independent parity conditions hold. On five names with the global flip that is the kind and nothing else (the one
    weight-two condition is its pin), so the pin and signed class are then read from the words, as KIND-RATE labels them."""
    if len(ws) != 24:
        return None
    for j in range(5):
        if len({w[:j] + w[j + 1:] for w in ws}) != 16:
            return None
    if TJ.affine_conditions({''.join(map(str, w)) for w in ws}, 5) != 2:
        return None
    for u, v in [(u, v) for u in range(5) for v in range(5) if u != v]:
        rest = [j for j in range(5) if j not in (u, v)]
        w = sorted(''.join(str(x[j]) for j in [u, v] + rest) for x in ws)
        for cls, cw in RB.CLASS_WORDS.items():
            if w == cw and (cls == 'neq' or S[u] < S[v]):
                return {'set': list(S), 'class': cls, 'pair': [S[u], S[v]]}
    return {'set': list(S), 'class': 'unclassed', 'pair': None}


def read_kind_fast(knots, rng, samples=1500):
    """`rate_by_size.read_kind` with an early exit and a pin-free grade. A candidate's words on its five names are the
    sampled states' words (allowed for certain) plus the others SAT allows, read one at a time and stopped as soon as more
    than 24 are allowed (then it is not the kind). Otherwise its words are graded by `grade5`, which needs no pin, so a
    kind first met under another pair's candidate is not lost (the original's recorded skip rule, KIND-RATE's finding).
    Candidates are generated exactly as there."""
    names = sorted({v for k in knots for v in k}); n = max(names) + 1
    s = RB.Cadical195()
    for k in knots:
        s.add_clause([v + 1 for v in k]); s.add_clause([-(v + 1) for v in k])
    rows = []
    tries = 0
    while len(rows) < samples and tries < samples * 4:
        tries += 1
        if s.solve(assumptions=[lit(v, rng.random() < 0.5) for v in rng.sample(names, min(8, len(names)))]):
            m = s.get_model(); rows.append([1 if m[v] > 0 else 0 for v in range(n)])
    X = np.array(rows, dtype=np.uint8)[:, names]
    W5 = np.array([16, 8, 4, 2, 1], dtype=np.int64)
    found = {}; other = set(); skipped = 0
    for ia, ib in combinations(range(len(names)), 2):
        for rel in (0, 1):
            R = X[(X[:, ia] ^ X[:, ib]) == rel]
            if len(R) < 16:
                extra = []
                for t_ in range(64):
                    va = t_ % 2
                    ass = [lit(names[ia], va), lit(names[ib], va ^ rel)] + \
                          [lit(v, rng.random() < 0.5) for v in rng.sample(names, min(6, len(names)))]
                    if s.solve(assumptions=ass):
                        m = s.get_model(); extra.append([1 if m[v] > 0 else 0 for v in names])
                    if len(R) + len(extra) >= 16:
                        break
                if extra:
                    R = np.vstack([R, np.array(extra, dtype=np.uint8)]) if len(R) else np.array(extra, dtype=np.uint8)
            if len(R) < 2:
                continue
            D = R ^ R[:, [ia]]
            D = D ^ D[0]
            others = [v for v in range(len(names)) if v not in (ia, ib)]
            # The candidates (x, y, z), x < y < z, with column x ^ column y = column z, in the original's order. Matched first
            # on each column's first 64 bits (XOR is bitwise, so no candidate is lost), then on the whole column.
            oth = np.array(others)
            Pk = np.packbits(D, axis=0)
            P8 = Pk[:8] if len(Pk) >= 8 else np.vstack([Pk, np.zeros((8 - len(Pk), Pk.shape[1]), np.uint8)])
            hO = np.ascontiguousarray(P8.T).view(np.uint64).ravel()[oth]
            if len(oth) not in TRI:
                TRI[len(oth)] = np.triu_indices(len(oth), 1)
            I, J = TRI[len(oth)]
            xr = hO[I] ^ hO[J]
            order = np.argsort(hO, kind='stable'); hs = hO[order]
            at = np.minimum(np.searchsorted(hs, xr), len(hs) - 1)
            cands = []
            for t_ in np.flatnonzero(hs[at] == xr):
                x, y = int(oth[I[t_]]), int(oth[J[t_]])
                p_ = int(at[t_])
                while p_ < len(hs) and hs[p_] == xr[t_]:
                    z = int(oth[order[p_]])
                    if z > y and np.array_equal(Pk[:, x] ^ Pk[:, y], Pk[:, z]):
                        cands.append((x, y, z))
                    p_ += 1
            for x, y, z in sorted(cands):
                if True:
                    key = tuple(sorted((ia, ib, x, y, z)))
                    if key in found or key in other:
                        continue
                    cols = [ia, ib, x, y, z]
                    seen = set((X[:, cols].astype(np.int64) @ W5).tolist())
                    allowed = set(seen)
                    for code in range(32):
                        if code in seen:
                            continue
                        w = [(code >> (4 - j)) & 1 for j in range(5)]
                        if s.solve(assumptions=[lit(names[c], bit) for c, bit in zip(cols, w)]):
                            allowed.add(code)
                            if len(allowed) > 24:
                                break
                    if len(allowed) > 24:
                        other.add(key); skipped += 1
                        continue
                    pos = {c: j for j, c in enumerate(cols)}
                    ws = {tuple((c_ >> (4 - pos[i])) & 1 for i in key) for c_ in allowed}
                    hit = grade5([names[i] for i in key], ws)
                    if hit:
                        found[key] = hit
                    else:
                        other.add(key)
    s.delete()
    return list(found.values()), len(other), skipped


def f_newborn(st, m, O, p, q):
    """Words on O + [new name] if a newborn on (p, q) were born after the first m births (O may hold p or q)."""
    U = list(O) + [v for v in (p, q) if v not in O]
    out = set()
    for w in st.words(m, U):
        val = dict(zip(U, w))
        o = w[:len(O)]
        for c in (0, 1):
            if not (val[p] == val[q] == c):
                out.add(o + (c,))
    return frozenset(out)


def place(S, x, n, words):
    """S's words re-ordered as (S - x) + [x], so they compare with f(S - x, ...) for a newborn n in x's place."""
    i = S.index(x)
    order = [j for j in range(len(S)) if j != i] + [i]
    return frozenset(tuple(w[j] for j in order) for w in words)


class Pairs:
    """Held pairs, fans and centres through the history, for the gate's fresh refusal (co-follower pairs)."""

    def __init__(self, start, acc):
        self.h = growth.Held([tuple(k) for k in start])
        self.acc, self.m = acc, 0

    def advance(self, m):
        while self.m < m:
            self.h.add(tuple(self.acc[self.m])); self.m += 1

    def refused(self, p, q):
        return bool(self.h.centres.get(p, set()) & self.h.centres.get(q, set()))

    def admissible_count(self):
        return sum(1 for (x, y) in self.h.pairs if not self.refused(x, y))

    def lemma_violations(self):
        """The advisor's lemma on a faithful stage: a refused pair's followers lie inside every centre it shares."""
        bad = 0
        for (x, y) in self.h.pairs:
            for c in self.h.centres.get(x, set()) & self.h.centres.get(y, set()):
                bad += not set(self.h.fans[(x, y)]) <= set(c)
        return bad


def arm_main():
    """The scaffold arm: histories at an old-third chance, not selected for holding the kind, every kind at 650 births classed
    by its first change. Usage: newborns.py arm CHANCE SEEDS OUT.json (law A), or arm wCHANCE ... (the walk law, stop 1/2)."""
    walk = sys.argv[2].startswith('w')
    chance, seeds, outp = float(sys.argv[2].lstrip('w')), [int(x) for x in sys.argv[3].split(',')], sys.argv[4]
    if walk:
        sys.path.insert(0, str(ROOT / 'research/SELF-LAYER-LAW-20261208-001'))
        import grow_walk
    else:
        sys.path.insert(0, str(ROOT / 'research/ONE-LAW-CHANCE-20261208-001'))
        import grow_chance
    out = []
    for sd in seeds:
        t0 = time.time()
        h = grow_walk.grow(sd, 650, chance, 0.5) if walk else grow_chance.grow(sd, 650, chance)
        rec = {'law': 'walk' if walk else 'A', 'chance': chance, 'seed': sd, 'stalled_after_births': h['stalled_after_births']}
        if h['stalled_after_births'] is not None:
            out.append(rec); Path(outp).write_text(json.dumps(out) + '\n')
            continue
        start, acc = [tuple(sorted(k)) for k in h['start']], [tuple(sorted(k)) for k in h['accepted']]
        st = Stage(start, acc)
        end = len(acc)
        fresh = {i for i, k in enumerate(acc, 1) if any(st.born.get(v) == i for v in k)}
        found, _, _ = read_kind_fast(start + acc, random.Random(sd))
        P = TJ.Prefixes(start, acc)
        kinds = []
        for x in found:
            tr = TJ.trajectory(P, x['set'], 0, end)
            R = tr[0]['birth']
            kinds.append({'set': x['set'], 'class': x['class'], 'first_change': R, 'first_is_newborn': R in fresh,
                          'made_at': next(t['birth'] for t in tr if t['allowed'] == 24), 'writes': len(tr),
                          'later_writes_hold_newborn': (R in fresh) and any(st.born.get(v) == R for t in tr[1:] for v in t['knot']),
                          'kind_without_first_knot_end': without_knot(start, acc, end, tr[0]['knot'], x['set'])})
        rec.update(names=st.names_at[-1], fresh_births=len(fresh), kinds=kinds, seconds=round(time.time() - t0, 1))
        for s in st.solvers.values():
            s.delete()
        out.append(rec)
        print(sd, len(kinds), rec['seconds'], flush=True)
        Path(outp).write_text(json.dumps(out) + '\n')


def is_kind_words(words):
    """True when the words (strings or tuples, five names) are the kind, by the pin-free grade."""
    ws = {tuple(int(c) for c in w) if isinstance(w, str) else tuple(w) for w in words}
    hit = grade5(list(range(5)), ws)
    return bool(hit) and hit['class'] != 'unclassed'


def without_knot(start, acc, m, knot, S):
    """Is S still the kind after the first m births with one written knot deleted (does the kind need that write)?"""
    rest = [k for k in start + acc[:m] if tuple(k) != tuple(knot)]
    return is_kind_words(TJ.words_on(rest, S))


def standing_offers(st, pr, m, sets):
    """For each kind S (after the first m births, pr advanced to m), each name x and each held pair (p, q) with (p, q, x)
    held: the offers where S's words equal f(S - x, p, q), and how many (kind, name, pair) triples were examined and refused."""
    offers, examined, refused = [], 0, 0
    for S in sets:
        w = st.words(m, S)
        for v in S:
            Sx = [u for u in S if u != v]
            for p, q in sorted(pr.h.centres.get(v, ())):
                if p in S and q in S:
                    continue                              # no writing knot holds three names of a kind
                examined += 1
                ref = pr.refused(p, q)
                refused += ref
                if f_newborn(st, m, Sx, p, q) == place(S, v, v, w):
                    offers.append({'set': S, 'name': v, 'pair': [p, q], 'refused': ref})
    return offers, examined, refused


def main():
    if sys.argv[1] == 'arm':
        return arm_main()
    law, seeds, outp = sys.argv[1], [int(x) for x in sys.argv[2].split(',')], sys.argv[3]
    rows = {}
    for f in RATE.glob(f'rate_{law}_*.json'):
        for r in json.loads(f.read_text())['rows']:
            rows[r['seed']] = r
    stored = {}
    for f in STORED.glob(f'kinds_{law}_*.json'):
        for r in json.loads(f.read_text()):
            stored[r['seed']] = r
    out = []
    for sd in seeds:
        t0 = time.time()
        start, acc = TJ.regrow(law, sd)
        assert len(acc) == 650, 'a holding history stalled before 650 births'
        st = Stage(start, acc)
        b150 = rows[sd]['reads']['150']['births']
        b100 = rows[sd]['reads']['100']['births']
        assert stored[sd]['b150'] == b150
        end = len(acc)
        fresh = [(i, k) for i, k in enumerate(acc, 1) if any(st.born.get(v) == i for v in k)]
        nb_of = {i: next(v for v in k if st.born.get(v) == i) for i, k in fresh}
        on_pair = {}
        for i, k in fresh:
            n = nb_of[i]
            on_pair.setdefault(tuple(sorted(set(k) - {n})), []).append((i, n))
        pos = {tuple(k): j for j, k in enumerate(start + acc)}      # knot -> index; birth i is index len(start) + i - 1

        def followers(p, q, m):
            return [z for z in range(st.names_at[m - 1] if m else 3) if z not in (p, q)
                    and pos.get(tuple(sorted((p, q, z))), 10 ** 9) < len(start) + m]

        def newborn_route(S, R):
            """The newborn n whose birth R is S's first change: its pair, the parents' sets, copies and twins."""
            n = nb_of[R]
            p, q = sorted(set(acc[R - 1]) - {n})
            O = [v for v in S if v != n]
            parents = []
            for v in (p, q):
                if v not in O:
                    P5 = sorted(O + [v])
                    parents.append({'parent': v, 'set': P5, 'state': st.state(R - 1, P5)})
            f_here = f_newborn(st, R - 1, O, p, q)
            twins = [sorted(set(O) | {z}) for z in followers(p, q, R - 1) if z not in S
                     and st.state(R - 1, sorted(set(O) | {z}))['kind']]
            weak = [n0 for (i0, n0) in on_pair[(p, q)] if i0 < R and f_newborn(st, i0 - 1, O, p, q) == f_here]
            return {'newborn': n, 'pair': [p, q], 'knot_names_in_set': len(set(acc[R - 1]) & set(S)),
                    'parents': parents, 'parent_copy': any(x['state']['kind'] for x in parents),
                    'twin_of': twins, 'weak_twin_of_newborns': weak, 'check_birth': place(S, n, n, st.words(R, S)) == f_here}

        rec = {'law': law, 'seed': sd, 'births': end, 'b100': b100, 'b150': b150, 'names_at_end': st.names_at[-1],
               'fresh_births': len(fresh), 'fresh_after_150': sum(1 for i, _ in fresh if i > b150),
               'fresh_indices': [i for i, _ in fresh]}
        # Part 1: the kinds at 150 names begun by a newborn's birth
        made = []
        routes150 = []
        for x in stored[sd]['sets']:
            S = x['set']
            tr = [t for t in x['trajectory'] if t['birth'] <= b150]
            R = tr[0]['birth']
            mk = next(t['birth'] for t in tr if t['allowed'] == 24)
            routes150.append({'set': S, 'first_change': R, 'made_at': mk, 'first_is_newborn': tr[0]['fresh_birth'],
                              'kind_without_first_knot_150': without_knot(start, acc, b150, tr[0]['knot'], S)})
            if not tr[0]['fresh_birth']:
                continue
            e = newborn_route(S, R)
            n, (p, q) = e['newborn'], e['pair']
            O = [v for v in S if v != n]
            T = O + [v for v in (p, q) if v not in O]
            later = []
            for (i, n2) in on_pair[(p, q)]:
                if i <= R:
                    continue
                S2 = sorted(O + [n2])
                later.append({'birth': i, 'newborn': n2, 'set': S2, 'at_birth': st.state(i, S2),
                              'check': place(S2, n2, n2, st.words(i, S2)) == f_newborn(st, i - 1, O, p, q),
                              'at_end': st.state(end, S2)})
            e.update(set=S, cls=x['class'], birth=R, made_at=mk, writes_to_150=len(tr),
                     later_writes_hold_newborn=any(n in t['knot'] for t in tr[1:]),
                     before=st.state(R - 1, T), before_names=len(T), after_birth=st.state(R, S),
                     stored_on_parents_150=place(S, n, n, st.words(b150, S)) == f_newborn(st, b150, O, p, q),
                     stored_on_parents_end=place(S, n, n, st.words(end, S)) == f_newborn(st, end, O, p, q),
                     state_end=st.state(end, S), later_newborns_on_pair=later)
            made.append(e)
        rec['made'] = made
        rec['kinds_150_routes'] = routes150
        # Part 2: standing offers at 150 names
        pr = Pairs(start, acc)
        pr.advance(b150)
        offers, ex, rf = standing_offers(st, pr, b150, [x['set'] for x in stored[sd]['sets']])
        rec.update(follower_triples_examined_150=ex, follower_triples_refused_150=rf,
                   held_pairs_150=len(pr.h.pairs), admissible_pairs_150=pr.admissible_count())
        # compensators: one pass over every fresh birth, with the admitted pairs just before it
        watch = {tuple(m['pair']) for m in made} | {tuple(o['pair']) for o in offers if not o['refused']}
        pw = Pairs(start, acc)
        A_at, adm = {}, {pp: set() for pp in watch}
        for i, _ in fresh:
            pw.advance(i - 1)
            A_at[i] = pw.admissible_count()
            for pp in watch:
                if pp in pw.h.fans and not pw.refused(*pp):
                    adm[pp].add(i)

        def comp(pp, lo, hi):
            return round(sum(1 / A_at[i] for i in adm[pp] if lo < i <= hi), 4)
        for m in made:
            m['compensator_after_birth'] = comp(tuple(m['pair']), m['birth'], end)
        for o in offers:
            pp = tuple(o['pair'])
            if o['refused']:
                continue
            o['compensator_150_to_end'] = comp(pp, b150, end)
            S, v = o['set'], o['name']
            Sx = [u for u in S if u != v]
            tw = []
            for (i, n2) in on_pair.get(pp, []):
                if i <= b150:
                    continue
                S2 = sorted(Sx + [n2])
                tw.append({'birth': i, 'newborn': n2, 'set': S2, 'at_birth': st.state(i, S2),
                           'check': place(S2, n2, n2, st.words(i, S2)) == f_newborn(st, i - 1, Sx, *pp),
                           'kind_still_at_birth_before': st.state(i - 1, S)['kind'], 'at_end': st.state(end, S2)})
            o['newborns_150_to_end'] = tw
        pw.advance(end)
        for o in offers:
            if not o['refused']:
                o['refused_by_end'] = pw.refused(*o['pair'])
        rec['offers'] = offers
        rec['kinds_150'] = len(stored[sd]['sets'])
        rec['compensator_per_admitted_pair_150_to_end'] = round(sum(1 / A_at[i] for i in A_at if i > b150), 4)
        rec['compensator_per_admitted_pair_100_to_150'] = round(sum(1 / A_at[i] for i in A_at if b100 < i <= b150), 4)
        # Part 3: every kind at 650 births; the ones new since the 150-name read, by route; offers at 650
        found, _, skipped = read_kind_fast(start + acc, random.Random(sd))
        rec['kinds_end'] = len(found); rec['census_skipped'] = skipped
        rec['census_unclassed'] = sum(x['class'] == 'unclassed' for x in found)
        at150 = {tuple(x['set']) for x in stored[sd]['sets']}
        at_end = {tuple(x['set']) for x in found}
        rec['kinds_150_not_at_end'] = [list(S) for S in sorted(at150 - at_end)]
        rec['kinds_150_not_at_end_direct'] = [st.state(end, list(S))['kind'] for S in sorted(at150 - at_end)]
        P = TJ.Prefixes(start, acc)
        newk = []
        for x in found:
            S = x['set']
            if tuple(S) in at150:
                continue
            tr = TJ.trajectory(P, S, 0, end)
            R = tr[0]['birth']
            mk = next(t['birth'] for t in tr if t['allowed'] == 24)
            e = {'set': S, 'class': x['class'], 'first_change': R, 'writes': len(tr), 'made_at': mk,
                 'first_is_newborn': tr[0]['fresh_birth'], 'first_state': tr[0]['allowed'],
                 'missed_at_150': mk <= b150 and st.state(b150, S)['kind'],
                 'kind_without_first_knot_end': without_knot(start, acc, end, tr[0]['knot'], S)}
            if tr[0]['fresh_birth']:
                e.update(newborn_route(S, R))
                e['later_writes_hold_newborn'] = any(e['newborn'] in t['knot'] for t in tr[1:])
            newk.append(e)
        rec['new_kinds'] = newk
        offers_end, ex, rf = standing_offers(st, pw, end, [x['set'] for x in found])
        rec['refused_lemma_violations_end'] = pw.lemma_violations()
        rec.update(offers_end=offers_end, follower_triples_examined_end=ex, follower_triples_refused_end=rf,
                   held_pairs_end=len(pw.h.pairs), admissible_pairs_end=pw.admissible_count())
        rec['seconds'] = round(time.time() - t0, 1)
        for s in st.solvers.values():
            s.delete()
        out.append(rec)
        print(sd, len(made), len(offers), len(newk), rec['seconds'], flush=True)
        Path(outp).write_text(json.dumps(out) + '\n')


if __name__ == '__main__':
    main()
