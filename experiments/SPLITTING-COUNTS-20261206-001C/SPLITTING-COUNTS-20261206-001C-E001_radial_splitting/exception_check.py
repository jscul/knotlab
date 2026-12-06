"""Replay all 32 conditioned draws for the two reported grown exceptions."""

from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
from multiprocessing import get_context
from time import perf_counter

from patterns import ART, binding, load_patterns
from summarize import audit_null, bfs, input_rows, neighbors, verify_comparison, verify_cut


CASES = {'ordinary_named_3_parity_accumulated': (36, 9), 'cubic_28': (2471, 8)}
FRAMES = {}


def check(item):
    name, rep = item
    p, row, graph, cut, depth = FRAMES[name]
    assert audit_null(p, row, graph, row['sphere_branch_receipts'][rep], True, [cut], depth) == 1
    return name, rep, cut['root_spheres'][rep]['gap']


def main():
    started = perf_counter()
    archive = ART / 'receipts.jsonl.gz'
    rows = {x['key']: x for x in input_rows(archive)}
    for p in load_patterns(CASES):
        center, r = CASES[p.key]
        row = next(x for x in rows[p.key]['roots'] if x['root'] == center)
        cut = next(a for a in row['annuli'] if a['r'] == r)
        assert cut['assessment'] == 'exception' and cut['sphere_envelope']['observed'] == 32
        graph = neighbors(p)
        depth = bfs(graph, {center})
        verify_cut(graph, depth, cut)
        verify_comparison(cut)
        FRAMES[p.key] = p, row, graph, cut, depth
    verified = {name: [] for name in CASES}
    with ProcessPoolExecutor(max_workers=4, mp_context=get_context('fork')) as pool:
        for name, rep, gap in pool.map(check, [(name, rep) for rep in range(32) for name in CASES]):
            assert rep == len(verified[name])
            verified[name].append(gap)
    output = {}
    for name, (_, row, _, cut, _) in FRAMES.items():
        assert verified[name] == cut['sphere_envelope']['branch_gaps']
        output[name] = {k: cut[k] for k in ('r', 'width', 'min_sphere', 'gap', 'assessment')}
        output[name].update({'physical_root_name':row['physical_root_name'],
                             'all_root_sphere_gaps_verified':verified[name],
                             'bound_q95':cut['sphere_envelope']['upper_q95'],
                             'bound_maximum':cut['sphere_envelope']['maximum'],
                             'global_observed':cut['unconditional_envelope']['observed']})
    result = {'receipts': binding(archive), 'exact_checks':64, 'results':output, 'wall_seconds':perf_counter()-started}
    path = ART / 'exceptions_independent.json'
    path.write_text(json.dumps(result,indent=2)+'\n')
    print(path.relative_to(ART.parents[2]), sha256(path.read_bytes()).hexdigest())


if __name__ == '__main__':
    main()
