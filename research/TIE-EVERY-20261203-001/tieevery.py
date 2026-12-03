"""tieevery.py: a tie at every height by one written rule.  TIE-EVERY-20261203-001.

The rule (written, a scaffold, A351).  Height 1 is the first cover P6; height 2 is the 48-knot tied layer of
HELD-TIE-20261203-001 (the advisor's, `replay.advisor_stage`).  From height h to h + 1 every knot lays a cover on its
three distinctions' new blocks, each distinction keeping its index and taking a new last digit (TIED-COPIES' written
substitution): the first cover P6's slot pattern beneath every knot, except one **special** knot, beneath which the
seven-knot T7-form cover is laid (slots 001, 012, 021, 022, 110, 112, 222: T7 with groups A and B and members 0 and 1
exchanged).  The plain substitution leaves at least three shared-pair components beneath any stage (its knots' group-0
and group-1 members share their last digit); the T7-form cover holds knots whose two last digits differ, the tie.
Choice of the special knot (the scaffold's choice): 'least' (the least knot by name) or a seeded uniform choice.

Readings at each height: strict (top bound, every knot needed at the top, every crossing bound: layer 1 P6, layer j the
knots of height j), the registered gate (exact `Reader` above 100 distinctions), shared-pair components (one is necessary, not sufficient, for held-pair births to grow the stage from one knot: a set of knots
forcing a missing one blocks every order, the referee), and whether the rest reaches given parts (A348's one-way reading):
the descendants of the six first-level copies, of the three Q_i and of every height-2 part found unrestricted.
The rest does not reach a part when some assignment outside the part's distinctions gives every other knot a 0 and a 1
among its members outside the part (an outside autarky, sufficient); otherwise a state of the part with no extension
is searched for (`replay.reaches`, exact, capped).
"""
import sys, itertools, json, time, random
from pathlib import Path
from pysat.solvers import Solver
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'research/HELD-TIE-20261203-001')); sys.path.insert(0, str(ROOT / 'research/TIED-COPIES-20261203-001'))
_argv = sys.argv[:]
import heldtie as H, replay as R
import tied
sys.argv = _argv

P6S = [tuple(l[g] - 3 * g for g in range(3)) for l in H.T]
T7F = [(0, 0, 1), (0, 1, 2), (0, 2, 1), (0, 2, 2), (1, 1, 0), (1, 1, 2), (2, 2, 2)]


def under(t, slots, h):
    """the knot beneath knot t (height h) holding slot s of each member's new block"""
    side = 3 ** h
    return tuple(sorted((x // side) * 3 * side + 3 * (x % side) + s for x, s in zip(sorted(t), slots)))


def lay(K, h, special):
    """height h + 1 from K: P6 beneath every knot, T7F beneath the special ones; returns knots and parent map"""
    out = {}
    for t in K:
        for p in (T7F if t in special else P6S):
            out.setdefault(under(t, p, h), t)
    return sorted(out), out


def crossings(stages):
    """layer 1 P6's laws; layer j the knots of height j (stages[j])"""
    cr = {1: tied.plain_crossings(H.T, 2)[1]}
    for j, K in stages.items():
        if j >= 2:
            cr[j] = [tuple(sorted(k)) for k in K]
    return cr


def outside_autarky(K, S):
    S = set(S); held = {x for k in S for x in k}; cl = []
    for k in K:
        if k in S:
            continue
        out = [x for x in k if x not in held]
        if len(out) < 2:
            return False
        cl.append([x + 1 for x in out]); cl.append([-(x + 1) for x in out])
    with Solver(name='g4', bootstrap_with=cl) as s:
        return s.solve()


def rest_reaches(K, S, cap=20000):
    """False: the rest never restricts S (by an outside autarky, or exhaustively); True: a state of S with no
    extension; None: undecided within the cap"""
    if outside_autarky(K, S):
        return False
    Sset = set(S)
    r, n = R.reaches(list(S), [k for k in K if k not in Sset], cap=cap)
    return r


def descendants(parts, parent_maps):
    """parts at height 2 (sets of knots) carried down through the parent maps of heights 3, 4, ..."""
    out = []
    for P in parts:
        cur = set(P)
        for pm in parent_maps:
            cur = {k for k, par in pm.items() if par in cur}
        out.append(sorted(cur))
    return out


def read(K, h, stages, gate=True, need=False):
    tw = tied.Tower(K, h, crossings(stages)); r = tw.read()
    out = {'height': h, 'knots': len(K), 'strict': r['strict'], 'top bound': r['top bound'],
           'knots needed': r['knots needed at the top'],
           'crossings bound': {j: f"{c['bound']}/{c['crossings']}" for j, c in r['crossings'].items()},
           'shared-pair components': len(H.components(K)) if len(K) <= 400 else None}
    if gate:
        t0 = time.time(); out['gate'] = tied.faithful(K, 3 * 3 ** h); out['gate seconds'] = round(time.time() - t0, 1)
    if need and r['strict']:
        ns = tw.need_sets(layers=(1,))
        out['work groups (layer-1 need sets)'] = sorted(len(c) for c in tied.components(len(K), [M for _, M in ns if M]))
    return out


def components_big(K):
    """shared-pair components for large stages (index by pairs of distinctions)"""
    par = list(range(len(K)))
    def f(a):
        while par[a] != a:
            par[a] = par[par[a]]; a = par[a]
        return a
    first = {}
    for i, k in enumerate(K):
        for pr in itertools.combinations(sorted(k), 2):
            if pr in first:
                par[f(i)] = f(first[pr])
            else:
                first[pr] = i
    return len({f(i) for i in range(len(K))})
