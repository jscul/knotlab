"""nextup.py: the strict height-3 layers grown here, as layers above for a third height.  STRICT-UP-20261203-001.
For each strict thinned height-3 layer: its units (crossings sharing two distinctions) and how many are private
(`private.privacy`); and whether the strict layers are different up to relabelling (Weisfeiler-Lehman hashes of the
coloured graph of distinctions, blocks at layers 2 and 1, groups, crossings of layers 2 and 1, and knots; different
hashes prove different classes).
Usage: nextup.py"""
import sys, json, glob, collections
from pathlib import Path
import networkx as nx
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
_argv = sys.argv[:]
import private as PR
sys.argv = _argv


def graph(K, K2, P):
    G = nx.Graph()
    for x in range(81):
        G.add_node(('d', x), c='d'); G.add_edge(('d', x), ('b2', x // 3))
    for b in range(27):
        G.add_node(('b2', b), c='b2'); G.add_edge(('b2', b), ('b1', b // 3))
    for b in range(9):
        G.add_node(('b1', b), c='b1'); G.add_edge(('b1', b), ('g', b // 3))
    for g in range(3):
        G.add_node(('g', g), c='g')
    for i, u in enumerate(K2):
        G.add_node(('c2', i), c='c2')
        for b in u:
            G.add_edge(('c2', i), ('b2', b))
    for i, u in enumerate(P):
        G.add_node(('c1', i), c='c1')
        for b in u:
            G.add_edge(('c1', i), ('b1', b))
    for i, t in enumerate(K):
        G.add_node(('k', i), c='k')
        for x in t:
            G.add_edge(('k', i), ('d', x))
    return G


if __name__ == '__main__':
    out = []; hashes = collections.defaultdict(list)
    for f in sorted(glob.glob(str(HERE / 'out' / 'h3_*.json'))):
        d = json.load(open(f))
        for r in d['rows']:
            if r['finished'] and r['thinned']['strict']:
                K = [tuple(k) for k in r['thinned list']]
                units, pr = PR.privacy(K)
                h = nx.weisfeiler_lehman_graph_hash(graph(K, [tuple(k) for k in d['layers']['2']], [tuple(k) for k in d['layers']['1']]), node_attr='c', iterations=4)
                hashes[h].append(f'{Path(f).name}#{r["run"]}')
                row = {'layer': f'{Path(f).name}#{r["run"]}', 'knots': len(K), 'units': len(units),
                       'unit sizes': sorted(len(u) for u in units), 'private units': sum(pr)}
                out.append(row); print(row, flush=True)
    print('strict height-3 layers', len(out), 'distinct hashes', len(hashes))
    (HERE / 'out' / 'nextup.json').write_text(json.dumps({'layers': out, 'hash classes': list(hashes.values())}, indent=1))
