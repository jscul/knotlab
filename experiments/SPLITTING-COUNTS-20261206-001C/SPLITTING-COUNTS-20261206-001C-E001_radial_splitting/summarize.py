"""Verify per-view receipts and summarize the registered comparisons."""

import argparse
from collections import Counter, deque
import gzip
from hashlib import sha256
import io
import json
from math import ceil
from pathlib import Path
from random import Random

from patterns import ART, ROOT, binding, canonical_bytes, load_patterns, null_seed, planned_roots
from radial import switch


def neighbors(pattern, rows=None):
    result = [set() for _ in pattern.names]
    for law in pattern.knots if rows is None else rows:
        same = set(law)
        for name in law:
            result[name].update(same - {name})
    return result


def bfs(graph, starting, removed=frozenset()):
    depth = {root: 0 for root in starting}
    queue = deque(starting)
    while queue:
        v = queue.popleft()
        for w in graph[v] - removed - depth.keys():
            depth[w] = depth[v] + 1
            queue.append(w)
    return depth


def verify_cut(graph, depth, record):
    r = record['r']
    left = {v for v, d in depth.items() if d <= r}
    right = {v for v, d in depth.items() if d >= 2 * r}
    witness = set(record['witness'])
    lo = min(sum(d == k for d in depth.values()) for k in range(r + 1, 2 * r))
    assert record['min_sphere'] == lo and lo - record['width'] == record['gap']
    assert len(witness) == len(record['paths']) == record['width']
    assert all(r < depth[v] < 2 * r for v in witness)
    assert not (right & bfs(graph, left, witness).keys())
    used = set()
    for path in record['paths']:
        hidden = set(path[1:-1])
        assert path[0] in left and path[-1] in right
        assert len(hidden) == len(path) - 2 and used.isdisjoint(hidden)
        assert all(r < depth[v] < 2 * r for v in hidden)
        assert all(b in graph[a] for a, b in zip(path, path[1:]))
        used.update(hidden)


def verify_comparison(a):
    admitted = []
    for treatment, report in [('unconditional', 'unconditional_envelope'), ('root_spheres', 'sphere_envelope')]:
        rows = a[treatment]
        assert [r['branch'] for r in rows] == list(range(32))
        gaps = [r.get('gap') for r in rows]
        ordered = sorted(x for x in gaps if x is not None)
        q = ordered[ceil(0.95 * len(ordered)) - 1] if ordered else None
        env = a[report]
        assert gaps == env['branch_gaps'] and len(ordered) == env['observed'] and env['upper_q95'] == q
        assert env['distinct_gaps'] == len(set(ordered))
        if len(ordered) < 24:
            assert env['status'] == 'insufficient' and env['includes'] is None
        elif len(set(ordered)) < 2:
            assert env['status'] == 'degenerate' and env['includes'] is None
        else:
            comparison = a['gap'] <= q
            assert env['status'] == 'informative' and comparison == env['includes']
            admitted.append(comparison)
    if a['gap'] == 0:
        assert a['assessment'] == 'exact_equality'
    elif not admitted:
        assert a['assessment'] == 'unresolved'
    elif all(admitted):
        assert a['assessment'] == 'within'
    elif not any(admitted):
        assert a['assessment'] == 'exception'
    else:
        assert a['assessment'] == 'exchange_rule_dependent'


def independent_width(graph, base_names, source, target):
    """A separate split-network implementation for a fixed audit sample."""
    import networkx as nx

    if any(graph[v] & target for v in source):
        return None
    possible = set(base_names) - source - target
    infinity = len(possible) + 1
    net = nx.DiGraph()
    net.add_nodes_from(['s', 't'])
    for v in possible:
        net.add_edge((v, 0), (v, 1), capacity=1)
        for w in graph[v] & possible:
            net.add_edge((v, 1), (w, 0), capacity=infinity)
        if graph[v] & source:
            net.add_edge('s', (v, 0), capacity=infinity)
        if graph[v] & target:
            net.add_edge((v, 1), 't', capacity=infinity)
    return nx.maximum_flow_value(net, 's', 't', flow_func=nx.algorithms.flow.shortest_augmenting_path)


def audit_null(pattern, row, graph, branch, conditional, cmp_rows, depth):
    mode = 'root_spheres' if conditional else 'unconditional'
    seed = null_seed(pattern, mode, branch['branch'], row['root'] if conditional else None)
    raw, counters = switch(pattern.knots, 2 * pattern.m, Random(seed),
                           depth=[depth.get(v, -1) for v in range(pattern.n)] if conditional else None)
    for k, v in counters.items():
        assert branch[k] == v
    assert branch['seed'] == f'{seed:064x}'
    assert branch['roster_sha256'] == sha256(canonical_bytes(sorted(tuple(sorted(r)) for r in raw))).hexdigest()
    assert Counter(v for row_ in raw for v in row_) == Counter(dict(enumerate(pattern.degree)))
    assert [len(r) for r in raw] == [len(r) for r in pattern.knots]
    assert len({frozenset(r) for r in raw}) == pattern.m
    switched = neighbors(pattern, raw)
    rd = bfs(switched, {row['root']})
    if conditional:
        assert rd == depth
    checked = 0
    for record in cmp_rows:
        r = record['r']
        result = record[mode][branch['branch']]
        observed = max(rd.values()) >= max(10, 2 * r)
        agenda = rd if observed else depth
        if not observed:
            assert not conditional and result['status'] != 'observed'
            result = result['fixed_terms']
        source = {v for v, d in agenda.items() if d <= r}
        target = {v for v, d in agenda.items() if d >= 2 * r}
        cut = independent_width(switched, agenda if observed else range(len(graph)), source, target)
        assert cut == result['width']
        if observed:
            mn = min(sum(d == k for d in rd.values()) for k in range(r + 1, 2 * r))
            assert (result['min_sphere'], result['gap']) == (mn, mn - cut)
        checked += 1
    return checked


def handoff_group(row):
    cohort = row['metadata']['cohort']
    if cohort.startswith('ordinary-') and not cohort.endswith('-founder'):
        return 'ordinary after real growth' if row['metadata']['complete_archived_rounds'] else 'ordinary without accepted growth'
    if cohort.startswith('ordinary-'):
        return 'ordinary founder alone'
    return {
        'held-pair-growth': 'grown held-pair', 'group-growth-raw': 'grown height-three raw',
        'group-growth-thinned': 'grown height-three thinned', 'deterministic-native-growth': 'cubic law',
        'reached-update-law-reading': 'reached band update',
    }.get(cohort, 'supplied control')


def totals(rows):
    roots = [root for row in rows for root in row['roots']]
    annuli = [a for root in roots for a in root['annuli']]
    counts = Counter(a['assessment'] for a in annuli)
    reached = Counter(x['status'] for a in annuli for x in a['unconditional'])
    stats = {'views': len(rows), 'views_present': sum(bool(row['names']) for row in rows),
             'views_with_eligible_root': sum(bool(row['components_with_enrolled_root']) for row in rows),
             'roots': len(roots), 'enrolled_roots': sum(r['enrolled'] for r in roots),
             'roots_with_ten_usable_annuli': sum(r['ten_usable_annuli'] for r in roots),
             'annuli': len(annuli), 'assessments': dict(counts),
             'observed_gap_range': [min(a['gap'] for a in annuli), max(a['gap'] for a in annuli)] if annuli else None,
             'actual_gaps': dict(sorted(Counter(a['gap'] for a in annuli).items())),
             'unconditional_radial_reach': dict(reached), 'fixed_terminal_fallback': {},
             'envelope': {mode: dict(Counter(a[mode]['status'] for a in annuli))
                          for mode in ('unconditional_envelope', 'sphere_envelope')}}
    for row in rows:
        for key, count in row['fixed_terminal_fallback'].items():
            stats['fixed_terminal_fallback'][key] = stats['fixed_terminal_fallback'].get(key, 0) + count
    stats['decision'] = 'unavailable' if not annuli else (
        'exception_present' if counts['exception'] else 'not_settled' if (counts['unresolved'] or counts['exchange_rule_dependent'])
        else 'all_observed_match'
    )
    return stats


def contrast_data(row):
    ks = sum(r['enrolled'] for r in row['roots'])
    e = min((r['eccentricity'] for r in row['roots']), default=None)
    m = max((r['eccentricity'] for r in row['roots']), default=None)
    return totals([row]) | {'names': row['names'], 'knots': row['knots'], 'cohort': row['metadata']['cohort'],
                            'planned_root_eccentricity_range': [e, m],
                            'distinct_global_ending_rosters': row['distinct_unconditional_ending_rosters'],
                            'distinct_sphere_ending_rosters_range': [min(r['distinct_sphere_ending_rosters'] for r in row['roots'] if r['enrolled']),
                                                                    max(r['distinct_sphere_ending_rosters'] for r in row['roots'] if r['enrolled'])] if ks else None}


def input_rows(path):
    opener = gzip.open if path.suffix == '.gz' else open
    with opener(path,'rb') as archive:
        entries = [json.loads(line) for line in archive]
    final = {r['case']: r for r in entries}
    assert all(r['status'] == 'ok' for r in final.values()), {k:v['status'] for k,v in final.items() if v['status'] != 'ok'}
    return [r['result'] for r in final.values()]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--raw',type=Path,default=ART/'receipts.jsonl.gz')
    ap.add_argument('--out',type=Path,default=ART)
    args = ap.parse_args()
    patterns = {p.key: p for p in load_patterns()}
    rows = {r['key']: r for r in input_rows(args.raw)}
    assert rows.keys() == patterns.keys(), patterns.keys() - rows.keys()
    groups = {}
    actual_verified = 0
    sample_verified = 0
    measures = []
    for key, pattern in patterns.items():
        row = rows[key]
        assert row['physical_roster_sha256'] == pattern.incidence_sha256
        graph = neighbors(pattern)
        assert [r['root'] for r in row['roots']] == list(planned_roots(pattern))
        groups.setdefault(handoff_group(row), []).append(row)
        for index, root in enumerate(row['roots']):
            depth = bfs(graph, {root['root']})
            ecc = max(depth.values())
            assert (min(depth), ecc) == (root['component'], root['eccentricity'])
            assert [record['r'] for record in root['annuli']] == (list(range(2, min(11, ecc // 2) + 1)) if ecc >= 10 else [])
            for a in root['annuli']:
                verify_cut(graph, depth, a)
                verify_comparison(a)
                actual_verified += 1
            if root['annuli'] and not any(x['annuli'] for x in row['roots'][:index]):
                first, last = root['annuli'][0], root['annuli'][-1]
                cmp_rows = [first] if first is last else [first, last]
                for kind, branches in ((False, row['unconditional_branch_receipts']), (True, root['sphere_branch_receipts'])):
                    for branch in branches[:2]:
                        sample_verified += audit_null(pattern, root, graph, branch, kind, cmp_rows, depth)
        measures.append(row)
    q = {'scientific_input': binding(args.raw.resolve()), 'manifest_views': len(rows),
         'view_receipts': {r['key']: contrast_data(r) for r in measures},
         'by_declared_group': {key: totals(values) for key, values in groups.items()},
         'all': totals(measures), 'original_cuts_independently_verified': actual_verified,
         'null_cuts_independently_resolved': sample_verified,
         'null_verification_selection': 'per view the first enrolled root, first/last registered radii, branches 0/1 in both modes',
         'worker_cpu_seconds': sum(r['cpu_seconds'] for r in measures),
         'views_with_smallest_sphere_as_exact_at_every_enrolled_annulus': [r['key'] for r in measures if r['comparison_counts']=={'exact_equality':r['comparison_counts'].get('exact_equality', 0)}]}
    args.out.mkdir(parents=True,exist_ok=True)
    with (args.out/'physical_sources.json.gz').open('wb') as outer:
        with gzip.GzipFile(filename='',fileobj=outer,mode='wb',mtime=0) as compressed:
            with io.TextIOWrapper(compressed,encoding='utf-8') as handle:
                json.dump([p.record() for p in patterns.values()], handle, separators=(',',':'), ensure_ascii=True)
                handle.write('\n')
    (args.out/'summary.json').write_text(json.dumps(q,indent=2)+'\n')
    print(json.dumps({'groups':q['by_declared_group'],'totals':q['all'],'null_checks':sample_verified,'cpu_seconds':q['worker_cpu_seconds']},indent=2))


if __name__=='__main__':
    main()
