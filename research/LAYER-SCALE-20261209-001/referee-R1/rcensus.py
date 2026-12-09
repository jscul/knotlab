"""Referee R1: the three-condition census recomputed with own code (rlib), and own tests of each event.

For each history: regrow with its law's frozen grower, cut at the rate row's 150-name read (names and knots checked),
take the listed kinds as data (each re-read with the referee's reader), and build the pin pairs by the instrument's rule
(own code). For each pin pair, exact forced spaces under P1, P2 and both, then:
- (i) every four-name parity T from four distinct classes of names under both pins (signatures cancel), every product;
- (ii) on disjoint pins, the width-2 family T = {a, b, u, v} and {x, y, u, v} with u ~ v (the stated exclusion), kept
  apart;
each T not inside the pins' names, not forced under either pin alone, with S = pins' names + T of six names or more and
|S| - rank = 3, read exactly on the unpinned stage: the form when the missing words are exactly "both pins hold and T
takes the other value"; every part with one name fewer is also read directly.
Events: (pin pair, the four classes of T under both pins). For each event, own tests:
- span: T in the span of the forced spaces under P1 alone and under P2 alone;
- test A: a listed kind whose pinned pair is forced under both pins and neither alone, its pin name and triple in the
  event's four classes; recorded with whether the forced sign is the kind's own sign;
- test B: every pair (u, v) tied under both pins and under neither alone, in the study's order (classes by least name,
  pairs in order), uncapped up to MAXB: T in the span of the forced space under the single pin (u, v, value) and the ties
  under both pins; the index of the first pair that passes is kept, so the cap of 400 can be judged;
- test B+: the union over all those pairs, with the constants under both pins added (a composition of several tie facts);
- optional test C (--two-step): for each such pair, T forced under P1 and the pin (u, v) without P2 being forced there
  (or the same with P2), a two-step composition keeping one pin.
Run from the repository root (one law per process):
  prlimit --as=8589934592 .venv/bin/python -B research/LAYER-SCALE-20261209-001/referee-R1/rcensus.py LAW SEEDS OUT.json
      [--maxb N] [--two-step] [--pins matched] [--brute6]
"""
from collections import Counter
from itertools import combinations, product
from pathlib import Path
import json
import random
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rlib as L   # noqa: E402


def frozen_pins(kinds):
    """The instrument's rule, own code: P1 = a kind's pinned pair (sorted) with its sign (eq 0, neq 1); P2 = each pair
    inside that kind's triple, and (a, q) for a = the pair's least name and q in the triple; both signs."""
    out = set()
    for K in kinds:
        a, b = sorted(K['pair'])
        s1 = 1 if K['class'] == 'neq' else 0
        tri = sorted(set(K['set']) - {a, b})
        sec = {tuple(sorted(p)) for p in combinations(tri, 2)} | {tuple(sorted((a, q))) for q in tri}
        for x, y in sec:
            for s2 in (0, 1):
                out.add(((a, b, s1), (x, y, s2)))
    return sorted(out)


def matched_pins(knots, kinds, rng, k=40):
    """The matched control's frozen draw, rewritten: shared pairs (a, b), (a, c) on names below 40, not a kind's pair."""
    names = sorted(v for v in {v for kk in knots for v in kk} if v < 40)
    kp = {tuple(sorted(x['pair'])) for x in kinds}
    out = set(); tries = 0
    while len(out) < k and tries < 10000:
        tries += 1
        a, b, c = rng.sample(names, 3)
        if tuple(sorted((a, b))) in kp or tuple(sorted((a, c))) in kp:
            continue
        out.add(((min(a, b), max(a, b), rng.randint(0, 1)), (min(a, c), max(a, c), rng.randint(0, 1))))
    return sorted(out)


WORD = {}


def allowed(rd, S, w):
    key = (S, w)
    if key not in WORD:
        if len(WORD) > 4_000_000:
            WORD.clear()
        WORD[key] = rd.s.solve(assumptions=[L.lit(v, b) for v, b in zip(S, w)])
    return WORD[key]


def form_ok(rd, S, P1, P2, T, val):
    """Early exit on the first word that disagrees with the form; when all agree, the full words and every part are
    read directly."""
    pos = {v: i for i, v in enumerate(S)}
    for w in product((0, 1), repeat=len(S)):
        bad = ((w[pos[P1[0]]] ^ w[pos[P1[1]]]) == P1[2] and (w[pos[P2[0]]] ^ w[pos[P2[1]]]) == P2[2]
               and (sum(w[pos[t]] for t in T) & 1) != val)
        if allowed(rd, S, w) == bad:
            return False, None, None
    W = rd.words(S)
    parts = all(len(rd.words(tuple(v for v in S if v != u))) == 2 ** (len(S) - 1) for u in S)
    return True, len(W), parts


def span_has(vec, vecs):
    piv = {}
    for v in vecs:
        L.add(v, piv)
    return L.red(vec, piv) == 0


def census(knots, kinds, pin_pairs, rng, rd, maxb=2000, two_step=False, brute6=False, log=None):
    cache = {}

    def sp(pins):
        key = tuple(sorted(pins))
        if key not in cache:
            cache[key] = L.Forced(knots, list(pins), rng)
        return cache[key]
    hits = []          # (S, P1, P2, T, val, classes, family)
    tally = Counter()
    events = {}
    brute = []
    for P1, P2 in pin_pairs:
        tally['pin pairs'] += 1
        shared = len({P1[0], P1[1]} & {P2[0], P2[1]}) > 0
        tally['shared' if shared else 'disjoint'] += 1
        V1, V2 = sp([P1]), sp([P2])
        V12 = L.Forced(knots, [P1, P2], rng)
        if V1.empty or V2.empty or V12.empty:
            tally['no state'] += 1
            continue
        tally['shared live' if shared else 'disjoint live'] += 1
        pinned = {P1[0], P1[1], P2[0], P2[1]}
        cls = {}
        for nm in V12.names:
            cls.setdefault(V12.sig[nm], []).append(nm)
        keys = sorted(cls)
        found_here = {}

        def consider(T, family):
            T = tuple(sorted(T))
            if set(T) <= pinned:
                return
            S = tuple(sorted(pinned | set(T)))
            if len(S) < 6 or (S, T) in found_here:
                return
            if V1.forced(T) or V2.forced(T):
                return
            if len(S) - V12.rank_of(S) != 3:
                return
            tally[f'candidates {family}'] += 1
            val = V12.value(T)
            ok, nw, parts = form_ok(rd, S, P1, P2, T, val)
            if not ok:
                return
            found_here[(S, T)] = True
            ev = tuple(sorted({V12.sig[t] for t in T}))
            hits.append({'S': list(S), 'P1': list(P1), 'P2': list(P2), 'T': list(T), 'value': val, 'family': family,
                         'parts_free': parts, 'words': nw, 'ev': [P1, P2, ev]})
            if (P1, P2, ev) not in events:
                events[(P1, P2, ev)] = {'P1': list(P1), 'P2': list(P2), 'T': list(T), 'S': list(S), 'family': family,
                                        'V': (V1, V2, V12)}
        # (i) four distinct classes with signatures cancelling
        by = {}
        for i, j in combinations(range(len(keys)), 2):
            by.setdefault(keys[i] ^ keys[j], []).append((i, j))
        seen = set()
        for key, prs in by.items():
            for (i, j), (k, l) in combinations(prs, 2):
                q = frozenset((i, j, k, l))
                if len(q) < 4 or q in seen:
                    continue
                seen.add(q)
                tally['class quads'] += 1
                for T in product(*(cls[keys[m]] for m in sorted(q))):
                    consider(T, 'four classes')
        # (ii) the width-2 family on disjoint pins
        if not shared:
            for (p, r) in ((P1[0], P1[1]), (P2[0], P2[1])):
                for c, ms in cls.items():
                    for u, v in combinations(ms, 2):
                        if u in pinned or v in pinned:
                            continue
                        consider((p, r, u, v), 'width-2 disjoint')
        # brute force: every six-name superset of the pins' names (shared: 3 more names; disjoint: 2 more) whose
        # signature deficiency is 3, read exactly; independent of the class argument
        if brute6:
            others = [v for v in V12.names if v not in pinned]
            need = 6 - len(pinned)
            nb = 0
            for extra in combinations(others, need):
                S = tuple(sorted(pinned | set(extra)))
                if len(S) - V12.rank_of(S) != 3:
                    continue
                nb += 1
                # any forced parity on S of four names, not forced under either pin alone, of the form?
                got = False
                for T in combinations(S, 4):
                    if set(T) <= pinned or not V12.forced(T) or V1.forced(T) or V2.forced(T):
                        continue
                    ok, nw, parts = form_ok(rd, S, P1, P2, T, V12.value(T))
                    if ok:
                        got = True
                        brute.append({'S': list(S), 'P1': list(P1), 'P2': list(P2), 'T': list(T)})
                        break
            tally['brute6 deficiency-3 sets'] += nb
    # dedup sets
    sets = {}
    for h in hits:
        sets.setdefault(tuple(h['S']), []).append(h)
    return hits, sets, events, tally, brute


def tests(knots, kinds, ev, rng, maxb, two_step):
    V1, V2, V12 = ev['V']
    P1, P2, T = tuple(ev['P1']), tuple(ev['P2']), ev['T']
    out = {}
    vT = V12.vec(T)
    out['span'] = span_has(vT, V1.F + V2.F)
    evc = sorted(V12.sig[t] for t in T)
    A = []
    for K in kinds:
        p, q = K['pair']
        if not V12.forced([p, q]) or V1.forced([p, q]) or V2.forced([p, q]):
            continue
        rest = [v for v in K['set'] if v not in (p, q)]
        if sorted(V12.sig[v] for v in [p] + rest) == evc:
            sK = 1 if K['class'] == 'neq' else 0
            A.append({'kind': K['set'], 'pair': [p, q], 'sign_fires': V12.value([p, q]) == sK})
    out['testA'] = A
    # test B in the study's order: classes by least name (names sorted), pairs in order
    cls = {}
    for nm in V12.names:
        cls.setdefault(V12.sig[nm], []).append(nm)
    ties = []
    consts = []
    for c, ms in cls.items():
        for m in ms[1:]:
            ties.append(V12.vec([ms[0], m]))
        if c == 0:
            consts += [V12.vec([m]) for m in ms]
    cand = [(u, v) for c, ms in cls.items() for u, v in combinations(ms, 2)
            if not V1.forced([u, v]) and not V2.forced([u, v])]
    out['B_available'] = len(cand)
    out['B_first_pass_index'] = None
    out['B_pass_pairs'] = []
    union = list(V1.F) + list(V2.F) + ties + consts
    tried = 0
    t0 = time.time()
    c_hits = []
    for idx, (u, v) in enumerate(cand[:maxb]):
        tried += 1
        W = L.Forced(knots, [(u, v, V12.value([u, v]))], rng)
        if W.empty:
            continue
        if span_has(vT, list(W.F) + ties):
            out['B_pass_pairs'].append([u, v, idx])
            if out['B_first_pass_index'] is None:
                out['B_first_pass_index'] = idx
        union += W.F
        if two_step:
            for keep, other in ((P1, P2), (P2, P1)):
                W2 = L.Forced(knots, [keep, (u, v, V12.value([u, v]))], rng)
                if W2.empty:
                    continue
                if W2.forced(T) and not W2.forced([other[0], other[1]]):
                    c_hits.append([u, v, list(keep)])
    out['B_tried'] = tried
    out['B_union'] = span_has(vT, union)
    out['B_union_without_consts'] = span_has(vT, list(V1.F) + list(V2.F) + ties + [w for w in union[len(V1.F) + len(V2.F) + len(ties) + len(consts):]])
    out['T_has_constant'] = any(V12.sig[t] == 0 for t in T)
    if two_step:
        out['C_two_step'] = c_hits[:20]
        out['C_two_step_count'] = len(c_hits)
    out['tests_seconds'] = round(time.time() - t0, 1)
    return out


def main():
    law, seeds, outp = sys.argv[1], [int(x) for x in sys.argv[2].split(',')], sys.argv[3]
    maxb = int(next((a.split('=')[1] for a in sys.argv if a.startswith('--maxb=')), 2000))
    two_step = '--two-step' in sys.argv
    brute6 = '--brute6' in sys.argv
    matched = '--pins=matched' in sys.argv
    notests = '--no-tests' in sys.argv
    rows = L.rate_rows(law)
    res = []
    for sd in seeds:
        t0 = time.time()
        r = rows[sd]
        v = r['reads']['150']
        knots = L.regrow(law, sd, v['births'])
        names = sorted({u for k in knots for u in k})
        check = (len(names) == v['names'], len(knots) == v['knots'])
        kinds = v.get('sets') or []
        rd = L.Reader(knots)
        kinds_ok = sum(1 for K in kinds if L.kind_of(tuple(K['set']), rd.words(tuple(K['set']))) is not None)
        if matched:
            rng = random.Random(sd)
            pins = matched_pins(knots, kinds, rng)
            rng = random.Random(1000 + sd)
        else:
            pins = frozen_pins(kinds)
            rng = random.Random(1000 + sd)
        hits, sets, events, tally, brute = census(knots, kinds, pins, rng, rd, maxb, two_step, brute6)
        evout = []
        for key, ev in events.items():
            x = {k: ev[k] for k in ('P1', 'P2', 'T', 'S', 'family')}
            x['sets'] = sorted({tuple(h['S']) for h in hits if h['ev'] == list(key)})
            if not notests:
                x.update(tests(knots, kinds, ev, rng, maxb, two_step))
            evout.append(x)
        rec = {'law': law, 'seed': sd, 'check_names_knots': check, 'kinds': len(kinds), 'kinds_reread_ok': kinds_ok,
               'pins': [list(map(list, p)) for p in pins] if matched else None,
               'tally': dict(tally), 'sets': [{'S': list(S), 'via': [[h['P1'], h['P2'], h['T'], h['family'], h['parts_free']] for h in hs]}
                                           for S, hs in sorted(sets.items())],
               'events': evout, 'brute6': brute, 'seconds': round(time.time() - t0, 1)}
        res.append(rec)
        print(sd, check, len(kinds), kinds_ok, dict(tally), 'sets', len(sets), 'events', len(events),
              rec['seconds'], flush=True)
        for x in evout:
            print('   ev', x['P1'], x['P2'], x['family'], len(x['sets']), {k: x.get(k) for k in
                  ('span', 'testA', 'B_available', 'B_first_pass_index', 'B_union', 'T_has_constant', 'C_two_step_count')},
                  flush=True)
        Path(outp).write_text(json.dumps(res, default=str) + '\n')
        rd.close()


if __name__ == '__main__':
    main()
