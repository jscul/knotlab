"""Control for the counting protocol. Run at the repository root."""
import argparse
import itertools
import json
import os
import subprocess
import sys

A = [(1, 2), (7, 11)]
B = [(1, 7), (2, 11)]


def physical(writes):
    knots = [tuple(range(1, 7))]
    for i, pair in enumerate([(5, 6)] + writes):
        knots.append((*pair, *range(7 + 4*i, 11 + 4*i)))
    return knots


def masks(xs):
    return sum(1 << (i-1) for i in xs)


def count(knots):
    """One vote for each full physical assignment, keyed by visible word."""
    names = list(range(1, max(max(k) for k in knots) + 1))
    visible = [x for x in names if sum(x in k for k in knots) == 1]
    bits = [masks(k) for k in knots]
    n = 1 << len(visible)
    hist = [0] * n
    for a in range(1 << len(names)):
        if all((a & k).bit_count() not in (2, 4) for k in bits):
            b = sum(((a >> (x-1)) & 1) << i for i, x in enumerate(visible))
            hist[b] += 1
    zeros = {i for i, c in enumerate(hist) if not c}
    assert zeros and all(w ^ (1 << i) not in zeros for w in zeros for i in range(len(visible)))
    pairs = [(x, y) for (i, x), (j, y) in itertools.combinations(enumerate(visible), 2)
             if any(w ^ (1 << i) ^ (1 << j) in zeros for w in zeros)]
    return visible, hist, pairs


def canonical(knots, vis, hist):
    names = sorted(set().union(*knots))
    def label(i):
        return 'v' + str(i)
    lines = []
    for knot in knots:
        for b in itertools.product((0, 1), repeat=6):
            if sum(b) in (2, 4):
                lines.append(' '.join(('~' if v else '')+label(i) for i,v in zip(knot,b)))
    cmd = [sys.executable, '-B', '-m', 'knotlab', 'check', '--cnf', ';'.join(lines),
           '--loops', *map(label, vis[:-1]), '--contact', label(vis[-1]),
           '--witnesses', *map(label, sorted(set(names)-set(vis))), '--json']
    result = json.loads(subprocess.check_output(cmd, env={**os.environ, 'PYTHONPATH':'tools'}))
    observed = {format(i, '0%db' % len(vis))[::-1] for i, c in enumerate(hist) if c}
    assert result['is_knot'] and set(result['allowed']) == observed
    return {k:result[k] for k in ('binding', 'coexistence', 'loss_on_erasure','minimum_width','erasure','is_knot')}


def check(writes, pilot):
    knots = physical(writes)
    if pilot:
        knots = knots[:3]
    rows=[]
    for i in range(1,len(knots)+1):
        vis,hist,pairs = count(knots[:i])
        if i < len(knots):
            assert knots[i][:2] in pairs
        rows.append({'names':vis, 'allowed':sum(bool(c) for c in hist),
                     'full_assignments':sum(hist), 'offers':len(pairs)})
    rows[-1]['knotlab'] = canonical(knots,vis,hist)
    return rows,vis,hist,pairs


def main(pilot):
    a,x,f,p = check(A,pilot)
    b,y,g,q = check(B,pilot)
    out = {'A': a, 'B': b}
    if not pilot:
        assert x == y and p == q and [bool(n) for n in f] == [bool(n) for n in g]
        assert f != g
        unequal = [w for w in range(len(f)) if f[w] != g[w]]
        example = sum(1 << x.index(i) for i in (8,9,15,16))
        out.update(different_counts=len(unequal), fixed_ones=[8,9,15,16],
                   completions=[f[example],g[example]], equal_support=True, equal_offers=True)
    print(json.dumps(out,indent=2))


if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--pilot',action='store_true')
    main(parser.parse_args().pilot)
