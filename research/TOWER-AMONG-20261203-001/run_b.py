"""run_b.py: half (b), two towers that share a group.  TOWER-AMONG-20261203-001.

Tower A is P6^h on distinctions 0 .. 3^(h+1) - 1 (group g holds g*3^h .. (g+1)*3^h - 1).  Tower B is P6^h with its group
r laid on A's group s through a one-to-one map phi of the 3^h places, its other two groups on new distinctions.  So the
two towers share exactly one group's distinctions and no knot.  The choices are scaffolds of the start (a sample under
A347): the roles (s, r), all nine; phi, either the identity, a random automorphism of the place tree (children
permuted at every node, so both towers read the shared group's blocks alike), or a random permutation (the towers read
the shared group by different blocks; only from h = 2).  `two` lays B's groups r and r' on A's groups s and s' (two
groups shared), the way copies under two laws of P6 that share two slots meet in P6^(h+1).

Read: the gate on the joint stage; the laws implied by the others (none means every order of one-distinction births
passes the gate, ONE-HELD's Lemma 1, so the two towers complete in any order and under any cadence); each tower's laws
needed at its own top and at the other's; whether either restricts the other's states (`among.restricts`, exact); and
the readings.  Each tower reads its own groups by block majorities.  For a layer L (the top, or the layer below it):
W_A and W_B are each tower's words on its layer-L readings alone, W_AB the joint words; F is what the joint words
would be if only the shared group's own readings at that layer crossed: pairs of words of W_A and W_B whose readings of
the shared group (by A's blocks and by B's) some state of the shared group's distinctions gives together.  W_AB = F
means the towers constrain each other only through the shared group's readings; W_AB smaller means more crosses.
Usage: run_b.py H S R PHI SEED [two]   (prints one JSON line)"""
import sys, json, random, itertools, time
from pathlib import Path
from pysat.solvers import Solver
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import among as am


def tree_perm(h, rng):
    """a random automorphism of the ternary place tree of depth h (places are base-3 words, first digit at the root)"""
    if h == 0:
        return [0]
    sub = [tree_perm(h - 1, rng) for _ in range(3)]
    top = rng.sample(range(3), 3)
    side = 3 ** (h - 1)
    out = [0] * (3 * side)
    for d in range(3):
        for i in range(side):
            out[d * side + i] = top[d] * side + sub[d][i]
    return out


S6 = [(0, 3, 6), (0, 3, 7), (1, 4, 6), (1, 4, 7), (2, 5, 6), (2, 5, 8)]
PAT = {'P6': am.P6, 'S6': S6}


def build(h, roles, phi, TA=am.P6, TB=am.P6):
    """A's laws, B's laws, A's leaf order, B's leaf order; roles = [(s, r), ...] (B's group r on A's group s)"""
    lawsA, n = am.stage(h, TA); laws, _ = am.stage(h, TB); side = 3 ** h
    mp = {}; nxt = n
    rmap = {r: s for s, r in roles}
    for g in range(3):
        for i in range(side):
            if g in rmap:
                mp[g * side + i] = rmap[g] * side + phi[g][i]
            else:
                mp[g * side + i] = nxt; nxt += 1
    B = [tuple(mp[x] for x in l) for l in laws]
    return list(lawsA), B, list(range(n)), [mp[x] for x in range(n)], nxt


class Two:
    """two block-majority circuits (one per tower, over its own leaf order) and a selector per knot"""

    def __init__(self, leavesA, leavesB, knots, V):
        nxt = [V + 1]; cl = []
        def new():
            nxt[0] += 1; return nxt[0] - 1
        def maj(a, b, c):
            o = new()
            for x, y in itertools.combinations((a, b, c), 2):
                cl.append([-x, -y, o]); cl.append([x, y, -o])
            return o
        def circuit(leaves):
            level = [x + 1 for x in leaves]; layers = [level]
            while len(level) > 3:
                level = [maj(*level[3 * i:3 * i + 3]) for i in range(len(level) // 3)]
                layers.append(level)
            return layers
        self.LA = circuit(leavesA); self.LB = circuit(leavesB)
        self.sel = [new() for _ in knots]
        cl += am.clauses(knots, self.sel)
        self.s = Solver(name='g4', bootstrap_with=cl)

    def sat(self, idx, lits):
        return self.s.solve(assumptions=[self.sel[i] for i in idx] + list(lits))

    def words(self, idx, vars_):
        return [w for w in itertools.product((0, 1), repeat=len(vars_))
                if self.sat(idx, [v if b else -v for v, b in zip(vars_, w)])]

    def joint(self, idx, va, vb, WA, WB):
        out = []
        for wa in WA:
            la = [v if b else -v for v, b in zip(va, wa)]
            for wb in WB:
                if self.sat(idx, la + [v if b else -v for v, b in zip(vb, wb)]):
                    out.append((wa, wb))
        return out

    def bound(self, idx, trip):
        return not (self.sat(idx, [-x for x in trip]) or self.sat(idx, list(trip)))

    def needed(self, idx, among, top):
        return [i for i in among if not self.bound([j for j in idx if j != i], top)]


def shared_positions(layer_len, side_groups):
    """positions of the readings of group g within a layer of length layer_len (3 groups, equal thirds)"""
    third = layer_len // 3
    return {g: list(range(g * third, (g + 1) * third)) for g in side_groups}


def read_layer(T, idxA, idxB, idxAB, LA, LB, roles):
    """W_A, W_B, W_AB and F at one layer (LA, LB: that layer's readings of A and of B)"""
    WA = T.words(idxA, LA); WB = T.words(idxB, LB)
    WAB = T.joint(idxAB, LA, LB, WA, WB)
    # the shared group's readings at this layer, by A's blocks and by B's
    pa = shared_positions(len(LA), [s for s, _ in roles]); pb = shared_positions(len(LB), [r for _, r in roles])
    sa = [i for s, _ in roles for i in pa[s]]; sb = [i for _, r in roles for i in pb[r]]
    # J: the pairs of shared readings some state of the shared distinctions gives (no knot active)
    J = set(tuple(w) for w in T.words([], [LA[i] for i in sa] + [LB[i] for i in sb]))
    F = [(wa, wb) for wa in WA for wb in WB if tuple(wa[i] for i in sa) + tuple(wb[i] for i in sb) in J]
    return {'readings': (len(LA), len(LB)), 'W_A': len(WA), 'W_B': len(WB), 'W_AB': len(WAB), 'F': len(F),
            'product W_A x W_B': len(WA) * len(WB), 'shared readings words J': len(J),
            'only the shared readings cross (W_AB = F)': len(WAB) == len(F)}


def sample(h, roles, phi_kind, seed, pa='P6', pb='P6'):
    t0 = time.time()
    rng = random.Random(seed); side = 3 ** h
    phi = {}
    for s, r in roles:
        if phi_kind == 'identity':
            phi[r] = list(range(side))
        elif phi_kind == 'tree':
            phi[r] = tree_perm(h, rng)
        else:
            phi[r] = rng.sample(range(side), side)
    A, B, lA, lB, V = build(h, roles, phi, PAT[pa], PAT[pb])
    knots = A + B
    iA = list(range(len(A))); iB = list(range(len(A), len(knots))); iAB = iA + iB
    out = {'h': h, 'patterns': [pa, pb], 'roles (A group, B group)': roles, 'phi': phi_kind, 'seed': seed, 'distinctions': V,
           'knots': len(knots)}
    out['joint stage faithful'] = am.faithful(knots)
    if V <= 60:
        out['joint stage faithful (registered reader)'] = am.faithful(knots, registered=True)
    if out['joint stage faithful']:
        fg = am.FastGate(knots)
        out['laws implied by the others'] = len(fg.forced_by_others(iAB))
    out['A restricts B'] = am.restricts(B, A)[0]
    out['B restricts A'] = am.restricts(A, B)[0]
    T = Two(lA, lB, knots, V)
    topA, topB = T.LA[-1], T.LB[-1]
    out['A laws needed at A top'] = len(T.needed(iAB, iA, topA))
    out['B laws needed at B top'] = len(T.needed(iAB, iB, topB))
    out['B laws needed at A top'] = len(T.needed(iAB, iB, topA))
    out['A laws needed at B top'] = len(T.needed(iAB, iA, topB))
    out['top'] = read_layer(T, iA, iB, iAB, topA, topB, roles)
    if h >= 2:
        out['below the top'] = read_layer(T, iA, iB, iAB, T.LA[-2], T.LB[-2], roles)
    out['seconds'] = round(time.time() - t0, 2)
    return out


if __name__ == '__main__':
    h, s, r, phi, seed = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], int(sys.argv[5])
    roles = [(s, r)]
    if len(sys.argv) > 6 and sys.argv[6] == 'two':
        roles = [(s, r), ((s + 1) % 3, (r + 1) % 3)]
    print(json.dumps(sample(h, roles, phi, seed)), flush=True)
