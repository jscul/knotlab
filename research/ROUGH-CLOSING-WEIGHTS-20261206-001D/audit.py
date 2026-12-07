"""Recheck complete parent readings, directed routes and mixed cyclic witnesses."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from itertools import combinations, permutations, product
from pathlib import Path
from time import monotonic
import gzip
import json
import sys

from pysat.solvers import Glucose3

from routes import Routes, mask, members

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TICKET = 'ROUGH-CLOSING-WEIGHTS-20261206-001D'
RESULTS = ROOT / 'artifacts' / TICKET / (TICKET + '-E001_cross_routes')
OLD = HERE.parent / 'ROUGH-JOINS-AND-CLOSINGS-20261206-001D'
sys.path.insert(0, str(OLD))
from matched_panels import first_eighty
from original_projection import OriginalScreen, clauses, literal


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read(path):
    with (gzip.open(path, 'rt') if path.suffix == '.gz' else path.open()) as stream:
        return json.load(stream)


def save(path, data):
    path.parent.mkdir(exist_ok=True, parents=True)
    raw = (json.dumps(data, separators=(',', ':'), allow_nan=False) + '\n').encode()
    if path.suffix == '.gz':
        raw = gzip.compress(raw, compresslevel=6, mtime=0)
    partial = path.with_suffix(path.suffix + '.part')
    partial.write_bytes(raw)
    partial.replace(path)


def attachment_check(base, routes):
    """Connected attachments and three-class written knots on the actual chronology."""
    assert len(set(base)) == len(base)
    held = set()
    names = set()
    counts = Counter()
    for i, knot in enumerate(base):
        row = tuple(sorted(knot))
        assert len(set(row)) == 3 and len({routes.colors[v] for v in row}) == 3
        pairs = set(combinations(row, 2))
        old_names = names & set(row)
        old_pairs = held & pairs
        if i == 0:
            assert not old_names
            counts['seed'] += 1
        elif len(old_names) == 2:
            assert old_pairs == {tuple(sorted(old_names))}
            counts['fresh_one_held_pair'] += 1
        else:
            assert len(old_names) == 3 and len(old_pairs) == 2
            counts['old_two_held_pairs'] += 1
        names.update(row)
        held.update(pairs)
    return counts


def certify_removals(routes):
    """An independent shortest-path implementation avoids one vertex at a time."""
    import numpy as np
    from scipy.sparse import csr_matrix
    from scipy.sparse.csgraph import shortest_path

    adj = routes.adjacency
    weights = [w for row in adj for _, w in row]
    tails = [u for u, row in enumerate(adj) for _ in row]
    heads = [v for row in adj for v, _ in row]
    graph = csr_matrix((weights, (tails, heads)), shape=(routes.size, routes.size))
    original = shortest_path(graph, directed=True, method='D')
    assert np.array_equal(original, routes.distance)
    for x in range(routes.size):
        live = [v for v in range(routes.size) if v != x]
        avoiding = shortest_path(graph[live, :][:, live], directed=True, method='D')
        expected = [[bool(routes.unavoidable[u][v] & 1 << x) for v in live] for u in live]
        assert np.array_equal(avoiding > original[np.ix_(live, live)], expected)
    return routes.size * (routes.size - 1) * (routes.size - 2)


def actual_words(solver, names):
    names = tuple(sorted(names))
    return [''.join(map(str, value)) for value in product((0, 1), repeat=len(names))
            if solver.solve(assumptions=[literal(v, b) for v, b in zip(names, value)])]


def control_record(routes, solver, left, right):
    failures = routes.split(mask(left), mask(right))
    left, right = tuple(sorted(left)), tuple(sorted(right))
    permitted = [actual_words(solver, axes) for axes in (left, right, sorted(set(left) | set(right)))]
    assert len(permitted[0]) == 1 << len(left) and len(permitted[1]) == 1 << len(right)
    common, = set(left) & set(right)
    dc = [[a, b, routes.distance[a][b], routes.distance[a][common] + routes.distance[common][b]]
          for u in left if u != common for v in right if v != common for a, b in ((u, v), (v, u))]
    return {'left': left, 'right': right, 'common': common, 'pass_by_direction': [p is None for p in failures],
            'ordered_private_cost_and_via_shared': dc, 'words_left_right_union': permitted}


def controls():
    fan = [(0, i + 1, i + 2) for i in range(8)]
    g = Routes(fan)
    expected = [('blocked', (0, 1), (0, 2), False, False, 6),
                ('tied', (0, 1), (0, 3), True, False, 8),
                ('strict', (0, 1), (0, 5), True, True, 8),
                ('two_three_name_parents', (0, 1, 3), (0, 7, 9), True, True, 32),
                ('free_without_additivity', (9, 1), (9, 3), False, False, 8)]
    result = {'fan_knots': fan, 'fan_attachment': attachment_check(fan, g),
              'fan_independent_avoiding_triples': certify_removals(g), 'fan_controls': {}}
    with Glucose3(bootstrap_with=clauses(fan)) as solver:
        full_states = [a for a in product((0, 1), repeat=10) if all(len({a[v] for v in row}) == 2 for row in fan)]
        for tag, left, right, weak, strong, number in expected:
            control = control_record(g, solver, left, right)
            flags = control['pass_by_direction']
            assert (all(flags[:2]), all(flags[2:])) == (weak, strong)
            assert len(control['words_left_right_union'][2]) == number
            for ids, words in zip((left, right, set(left) | set(right)), control['words_left_right_union']):
                direct = {''.join(str(a[v]) for v in sorted(ids)) for a in full_states}
                assert set(words) == direct
            result['fan_controls'][tag] = control
        result['all_fan_assignments'] = 1 << 10
        result['allowed_fan_assignments'] = len(full_states)
    base, binding = first_eighty(0)
    g = Routes(base)
    written = {tuple(sorted(knot)) for knot in base}
    native = {}
    examined = 0
    with Glucose3(bootstrap_with=clauses(base)) as solver:
        for x in range(80):
            for u, v in combinations([u for u in range(80) if u != x], 2):
                examined += 1
                failures = g.split(mask((x, u)), mask((x, v)))
                weak, strong = not any(failures[:2]), not any(failures[2:])
                if tuple(sorted((u, v, x))) in written:
                    tag = 'blocked'
                else:
                    tag = 'strict' if strong else 'tied' if weak else 'free_without_additivity'
                if tag not in native:
                    item = control_record(g, solver, (x, u), (x, v))
                    assert (len(item['words_left_right_union'][2]) == 8) == (tag != 'blocked')
                    native[tag] = item
                if len(native) == 4:
                    break
            if len(native) == 4:
                break
    result.update({'native_tape_00': binding, 'native_triples_examined': examined, 'native_controls': native})
    save(RESULTS / 'controls.json', result)


@dataclass(frozen=True, slots=True)
class Parent:
    axes: int
    ones: int
    cuts: int


def compact_parents(bank, requested):
    roster = {}
    for group in ('old_roles', 'new_roles'):
        for row in bank.pop(group):
            proof = row['proof']
            key = tuple(proof['physical_variant_indices'])
            if key not in requested:
                continue
            pins = proof['signed_original_pins']
            axes = mask(v for v, _ in pins)
            pr = proof['original_projection']
            assert len(pins) == axes.bit_count()
            assert pr['status'] == 'full' and mask(pr['axes']) == axes
            assert pr['original_words_verified_independently'] == 1 << axes.bit_count()
            cuts = mask(v['lower_index'] for v in proof['cut_originals_hex'])
            assert cuts.bit_count() == 8 and key not in roster
            roster[key] = Parent(axes, mask(v for v, bit in pins if bit), cuts)
    assert set(roster) == requested
    return roster


def forbidden_cycle(routes, pins):
    ids = sorted(v for v, _ in pins)
    assert len(ids) in (3, 4)
    distance = routes.distance
    # Rotate the list to its least vertex; both orientations remain included.
    for k in range(3, len(ids) + 1):
        for chosen in combinations(ids, k):
            for rest in permutations(chosen[1:]):
                cycle = (chosen[0], *rest)
                cost = sum(distance[a][b] for a, b in zip(cycle, (*cycle[1:], cycle[0])))
                if cost <= 3 * (k - 2):
                    return cycle, cost
    raise ValueError("The signed original blocker has no short closed-cost witness")


def audit_tape(tape):
    started = monotonic()
    basename = lambda tag: OLD / 'native' / f'{tag}_{tape:02d}.json.gz'
    baseline = read(OLD / 'native_summary.json')[tape]
    bank_file, pairs_file = basename('bank'), basename('pairs')
    assert digest(bank_file) == baseline['native_bank_sha256']
    assert digest(pairs_file) == baseline['pair_result_sha256']
    b = read(bank_file)
    d = read(pairs_file)
    rows = d['eligible_rows']
    request = {tuple(key) for r in rows for key in r[2:4]}
    loaded_base = tuple(map(tuple, b['base']))
    base, binding = first_eighty(tape)
    assert base == loaded_base and b['base_sha256'] == d['base_sha256'] == binding['prefix_sha256']
    parents = compact_parents(b, request)
    del b
    routes = Routes(base)
    attachment = attachment_check(base, routes)
    removed_count = certify_removals(routes)
    raws = sorted({p.axes for p in parents.values()})
    parent_index = {bits: i for i, bits in enumerate(raws)}
    independent_parents = []
    with OriginalScreen(base) as oracle:
        for n, axes in enumerate(raws):
            if monotonic() - started > 470:
                break
            got = oracle.check(axes)
            assert got['status'] == 'full'
            independent_parents.append(got)
    print(tape, 'checked full parents', len(independent_parents), '/', len(raws), flush=True)
    union_rows = d['projection_results']
    unions = []
    core_cache = {}
    with Glucose3(bootstrap_with=clauses(base)) as solver:
        for outcome in union_rows:
            assert outcome['status'] == 'missing'
            pins = tuple(map(tuple, outcome['forbidden_pins']))
            axes = mask(outcome['axes'])
            assert mask(n for n, _ in pins) & ~axes == 0
            if pins not in core_cache:
                for flip in (0, 1):
                    assert not solver.solve(assumptions=[literal(v, b ^ flip) for v, b in pins])
                cycle, cost = forbidden_cycle(routes, pins)
                core_cache[pins] = (len(core_cache), cycle, cost)
            unions.append((axes, core_cache[pins][0], outcome['cause']))

    split_index, information = {}, []
    unsigned, signed, signed_output, signed_union = (set() for _ in range(4))
    grouped = defaultdict(Counter)
    split_bins = Counter()
    directions = Counter()
    archived_rows = []
    for r in rows:
        rank, kind, aa, bb, x, ix, _, aligned, nominated = r[:9]
        a, b = parents[tuple(aa)], parents[tuple(bb)]
        common = 1 << x
        union, core_ix, why = unions[ix]
        assert a.axes & b.axes == common and a.axes | b.axes == union and not a.cuts & b.cuts
        flips = bool((a.ones ^ b.ones) & common)
        assert aligned == (not flips)
        joint_one = a.ones | (b.ones ^ (b.axes if flips else 0))
        canon_sign = min(joint_one, union ^ joint_one)
        ordered = (parent_index[a.axes], parent_index[b.axes])
        canon_split = tuple(sorted(ordered))
        unsigned.add(canon_split)
        signed.add((*canon_split, canon_sign))
        signed_output.add((*canon_split, canon_sign, aligned))
        signed_union.add((union, canon_sign))
        if ordered not in split_index:
            failures = routes.split(a.axes, b.axes)
            i = len(split_index)
            split_index[ordered] = i
            detail = []
            for fail in failures:
                if fail is None:
                    detail.append(None)
                else:
                    u, v = fail
                    detail.append([u, v, routes.distance[u][v], routes.distance[u][x] + routes.distance[x][v]])
            information.append([*ordered, x, detail])
            split_bins[''.join(str(int(f is None)) for f in failures)] += 1
        i = split_index[ordered]
        detail = information[i][3]
        flag = ''.join(str(int(f is None)) for f in detail)
        for label in ('all_physical', why, kind, 'output_aligned' if aligned else 'opposite_output',
                      'nominated_allowed' if nominated else 'nominated_missing'):
            grouped[label][flag] += 1
        for axis, verdict in zip(('weak_LR', 'weak_RL', 'strict_LR', 'strict_RL'), flag):
            directions[axis] += int(verdict)
        directions['weak_both'] += flag[:2] == '11'
        directions['strict_both'] += flag[2:] == '11'
        archived_rows.append([rank, aa, bb, ix, i, core_ix, aligned, hex(canon_sign)])
    assert len(rows) == baseline['registered_eligible_reached']
    summary = {'tape': tape, 'observed_offers': len(rows), 'old_blockers': dict(Counter(unions[r[5]][2] for r in rows)),
               'distinct_eight_cause_physical_parents': len(request), 'distinct_full_parent_panels': len(raws),
               'distinct_parent_panels_rechecked': len(independent_parents), 'distinct_ordered_splits': len(information),
               'distinct_unordered_splits': len(unsigned), 'distinct_normalized_signed_splits': len(signed),
               'distinct_signed_splits_including_nominated_output_alignment': len(signed_output),
               'distinct_joint_axes': len(unions), 'distinct_signed_union': len(signed_union),
               'signed_short_cores': len(core_cache), 'directed_tests': dict(directions),
               'physical_counts_by_flags': dict(grouped), 'distinct_ordered_split_counts_by_flags': split_bins,
               'attachment_counts': attachment, 'independent_deleted_name_ordered_private_triples': removed_count,
               'exact_parent_methods': Counter(v['method'] for v in independent_parents),
               'seconds': round(monotonic() - started, 4)}
    full = {'schema': 'all-physical-older-routes-v1', 'input': binding, 'prior_role_sha256': digest(bank_file),
            'prior_pairs_sha256': digest(pairs_file), 'colors_by_physical_name': [routes.colors[x] for x in range(80)],
            'summary': summary, 'parent_panels': [list(members(v)) for v in raws], 'independent_parent_proofs': independent_parents,
            'panels_in_ordered_splits_and_shared_name_and_directed_failures': information,
            'signed_core_columns': ['forbidden_pins', 'distinct_violating_cycle', 'D_sum'],
            'signed_cores': [[pins, cycle, cost] for pins, (_, cycle, cost) in core_cache.items()],
            'physical_row_columns': ['original_offer_rank','left_role','right_role','old_joint_projection_index',
                                     'ordered_split_index','signed_core_index','outputs_align','normalized_signed_word_mask'],
            'physical_rows': archived_rows}
    save(RESULTS / f'tape_{tape:02d}.json.gz', full)
    save(RESULTS / f'summary_{tape:02d}.json', summary)
    print(tape, len(rows), dict(directions), summary['seconds'], flush=True)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    units = parser.add_mutually_exclusive_group(required=True)
    units.add_argument('--tape', type=int, choices=range(4))
    units.add_argument('--controls', action='store_true')
    args = parser.parse_args()
    if args.controls:
        controls()
    else:
        audit_tape(args.tape)
