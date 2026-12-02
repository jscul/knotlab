"""bridges.py: can held-pair births reach the built strict tower's laws by adding knots outside it?  And are the
other two built strict carriers of TWO-STACK growable at all?  ONE-HELD-20261202-001.

  bridges  The advisor's construction.  P6^2 splits into 9 parts of 4 laws under shared pairs (laws (p, q) with the same
           (A[p], B[p])).  After a held law (A[p], B[p], C[q]) of one part, two outside knots carry a held pair over to
           a law (A[p'], B[p'], C[q]) of the next part: (A[p], C[q], z) with z a new distinction, then (C[q], z, A[p']).
           Every birth is a held-pair proposal; the registered gate is run on every prefix.  At height 2 the final stage
           holds all 36 laws of P6^2 and 16 outside knots; its readings (top, crossings, laws needed at the top) are those of the
           strict reading with the outside knots counted.
  carriers TWO-STACK's other built strict two-layer carriers (the 24-knot and 27-knot ones, from its referee's
           growth_reach.json): faithful under the exact reader?  A stage that is not faithful ends no growth under the
           registered gate, whatever the proposal.
           At height 3 the gate is the registered one up to 100 distinctions and the exact reader above.
Usage: bridges.py [H]"""
import sys, json, itertools, time
from pathlib import Path
from pysat.solvers import Solver
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(ROOT / 'research/TAKE-UP-20261202-001'))
sys.path.insert(0, str(ROOT / 'research/PAIR-TOWER-20261202-001'))
_argv = sys.argv[:]
import takeup as tk
import controls, onedist
sys.argv = _argv


def needed_at_top(laws, n, blocks_n):
    """laws needed at the top, with block majorities over the first blocks_n distinctions (the tower's own); outside
    distinctions are read by no block"""
    nxt = [n + 1]; cl = []
    def new():
        nxt[0] += 1; return nxt[0] - 1
    def maj(a, b, c):
        o = new()
        for x, y in itertools.combinations((a, b, c), 2):
            cl.append([-x, -y, o]); cl.append([x, y, -o])
        return o
    level = [x + 1 for x in range(blocks_n)]
    while len(level) > 3:
        level = [maj(*level[3 * i:3 * i + 3]) for i in range(len(level) // 3)]
    sel = [new() for _ in laws]
    for s_, l in zip(sel, laws):
        cl.append([-s_] + [x + 1 for x in l]); cl.append([-s_] + [-(x + 1) for x in l])
    with Solver(name='g4', bootstrap_with=cl) as s:
        bound = not (s.solve(assumptions=sel + [-t for t in level]) or s.solve(assumptions=sel + list(level)))
        need = [bool(s.solve(assumptions=sel[:i] + sel[i + 1:] + [-t for t in level]) or
                     s.solve(assumptions=sel[:i] + sel[i + 1:] + list(level))) for i in range(len(laws))]
    return bound, need


def bridges(h=2):
    laws, n = controls.stage(onedist.PATTERNS['P6'], h)
    A = lambda l: l[0]; B = lambda l: l[1]; C = lambda l: l[2]
    parts = {}
    for i, l in enumerate(laws):
        parts.setdefault((A(l), B(l)), []).append(i)
    order = []                       # list of knots (tuples of distinction ids; ids >= n are outside)
    held_parts = []; nz = n
    first = (A(laws[0]), B(laws[0]))
    order += [laws[i] for i in parts[first]]; held_parts.append(first)
    while len(held_parts) < len(parts):
        held_C = {C(k) for k in order if k[2] < n}
        nxt = None
        for key, idx in sorted(parts.items()):
            if key in held_parts:
                continue
            for i in idx:
                if C(laws[i]) in held_C:
                    nxt = (key, i); break
            if nxt:
                break
        key, i = nxt
        src = next(k for k in order if len(k) == 3 and k[2] == C(laws[i]) and k[0] < n and k[1] < n and k[2] < n
                   and (k[0], k[1]) in held_parts)
        z = nz; nz += 1
        order.append((A(src), C(src), z))                    # pair (A[p], C[q]) held by src
        order.append((C(src), z, A(laws[i])))                # pair (C[q], z) held by the previous knot
        rest = [laws[i]] + [laws[j] for j in parts[key] if j != i]
        order += rest; held_parts.append(key)
    # legality as held-pair births with first-appearance names, and the registered gate on every prefix
    name = {}; seq = []
    for k in order:
        for x in sorted(k, key=lambda x: (x not in name, x)):
            name.setdefault(x, len(name))
        seq.append(tuple(sorted(name[x] for x in k)))
    illegal = onedist.legal(seq, 2)
    def gate(T):
        V = max(max(t) for t in T) + 1
        return ('registered', tk.registered(V, T)) if V <= 100 else ('exact', bool(tk.Reader(V, T).read()['faithful']))
    checks = [gate(seq[:m]) for m in range(1, len(seq) + 1)]
    faithful = [ok for _, ok in checks]
    bound, need = needed_at_top([tuple(k) for k in order], nz, n)
    is_tower = [k[0] < n and k[1] < n and k[2] < n for k in order]
    return {'knots': len(order), 'laws of the tower among them': sum(is_tower), 'outside knots': len(order) - sum(is_tower),
            'illegal held-pair births': illegal, 'prefixes': len(faithful), 'prefixes faithful': sum(faithful),
            'prefixes read by the registered gate': sum(k == 'registered' for k, _ in checks),
            'prefixes read by the exact reader (above 100 distinctions)': sum(k == 'exact' for k, _ in checks),
            'top bound': bound, 'tower laws needed at the top': sum(n_ for n_, t in zip(need, is_tower) if t),
            'outside knots needed at the specified top': sum(n_ for n_, t in zip(need, is_tower) if not t),
            'strict (every knot needed at the top)': bound and all(need)}, order


def carriers():
    d = json.load(open(ROOT / 'research/TWO-STACK-20261130-001/referee-R1/growth_reach.json'))['variants']
    out = {}
    for key in ('four', 'three_holders', 'six'):
        g = d[key]['growth']
        knots = [tuple(sorted(k)) for k in g['initial']] + [tuple(sorted(k)) for k in g['proposed_order']]
        V = max(max(k) for k in knots) + 1
        r = tk.Reader(V, knots).read()
        out[key] = {'knots': len(knots), 'distinctions': V, 'faithful (exact reader)': r['faithful'],
                    'faithful (registered gate)': tk.registered(V, knots),
                    'implied relations of the knot shape on no knot': len(r['forced']),
                    'bonds of another shape': len(r['twisted']), 'ties': len(r['ties']),
                    "the record's raw_faithful": g['raw_faithful']}
    return out


if __name__ == '__main__':
    t0 = time.time()
    h = int(sys.argv[1]) if len(sys.argv) > 1 else 2
    b, order = bridges(h)
    out = {'height': h, 'bridges': b}
    if h == 2:
        out['carriers'] = carriers()
    out['seconds'] = round(time.time() - t0, 1)
    print(json.dumps(out, indent=1))
    json.dump({**out, 'bridged order': order}, open(HERE / ('out/bridges.json' if h == 2 else f'out/bridges_h{h}.json'), 'w'), indent=1)
