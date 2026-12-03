"""outer.py: a tower made of outside knots on the strict tower's held readings.  HELD-READING-20261203-001.

At P6^H the layer-1 readings of groups A and B can all be held (which.py); C readings never can.  Choose nine held A and
B readings as three outer groups X, Y, Z and lay the pattern P6 on their held distinctions (an outer layer): its top is
(maj X, maj Y, maj Z), which P6 binds whatever the readings are.  With H = 4 there are 54 held A and B readings, enough
for an outer P6^2 on 27 of them.  Two choices of outer groups (a scaffold): 'blocks', groups that are tower blocks of
the layer above (so the outer top is three tower readings of layer 2), and 'across', groups taking one reading from each
of three different tower blocks.  Read:
  - the gate on every prefix of the births (gadgets first, then the outer laws in breadth-first order; fast form once
    the whole stage passes);
  - the outer top's words, with and without the outer laws; the tower's top words and its laws needed (unchanged?);
  - both kinds for the outer layer: each outer law needed at the outer top, each gadget knot needed at the outer top;
  - the next layer of the tower (P6^(H+1)) with the outer layer on the copy under (0, 3, 6) through the gate (H = 3).
The outer pattern is P6 or, as a scaffold swap, S6 (ONE-HELD's second six-law class).
Usage: outer.py H OUTER_HEIGHT CHOICE OUT.json [P6|S6]"""
import sys, json, time, itertools
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import held as hd
import among as am


def groups(H, oh, choice):
    """three outer groups of 3^oh layer-1 readings each, all of groups A and B of the tower"""
    n1 = 3 ** H                       # layer-1 readings: A 0..n1/3-1, B n1/3..2n1/3-1, C the rest
    A = list(range(n1 // 3)); B = list(range(n1 // 3, 2 * n1 // 3))
    size = 3 ** oh
    if choice == 'blocks':
        return [A[:size], B[:size], A[size:2 * size]]
    # across: one reading from each of three tower blocks of layer 2 (stride 3), as far as possible
    pool_a = [A[i] for i in sorted(range(len(A)), key=lambda i: (i % 3, i))]
    pool_b = [B[i] for i in sorted(range(len(B)), key=lambda i: (i % 3, i))]
    return [pool_a[:size], pool_b[:size], pool_a[size:2 * size]]


def main(H, oh, choice, outname, opat='P6'):
    t0 = time.time()
    laws, n = am.stage(H)
    X, Y, Z = groups(H, oh, choice)
    Hd = hd.Holder(n, n)
    births = []
    for i in X + Y + Z:
        births += Hd.hold(1, i)
    o = {i: Hd.held[(1, i)][0] for i in X + Y + Z}
    outer_laws_pat, _ = am.stage(oh, hd.PAT[opat])         # the outer pattern^oh on 3 * 3^oh slots: group g slot s
    slot = {}
    for g, grp in enumerate((X, Y, Z)):
        for s, i in enumerate(grp):
            slot[g * 3 ** oh + s] = o[i]
    outer = [tuple(sorted(slot[x] for x in l)) for l in outer_laws_pat]
    allb = births + outer
    S = list(laws) + allb
    out = {'H': H, 'outer height': oh, 'choice': choice, 'outer pattern': opat, 'groups (layer-1 readings)': [X, Y, Z],
           'gadget knots': len(births), 'outer laws': len(outer)}
    ok = am.faithful(S)
    out['whole stage through the gate'] = ok
    if ok:
        fg = am.FastGate(S); base = list(range(len(laws)))
        first = None
        for k in range(1, len(allb) + 1):
            if not fg.ok(base + list(range(len(laws), len(laws) + k))):
                first = k; break
        out['first refused prefix'] = first
    else:
        out['refused because'] = am.why_refused(S)
    idx = list(range(len(S))); R = am.Readings(n, S)
    # outer readings: majorities of the held distinctions, group by group, layer by layer (circuit on new variables)
    from pysat.solvers import Solver
    def outer_top():
        lits = [slot[g * 3 ** oh + s] + 1 for g in range(3) for s in range(3 ** oh)]
        return lits
    # build an outer majority circuit inside R's solver by adding clauses
    nxt = [max(max(v) for v in [R.sel]) + 1]
    def maj(a, b, c):
        v = nxt[0]; nxt[0] += 1
        for x, y in itertools.combinations((a, b, c), 2):
            R.s.add_clause([-x, -y, v]); R.s.add_clause([x, y, -v])
        return v
    level = outer_top()
    while len(level) > 3:
        level = [maj(*level[3 * j:3 * j + 3]) for j in range(len(level) // 3)]
    otop = level
    without = list(range(len(laws) + len(births)))
    out['outer top words (sign of held distinctions)'] = len(R.words(idx, otop))
    out['outer top words without the outer laws'] = len(R.words(without, otop))
    out['outer top bound'] = R.bound(idx, otop)
    ol = list(range(len(laws) + len(births), len(S)))
    gl = list(range(len(laws), len(laws) + len(births)))
    out['outer laws needed at the outer top'] = len(R.needed_at(idx, ol, otop)) if hasattr(R, 'needed_at') else None
    need_o = [j for j in ol if not R.bound([k for k in idx if k != j], otop)]
    need_g = [j for j in gl if not R.bound([k for k in idx if k != j], otop)]
    out['outer laws needed at the outer top'] = len(need_o)
    out['gadget knots needed at the outer top'] = len(need_g)
    out['every outside knot needed (strict kind)'] = (len(need_o) == len(ol) and len(need_g) == len(gl))
    # the same outer top read from the tower's own layer-1 readings (not the held distinctions): a binding of the
    # tower's readings by the surroundings; here the gadget knots can be needed
    L1 = R.layers[1]
    level = [L1[i] for i in X + Y + Z]
    while len(level) > 3:
        level = [maj(*level[3 * j:3 * j + 3]) for j in range(len(level) // 3)]
    rtop = level
    out['outer top read from the tower readings: words'] = len(R.words(idx, rtop))
    out['outer top read from the tower readings: words without any outside knot'] = len(R.words(list(range(len(laws))), rtop))
    need_o2 = [j for j in ol if not R.bound([k for k in idx if k != j], rtop)]
    need_g2 = [j for j in gl if not R.bound([k for k in idx if k != j], rtop)]
    out['read from the tower readings: outer laws needed'] = len(need_o2)
    out['read from the tower readings: gadget knots needed'] = len(need_g2)
    out['read from the tower readings: every outside knot needed (strict kind)'] = (
        R.bound(idx, rtop) and len(need_o2) == len(ol) and len(need_g2) == len(gl))
    out['tower top words'] = len(R.words(idx, R.top))
    out['tower laws needed at the top'] = len(R.needed(idx, list(range(len(laws)))))
    if ok and H <= 3:
        laws_up, n_up, cps = am.copies(H); emb = am.embed(H)
        m = lambda x: emb[x] if x < n else x - n + n_up
        out['next layer of the tower through the gate'] = am.faithful(list(laws_up) + [tuple(sorted(m(x) for x in t)) for t in allb])
    out['seconds'] = round(time.time() - t0, 1)
    json.dump(out, open(HERE / outname, 'w'), indent=1)
    print(json.dumps(out))


if __name__ == '__main__':
    main(int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], sys.argv[4], *(sys.argv[5:6]))
