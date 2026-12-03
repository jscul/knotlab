"""iso.py: are the finished layers different up to relabelling?  CHECK-ABOVE-20261203-001.

Two height-2 layers are the same up to relabelling when one is carried to the other by exchanging members inside blocks,
relabelling blocks so that groups and P6's crossings go to groups and crossings, and relabelling groups.  Read exactly
as an isomorphism of coloured graphs (distinctions, blocks, groups, crossings and knots as vertices; membership as
edges): Weisfeiler-Lehman hashes first, then `networkx.is_isomorphic` within each hash.
Usage: iso.py FILE.json [FILE.json ...]   (the thinned strict layers of every finished run)"""
import sys, json, collections
from pathlib import Path
import networkx as nx
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
_argv = sys.argv[:]
import above as A
sys.argv = _argv


def graph(K):
    G = nx.Graph()
    for x in range(27):
        G.add_node(('d', x), c='d'); G.add_node(('b', x // 3), c='b'); G.add_edge(('d', x), ('b', x // 3))
    for b in range(9):
        G.add_node(('g', b // 3), c='g'); G.add_edge(('b', b), ('g', b // 3))
    for i, u in enumerate(A.P6):
        G.add_node(('c', i), c='c')
        for b in u:
            G.add_edge(('c', i), ('b', b))
    for i, t in enumerate(K):
        G.add_node(('k', i), c='k')
        for x in t:
            G.add_edge(('k', i), ('d', x))
    return G


def classes(stages):
    """stages: {name: knots}; returns a list of classes (lists of names)"""
    by = collections.defaultdict(list)
    for name, K in stages.items():
        g = graph(K); by[nx.weisfeiler_lehman_graph_hash(g, node_attr='c', iterations=4)].append((name, g))
    out = []
    nm = lambda a, b: a['c'] == b['c']
    for h, items in by.items():
        reps = []
        for name, g in items:
            for rep in reps:
                if nx.is_isomorphic(rep[1], g, node_match=nm):
                    rep[2].append(name); break
            else:
                reps.append((name, g, [name]))
        out += [r[2] for r in reps]
    return out


if __name__ == '__main__':
    stages = {}
    for f in sys.argv[1:]:
        for r in json.load(open(f))['rows']:
            if r['stop'] in ('finished', 'bound') and r.get('thinned', {}).get('strict'):
                stages[f'{Path(f).stem}#{r["run"]}'] = [tuple(k) for k in r['thinned list']]
    cl = classes(stages)
    sizes = collections.Counter(len(stages[c[0]]) for c in cl)
    print(len(stages), 'strict layers;', len(cl), 'classes up to relabelling; class sizes',
          sorted(len(c) for c in cl)[-5:], '; knots per class', dict(sorted(sizes.items())))
    (HERE / 'out' / 'iso.json').write_text(json.dumps({'layers': len(stages), 'classes': cl}, indent=1))
