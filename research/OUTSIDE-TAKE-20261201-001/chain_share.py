"""chain_share.py: of the carriers found (bound by their needed laws alone, a birth among them), how many are, up to
renaming, a contiguous segment of the bare chain (f_{t-1}, f_{t-3}, f_t), the pattern the newest choice settles into on
a lone chain of one-parent births (the advisor's)?  Reads the stored carrier lists (at most 20 per stage) and re-grows
nothing: each carrier's laws are rebuilt from the stage's growth by rerunning the start.  OUTSIDE-TAKE-20261201-001."""
import sys, json, glob, collections
from pathlib import Path
import networkx as nx
from networkx.algorithms.isomorphism import GraphMatcher
sys.argv = sys.argv[:1]
import outside_take as OT
import pm, forbid as F
HERE = Path(__file__).resolve().parent
starts = F.census()

def graph(laws):
    G = nx.Graph()
    for j, k in enumerate(laws):
        G.add_node(('k', j), t='k')
        for x in k:
            G.add_node(('d', x), t='d'); G.add_edge(('k', j), ('d', x))
    return G

def is_chain(laws):
    n = len(laws); C = graph([(t - 1, t - 3, t) for t in range(3, 3 + n)])
    G = graph(laws)
    return G.number_of_nodes() == C.number_of_nodes() and GraphMatcher(G, C, node_match=lambda a, b: a['t'] == b['t']).is_isomorphic()

out = {}
for form in ('MN', 'N1', 'MC', 'MO', 'M1'):
    law = pm.Law(**OT.FORMS[form])
    c = collections.Counter(); sizes = collections.Counter()
    for fn in sorted(glob.glob(str(HERE / f'out/run/{form}_*.jsonl'))):
        for line in open(fn):
            r = json.loads(line)
            want = {x['round']: x for x in r['rounds'] if x.get('carrier list')}
            if not want: continue
            S = pm.from_stars(F.supports_of(starts[r['start']]))
            for t in range(1, max(want) + 1):
                pm.round_step(S, law)
                if t in want:
                    stage = tuple(tuple(S.places[u]) for u in S.knots())
                    for cr in want[t]['carrier list']:
                        if not (cr['bound by N alone'] and cr['a birth in N']): continue
                        N = [stage[j] for j in cr['needed laws']]
                        ch = is_chain(N)
                        c['carriers'] += 1; c['chain segment'] += ch; c['born'] += cr['born']
                        c['born chain segment'] += ch and cr['born']; sizes[len(N)] += 1
    out[form] = dict(c) | {'sizes': dict(sorted(sizes.items()))}
    print(form, out[form], flush=True)
(HERE / 'out/chain_share.json').write_text(json.dumps(out, indent=1))
