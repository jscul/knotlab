"""What a fact turns into: the trajectory of a set's allowed words through births, write by write.

A set's allowed words only shrink as knots are written. For a set S on a history, its trajectory is the list of births at
which its allowed words shrink (found by bisection on prefixes), and the state after each: the number of allowed words, the
missed words, whether S is then an implied knot (every part with one name fewer free), and, when the missed words form an
affine set, the number of independent parity conditions (2^n / allowed = 2^k). The write at each change is one knot, so
every change is a single write; recorded too: how many words that write removed, and whether the knot holds a name of S.

Part 1 (the kinds): every five-name set of the kind at 150 names on the rate sample's growing histories (both laws), traced
from the start to its 150-name read and on to 650 births. The question: what was each kind before it was a kind? Free (32
words) straight to the kind, or a weaker fact first (an implied knot with more allowed words), or a set with a constrained
part first?
Part 2 (forward from the three-condition form): every six-name set of the three-condition form found at 150 names by the
layer census, traced from its 150-name read to 650 births; with a matched control per set: the same set with one free name
(a name in the parity but in neither pin) replaced by a name of the stage with the same number of knots at the 150-name read
and absent from the set (seeded), traced the same way. The question: does the weaker fact tighten (lose words, or have a
part become a kind or a knot-strength fact) more often than a set of matched exposure that is not a fact?
Part 1 also records, for each write, whether the set together with the writing knot's names was an implied knot just before
it (the advisor's question: does a fact strengthen by shedding a name and a condition together?), whether the knot is a fresh
birth, the kind's direct word counts at the rate study's reads (against the stored ones), and, at the 150-name read, how many
missed words return when each writing knot is deleted (shared causes). Part 2 also reads the control's five-name parts at the
end, and whether the knot on the three pinned names (when the pins share a name) is admitted by the gate at 150 names and is
written by 650 births: for pins (a, b) and (a, c), writing (a, b, c) makes a kind on five of the six names in most sign cases.
Part 3 (does the weaker fact lead to the stronger, beyond exposure? a case-control reading): on each history, 3,000 five-name
sets drawn (seeded) from names below 40, read at the 100-name read: their state (free, or an implied knot with its condition
count, or other) and their exposure (the knots on their names). With every kind at 150 names wholly on names below 40 read
at the same 100-name stage, the rate at which a set in each state at 100 names is a kind at 150 names is estimated per
exposure band as (kinds in that state) / (sampled share in that state times all five-name sets of names below 40). The
sampled sets that are free or implied knots at 100 names are also read again at 150 names (forward rates by word count).
Run from the repository root (one law per process):
  .venv/bin/python -B research/STRENGTHEN-20261209-001/trajectory.py PART LAW SEEDS OUT.json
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
sys.path.insert(0, str(ROOT / 'experiments/REUSE-GROWN-20261203-001/REUSE-GROWN-20261203-001-E001_free_births'))
import growth   # noqa: E402
RATE = ROOT / 'research/KIND-RATE-20261209-001/out'
LAYER = ROOT / 'research/LAYER-SCALE-20261209-001/out'


def lit(v, b):
    return (v + 1) if b else -(v + 1)


def regrow(law, seed):
    if law == 'walk':
        sys.path.insert(0, str(ROOT / 'research/SELF-LAYER-LAW-20261208-001'))
        import grow_walk
        h = grow_walk.grow(seed, 650, 0.9, 0.5)
    else:
        sys.path.insert(0, str(ROOT / 'research/ONE-LAW-CHANCE-20261208-001'))
        import grow_chance
        h = grow_chance.grow(seed, 650, 0.9)
    return [tuple(sorted(k)) for k in h['start']], [tuple(sorted(k)) for k in h['accepted']]


class Prefixes:
    """Allowed words of a set on a prefix of the history, with a solver per prefix length cached lazily."""

    def __init__(self, start, acc):
        self.start, self.acc = start, acc
        self.cache = {}

    def words(self, m, S):
        key = (m, tuple(S))
        if key in self.cache:
            return self.cache[key]
        s = Solver(name='cadical153')
        for k in self.start + self.acc[:m]:
            s.add_clause([v + 1 for v in k]); s.add_clause([-(v + 1) for v in k])
        names = {v for k in self.start + self.acc[:m] for v in k}
        free = [v for v in S if v not in names]
        out = frozenset(''.join(map(str, w)) for w in product((0, 1), repeat=len(S))
                        if s.solve(assumptions=[lit(v, b) for v, b in zip(S, w) if v not in free]))
        s.delete()
        self.cache[key] = out
        return out


def words_on(knots, S):
    s = Solver(name='cadical153')
    for k in knots:
        s.add_clause([v + 1 for v in k]); s.add_clause([-(v + 1) for v in k])
    names = {v for k in knots for v in k}
    out = frozenset(''.join(map(str, w)) for w in product((0, 1), repeat=len(S))
                    if s.solve(assumptions=[lit(v, b) for v, b in zip(S, w) if v in names]))
    s.delete()
    return out


def affine_conditions(words, n):
    """If the missed words are exactly where k independent parity conditions all hold, return k; else None."""
    full = {''.join(map(str, t)) for t in product((0, 1), repeat=n)}
    miss = sorted(full - set(words))
    if not miss:
        return 0
    if len(miss) & (len(miss) - 1):
        return None
    vecs = [int(m, 2) for m in miss]
    base = vecs[0]
    span = {0}
    for v in vecs[1:]:
        d = v ^ base
        if d not in span:
            span |= {x ^ d for x in span}
    if len(span) != len(miss) or {base ^ x for x in span} != set(vecs):
        return None
    k = n - (len(miss).bit_length() - 1)
    return k


def state(P, m, S):
    w = P.words(m, S)
    n = len(S)
    parts_free = all(len(P.words(m, [u for u in S if u != v])) == 2 ** (n - 1) for v in S) if len(w) < 2 ** n else True
    return {'allowed': len(w), 'implied_knot': parts_free and len(w) < 2 ** n, 'conditions': affine_conditions(w, n)}


def trajectory(P, S, lo, hi):
    """Births in (lo, hi] at which S's allowed words shrink, with the state after each, by bisection."""
    out = []
    a = lo
    wa = P.words(a, S)
    while a < hi:
        if P.words(hi, S) == wa:
            break
        L, R = a, hi                                     # words at L equal wa, at R smaller
        while R - L > 1:
            mid = (L + R) // 2
            if P.words(mid, S) == wa:
                L = mid
            else:
                R = mid
        knot = P.acc[R - 1]
        st = state(P, R, S)
        U = sorted(set(S) | set(knot))
        before = state(P, R - 1, U) if len(U) <= 8 else None
        prev_names = {v for k in P.start + P.acc[:R - 1] for v in k}
        st.update(birth=R, lost=len(wa) - len(P.words(R, S)), knot=list(knot), knot_in_set=len(set(knot) & set(S)),
                  fresh_birth=any(v not in prev_names for v in knot),
                  union_before={'names': len(U), **before} if before else None)
        out.append(st)
        a, wa = R, P.words(R, S)
    return out


def main():
    part, law, seeds, outp = sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3].split(',')], sys.argv[4]
    rows = {}
    for f in RATE.glob(f'rate_{law}_*.json'):
        for r in json.loads(f.read_text())['rows']:
            rows[r['seed']] = r
    layer = {}
    if part == 'forward':
        for f in LAYER.glob(f'census_{law}_*.json'):
            for r in json.loads(f.read_text()):
                layer[r['seed']] = r
    out = []
    for sd in seeds:
        t0 = time.time()
        start, acc = regrow(law, sd)
        if part == 'sample':
            P = Prefixes(start, acc)
            b100 = rows[sd]['reads']['100']['births']
            deg = {}
            for k in start + acc[:b100]:
                for v in k:
                    deg[v] = deg.get(v, 0) + 1
            low = sorted(v for v in deg if v < 40)
            rng = random.Random(sd)
            samp = Counter()
            b150s = rows[sd]['reads']['150']['births']
            forward = Counter()
            for _ in range(3000):
                S = sorted(rng.sample(low, 5))
                st = state(P, b100, S)
                key = 'free' if st['allowed'] == 32 else (f"implied knot, {st['conditions']} conditions" if st['implied_knot'] else 'other')
                samp[(key, sum(deg[v] for v in S) // 20 * 20)] += 1
                if key != 'other':                       # forward: the same set read again at the 150-name stage
                    s2 = state(P, b150s, S)
                    k2 = 'unchanged' if s2['allowed'] == st['allowed'] else (
                        f"{s2['allowed']} words, implied knot" if s2['implied_knot'] else f"{s2['allowed']} words, part constrained")
                    forward[(st['allowed'], k2)] += 1
            kinds = []
            for x in rows[sd]['reads']['150']['sets']:
                S = x['set']
                if max(S) >= 40:
                    continue
                st = state(P, b100, S)
                key = 'free' if st['allowed'] == 32 else (f"implied knot, {st['conditions']} conditions" if st['implied_knot'] else 'other')
                kinds.append({'set': S, 'state_100': key, 'allowed_100': st['allowed'], 'exposure_100': sum(deg.get(v, 0) for v in S)})
            out.append({'law': law, 'seed': sd, 'names_below_40': len(low), 'sample': {f'{a}|{b}': c for (a, b), c in samp.items()},
                        'forward_100_to_150': {f'{a}|{b}': c for (a, b), c in forward.items()},
                        'kinds_below_40': kinds, 'seconds': round(time.time() - t0, 1)})
            print(sd, len(kinds), out[-1]['seconds'], flush=True)
            Path(outp).write_text(json.dumps(out) + '\n')
            continue
        P = Prefixes(start, acc)
        r150 = rows[sd]['reads']['150']
        b150 = r150['births']
        kn150 = start + acc[:b150]
        assert len({v for k in kn150 for v in k}) == r150['names'] and len(kn150) == r150['knots'], 'regrown stage differs'
        rec = {'law': law, 'seed': sd, 'births': len(acc), 'b150': b150, 'sets': []}
        if part == 'kinds':
            for x in r150['sets']:
                S = x['set']
                tr = trajectory(P, S, 0, len(acc))
                upto = [t_ for t_ in tr if t_['birth'] <= b150]
                assert upto and upto[-1]['allowed'] == 24, ('kind not at 24 words at 150', S)
                # the stored direct counts at the rate study's reads, read again here (an independent check of the reader)
                direct = {}
                for N, v in rows[sd]['reads'].items():
                    if 'births' in v:
                        direct[N] = len(P.words(v['births'], S))
                stored = {N: rows[sd].get('direct', {}).get(N, {}).get(' '.join(map(str, S))) for N in direct}
                # delete each writing knot (up to the 150-name read) and see which missed words return
                w150 = P.words(b150, S)
                deletions = []
                for t_ in upto:
                    k = tuple(t_['knot'])
                    rest = [kk for kk in kn150 if kk != k]
                    back = len(words_on(rest, S)) - len(w150)
                    deletions.append({'birth': t_['birth'], 'words_back': back, 'own_loss': t_['lost']})
                rec['sets'].append({'set': S, 'class': x['class'], 'pair': x['pair'], 'trajectory': tr,
                                    'direct_here': direct, 'direct_stored': stored, 'deletions_at_150': deletions})
        else:
            names150 = {}
            for k in start + acc[:b150]:
                for v in k:
                    names150[v] = names150.get(v, 0) + 1
            rng = random.Random(sd)
            for x in layer.get(sd, {}).get('sets', []):
                S = x['set']
                pinned = set(x['P1'][:2]) | set(x['P2'][:2])
                tr = trajectory(P, S, b150, len(acc))
                free = [v for v in S if v not in pinned]
                u = rng.choice(free)
                pool = [v for v in names150 if v not in S and names150[v] == names150[u]]
                ctl = None
                if pool:
                    m = rng.choice(sorted(pool))
                    C = sorted(set(S) - {u} | {m})
                    ctl = {'set': C, 'replaced': [u, m], 'state_150': state(P, b150, C), 'trajectory': trajectory(P, C, b150, len(acc))}
                ends = {}
                for sub in combinations(S, 5):
                    w = P.words(len(acc), list(sub))
                    ends[' '.join(map(str, sub))] = len(w)
                if ctl:
                    ctl['five_parts_at_end'] = {' '.join(map(str, sub)): len(P.words(len(acc), list(sub))) for sub in combinations(ctl['set'], 5)}
                triple = None
                if len(pinned) == 3:
                    tri = tuple(sorted(pinned))
                    triple = {'triple': list(tri), 'admitted_at_150': bool(growth.faithful(sorted(kn150 + [tri]))) if tri not in kn150 else 'already written',
                              'written_by_650': tri in (start + acc)}
                rec['sets'].append({'set': S, 'P1': x['P1'], 'P2': x['P2'], 'state_150': state(P, b150, S), 'trajectory': tr,
                                    'five_parts_at_end': ends, 'control': ctl, 'pin_triple': triple})
        rec['seconds'] = round(time.time() - t0, 1)
        out.append(rec)
        print(sd, len(rec['sets']), rec['seconds'], flush=True)
        Path(outp).write_text(json.dumps(out) + '\n')


if __name__ == '__main__':
    main()
