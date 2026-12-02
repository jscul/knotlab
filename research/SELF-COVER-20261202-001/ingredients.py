"""ingredients.py: the self-cover rule with one ingredient removed or changed, over seeds, with every prefix read and
each final stage compared with the cover pattern's tower up to renaming.  SELF-COVER-20261202-001.

For each run: the rounds completed with every read prefix faithful, the first refusal, whether the final stage equals
R^r by the written names and up to renaming (an isomorphism of the incidence graph of distinctions and knots,
networkx), a class key for the stage (Weisfeiler-Lehman hash of that graph), and the readings of the last round (strict
or not) along the written blocks.
Usage: ingredients.py VARIANT[+skip] ROUNDS FIRST_SEED SEEDS CHECK RECIPE"""
import sys, json, time, io, contextlib
from pathlib import Path
import networkx as nx
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
_argv = sys.argv[:]
import selfcover as SC
import controls
sys.argv = _argv


def graph(knots):
    G = nx.Graph()
    for i, k in enumerate(knots):
        G.add_node(('k', i), t='k')
        for x in k:
            G.add_node(('d', x), t='d'); G.add_edge(('k', i), ('d', x))
    return G


def iso_to_power(knots, recipe, r):
    laws, n = controls.stage(SC.RECIPES[recipe], r)
    if len(laws) != len(knots):
        return False
    return nx.is_isomorphic(graph(knots), graph(laws), node_match=lambda a, b: a['t'] == b['t'])


if __name__ == '__main__':
    variant, rounds, first, seeds, check, recipe = (sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]),
                                                    int(sys.argv[5]), sys.argv[6])
    if variant.endswith('+skip'):
        variant = variant[:-5]; SC.SKIP = True
    t0 = time.time(); rows = []
    for sd in range(first, first + seeds):
        with contextlib.redirect_stdout(io.StringIO()):
            W, rr = SC.grow(recipe, variant, rounds, sd, check)
        last = rr[-1]
        done = len(rr) == rounds and last['round stage faithful']
        rd = SC.readings(W, rounds) if done and rounds <= 3 else None
        G = graph(W.knots)
        rows.append({'seed': sd, 'rounds completed faithful': sum(r['round stage faithful'] for r in rr),
                     'first refusal': next(((r['round'], r['first refusal']) for r in rr if r['first refusal']), None),
                     'refused and skipped': sum(r.get('refused and skipped', 0) for r in rr),
                     'knots': last['knots'], 'equals R^r by name': last['equals R^r under the record'],
                     # a renaming test of the incidence graph is fast at round 2 and does not finish at round 3 on
                     # these symmetric stages, so it is run only up to round 2
                     'isomorphic to R^r': (iso_to_power(W.knots, recipe, len(rr)) if done else False) if rounds <= 2 else None,
                     'class key': nx.weisfeiler_lehman_graph_hash(G, node_attr='t', iterations=4),
                     'strict': None if rd is None else rd['strict'],
                     'laws needed at the top': None if rd is None else rd['laws needed at the top']})
    keys = {}
    for r in rows:
        if r['rounds completed faithful'] == rounds:
            keys[r['class key']] = keys.get(r['class key'], 0) + 1
    out = {'variant': variant + ('+skip' if SC.SKIP else ''), 'recipe': recipe, 'rounds': rounds, 'seeds': seeds, 'check every': check,
           'reached the last round with every read prefix faithful': sum(r['rounds completed faithful'] == rounds for r in rows),
           'equal to R^r by name': sum(bool(r['equals R^r by name']) for r in rows),
           'isomorphic to R^r': (sum(bool(r['isomorphic to R^r']) for r in rows) if rounds <= 2 else 'not run at round 3'),
           'strict at the last round': sum(bool(r['strict']) for r in rows),
           'classes among the faithful (hash)': len(keys), 'class sizes': sorted(keys.values(), reverse=True),
           'seconds': round(time.time() - t0, 1)}
    print(json.dumps(out, indent=1))
    tag = f"{out['variant'].replace('/', '+')}_{recipe}_r{rounds}_s{first}-{first + seeds - 1}_c{check}"
    json.dump({**out, 'runs': rows}, open(HERE / f'out/ingredients_{tag}.json', 'w'), indent=1)
