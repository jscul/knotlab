"""motif.py: the laws that carry the sign at its first round (round 8) on each sign start: the union of the needed laws
of every triple in a sign pair.  Are these sub-stages the same up to renaming across starts?  Exploration before the
direction-1 design.  ONE-BLOCK-20261201-001."""
import sys, gzip, json, glob, itertools, collections
from pathlib import Path
import networkx as nx
from networkx.algorithms.isomorphism import GraphMatcher
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import wide_reader as RD
def graph(laws):
    G = nx.Graph()
    for j, k in enumerate(laws):
        G.add_node(('k', j), t='k')
        for x in k: G.add_node(('d', x), t='d'); G.add_edge(('k', j), ('d', x))
    return G
stages = {}
for l in gzip.open(HERE / 'out/later_stages.jsonl.gz', 'rt'):
    d = json.loads(l); stages[(d['form'], d['start'], d['round'])] = d
kinds = []; out = {}
for i in json.load(open(HERE / 'out/sign_starts.json')):
    key = ('MN', i, 8)
    if key not in stages: continue
    d = stages[key]; st = tuple(tuple(sorted(k)) for k in d['stage'])
    r = RD.read_stage(st, d['n_start'])
    H = [(tuple(sorted(tuple(b) for b in h['blocks'])), h['needed']) for h in r['hits']]
    U = set(); pairs = 0; X = set()
    for (t1, n1), (t2, n2) in itertools.combinations(H, 2):
        c = set(t1) & set(t2)
        if len(c) == 1:
            x = next(iter(c))
            if not (set().union(*[b for b in t1 if b != x]) & set().union(*[b for b in t2 if b != x])):
                U |= set(n1) | set(n2); pairs += 1; X.add(x)
    sub = tuple(st[j] for j in sorted(U)); G = graph(sub)
    kid = next((n for n, K in enumerate(kinds) if GraphMatcher(G, K, node_match=lambda a, b: a['t'] == b['t']).is_isomorphic()), None)
    if kid is None: kinds.append(G); kid = len(kinds) - 1
    hold = collections.Counter(x for k in sub for x in k)
    out[i] = {'pairs': pairs, 'shared blocks': sorted(X), 'laws carrying the sign': len(sub), 'kind': kid,
              'born laws': sum(1 for j in U if j >= d['n_start']), 'holder profile': dict(sorted(collections.Counter(hold.values()).items())),
              'laws': sub}
    print(i, {k: out[i][k] for k in ('pairs', 'laws carrying the sign', 'born laws', 'kind', 'holder profile', 'shared blocks')}, flush=True)
(HERE / 'out/motif.json').write_text(json.dumps(out, indent=1, default=list))
print(out[min(out)]['laws'])
