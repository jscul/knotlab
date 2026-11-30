"""strict_closed.py OUT.json: strict block majorities bound by not-all-equal on closed stages.  STRICT-CLOSED-20261130-001.

A strict bound triple (ONE-RULE's strict_blocks.py) is three blocks of three distinctions, pairwise disjoint, none holding
two places of one knot, whose majorities take exactly the six not-all-equal words, none read at a single knot.
  S1  the stock-take's six-knot closed system: its strict bound triples, with the laws each needs
  S2  every connected closed system of six three-place knots with every distinction held by exactly two knots (a
      connected three-regular graph on six points, parallel links allowed, no loops, read the other way round: knots are
      points, distinctions links), each class once: which carry a strict bound triple with every law needed
  S3  the stages closed by growth under the two rival laws (CLOSED-BY-CUTS-20261127-001: 171 census starts under each,
      regrown from their starts): strict bound triples, and whether a birth's law is needed
  S4  the advisor's ingredient: the one-pair class less a knot off the pair, (0,1,2) (0,1,3) (3,6,7) (4,6,8) (5,7,8),
      with the missing knot (2,4,5) given as a birth (a built control, n_start = 5), and the same start grown up to six
      rounds under ordinary growth and each rival law: whether growth closes it, and strict bound triples on what it makes"""
import sys, json, itertools, collections
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'ONE-RULE-20261130-001'))
import strict_blocks as SB
import networkx as nx
RB = SB.RB; F = RB.forbid


def hits(sup, n_start):
    r = SB.bound_triples(sup, 'maj', n_start=n_start)
    full = [t for t in r['bound triples'] if len(t['laws needed']) == len(sup)]
    return {'distinctions': r['distinctions'], 'strict bound triples': len(r['bound triples']),
            'with every law needed': len(full), 'with a birth needed': sum(1 for t in r['bound triples'] if t.get('a birth needed')),
            'examples': r['bound triples'][:2]}


def cubic_multigraphs(n=6):
    """connected 3-regular loopless multigraphs on n points, up to isomorphism (brute force over edge multisets)"""
    pairs = list(itertools.combinations(range(n), 2)); out = []
    def rec(deg, i, edges):
        if i == len(pairs):
            if all(d == 3 for d in deg): yield list(edges)
            return
        a, b = pairs[i]
        for m in range(0, 3):
            if deg[a] + m > 3 or deg[b] + m > 3: break
            deg[a] += m; deg[b] += m; edges.extend([(a, b)] * m)
            yield from rec(deg, i + 1, edges)
            del edges[len(edges) - m:]; deg[a] -= m; deg[b] -= m
    for E in rec([0] * n, 0, []):
        g = nx.MultiGraph(); g.add_nodes_from(range(n)); g.add_edges_from(E)
        if not nx.is_connected(g): continue
        if any(nx.is_isomorphic(g, h) for h in out): continue
        out.append(g)
    return out


def system(g):
    lab = {}; k = 0
    for u, w, key in g.edges(keys=True): lab[(min(u, w), max(u, w), key)] = k; k += 1
    return tuple(tuple(sorted(lab[(min(u, w), max(u, w), key)] for u, w, key in g.edges(v, keys=True))) for v in sorted(g.nodes()))


if __name__ == '__main__':
    out = {}
    a, b, c = [0, 1, 2], [3, 4, 5], [6, 7, 8]
    S6 = ((a[0], b[0], c[0]), (a[1], b[1], c[1]), (a[2], b[2], c[2]), (a[0], b[0], c[1]), (a[1], b[1], c[2]), (a[2], b[2], c[0]))
    out['S1 stock-take system'] = hits(S6, 6)
    G = cubic_multigraphs(6)
    rows = []
    for g in G:
        h = hits(system(g), 6); rows.append({'links': sorted(map(list, g.edges())), 'parallel pairs': sum(1 for u, v in set(g.edges()) if g.number_of_edges(u, v) > 1), **h})
    out['S2 closed six-knot classes'] = {'classes': len(G), 'with a strict bound triple': sum(1 for r in rows if r['strict bound triples']),
                                         'with every law needed': sum(1 for r in rows if r['with every law needed']), 'rows': rows}
    starts = F.census(); s3 = {}
    for arm in ('one_fewer', 'arity_floor'):
        recs = [json.loads(l) for f in sorted((HERE.parent / 'CLOSED-BY-CUTS-20261127-001' / 'out').glob(arm + '_*.jsonl')) for l in open(f)]
        recs = [r for r in recs if 'start' in r]; c = collections.Counter(); ex = []
        for r in recs:
            i = int(r['start'].split()[1]); S = F.supports_of(starts[i]); st = S
            for _ in range(r['closed after round']):
                st, status, births = F.grown(st, 'nae', arm)
            assert sum(1 for v in F.holders(st).values() if len(v) == 1) == 0, 'not closed'
            c['closed stages'] += 1
            if len({x for k in st for x in k}) < 9: c['fewer than nine distinctions'] += 1; continue
            h = hits(st, len(S)); c['read'] += 1; c['with a strict bound triple'] += h['strict bound triples'] > 0
            c['with a birth needed'] += h['with a birth needed'] > 0
            if h['strict bound triples'] and len(ex) < 3: ex.append({'start': r['start'], 'stage': [list(k) for k in st], **h})
        s3[arm] = {**dict(c), 'examples': ex}
    out['S3 stages closed by the rival laws'] = s3
    S5 = ((0, 1, 2), (0, 1, 3), (3, 6, 7), (4, 6, 8), (5, 7, 8)); s4 = {'built, (2,4,5) as a birth': hits(S5 + ((2, 4, 5),), 5)}
    for arm in ('ordinary', 'one_fewer', 'arity_floor'):
        st = S5; rows = []
        for t in range(1, 7):
            nxt, status, births = F.grown(st, 'nae', arm)
            if status != 'funded': rows.append({'stopped': status, 'after round': t - 1}); break
            st = nxt; loose = sum(1 for v in F.holders(st).values() if len(v) == 1)
            row = {'round': t, 'knots': len(st), 'loose': loose, 'births': [list(b['inputs']) + ['fresh %d' % len(b['fresh'])] for b in births]}
            if len({x for k in st for x in k}) <= 22: row.update({k: v for k, v in hits(st, len(S5)).items() if k != 'examples'})
            rows.append(row)
        s4[arm] = rows
    out['S4 the ingredient'] = s4
    json.dump(out, open(sys.argv[1], 'w'), indent=1, default=list)
    print(json.dumps({'S1': {k: v for k, v in out['S1 stock-take system'].items() if k != 'examples'},
                      'S2': {k: v for k, v in out['S2 closed six-knot classes'].items() if k != 'rows'},
                      'S3': {a: {k: v for k, v in d.items() if k != 'examples'} for a, d in s3.items()},
                      'S4': out['S4 the ingredient']}, indent=1, default=list))
