"""Cross-check physical fields with the independent generator and the SciPy reader."""
import gzip
from itertools import combinations, product
import json
from pathlib import Path
from time import perf_counter
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
from measure import HERE, INPUT
from logical import first_prefix, metriclib


def read(path):
    return json.loads(gzip.decompress(path.read_bytes()))


def physical_check():
    checks = json.loads((INPUT.parent/'run.json').read_bytes())['panel']
    total = 0
    for g in checks:
        tape = read(HERE/'receipts'/f"tape_{g['seed_id']:02d}.json.gz")
        for h in g['checks']:
            u = tape['sizes'][str(h['knots'])]['structural']
            assert (u['knots'],u['names'],u['coheld_pairs'],u['singly_held_pairs'],u['selvage_names']) == (
                h['knots'],h['names'],h['pairs'],h['selvage_pairs'],h['selvage_pairs'])
            assert u['incident_knots_off_selvage'] == h['closed_degrees']
            assert h['three_coloring_verified'] and h['every_three_clique_written_verified']
            total += 1
    return total


def step_check():
    source = read(INPUT/'seed_00.json.gz')
    row = read(HERE/'receipts'/'tape_00.json.gz')['sizes']['65536']
    roots = row['steps']['roots']
    ids = [int(k) for k in roots]
    n = row['structural']['names']
    t = np.array(source['knots'],dtype=np.int32)
    a = np.concatenate((t[:,0],t[:,0],t[:,1]))
    b = np.concatenate((t[:,1],t[:,2],t[:,2]))
    graph = csr_matrix((np.ones(len(a),dtype=np.int8),(a,b)),shape=(n,n))
    singles = graph.tocoo()
    selvage = np.unique(np.concatenate((singles.row[singles.data==1], singles.col[singles.data==1])))
    depth = dijkstra(graph, indices=selvage, directed=False, unweighted=True, min_only=True)
    all_steps = dijkstra(graph, indices=ids, directed=False, unweighted=True)
    seed = []
    for v,d in zip(ids,all_steps):
        assert np.all(np.isfinite(d))
        assert np.bincount(d.astype(np.int32)).tolist() == roots[str(v)]['shells']
        cumulative = np.bincount(d.astype(np.int32),minlength=65).cumsum()[:65].tolist()
        assert cumulative == roots[str(v)]['balls']
        assert depth[v] == roots[str(v)]['boundary_steps']
        if v<3:seed.append(d)
    seed_min = np.min(seed,axis=0)
    assert np.bincount(seed_min.astype(np.int32)).tolist() == row['steps']['seed_union']['shells']
    true_depth = np.bincount(depth.astype(np.int32)).tolist()
    assert true_depth == [row['steps']['depth_to_selvage_hist'][str(i)] for i in range(len(true_depth))]
    return {'seed_id':0,'size':len(t),'distinct_roots_checked':len(ids),'names':n,'all_shells_match':True,
            'all_selvage_depths_match':True,'seed_union_shells_match':True}


def exact_examples():
    result = {}
    for tid,n,pair,focus in ((2,8,(5,6),(0,3,5,6)),(6,10,(8,9),None)):
        t = read(INPUT/f'seed_{tid:02d}.json.gz')['knots']
        rows = first_prefix(t,n)
        panel = read(HERE/'receipts'/f'tape_{tid:02d}.json.gz')['small_complete_rosters'][str(n)]
        free = panel['minimal_supports']
        states = metriclib.states(n,[(metriclib.NAE,t) for t in rows])
        i,j = pair
        holding = [s for s in free if i in s and j in s]
        item = {'tape':tid,'knots':rows,'names':n,'pair':pair,'allowed_states':len(states),
                'all_minimal_supports_holding_pair':holding,'step_separation':3,
                'bond_distance':min((len(s)-1 for s in holding),default=None)}
        adjacency = [{w for t in rows if v in t for w in t if w!=v} for v in range(n)]
        reached = {i}
        for r in range(1,4):
            reached |= {w for v in reached for w in adjacency[v]}
            assert (j in reached)==(r==3)
        if focus:
            project = lambda ids: {tuple((int(s)>>v)&1 for v in ids) for s in states}
            item['four_names'] = focus
            item['forbidden_words'] = sorted(set(product((0,1),repeat=4))-project(focus))
            item['three_place_projection_sizes'] = [len(project(t)) for t in combinations(focus,3)]
        result['shorter_than_steps_plus_one' if focus else 'no_common_bond'] = item
    return result


if __name__ == '__main__':
    start = perf_counter()
    result = {'generation_reconstructions_matched':physical_check(),'independent_SciPy_full_bfs':step_check(),
              'small_literal_examples':exact_examples()}
    result['seconds'] = perf_counter()-start
    (HERE/'checks.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result['generation_reconstructions_matched'],result['independent_SciPy_full_bfs'],round(result['seconds'],3))
