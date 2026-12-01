"""carrier_kinds.py: the kinds of carrier found, up to renaming (bipartite incidence of laws and distinctions; the
three read blocks are not part of the kind).  Per form: the number of kinds, the commonest with counts and an example,
and which are the five-knot control G5, the six-knot C6 (the stock-take class) or a bare-chain segment.
OUTSIDE-TAKE-20261201-001."""
import sys, json, glob, collections
from pathlib import Path
import networkx as nx
from networkx.algorithms.isomorphism import GraphMatcher
sys.argv = sys.argv[:1]
import outside_take as OT
import pm, forbid as F
from chain_share import graph
HERE = Path(__file__).resolve().parent
starts = F.census()
G5 = ((1, 4, 7), (2, 5, 8), (0, 4, 8), (0, 5, 7), (0, 3, 6))
C6 = ((0, 3, 6), (1, 3, 6), (1, 4, 8), (1, 5, 7), (2, 4, 8), (2, 5, 7))
STOCK = ((0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 3, 7), (1, 4, 8), (2, 5, 6))
NAMED = {'G5': graph(G5), 'C6': graph(C6), 'stock-take': graph(STOCK)}
iso = lambda A, B: GraphMatcher(A, B, node_match=lambda a, b: a['t'] == b['t']).is_isomorphic()
out = {}
for form in ('MN', 'N1', 'MC', 'MO', 'M1'):
    law = pm.Law(**OT.FORMS[form])
    kinds = []      # [graph, count, starts, example, born]
    for fn in sorted(glob.glob(str(HERE / f'out/run/{form}_*.jsonl'))):
        for line in open(fn):
            r = json.loads(line)
            want = {x['round']: x for x in r['rounds'] if x.get('carrier list')}
            if not want: continue
            S = pm.from_stars(F.supports_of(starts[r['start']]))
            for t in range(1, max(want) + 1):
                pm.round_step(S, law)
                if t not in want: continue
                stage = tuple(tuple(S.places[u]) for u in S.knots())
                for cr in want[t]['carrier list']:
                    if not (cr['bound by N alone'] and cr['a birth in N']): continue
                    N = tuple(stage[j] for j in cr['needed laws']); G = graph(N)
                    h = nx.weisfeiler_lehman_graph_hash(G, node_attr='t')
                    for k in kinds:
                        if k[5] == h and iso(G, k[0]):
                            k[1] += 1; k[2].add(r['start']); k[4] += cr['born']; break
                    else:
                        kinds.append([G, 1, {r['start']}, {'start': r['start'], 'round': t, 'laws': N,
                                                           'blocks': cr['example blocks'], 'births': cr['births in N']},
                                      int(cr['born']), h])
    kinds.sort(key=lambda k: -len(k[2]))
    rows = []
    for G, n, st, ex, born, h in kinds:
        name = next((nm for nm, H in NAMED.items() if iso(G, H)), None)
        holders = collections.Counter(collections.Counter(x for k in ex['laws'] for x in k).values())
        rows.append({'laws': len(ex['laws']), 'occurrences': n, 'starts': len(st), 'born occurrences': born,
                     'named': name, 'holder profile': dict(sorted(holders.items())), 'example': ex})
    out[form] = {'kinds': len(rows), 'rows': rows}
    print(form, 'kinds', len(rows))
    for row in rows[:6]:
        print('   ', {k: row[k] for k in ('laws', 'occurrences', 'starts', 'born occurrences', 'named', 'holder profile')}, row['example']['laws'])
(HERE / 'out/carrier_kinds.json').write_text(json.dumps(out, indent=1, default=list))
