"""copycover.py: each knot copies the cover it lies in.  COPY-COVER-20261202-001.

The copying rule.  The written record keeps, for every distinction, its block (the distinction it was made from, and the
round) and its slot in that block (0, 1 or 2).  No cover pattern is written.  Round 1 lays the first cover on the
founder's three blocks (supplied, or grown: `--first`).  In every later round, each knot K present at the round's start
reads the pattern of the cover it lies in: the laws present whose three distinctions lie one in each of K's three
blocks, written as triples of slots.  K then lays that pattern on its own distinctions' new blocks, itself in its own
place: a distinction x keeps its slot s in its own new block (x is the new block's member s), and the block's two other
members are new.  So what round r lays is read off what round r - 1 laid.

Births are one-distinction proposals (ONE-HELD's A342) under the registered gate (KNOTS-ALONE's `read_law_sat`), laid
breadth-first by shared distinctions within each cover; a law that meets no held distinction yet waits; the rule stops
at the first refusal.  The gate is read on every CHECK-th prefix and the last of each round.  The stage is compared
with R^r (R the first cover's pattern) under the record's naming: x's digits followed by its slot at each level.
Readings use the written blocks: block majorities layer by layer; crossings at layer k are the knots present k rounds
before the last.
Each round's row carries a census of the covers laid that round (one per parent knot): bound or not, every law needed
or not, and whether its class is one of the four grown strict classes.  Controls: --skip (a refused birth is left out
and the rule goes on), --fixed (every knot lays the first cover as written: the repetition control), --fixed-last (the
written rule with the laws the copy would not propose offered last, to separate feedback from order).
Usage: copycover.py FIRST ROUNDS [CHECK] [--skip] [--fixed | --fixed-last]   (FIRST: a pattern name, offeredN or boundN)"""
import sys, json, itertools, time, random
from pathlib import Path
from pysat.solvers import Solver
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'research/TAKE-UP-20261202-001')); sys.path.insert(0, str(ROOT / 'research/ONE-HELD-20261202-001'))
sys.path.insert(0, str(ROOT / 'research/SELF-COVER-20261202-001'))
_argv = sys.argv[:]
import takeup as tk
import controls, onedist
import selfcover as SC
import strict_open as SO
sys.argv = _argv

# the four strict classes ONE-HELD found grown by one-distinction births through height 3
GROWN = {tuple(tuple(t) for t in c['class'])
         for f in ('strict_h3.json', 'strict_h3_patterns_5.json')
         for c in json.load(open(ROOT / 'research/ONE-HELD-20261202-001/out' / f))['classes']
         if c.get('strict at height 3') and c['one held distinction']['grown to the whole stage']}
assert len(GROWN) == 4
_KIND = {}


def cover_kind(T):
    """a cover pattern (in group order) by kind: its class, whether it binds its three block majorities, whether every
    law is needed for that, whether its class is grown"""
    T = tuple(sorted(T))
    if T not in _KIND:
        M = (1 << 512) - 1
        for t in T:
            M &= SO.PT.NAE[t]
        c = SO.canon(list(T))
        _KIND[T] = {'class': c, 'bound': not (M & SO.PT.TOPEQ), 'every law needed': SO.strict1(list(T)), 'grown': c in GROWN}
    return _KIND[T]


def census(C, parents):
    """the covers laid this round, one per parent knot, by kind"""
    out = {'covers': 0, 'bound, every law needed': 0, 'bound, a law spare': 0, 'not bound': 0, 'a grown strict class': 0,
           'knots in covers that lost a law': 0}
    classes = {}
    for k in parents:
        g = sorted(range(3), key=lambda i: C.group[k[i]])
        T = [(p[g[0]], 3 + p[g[1]], 6 + p[g[2]]) for p in cover_of(C, k, C.knots)]
        kd = cover_kind(T)
        out['covers'] += 1
        if not kd['bound']:
            out['not bound'] += 1
        elif kd['every law needed']:
            out['bound, every law needed'] += 1
        else:
            out['bound, a law spare'] += 1
        out['a grown strict class'] += kd['grown']
        if len(T) < len(C.first):
            out['knots in covers that lost a law'] += len(T)
        key = json.dumps(kd['class']); classes[key] = classes.get(key, 0) + 1
    out['classes'] = len(classes)
    return out

SKIP = False            # 'skip': a refused birth is left out and the rule goes on
NOGATE = False          # control for the offered first cover: keep every offered law, no gate
UNTIL_BOUND = False     # an offered first cover stops as soon as the founder's block majorities are bound
FIXED_LAST = False      # control: the written rule with the laws the copy would not propose offered last in the round
FIXED = False           # control: every knot lays the first cover's pattern as written, instead of the cover it lies in
PATTERNS = dict(SC.RECIPES)
PATTERNS['S6'] = [(0, 3, 6), (0, 3, 7), (1, 4, 6), (1, 4, 7), (2, 5, 6), (2, 5, 8)]      # the second strict six-law class
PATTERNS['C7'] = [(0, 3, 6), (0, 3, 7), (0, 4, 6), (1, 4, 7), (2, 4, 8), (2, 5, 7), (2, 5, 8)]   # the seven-law strict class
PATTERNS['K27'] = [(a, b, c) for a in range(3) for b in range(3, 6) for c in range(6, 9)]


class Copy:
    def __init__(self):
        self.block = {}          # distinction -> block id (owner, round); founder's: ('top', g)
        self.slot = {}           # distinction -> slot in its block
        self.digits = {}
        self.group = {}
        self.knots = []; self.kset = set(); self.held = set()
        self.V = 0
        self.new_member = {}     # (owner, slot, round) -> distinction
        self.layers = {}

    def fresh(self):
        y = self.V; self.V += 1
        return y

    def member(self, x, s, r):
        """the member of x's round-r block in slot s: x itself in its own slot, else a new distinction"""
        if s == self.slot[x]:
            return x
        key = (x, s, r)
        if key not in self.new_member:
            y = self.fresh()
            self.new_member[key] = y
            self.block[y] = (x, r); self.slot[y] = s; self.group[y] = self.group[x]
            self.digits[y] = self.digits[x][:-1] + (s,)      # x has already moved into its round-r block
        return self.new_member[key]

    def advance(self, r):
        """at round r every distinction present moves into its own round-r block, keeping its slot"""
        for x in list(self.block):
            if (x, r) not in self.moved:
                self.moved.add((x, r))
                self.digits[x] = self.digits[x] + (self.slot[x],)
                self.block[x] = (x, r)


def first_cover(C, pattern):
    """the founder (0, 1, 2), slots 0 in groups 0, 1, 2; round 1 lays the pattern on their blocks"""
    for g in range(3):
        x = C.fresh(); C.block[x] = ('top', g); C.slot[x] = 0; C.digits[x] = (); C.group[x] = g
    C.knots = [(0, 1, 2)]; C.kset = {(0, 1, 2)}; C.held = {0, 1, 2}
    C.moved = set()
    C.advance(1)
    laws = []
    for t in pattern:
        a, b, c = t[0], t[1] - 3, t[2] - 6
        laws.append(tuple(sorted((C.member(0, a, 1), C.member(1, b, 1), C.member(2, c, 1)))))
    return laws


def cover_of(C, k, knots):
    """the pattern of the cover k lies in: slot triples of the laws present on k's three blocks, in k's place order"""
    bl = [C.block[x] for x in k]
    pat = []
    for o in knots:
        ob = [C.block[x] for x in o]
        if sorted(ob, key=repr) == sorted(bl, key=repr):
            # order o's distinctions by k's blocks
            byb = {C.block[x]: x for x in o}
            pat.append(tuple(C.slot[byb[b]] for b in bl))
    return pat


def lay(C, births, check, row):
    """births in order; a birth that meets no held distinction waits for a later pass; the gate on every CHECK-th
    prefix (every prefix under SKIP); stop at the first refusal, or under SKIP leave the refused birth out"""
    pending = [b for b in dict.fromkeys(births) if b not in C.kset]
    names = {}
    for k in C.knots:
        for x in k:
            names.setdefault(x, len(names))
    first_pass = True; unread = False
    while pending:
        later = []; progress = False
        for t in pending:
            if t in C.kset:
                continue
            if not set(t) & C.held:
                later.append(t)
                if first_pass:
                    row['births that waited'] += 1
                continue
            progress = True
            for x in sorted(t):
                names.setdefault(x, len(names))
            C.knots.append(t); C.kset.add(t); row['births'] += 1
            unread = True
            if SKIP or row['births'] % check == 0:
                unread = False
                T = [tuple(sorted(names[x] for x in k)) for k in C.knots]
                V = max(max(k) for k in T) + 1
                ok = tk.registered(V, T) if V <= 100 else bool(tk.Reader(V, T).read()['faithful'])
                row['prefixes read'] += 1; row['prefixes faithful'] += ok
                if not ok:
                    if row['first refusal'] is None:
                        row['first refusal'] = row['births']
                    if not SKIP:
                        # the refused trial is not held: take it out, and keep it apart (the referee's label fix; the
                        # saved outputs of the stopped runs predate this and count it in `knots`)
                        C.knots.pop(); C.kset.discard(t); row['refused trial'] = list(t)
                        return False
                    # skip: the refused birth is not made, and the rule goes on (a later copy reads the cover without it)
                    C.knots.pop(); C.kset.discard(t); row['refused and skipped'] += 1
                    continue
            C.held |= set(t)
        first_pass = False
        if not progress:
            row['births never legal'] = len(later); break
        pending = later
    if row['births'] and unread:                 # the round's last prefix is always read
        T = [tuple(sorted(names[x] for x in k)) for k in C.knots]
        V = max(max(k) for k in T) + 1
        ok = tk.registered(V, T) if V <= 100 else bool(tk.Reader(V, T).read()['faithful'])
        row['prefixes read'] += 1; row['prefixes faithful'] += ok
        if not ok:
            row['first refusal'] = 'at the round\'s last read'; return False
    return True


def founder_bound(C):
    """after round 1: are the majorities of the founder's three round-1 blocks never all equal, under the laws present?"""
    xs = sorted(C.block); var = {x: i + 1 for i, x in enumerate(xs)}; n = len(xs)
    cl = []; o = []
    for g in range(3):
        kids = [g] + [C.new_member[(g, s_, 1)] for s_ in range(3) if (g, s_, 1) in C.new_member]
        if len(kids) < 3:
            return False
        n += 1; o.append(n)
        for p_, q_ in itertools.combinations([var[y] for y in kids], 2):
            cl.append([-p_, -q_, n]); cl.append([p_, q_, -n])
    for k in C.knots:
        cl.append([var[x] for x in k]); cl.append([-var[x] for x in k])
    with Solver(name='g4', bootstrap_with=cl) as s_:
        return not (s_.solve(assumptions=o) or s_.solve(assumptions=[-v for v in o]))


def newrow(r):
    return {'round': r, 'births': 0, 'births that waited': 0, 'births never legal': 0, 'prefixes read': 0,
            'prefixes faithful': 0, 'first refusal': None, 'refused and skipped': 0}


def slots_in_group_order(C, k):
    return tuple(C.slot[x] for x in sorted(k, key=lambda x: C.group[x]))


def run(pattern, rounds, check, seed=None):
    """pattern: the told first cover; with seed, the first cover is offered instead: all 27 laws on the founder's
    blocks in a seeded random order, each kept if the gate admits it (SKIP is then on in round 1)"""
    global SKIP
    t0 = time.time()
    C = Copy()
    rows = []
    row = newrow(1)
    if seed is None:
        laws1 = first_cover(C, pattern)
        ok = lay(C, [t for t in laws1 if t != (0, 1, 2)], check, row)
    else:
        laws1 = first_cover(C, PATTERNS['K27'])
        rest = [t for t in laws1 if t != (0, 1, 2)]
        random.Random(seed).shuffle(rest)
        keep = SKIP; SKIP = True
        if not UNTIL_BOUND:
            ok = lay(C, rest, 1, row)
        else:
            # offered one at a time (the first that meets a held distinction), each kept if the gate admits it,
            # until the founder's three block majorities are bound by the laws kept
            ok = True; row['offered'] = 0
            while rest and not founder_bound(C):
                t = next((t for t in rest if set(t) & C.held), None)
                if t is None:
                    break
                rest.remove(t); row['offered'] += 1
                if NOGATE:                         # control: every offered law kept, no gate
                    C.knots.append(t); C.kset.add(t); C.held |= set(t); row['births'] += 1
                else:
                    lay(C, [t], 1, row)
            row['bound when the offer stopped'] = founder_bound(C)
            ok = row['bound when the offer stopped']
        SKIP = keep
    first = sorted(slots_in_group_order(C, k) for k in C.knots)
    C.first = [(a, 3 + b, 6 + c) for a, b, c in first]
    if pattern is not None and seed is None:
        row['first cover laid as told'] = sorted(C.first) == sorted(tuple(t) for t in pattern)
    row['first cover (slots)'] = first
    row['knots'] = len(C.knots); row['equals R^r under the record'] = equals_power(C, C.first, 1) if ok else None
    rows.append(row); C.layers[1] = list(C.knots)
    patterns_read = {}
    for r in range(2, rounds + 1):
        if not ok:
            break
        row = newrow(r)
        start = list(C.knots)
        def written(k):
            # the first cover as written, put in k's place order
            g = [C.group[x] for x in k]
            return [tuple(f[g[i]] for i in range(3)) for f in first]
        if FIXED and not FIXED_LAST:
            pats = [(k, written(k)) for k in start]
        else:
            pats = [(k, cover_of(C, k, start)) for k in start]
        extra = [(k, [p for p in written(k) if p not in set(pat)]) for k, pat in pats] if FIXED_LAST else []
        C.advance(r)
        births = []
        for k, pat in pats:
            perm = sorted(range(3), key=lambda i: C.group[k[i]])          # places in founder-group order, for the count only
            key = tuple(sorted(tuple(p[i] for i in perm) for p in pat)); patterns_read[key] = patterns_read.get(key, 0) + 1
            for p in pat:
                births.append(tuple(sorted(C.member(x, s, r) for x, s in zip(k, p))))
        for k, pat in extra:                       # the re-proposed laws, after every law the copy proposes
            for p in pat:
                births.append(tuple(sorted(C.member(x, s, r) for x, s in zip(k, p))))
        ok = lay(C, births, check, row)
        row['covers laid'] = census(C, start)
        row['knots'] = len(C.knots); row['distinct cover patterns read'] = len(patterns_read)
        row['equals R^r under the record'] = equals_power(C, C.first, r) if ok else None
        row['seconds'] = round(time.time() - t0, 1)
        rows.append(row); C.layers[r] = list(C.knots)
        patterns_read = {}
    return C, rows


def readings(C, r):
    """block majorities along the written blocks; top = the founder's three distinctions' readings at layer r"""
    xs = sorted(C.block)
    var = {x: i + 1 for i, x in enumerate(xs)}
    nxt = [len(xs) + 1]; cl = []
    def new():
        nxt[0] += 1; return nxt[0] - 1
    def maj(lits):
        o = new()
        for p, q in itertools.combinations(lits, 2):
            cl.append([-p, -q, o]); cl.append([p, q, -o])
        return o
    # members of x's round-k block: x and the two new members made at round k
    def block_members(x, k):
        return [x] + [C.new_member[(x, s, k)] for s in range(3) if (x, s, k) in C.new_member]
    born = {}
    for x in xs:
        born[x] = 0 if C.block[x][0] == 'top' or x in (0, 1, 2) else None
    for (x, s, k), y in C.new_member.items():
        born[y] = k
    read = {(x, 0): var[x] for x in xs}
    for k in range(1, r + 1):
        for x in xs:
            if born[x] is not None and born[x] <= r - k:
                kids = block_members(x, r - k + 1)
                while len(kids) < 3:                 # a member never made holds no knot: a free distinction
                    v = new(); kids.append(('free', v))
                    for j in range(r + 1):
                        read[(('free', v), j)] = v
                read[(x, k)] = maj([read[(y, k - 1)] for y in kids])
    top = [read[(x, r)] for x in (0, 1, 2)]
    sel = [new() for _ in C.knots]
    for s_, k in zip(sel, C.knots):
        cl.append([-s_] + [var[x] for x in k]); cl.append([-s_] + [-var[x] for x in k])
    out = {}
    with Solver(name='g4', bootstrap_with=cl) as s:
        bound = lambda lits, act: not (s.solve(assumptions=act + [-t for t in lits]) or s.solve(assumptions=act + list(lits)))
        out['top bound'] = bound(top, sel)
        out['laws needed at the top'] = sum(not bound(top, sel[:i] + sel[i + 1:]) for i in range(len(sel))) if out['top bound'] else None
        per = []
        for k in range(1, r):
            cross = [[read[(x, k)] for x in kn] for kn in C.layers[r - k]]
            per.append({'layer': k, 'crossings': len(cross), 'bound': sum(bound(c, sel) for c in cross)})
        out['crossings'] = per
    out['strict'] = bool(out['top bound'] and out['laws needed at the top'] == len(C.knots)
                         and all(p['bound'] == p['crossings'] for p in out['crossings']))
    return out


def equals_power(C, pattern, r):
    """the stage against R^r under the record's naming: a distinction's founder group and its digits, one per round"""
    laws, n = controls.stage(pattern, r)
    def lab(x):
        idx = 0
        for d in C.digits[x]:
            idx = 3 * idx + d
        return C.group[x] * 3 ** r + idx
    if any(len(C.digits[x]) != r for x in C.held):
        return False
    return {tuple(sorted(lab(x) for x in k)) for k in C.knots} == {tuple(sorted(l)) for l in laws}


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    SKIP = '--skip' in sys.argv; FIXED = '--fixed' in sys.argv or '--fixed-last' in sys.argv
    FIXED_LAST = '--fixed-last' in sys.argv
    name, rounds = args[0], int(args[1])
    check = int(args[2]) if len(args) > 2 else 1
    UNTIL_BOUND = name.startswith('bound')
    seed = int(name[len('offered'):]) if name.startswith('offered') else int(name[len('bound'):]) if UNTIL_BOUND else None
    C, rows = run(PATTERNS.get(name), rounds, check, seed)
    for row in rows:
        print(json.dumps(row), flush=True)
    last_ok = (SKIP or rows[-1]['first refusal'] is None) and len(rows) == rounds
    rd = readings(C, rounds) if last_ok and rounds <= 3 else None
    print(json.dumps({'readings of the last round': rd}), flush=True)
    tag = name + ('_skip' if SKIP else '') + ('_fixedlast' if FIXED_LAST else '_fixed' if FIXED else '')
    json.dump({'first cover': name, 'skip': SKIP, 'fixed': FIXED, 'rounds': rows, 'readings': rd, 'knots': C.knots},
              open(HERE / f'out/copy_{tag}_r{rounds}.json', 'w'))
