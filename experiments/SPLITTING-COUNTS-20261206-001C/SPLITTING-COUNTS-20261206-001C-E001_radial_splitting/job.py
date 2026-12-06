"""Frozen per-view measurement for the shared runner."""

from collections import Counter, deque
from hashlib import sha256
from pathlib import Path
from random import Random
from time import perf_counter, process_time
import sys


HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from patterns import BANK, binding, canonical_bytes, load_patterns, null_seed, open_json, planned_roots
from radial import adjacency, distances, fixed_terminal, radial, switch


BRANCHES = 32
MIN_OBSERVED = 24
P = {}


def cases():
    """Only fixed manifest entries, without opening a scientific read."""
    for row in open_json(BANK)['patterns']:
        yield row['key'], {}


def setup(params):
    if params:
        raise ValueError('The study admits no runtime parameters')
    P.update((p.key, p) for p in load_patterns())


def components(links):
    unseen = set(range(len(links)))
    belong = [None] * len(links)
    counts = []
    for anchor in range(len(links)):
        if anchor not in unseen:
            continue
        unseen.remove(anchor)
        contain = [anchor]
        queue = deque(contain)
        while queue:
            v = queue.popleft()
            for w in links[v]:
                if w in unseen:
                    unseen.remove(w)
                    contain.append(w)
                    queue.append(w)
        counts.append({'id': anchor, 'size': len(contain)})
        for v in contain:
            belong[v] = anchor
    return counts, belong


def roster_digest(rows):
    return sha256(canonical_bytes(sorted(tuple(sorted(r)) for r in rows))).hexdigest()


def envelope(observed, branch_gaps):
    gaps = sorted(g for g in branch_gaps if g is not None)
    n = len(gaps)
    upper = gaps[(95 * n + 99) // 100 - 1] if n else None
    distinct = len(set(gaps))
    status = 'informative' if n >= MIN_OBSERVED and distinct >= 2 else (
        'insufficient' if n < MIN_OBSERVED else 'degenerate'
    )
    return {'branch_gaps': branch_gaps, 'observed': n, 'distinct_gaps': distinct, 'upper_q95': upper,
            'minimum': gaps[0] if gaps else None, 'maximum': gaps[-1] if gaps else None, 'status': status,
            'includes': observed <= upper if status == 'informative' else None}


def agreement(gap, global_summary, sphere_summary):
    if gap == 0:
        return 'exact_equality'
    signs = {row['includes'] for row in (global_summary, sphere_summary) if row['includes'] is not None}
    return {frozenset(): 'unresolved', frozenset({True}): 'within', frozenset({False}): 'exception',
            frozenset({False, True}): 'exchange_rule_dependent'}[frozenset(signs)]


def short_read(reading):
    return {k: reading[k] for k in ('width', 'min_sphere', 'gap')}


def root_info(links, pattern, component, root):
    depth = distances(links, root)
    ecc = max(depth)
    available = list(range(2, min(11, ecc // 2) + 1)) if ecc >= 10 else []
    counts = Counter(d for d in depth if d >= 0)
    start = {'root': root, 'physical_root_name': pattern.names[root], 'component': component,
             'authored_landmark': root in pattern.landmarks, 'eccentricity': ecc,
             'enrolled': bool(available), 'ten_usable_annuli': len(available) == 10,
             'radii_counts': [counts[i] for i in range(ecc + 1)], 'annuli': []}
    for r in available:
        start['annuli'].append(radial(links, depth, r, paths=True) | {'unconditional': [], 'root_spheres': []})
    return start, depth


def global_branches(pattern, enrolled):
    receipts = []
    for rep in range(BRANCHES):
        seed = null_seed(pattern, 'unconditional', rep)
        rows, audit = switch(pattern.knots, 2 * pattern.m, Random(seed))
        graph = adjacency(pattern.n, rows)
        parts, by = components(graph)
        for row, original_depth in enrolled:
            root = row['root']
            depth = distances(graph, root)
            ecc = max(depth)
            for record in row['annuli']:
                r = record['r']
                entry = {'branch': rep, 'eccentricity': ecc, 'component': by[root]}
                if ecc >= max(10, 2 * r):
                    entry.update(short_read(radial(graph, depth, r)) | {'status': 'observed'})
                else:
                    counter = fixed_terminal(graph, original_depth, r)
                    entry.update({'status': 'short_root' if ecc < 10 else 'outer_radius_missing',
                                  'fixed_terms': {k: v for k, v in counter.items() if k != 'witness'}})
                record['unconditional'].append(entry)
        receipts.append(audit | {'branch': rep, 'seed': f'{seed:064x}', 'roster_sha256': roster_digest(rows),
                                 'components': parts})
    return receipts


def sphere_branches(pattern, row, depth):
    receipts = []
    for rep in range(BRANCHES):
        seed = null_seed(pattern, 'root_spheres', rep, row['root'])
        rows, audit = switch(pattern.knots, 2 * pattern.m, Random(seed), depth=depth)
        graph = adjacency(pattern.n, rows)
        assert distances(graph, row['root']) == depth
        for record in row['annuli']:
            record['root_spheres'].append(short_read(radial(graph, depth, record['r'])) | {'branch': rep})
        receipts.append(audit | {'branch': rep, 'seed': f'{seed:064x}', 'roster_sha256': roster_digest(rows)})
    return receipts


def distinct_digest_count(branches):
    return len({entry['roster_sha256'] for entry in branches})


def run(case_id, payload):
    assert not payload
    pattern = P[case_id]
    wall = perf_counter()
    cpu = process_time()
    links = adjacency(pattern.n, pattern.knots)
    parts, by = components(links)
    roots_and_depths = [root_info(links, pattern, by[root], root) for root in planned_roots(pattern)]
    enrolled = [(row, depth) for row, depth in roots_and_depths if row['enrolled']]
    unconditional = global_branches(pattern, enrolled) if pattern.n else []
    totals = Counter()
    fallback = Counter()
    for row, depth in enrolled:
        receipts = sphere_branches(pattern, row, depth)
        row['sphere_branch_receipts'] = receipts
        row['distinct_sphere_ending_rosters'] = distinct_digest_count(receipts)
        for record in row['annuli']:
            rad = envelope(record['gap'], [x.get('gap') for x in record['unconditional']])
            sph = envelope(record['gap'], [x.get('gap') for x in record['root_spheres']])
            record['unconditional_envelope'] = rad
            record['sphere_envelope'] = sph
            record['assessment'] = assessment = agreement(record['gap'], rad, sph)
            totals[assessment] += 1
            for x in record['unconditional']:
                if 'fixed_terms' in x:
                    t = x['fixed_terms']
                    status = t['status'] if t['status'] != 'finite' else ('disconnected' if t['width'] == 0 else 'finite_nonzero')
                    fallback[status] += 1
    return {'key': case_id, 'names': pattern.n, 'knots': pattern.m, 'metadata': pattern.metadata,
            'arity_histogram': dict(sorted(Counter(map(len, pattern.knots)).items())),
            'exchange_type': 'ternary' if all(len(r) == 3 for r in pattern.knots) else 'same_arity_vector',
            'manifest': binding(BANK), 'physical_roster_sha256': pattern.incidence_sha256,
            'compact_names_to_components': by, 'components': parts, 'roots': [row for row, _ in roots_and_depths],
            'components_with_enrolled_root': sorted({row['component'] for row, _ in enrolled}),
            'unconditional_branch_receipts': unconditional,
            'distinct_unconditional_ending_rosters': distinct_digest_count(unconditional), 'comparison_counts': dict(totals),
            'fixed_terminal_fallback': dict(fallback), 'cpu_seconds': process_time() - cpu, 'wall_seconds': perf_counter() - wall}
