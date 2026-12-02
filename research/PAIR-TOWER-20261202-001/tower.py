"""tower.py: the pair rule's grown tower, rerun under the rule's registered faithfulness gate.  PAIR-TOWER-20261202-001.

The co-knotted-pair rule (GROW-COUNT-20261111-001, rule 'free'): from the founder knot (0,1,2), each birth is a knot on
a pair of distinctions that an existing knot holds together, its third distinction old or the next new one; it is kept
only while the not-all-equal law reads the stage faithfully (no frozen distinction, no tie, three-place bonds exactly
the knots), tested by KNOTS-ALONE's `read_law_sat` (hash-checked, as GROW-COUNT's census does).

The tower: T7, the seven-law first layer the rule grows from its founder (the TWO-STACK referee's growth_notes.md,
"Single-founder controls"), substituted into itself.  At height h the stage has 7^h laws on 3^(h+1) distinctions: a law
is a word (L_1, ..., L_h) of T7 laws, and in group g its distinction has base-3 digits (L_1[g], ..., L_h[g]) (slot
indices 0-2 of each law's member in that group).  Blocks are the distinctions agreeing in all but the last digit;
the reading takes block majorities layer by layer.
Usage: tower.py check H   (legal pair order, the registered gate on every prefix, the readings and needed laws)"""
import sys, json, itertools, hashlib, time
from pathlib import Path
from collections import Counter
from pysat.solvers import Solver
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
LIB = ROOT / 'experiments/KNOTS-ALONE-20261111-001A/KNOTS-ALONE-20261111-001A-E001_knots_alone_census'
LIB_SHA = 'aee9a2eda0907064b89eae4fe4badddb22b80fecb62bd91d5a5fa448397010de'
sys.path.insert(0, str(LIB))
import knots_alone as ka

T7 = [(0, 3, 6), (0, 3, 8), (0, 4, 8), (1, 4, 7), (2, 4, 7), (2, 4, 8), (2, 5, 8)]       # slots: group g holds 3g..3g+2
F7 = [(0, 1, 2), (0, 2, 3), (1, 2, 4), (1, 4, 5), (4, 5, 6), (0, 1, 7), (2, 3, 8)]       # as grown from the founder
F7_BLOCKS = [(0, 4, 8), (1, 3, 6), (2, 5, 7)]


def lib_ok():
    return hashlib.sha256((LIB / 'knots_alone.py').read_bytes()).hexdigest() == LIB_SHA


def renaming_check():
    """the advisor's claim: 0..8 -> 2,8,4,7,0,3,6,5,1 carries F7 onto T7 and its blocks onto the groups"""
    m = [2, 8, 4, 7, 0, 3, 6, 5, 1]
    laws = sorted(tuple(sorted(m[x] for x in l)) for l in F7)
    blocks = sorted(tuple(sorted(m[x] for x in b)) for b in F7_BLOCKS)
    return laws == sorted(T7), blocks == [(0, 1, 2), (3, 4, 5), (6, 7, 8)]


def stage(h):
    """laws as tuples of distinction indices in [0, 3^(h+1)); group g occupies [g*3^h, (g+1)*3^h)"""
    side = 3 ** h
    laws = []
    for word in itertools.product(range(7), repeat=h):
        law = []
        for g in range(3):
            idx = 0
            for li in word:
                idx = 3 * idx + (T7[li][g] - 3 * g)
            law.append(g * side + idx)
        laws.append(tuple(law))
    return laws, 3 * side


def pair_order(laws):
    """a birth order from the first law in which every later law shares a pair with an earlier one (breadth first)"""
    S = [set(l) for l in laws]
    order, rest = [0], set(range(1, len(laws)))
    i = 0
    while i < len(order):
        for j in sorted(rest):
            if len(S[order[i]] & S[j]) == 2:
                order.append(j); rest.discard(j)
        i += 1
    return order, not rest


def relabel(laws, order):
    """names by first appearance along the order, as the rule's world names new distinctions"""
    name = {}
    out = []
    for i in order:
        l = laws[i]
        for x in sorted(l, key=lambda x: (x not in name, x)):
            if x not in name:
                name[x] = len(name)
        out.append(tuple(sorted(name[x] for x in l)))
    return out, name


def legal_steps(seq):
    """each birth after the founder holds a pair an existing knot holds, and at most one new distinction, the next"""
    pairs = set(itertools.combinations(seq[0], 2)); V = 3; bad = []
    for k, t in enumerate(seq[1:], 1):
        new = [x for x in t if x >= V]
        okp = any(p in pairs for p in itertools.combinations(t, 2))
        if not okp or len(new) > 1 or (new and new[0] != V):
            bad.append(k)
        V = max(V, max(t) + 1)
        pairs |= set(itertools.combinations(t, 2))
    return bad


def gate(seq, every=1):
    out = []
    for k in range(1, len(seq) + 1, every):
        T = seq[:k]
        V = max(max(t) for t in T) + 1
        r = ka.read_law_sat(V, sorted(T), ka.LAWS['NAE'])
        out.append({'knots': k, 'faithful': bool(r.get('faithful')), 'frozen': r.get('frozen'), 'ties': r.get('ties'),
                    'extra_bonds3': r.get('extra_bonds3')})
    return out


def readings(laws, h, n):
    """layer by layer: block majorities, each layer's image and the top; which laws each layer needs"""
    var = {}
    nxt = [n + 1]
    def new():
        nxt[0] += 1; return nxt[0] - 1
    clauses = []
    def maj(a, b, c):
        o = new()
        for x, y in itertools.combinations((a, b, c), 2):
            clauses.append([-x, -y, o]); clauses.append([x, y, -o])
        return o
    level = [x + 1 for x in range(n)]          # SAT variables of the current layer's readings
    layers = [level]
    while len(level) > 3:
        level = [maj(*level[3 * i:3 * i + 3]) for i in range(len(level) // 3)]
        layers.append(level)
    sel = [new() for _ in laws]
    for s_, l in zip(sel, laws):
        clauses.append([-s_] + [x + 1 for x in l]); clauses.append([-s_] + [-(x + 1) for x in l])
    top = layers[-1]
    res = {'layers': [len(L) for L in layers]}
    with Solver(name='g4', bootstrap_with=clauses) as s:
        allon = sel[:]
        res['top words'] = [w for w in itertools.product((0, 1), repeat=3)
                            if s.solve(assumptions=allon + [t if b else -t for t, b in zip(top, w)])]
        needed_top = []
        for i in range(len(laws)):
            act = allon[:i] + allon[i + 1:]
            needed_top.append(s.solve(assumptions=act + [-t for t in top]) or s.solve(assumptions=act + list(top)))
        res['laws needed at the top'] = sum(needed_top)
        res['needed at the top'] = [i for i, v in enumerate(needed_top) if v]
        # each layer below the top: the crossing triples (one reading from each upper group, along a word of T7 laws)
        per = []
        for li in range(1, len(layers) - 1):
            L = layers[li]
            side = len(L) // 3
            depth = h - li
            bound = within = 0
            for word in itertools.product(range(7), repeat=depth):
                trip = []
                for g in range(3):
                    idx = 0
                    for wj in word:
                        idx = 3 * idx + (T7[wj][g] - 3 * g)
                    trip.append(L[g * side + idx])
                eq = s.solve(assumptions=allon + [-x for x in trip]) or s.solve(assumptions=allon + list(trip))
                bound += not eq
            for g in range(3):          # control: the three readings of one block one layer up (within-block)
                for i in range(0, side, 3):
                    trip = L[g * side + i:g * side + i + 3]
                    eq = s.solve(assumptions=allon + [-x for x in trip]) or s.solve(assumptions=allon + list(trip))
                    within += not eq
            per.append({'layer': li, 'crossing triples': 7 ** depth, 'crossing triples bound (no 000 or 111)': bound,
                        'within-block triples bound (control)': within})
        res['middle layers'] = per
    return res


if __name__ == '__main__':
    cmd, h = sys.argv[1], int(sys.argv[2])
    t0 = time.time()
    out = {'height': h, 'library hash ok': lib_ok(), 'renaming F7 -> T7, blocks -> groups': renaming_check()}
    laws, n = stage(h)
    order, connected = pair_order(laws)
    seq, name = relabel(laws, order)
    out.update({'laws': len(laws), 'distinctions': n, 'pair order covers every law': connected,
                'illegal steps': legal_steps(seq), 'founder': seq[0]})
    if h <= 3:
        g = gate(seq)
        out['prefixes faithful (registered gate)'] = sum(r['faithful'] for r in g)
        out['prefixes'] = len(g)
        out['first unfaithful prefix'] = next((r for r in g if not r['faithful']), None)
    out['readings'] = readings(laws, h, n)
    out['seconds'] = round(time.time() - t0, 1)
    print(json.dumps({k: v for k, v in out.items() if k != 'readings'}, indent=1))
    print(json.dumps({k: v for k, v in out['readings'].items() if k != 'needed at the top'}, indent=1))
    json.dump({**out, 'birth order (relabelled)': seq}, open(HERE / ('out/tower_h%d.json' % h), 'w'), indent=1)
