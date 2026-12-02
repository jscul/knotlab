"""repair.py: copying with repair.  COPY-REPAIR-20261202-001.

The copying rule of COPY-COVER-20261202-001 (each knot reads the laws on its own three blocks, the cover it lies in, and
lays them on its own new blocks, each distinction keeping its slot; one-distinction births under the registered gate;
a refused birth is left out and the rule goes on), with one addition, the repair.  After a round's copies are laid,
each parent knot k, in the order the round read them, may offer further laws on its own three new blocks: the slot
triples its cover did not hold, in a uniformly random order (seed), each kept if it meets a held distinction and the
gate admits the stage with it.  Two arms:
  A  triggered when one of k's copied laws was refused; stops at the first law kept.
  B  triggered when k's crossing (the majorities of its three new blocks) is not bound by the stage after the copy;
     stops as soon as it is bound, or when every triple has been offered.
Children copy the result: the next round each knot reads the cover now on its blocks, repaired laws included.
Round 1 lays the first cover on the founder's blocks and is repaired like any other round (the founder is the parent).
The start `founder` is the founder alone (its cover is itself).  Under arm B its round-1 repair resembles COPY-COVER's
W_offer but is not it: offers pass once, and a triple that meets nothing held at its turn is dropped (W_offer rescans).

Per round and parent: the cover read and the cover laid (slot triples in founder-group order); whether the laid cover
is a part of the first cover; whether it binds its own crossing on its own, with every law needed (least binding);
whether its class is one of the four strict classes grown by one-distinction births; whether it equals the cover read
(the parent copied it unchanged).  At the last round: the readings along the written blocks.
Usage: repair.py START ARM ROUNDS SEED   (START: a pattern name from copycover.PATTERNS, cls:I for class I of
COPY-COVER's out/firstcover_bound_2000.json, or founder)"""
import sys, json, itertools, random, time
from pathlib import Path
from pysat.solvers import Solver
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'research/COPY-COVER-20261202-001'))
_argv = sys.argv[:]
import copycover as CC
sys.argv = _argv
CC.SKIP = True
TABLE = ROOT / 'research/COPY-COVER-20261202-001/out/firstcover_bound_2000.json'


def start_pattern(start):
    if start == 'founder':
        return [(0, 3, 6)]
    if start.startswith('cls:'):
        return [tuple(t) for t in json.load(open(TABLE))['class table'][int(start[4:])]['class']]
    return [tuple(t) for t in CC.PATTERNS[start]]


def crossing_bound(C, k, r):
    """are the majorities of k's three round-r blocks never all equal, under every law present?"""
    for x in k:
        for s in range(3):
            C.member(x, s, r)                          # a member no law holds is a free distinction
    xs = sorted(C.block); var = {x: i + 1 for i, x in enumerate(xs)}; n = len(xs)
    cl = []; outs = []
    for x in k:
        kids = [C.member(x, s, r) for s in range(3)]
        n += 1; outs.append(n)
        for p, q in itertools.combinations([var[y] for y in kids], 2):
            cl.append([-p, -q, n]); cl.append([p, q, -n])
    for t in C.knots:
        cl.append([var[x] for x in t]); cl.append([-var[x] for x in t])
    with Solver(name='g4', bootstrap_with=cl) as s:
        return not (s.solve(assumptions=outs) or s.solve(assumptions=[-o for o in outs]))


def in_group_order(C, k, pat):
    g = sorted(range(3), key=lambda i: C.group[k[i]])
    return sorted((p[g[0]], 3 + p[g[1]], 6 + p[g[2]]) for p in pat)


def repair(C, k, pat_read, births_k, arm, r, rng, row):
    refused = any(b not in C.kset for b in births_k)
    if arm == 'A' and not refused:
        return
    if arm == 'B' and crossing_bound(C, k, r):
        return
    row['repairs'] += 1
    cands = [p for p in itertools.product(range(3), repeat=3) if p not in set(pat_read)]
    rng.shuffle(cands)
    for p in cands:
        t = tuple(sorted(C.member(x, s, r) for x, s in zip(k, p)))
        if t in C.kset:
            continue
        if not set(t) & C.held:
            row['offers that met nothing held'] += 1
            continue
        row['laws offered in repair'] += 1
        before = len(C.knots)
        CC.lay(C, [t], 1, row)
        if len(C.knots) > before:
            row['laws kept in repair'] += 1
            if arm == 'A':
                return
            if crossing_bound(C, k, r):
                return


def census(C, parents, read, first):
    out = {'covers': 0, 'a part of the first cover': 0, 'new laws': 0, 'least binding (alone)': 0,
           'new and least binding': 0, 'a grown strict class': 0, 'not bound (alone)': 0,
           'copied unchanged': 0, 'new least binding, copied unchanged': 0, 'read new least binding': 0}
    firstset = set(first); nl = {}
    for k in parents:
        laid = in_group_order(C, k, CC.cover_of(C, k, C.knots))
        rd = in_group_order(C, k, read[k])
        kd = CC.cover_kind(laid)
        new = not set(laid) <= firstset
        least = kd['bound'] and kd['every law needed']
        out['covers'] += 1
        out['a part of the first cover'] += not new
        out['new laws'] += new
        out['least binding (alone)'] += least
        out['new and least binding'] += new and least
        if new and least:
            key = json.dumps([list(t) for t in kd['class']]); nl[key] = nl.get(key, 0) + 1
        out['a grown strict class'] += kd['grown']
        out['not bound (alone)'] += not kd['bound']
        out['copied unchanged'] += laid == rd
        rkd = CC.cover_kind(rd) if rd else None
        rnl = bool(rd) and not set(rd) <= firstset and rkd['bound'] and rkd['every law needed']
        out['read new least binding'] += rnl
        out['new least binding, copied unchanged'] += rnl and laid == rd
    out['new least binding classes'] = nl
    return out


def run(start, arm, rounds, seed):
    rng = random.Random(seed)
    first = start_pattern(start)
    C = CC.Copy(); rows = []; t0 = time.time()
    for r in range(1, rounds + 1):
        row = CC.newrow(r); row.update({'repairs': 0, 'laws offered in repair': 0, 'laws kept in repair': 0,
                                        'offers that met nothing held': 0})
        if r == 1:
            laws1 = CC.first_cover(C, first)
            parents = [(0, 1, 2)]
            read = {(0, 1, 2): [(p[0], p[1] - 3, p[2] - 6) for p in first]}
            births = {(0, 1, 2): laws1}
            CC.lay(C, [t for t in laws1 if t != (0, 1, 2)], 1, row)
        else:
            parents = list(C.knots)
            read = {k: CC.cover_of(C, k, parents) for k in parents}
            C.advance(r)
            births = {k: [tuple(sorted(C.member(x, s, r) for x, s in zip(k, p))) for p in read[k]] for k in parents}
            allb = [b for k in parents for b in births[k]]
            CC.lay(C, allb, 1, row)
        for k in parents:
            repair(C, k, read[k], births[k], arm, r, rng, row)
        if r == 1:
            C.first = sorted(CC.slots_in_group_order(C, k) for k in C.knots)
        row['covers laid'] = census(C, parents, read, first)
        row['knots'] = len(C.knots); row['seconds'] = round(time.time() - t0, 1)
        C.layers[r] = list(C.knots)
        rows.append(row)
    return C, rows


if __name__ == '__main__':
    start, arm, rounds, seed = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
    C, rows = run(start, arm, rounds, seed)
    rd = CC.readings(C, rounds) if rounds <= 3 else None
    for row in rows:
        print(json.dumps(row), flush=True)
    print(json.dumps({'readings of the last round': rd}), flush=True)
