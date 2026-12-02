"""onedist.py: births on one held distinction against births on a held pair, under the registered gate, on the built
strict tower and on T7's tower.  ONE-HELD-20261202-001.

Patterns on three groups of three slots (group g holds 3g, 3g+1, 3g+2; each law one slot per group):
  P6  the stock-take pattern of TWO-STACK-20261130-001 (`two_stack.py`, UP): (A_i, B_i, C_i) and (A_i, B_i, C_(i+1));
      substituted into itself it is the built tower, strict at every height (TWO-STACK referee, `substitution.md`);
  T7  the pair rule's grown first layer (PAIR-TOWER-20261202-001), the control.
S_h is the pattern substituted into itself h times (TAKE-UP's `controls.stage`; blocks agree in all but the last slot).

Proposals.  The registered rule (GROW-COUNT-20261111-001, rule "free") proposes a knot on a pair of distinctions an
existing knot holds, its third distinction old or the next new one.  The rival proposes a knot on ONE distinction an
existing knot holds, its other two distinctions old or the next new ones.  Both keep a birth only if the registered gate
(KNOTS-ALONE's `read_law_sat`) reads the new stage faithfully.

For each pattern and height:
  - the stage: faithful (registered gate up to 100 distinctions, the exact reader of TAKE-UP above), laws forced by the
    others (fast gate), parts under shared pairs and under shared distinctions;
  - the strict reading (A339): the top bound, every crossing triple bound, the pattern binding its top on free readings
    (so the crossings alone bind each next layer), and the laws needed at the top;
  - growth from law 0 along the breadth-first order under each proposal (each law sharing a pair, or a distinction, with
    an earlier one), every birth checked legal under that proposal, and the registered gate on every prefix (the exact
    reader above 100 distinctions; the fast gate on every prefix in either case).
Usage: onedist.py PATTERN H"""
import sys, json, itertools, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'research/TAKE-UP-20261202-001')); sys.path.insert(0, str(ROOT / 'research/PAIR-TOWER-20261202-001'))
_argv = sys.argv[:]
import takeup as tk
import controls, order2
sys.argv = _argv

PATTERNS = {'P6': [(0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 3, 7), (1, 4, 8), (2, 5, 6)], 'T7': controls.PATTERNS['T7']}
# controls: two relabelled deletions of P6, with different chosen founders (a symmetry of P6 exchanges them); the top and
# the designated crossings take all eight words
PATTERNS['P6-0'] = [l for l in PATTERNS['P6'] if l != (0, 3, 6)]
PATTERNS['P6-3'] = [l for l in PATTERNS['P6'] if l != (0, 3, 7)]


def parts(laws, share):
    """connected parts of the laws when two laws are joined if they share at least `share` distinctions"""
    sets = [set(l) for l in laws]
    by = {}
    for i, l in enumerate(laws):
        for x in l:
            by.setdefault(x, []).append(i)
    seen = [False] * len(laws); sizes = []
    for s in range(len(laws)):
        if seen[s]:
            continue
        seen[s] = True; stack = [s]; n = 0
        while stack:
            u = stack.pop(); n += 1
            for x in laws[u]:
                for v in by[x]:
                    if not seen[v] and len(sets[u] & sets[v]) >= share:
                        seen[v] = True; stack.append(v)
        sizes.append(n)
    return sorted(sizes, reverse=True)


def bfs_order(laws, share):
    sets = [set(l) for l in laws]
    order = [0]; rest = set(range(1, len(laws))); i = 0
    while i < len(order):
        for j in sorted(rest):
            if len(sets[order[i]] & sets[j]) >= share:
                order.append(j); rest.discard(j)
        i += 1
    return order


def legal(seq, share):
    """each birth after the first holds `share` distinctions in common with one existing knot (a pair, or one held
    distinction), and its new distinctions are the next new names"""
    V = 3; bad = []
    held_sets = [set(seq[0])]
    for k, t in enumerate(seq[1:], 1):
        new = sorted(x for x in t if x >= V)
        ok = any(len(set(t) & h) >= share for h in held_sets) and new == list(range(V, V + len(new)))
        if share == 2:
            ok = ok and len(new) <= 1
        if not ok:
            bad.append(k)
        V = max(V, max(t) + 1); held_sets.append(set(t))
    return bad


def relabel(laws, order):
    name = {}; out = []
    for i in order:
        for x in sorted(laws[i], key=lambda x: (x not in name, x)):
            name.setdefault(x, len(name))
        out.append(tuple(sorted(name[x] for x in laws[i])))
    return out


def grow(laws, n, share, every_registered):
    """the breadth-first order under the proposal; how far the registered gate lets it go"""
    order = bfs_order(laws, share)
    seq = relabel(laws, order)
    G = order2.Gate(laws); sets = [set(l) for l in laws]
    fast_ok = 0; first_fast_refusal = None
    for k in range(2, len(order) + 1):
        P = order[:k]; Ps = set(P); D = set().union(*(sets[i] for i in P))
        if any(G.implied(P, t) for t in range(len(laws)) if t not in Ps and sets[t] <= D):
            first_fast_refusal = k; break
        fast_ok += 1
    reg = {}
    stop = first_fast_refusal or len(order) + 1
    for k in range(1, len(order) + 1, every_registered):
        if k >= stop:
            break
        T = seq[:k]; V = max(max(t) for t in T) + 1
        reg[k] = tk.registered(V, T) if V <= 100 else bool(tk.Reader(V, T).read()['faithful'])
    return {'laws reached by the proposal (breadth-first)': len(order),
            'illegal births under the proposal': legal(seq, share),
            'prefixes passing the fast gate': fast_ok + 1, 'first prefix the fast gate refuses': first_fast_refusal,
            'prefixes checked with the registered gate (exact reader above 100 distinctions)': len(reg),
            'of which faithful': sum(reg.values()),
            'grown to the whole stage': first_fast_refusal is None and len(order) == len(laws)}, order


def run(name, h):
    t0 = time.time()
    T = PATTERNS[name]
    laws, n = controls.stage(T, h)
    out = {'pattern': name, 'height': h, 'laws': len(laws), 'distinctions': n}
    out['faithful'] = tk.registered(n, laws) if n <= 100 else bool(tk.Reader(n, laws).read()['faithful'])
    G = order2.Gate(laws)
    out['laws forced by the others'] = sum(G.implied([i for i in range(len(laws)) if i != t], t) for t in range(len(laws)))
    out['parts under shared pairs'] = parts(laws, 2)
    out['parts under shared distinctions'] = parts(laws, 1)
    if h <= 4:
        r = controls.readings(T, laws, h, n)
        out['top words'] = r['top words']; out['top bound'] = r['top bound']
        out['laws needed at the top'] = r['laws needed at the top']
        out['crossing triples bound'] = r['middle layers']
    pat, _ = controls.stage(T, 1)
    rp = controls.readings(T, pat, 1, 9)
    out['the pattern binds its top on free readings (crossings alone bind the next layer)'] = rp['top bound']
    out['strict (every crossing bound, crossings alone bind, every law needed at the top)'] = (
        h <= 4 and out['top bound'] and rp['top bound'] and out['laws needed at the top'] == len(laws)
        and all(m['bound'] == m['crossing triples'] for m in out['crossing triples bound']))
    every = 1 if h <= 3 else 50
    out['one held distinction'], order1 = grow(laws, n, 1, every)
    out['a held pair'], order2_ = grow(laws, n, 2, every)
    out['seconds'] = round(time.time() - t0, 1)
    return out, {'one-distinction order': order1, 'pair order': order2_}


if __name__ == '__main__':
    name, h = sys.argv[1], int(sys.argv[2])
    out, orders = run(name, h)
    print(json.dumps(out), flush=True)
    json.dump({**out, **orders}, open(HERE / f'out/onedist_{name}_h{h}.json', 'w'))
