"""template.py: the stage as the template, with no copying rule.  STAGE-TEMPLATE-20261202-001.

Start from a built strict stage R^h (TAKE-UP's `controls.stage`: the words of h laws of the cover pattern R) and remove
the cover under one knot: the laws (w, l) for one word w of h - 1 laws and every l in R, except the kept law (`own`:
(w, last letter of w repeated), the knot as the copying rule names it; `zero`: (w, (0,3,6)), as the written rule names
it; `none`: nothing kept).  Then offer the slot triples on that knot's three blocks (one member of each block) that the
stage does not hold, in a uniformly random order (seed); a law is offered only once it meets a held distinction (the
one-distinction proposal, A342), and the registered gate (KNOTS-ALONE's `read_law_sat`) alone decides whether it is
kept.  No pattern is read or written: what comes back is whatever the rest of the stage lets the gate keep.
  arm G (the gate only): passes over the order until a pass keeps nothing; every triple is offered.
  arm B (stop at binding): W_offer's schedule (the first in the order that meets a held distinction, each offered once)
        until the majorities of the knot's three blocks are bound by the stage; this reads the block majorities.
The template `empty` keeps only the kept law on the knot's blocks and removes every other law of the stage: the
founder alone, the no-template baseline in the same code.
For each run: the laws kept on the knot's blocks (as slot triples), whether they are the removed cover by name, whether
they are in R's class (ONE-HELD's `canon`), whether the refilled cover binds alone with every law needed, and the
readings of the whole stage (strict along the written blocks; not read under `--empty`, where the field is absent).
The rows keep the class of the kept laws and whether they hold the removed cover, not the kept laws by name.
Usage: template.py PATTERN H ARM KEEP SEEDS [WORKERS] [--empty]"""
import sys, json, itertools, random, time, io, contextlib
from pathlib import Path
from multiprocessing import Pool
from pysat.solvers import Solver
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'research/COPY-COVER-20261202-001'))
_argv = sys.argv[:]
import copycover as CC
import controls
import strict_open as SO
import takeup as tk
sys.argv = _argv


def setup(R, h, ci, keep, empty):
    """the stage less one cover; ci indexes the word w of h - 1 laws of R"""
    laws, n = controls.stage(R, h)
    side = 3 ** h
    words = list(itertools.product(range(len(R)), repeat=h - 1))
    w = words[ci % len(words)]
    pre = [[R[li][g] - 3 * g for li in w] for g in range(3)]          # w's digits in each group

    def idx(g, last):
        v = 0
        for d in pre[g] + [last]:
            v = 3 * v + d
        return g * side + v
    cover = {tuple(idx(g, l[g] - 3 * g) for g in range(3)) for l in R}
    kept = []
    if keep == 'own':
        kept = [tuple(idx(g, pre[g][-1]) for g in range(3))]
    elif keep == 'zero':
        kept = [tuple(idx(g, 0) for g in range(3))]
    assert all(k in cover for k in kept)
    base = kept[:] if empty else [t for t in laws if t not in cover] + kept
    pool = [tuple(idx(g, s[g]) for g in range(3)) for s in itertools.product(range(3), repeat=3)]
    pool = [t for t in pool if t not in set(base)]
    blocks = [[idx(g, s) for s in range(3)] for g in range(3)]
    return base, pool, cover, blocks, n, idx


def gate(stage):
    names = {}
    for t in stage:
        for x in t:
            names.setdefault(x, len(names))
    T = [tuple(sorted(names[x] for x in t)) for t in stage]
    V = len(names)
    return tk.registered(V, T) if V <= 100 else bool(tk.Reader(V, T).read()['faithful'])


def bound(stage, blocks):
    xs = sorted({x for t in stage for x in t} | {x for b in blocks for x in b})
    var = {x: i + 1 for i, x in enumerate(xs)}; n = len(xs); cl = []; outs = []
    for b in blocks:
        n += 1; outs.append(n)
        for p, q in itertools.combinations([var[y] for y in b], 2):
            cl.append([-p, -q, n]); cl.append([p, q, -n])
    for t in stage:
        cl.append([var[x] for x in t]); cl.append([-var[x] for x in t])
    with Solver(name='g4', bootstrap_with=cl) as s:
        return not (s.solve(assumptions=outs) or s.solve(assumptions=[-o for o in outs]))


def one(job):
    name, h, arm, keep, seed, empty = job
    R = [tuple(t) for t in CC.PATTERNS[name]]
    rng = random.Random(seed)
    nwords = len(R) ** (h - 1)
    ci = seed % nwords
    base, pool, cover, blocks, n, idx = setup(R, h, ci, keep, empty)
    stage = list(base); sset = set(stage)
    held = {x for t in stage for x in t}
    assert gate(stage), 'the stage less one cover must pass the gate'
    order = pool[:]; rng.shuffle(order)
    offered = kept = 0
    if arm == 'G':
        changed = True
        while changed:
            changed = False
            for t in order:
                if t in sset or not set(t) & held:
                    continue
                offered += 1
                if gate(stage + [t]):
                    stage.append(t); sset.add(t); held |= set(t); kept += 1; changed = True
    else:
        rest = order[:]
        while rest and not bound(stage, blocks):
            t = next((t for t in rest if set(t) & held), None)
            if t is None:
                break
            rest.remove(t); offered += 1
            if gate(stage + [t]):
                stage.append(t); sset.add(t); held |= set(t); kept += 1
    onblocks = sorted(t for t in stage if all(t[g] in blocks[g] for g in range(3)))
    slots = sorted(tuple(blocks[g].index(t[g]) for g in range(3)) for t in onblocks)
    pat = [(a, 3 + b, 6 + c) for a, b, c in slots]
    removed = sorted(tuple(blocks[g].index(t[g]) for g in range(3)) for t in cover)
    kd = CC.cover_kind(pat) if pat else {'class': (), 'bound': False, 'every law needed': False, 'grown': False}
    row = {'pattern': name, 'h': h, 'arm': arm, 'keep': keep, 'empty': empty, 'seed': seed, 'cover index': ci,
           'offered': offered, 'kept': kept, 'laws on the blocks': len(onblocks),
           'the removed cover by name': slots == removed, 'holds the removed cover': set(removed) <= set(slots),
           "in R's class": kd['class'] == SO.canon(R), 'class': [list(t) for t in kd['class']],
           'binds alone': kd['bound'], 'least binding alone': kd['bound'] and kd['every law needed'],
           'a grown strict class': kd['grown'], 'crossing bound in the stage': bound(stage, blocks)}
    if not empty and h <= 3:
        laws = sorted(tuple(t) for t in stage)
        rd = controls.readings(R, laws, h, n)
        mid = rd['middle layers']
        row.update({'top bound': rd['top bound'], 'laws needed at the top': rd['laws needed at the top'],
                    'laws': len(laws), 'every crossing bound': all(m['bound'] == m['crossing triples'] for m in mid),
                    'strict': bool(rd['top bound'] and rd['laws needed at the top'] == len(laws)
                                   and all(m['bound'] == m['crossing triples'] for m in mid))})
    return row


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    empty = '--empty' in sys.argv
    name, h, arm, keep, seeds = args[0], int(args[1]), args[2], args[3], int(args[4])
    workers = int(args[5]) if len(args) > 5 else 8
    t0 = time.time()
    jobs = [(name, h, arm, keep, sd, empty) for sd in range(1, seeds + 1)]
    with Pool(workers) as p:
        rows = p.map(one, jobs, chunksize=4)
    R = [tuple(t) for t in CC.PATTERNS[name]]
    classes = {}
    for r in rows:
        k = json.dumps(r['class']); classes[k] = classes.get(k, 0) + 1
    out = {'pattern': name, 'h': h, 'arm': arm, 'keep': keep, 'empty': empty, 'seeds': seeds,
           'the removed cover by name': sum(r['the removed cover by name'] for r in rows),
           'holds the removed cover': sum(r['holds the removed cover'] for r in rows),
           "in R's class": sum(r["in R's class"] for r in rows),
           'least binding alone': sum(r['least binding alone'] for r in rows),
           'a grown strict class': sum(r['a grown strict class'] for r in rows),
           'crossing bound in the stage': sum(r['crossing bound in the stage'] for r in rows),
           'strict stage': sum(bool(r.get('strict')) for r in rows),
           'laws on the blocks (min, mean, max)': [min(r['laws on the blocks'] for r in rows),
                                                   round(sum(r['laws on the blocks'] for r in rows) / len(rows), 2),
                                                   max(r['laws on the blocks'] for r in rows)],
           'classes': len(classes), 'top classes': sorted(classes.items(), key=lambda kv: -kv[1])[:5],
           'seconds': round(time.time() - t0, 1)}
    print(json.dumps(out, indent=1))
    tag = f"{name}_h{h}_{arm}_{keep}{'_empty' if empty else ''}_s{seeds}"
    json.dump({**out, 'rows': rows}, open(HERE / f'out/template_{tag}.json', 'w'), indent=1)
