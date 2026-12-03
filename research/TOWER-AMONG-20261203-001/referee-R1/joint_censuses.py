"""Exact finite audits for two outside knots, and a pair arriving during growth.

Run with the repository interpreter, -B, OMP_NUM_THREADS=1, from any directory.
--pilot restricts the input rows, using the same readers.
"""
import argparse
import json
import resource
import time
from collections import Counter, defaultdict
from itertools import combinations, product, islice
from pathlib import Path

from pysat.solvers import Solver

HERE = Path(__file__).resolve().parent
RAW = HERE.parent / 'out'
BASE = tuple((i, 3 + i, 6 + (i + d) % 3) for d in (0, 1) for i in range(3))
UP = tuple(tuple(3*x + y%3 for x, y in zip(s, t)) for s in BASE for t in BASE)
COPY = (0, 1, 2, 9, 10, 11, 18, 19, 20, 27)
ALL = (1 << 1024) - 1
BIT = [sum(1 << w for w in range(1024) if w & (1 << j)) for j in range(10)]


def inside(knot):
    return tuple(9 if x == 27 else x for x in knot)


def accepted(knot):
    a, b, c = (BIT[j] for j in knot)
    return (a ^ b) | (a ^ c)


def rows(file):
    with (RAW / file).open() as f:
        for line in f:
            yield json.loads(line)


class ProjectedGate:
    """A mask represents all 1,024 words on the nine copy members and the loose bit.

    Pin a query triple to a word. For each copy word consistent with those pins,
    any tower A/B pair not fully pinned can be made opposite. Each fully pinned
    equal pair forces its C members to the opposite value. These requirements
    are necessary and sufficient, including when several pairs force the same C.
    Build a mask of extendible copy words for every triple prescription. Intersect
    each mask with the two outside laws. Complement symmetry halves the queries.
    With >=3 held bits, the prescribed triple projections also certify pair and
    singleton freedom. An unused loose bit may be included as a free coordinate.
    """
    def __init__(self, up):
        self.copy = COPY if up else tuple(range(10))
        self.base = UP if up else BASE
        self.size = 28 if up else 10
        self.lookup = dict(zip(self.copy, BIT))
        n = (self.size - 1) // 3
        self.by_pair = {i: [c for a, b, c in self.base if a == i] for i in range(n)}
        self.checks = defaultdict(list)
        held = set(self.base)
        for t in combinations(range(self.size), 3):
            for w in range(4):
                mask = self.extensions(dict(zip(t, [(w >> j) & 1 for j in range(3)])))
                if mask:
                    self.checks[mask].append((t, w))
                else:
                    assert w == 0 and t in held

    def extensions(self, pins):
        vals = dict(self.lookup)
        allowed = ALL
        for x, v in pins.items():
            if x in vals:
                allowed &= vals[x] if v else ALL ^ vals[x]
            vals[x] = ALL if v else 0
        side = len(self.by_pair)
        # force_zero[c] and force_one[c] are sets of copy words
        force_zero = defaultdict(int)
        force_one = defaultdict(int)
        for i, members in self.by_pair.items():
            if i not in vals or side+i not in vals:
                continue
            a, b = vals[i], vals[side+i]
            for c in members:
                force_zero[c] |= a & b
                force_one[c] |= ALL ^ (a | b)
        for c, zero in force_zero.items():
            one = force_one[c]
            allowed &= ALL ^ (zero & one)
            if c in vals:
                allowed &= ALL ^ ((zero & vals[c]) | (one & (ALL ^ vals[c])))
        return allowed

    def profile(self, hurdles):
        mask = ALL
        for t in hurdles:
            mask &= accepted(t)
        new_knots = {tuple(sorted(self.copy[i] for i in t)) for t in hurdles}
        missing = [(t, w) for ok, tests in self.checks.items() if not mask & ok
                   for t, w in tests if w or t not in new_knots]
        return missing


class Majority:
    """Selector-free outside laws and optional tower laws. All identifiers are local."""
    def __init__(self, laws, n, extra):
        self.knots = list(laws) + list(extra)
        self.s = Solver()
        top = max(n, 1 + max(x for t in self.knots for x in t))
        def fresh():
            nonlocal top
            top += 1
            return top
        level = list(range(1, n + 1))
        self.layers = [level]
        while len(level) > 3:
            nxt = []
            for j in range(0, len(level), 3):
                z = fresh()
                for a, b in combinations(level[j:j+3], 2):
                    self.s.add_clause([-a, -b, z])
                    self.s.add_clause([a, b, -z])
                nxt.append(z)
            self.layers.append(nxt)
            level = nxt
        self.ids = []
        for t in self.knots:
            i = fresh()
            self.ids.append(i)
            self.s.add_clause([-i] + [x+1 for x in t])
            self.s.add_clause([-i] + [-x-1 for x in t])

    def sat(self, active, literals):
        return self.s.solve(assumptions=[self.ids[i] for i in active] + literals)

    def bound(self, active):
        return not self.sat(active, [-x for x in self.layers[-1]])

    def outside_core(self, base_len):
        active = list(range(len(self.ids)))
        spare = [i for i in range(base_len) if self.bound([j for j in active if j != i])]
        if not spare:
            return base_len, False, False
        # Removing a law cannot make a previously necessary law spare.
        for i in list(active):
            rest = [j for j in active if j != i]
            if self.bound(rest):
                active = rest
        assert all(not self.bound([j for j in active if j != i]) for i in active)
        # A subset of a faithful final stage fails precisely by implying an absent law.
        gate = all(self.sat(active, [-x-1 for x in t]) for i,t in enumerate(self.knots) if i not in active)
        crossing = len(self.layers) < 3 or all(
            not self.sat(active, [-self.layers[1][x] for x in t]) for t in BASE)
        using = any(i >= base_len for i in active)
        return base_len-len(spare), using and gate, using and gate and crossing


def below_masks(final):
    # For each allowed nine-bit word of the layer above the raw distinctions,
    # retain precisely the assignments on the copy that admit it. Its union
    # with two outside knots preserves the word iff the three masks intersect.
    read = Majority(UP, 27, [])
    upper = read.layers[1]
    active = list(range(len(UP)))
    projections = []
    unpinned = final.extensions({})
    try:
        for w in product(range(2),repeat=9):
            if w[0] or any(w[a]==w[b]==w[c] for a,b,c in BASE):
                continue
            pins=[v if bit else -v for bit,v in zip(w,upper)]
            mask=0
            for i in range(512):
                if not (unpinned >> i) & 1:
                    continue
                raw=[v+1 if i & (1<<k) else -v-1 for k,v in enumerate(COPY[:9])]
                if read.sat(active, pins+raw):
                    mask |= (1<<i) | (1<<(i+512))
            assert mask
            projections.append(mask)
    finally:
        read.s.delete()
    assert len(projections)==63  # complement pairs
    return projections


def lemma_controls():
    # Compare every one-, two- and three-place projection to the advertised law.
    cases = {
        'third distinction equals A': ((0,1,2),(0,1,3),(0,2,3)),
        'distinct third distinction': ((0,1,2),(0,1,3),(2,3,4)),
        'additional law on third distinction': ((0,1,2),(0,1,3),(2,3,4),(0,1,4)),
        'intact first tower with endpoint case': BASE + ((0,6,7),),
    }
    controls = {}
    for name,laws in cases.items():
        n = 1+max(x for t in laws for x in t)
        states = [v for v in product((0,1),repeat=n) if all(len({v[i] for i in t})>1 for t in laws)]
        unexpected = []
        for size in (1,2,3):
            for t in combinations(range(n),size):
                got = {tuple(v[i] for i in t) for v in states}
                expected = {w for w in product((0,1),repeat=size) if t not in laws or len(set(w))>1}
                if got != expected:
                    unexpected.append({'distinctions':t,'additionally missing words': sorted(expected-got)})
        controls[name] = {'states':len(states), 'unexpected restrictions':unexpected}
    assert [s['states'] for s in controls.values()] == [8,14,12,100]
    return controls


def recount_pairs(limit):
    initial, final = ProjectedGate(False), ProjectedGate(True)
    below = below_masks(final)
    alone = {}
    def measure(g, ts):
        up = g is final
        extra = [tuple(sorted(g.copy[x] for x in t)) for t in ts]
        r = Majority(g.base, 27 if up else 9, extra)
        try:
            return r.outside_core(len(g.base))
        finally:
            r.s.delete()
    def label(t):
        if t not in alone:
            if initial.profile([t]):
                val = 'refused'
            elif final.profile([t]):
                val = 'breaks'
            else:
                val = 'swaps' if measure(final, [t])[0] < 36 else 'kept'
            alone[t] = val
        return alone[t]

    chords = sorted(set(combinations(range(9), 3)) - set(BASE))
    pairs = [(*xy, 9) for xy in combinations(range(9), 2)]
    results = {}
    healed = []
    for kind, population in [('chords',combinations(chords,2)), ('chain',combinations(pairs,2)),
                              ('mixed',product(chords,pairs))]:
        source = rows(f'census2_{kind}.jsonl')
        counts = Counter()
        bad = Counter()
        for case,r in zip(islice(population, limit), islice(source, limit), strict=True):
            a,b = case
            assert [inside(t) for t in r['pair']] == [a,b]
            labels = [label(a), label(b)]
            assert labels == r['alone']
            counts['rows'] += 1
            missed = initial.profile(case)
            assert (not missed) == r['kept beside P6']
            if missed:
                if labels == ['kept', 'kept']:
                    counts['joint refusal, both harmless singly'] += 1
                counts['joint refusal, both pass singly'] += 'refused' not in labels
                continue
            if 'refused' in labels:
                counts['pass together despite single refusal, no further stored tests'] += 1
                continue
            m = measure(initial, case)
            assert m[:2] == (r['start: tower laws needed'],r['start: strict core with neighbours'])
            missed = final.profile(case)
            assert (not missed) == r['next layer faithful']
            if labels == ['kept','kept']:
                counts['harmless alone and kept together at start'] += 1
            if missed:
                if 'breaks' not in labels:
                    counts['joint loss'] += 1
                    assert all(w == 0 for _, w in missed)
                    healed.append({'added': case, 'forced': [t for t,_ in missed]})
                continue
            m = measure(final, case)
            assert m[:2] == (r['end: tower laws needed'],r['end: strict core with neighbours'])
            restriction = any(not (mask & accepted(a) & accepted(b)) for mask in below)
            assert restriction == r['end: restricts readings']
            counts['grown stages with changed readings'] += restriction
            if m[1] and not m[2]:
                bad['top-minimal passing core with an unbound crossing'] += 1
            if labels == ['kept','kept']:
                counts['harmless alone and grown together'] += 1
                counts['joint law place, strict core'] += m[2]
        results[kind] = dict(counts | bad)
    return results, healed


def lay_in_order(case):
    """Replay an order of one-distinction births under unbounded laying.
    The final tested stage has only the recorded extra NAE relations. Laying
    them leaves its states unchanged. Every current unlisted constrained
    triple must therefore be among the knots of this faithful final closure,
    since every final state is also a state of the prefix. Test all of those.
    """
    new=tuple(tuple(COPY[x] for x in t) for t in case['added'])
    target=set(UP) | set(new) | set(case['forced'])
    held=set(UP[:6]) | set(new)
    events=[]
    while not set(UP)<=held:
        names={x for t in held for x in t}
        t=next(t for t in UP if t not in held and names.intersection(t))
        held.add(t)
        names.update(t)
        with Solver() as solver:
            for u in held:
                solver.add_clause([1+x for x in u])
                solver.add_clause([-1-x for x in u])
            implied=[u for u in sorted(target-held) if set(u)<=names and
                     not solver.solve(assumptions=[-x-1 for x in u])]
        if implied:
            events.append({'after_tower_law':t,'laid':implied})
        held.update(implied)
    assert held == target
    return events


def during(limit):
    """Tower-only prefixes are faithful by the single-law deletion witnesses.
    For one loose bit o, tower words still extend (choose o). Pinning o and two
    tower bits can exclude a new word only if those pins force both nominated
    bits equal to o. For C,C, only an equal matched A/B pair can do this,
    through its two already present laws. For other pair types, full acceptance
    is independently tested by the single census; deletion witnesses extend by o.
    """
    stats = Counter()
    for (x,y),r in zip(islice(combinations(range(27),2), limit), islice(rows('census_during_h1.jsonl'),limit),strict=True):
        assert list((x,y)) == r['pair']
        placed = list(UP[:6])
        todo = list(UP[6:])
        kept = None
        def common(P):
            return [p for p in range(9) if (p,9+p,x) in P and (p,9+p,y) in P]
        while True:
            held = {d for t in placed for d in t}
            if kept is None and {x,y} <= held:
                both = common(placed)
                kept = not both
                assert len(placed) == r['proposed after laws born'] and kept == r['kept']
                if x>=18:
                    assert len(both) == r['common cubes with both laws born']
            for t in todo:
                if held.intersection(t) and not (kept and common(placed+[t])):
                    placed.append(t)
                    todo.remove(t)
                    break
            else:
                break
        assert len(todo)==r['tower laws left unborn']
        assert [r['words'][j] for j in range(2)] == [[k//9, list(divmod(k%9,3))] for k in (x,y)]
        if x>=18:
            e=sum(i==j for i,j in zip(divmod(x-18,3),divmod(y-18,3)))
            full=common(UP)
            assert len(full) == 2**e == r['common cubes'] and e==r['equal letters e']
            assert kept==r['rule: kept'] and len(todo)==r['rule: left unborn']
            if kept:
                assert {t[0] for t in todo} == set(full) and all(t[2] in (x,y) for t in todo)
                stats[f'C pair accepted, {len(todo)} laws unborn']+=1
            else:
                stats['C pair refused']+=1
        else:
            assert kept and not todo
            stats['other pair accepted, complete']+=1
    return dict(stats)


if __name__=='__main__':
    opt=argparse.ArgumentParser()
    opt.add_argument('--pilot',type=int)
    args=opt.parse_args()
    begin=time.monotonic()
    pairs,healed=recount_pairs(args.pilot)
    for case in healed:
        case['laying_births'] = lay_in_order(case)
    output={'two_outside_knots':pairs,'healed_by_laying':healed,'during':during(args.pilot),
            'lemma_controls':lemma_controls(),
            'seconds':round(time.monotonic()-begin,3),'peak_KiB':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    if args.pilot:
        print(json.dumps(output))
    else:
        (HERE/'joint_counts.json').write_text(json.dumps(output,indent=2)+'\n')
