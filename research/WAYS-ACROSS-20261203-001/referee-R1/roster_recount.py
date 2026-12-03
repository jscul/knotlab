"""Recount Part A from the written plan and the reach engine's knot holdings.

The original raw rows are used only for comparison. Two sparse products find
holder and witnessed neighbours from the knots' lists of distinctions. For
each member, two independent breadth-first readings give integer step counts
inside its witnessed part. Holder paths may use any knot of the history.
"""

from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction
import gzip
import hashlib
from itertools import accumulate, combinations, count, product
import json
from math import comb, pi, tan
from pathlib import Path
import resource
import sys
from time import perf_counter

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import breadth_first_order, connected_components


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REACH = ROOT / 'experiments/KNOTS-WITHIN-REACH-20261125-001A'
sys.path.insert(0, str(next(REACH.glob('*/kwr.py')).parent))
import kwr


CENSUS = ROOT / 'research/KNOTS-WITHIN-REACH-20261125-001A/census_starts.json'
RAW = HERE.parent / 'a.json.gz'
LAWS = ('L0', 'L9', 'L11', 'L6', 'L1')
START_ROWS = (
    ('row 1', (19, 164, 172, 214, 1350, 2086, 2216, 2772, 3075), (10, 20, 40, 66), 3),
    ('row 2', (177, 218, 3195, 3288), (8, 14, 20, 26), 4),
    ('row 3', (178, 179, 219, 1382, 2218, 2231, 2694, 3077), (10, 20), None),
    ('row 4', (1964, 2236), (10, 20), None),
)
PILOT_ROUNDS = {'census:19': (10, 20, 40), 'census:177': (8, 14, 20)}
INTACT_LAWS = ('L0', 'L9', 'L11')


def five_knot_start():
    names = count()
    shared = {pair: next(names) for pair in combinations(range(5), 2)}
    holdings = [[d for pair, d in shared.items() if knot in pair] for knot in range(5)]
    return [held + [next(names), next(names)] for held in holdings]


def no_self_steps(steps):
    steps.setdiag(0)
    steps.eliminate_zeros()
    steps.data.fill(1)
    steps.sort_indices()
    return steps


def step_relations(growth, round_):
    knots = growth.n_knots[round_]
    rows, columns = [], []
    for knot, places in enumerate(growth.S.places[:knots]):
        rows.extend([knot] * len(places))
        columns.extend(places)
    holds = csr_matrix(
        (np.ones(len(rows)), (rows, columns)), shape=(knots, growth.n_dist[round_]),
    )
    holder = no_self_steps(holds @ holds.T)
    members = np.asarray(growth.members[round_])
    meeting = holder[members]
    witnessed = no_self_steps(meeting @ meeting.T)
    return holder, witnessed, members


def steps_from(relation, source):
    order, parent = breadth_first_order(relation, source, directed=True)
    terminal = parent < 0
    depth = (~terminal).astype(np.int32)
    parent[terminal] = np.flatnonzero(terminal)
    # A predecessor path has one step per nonroot vertex. Sum it by repeatedly
    # doubling how many successive predecessors each vertex accounts for.
    while (more := depth[parent]).any():
        depth += more
        parent = parent[parent]
    reached = np.zeros(len(parent), dtype=bool)
    reached[order] = True
    depth[~reached] = -1
    return depth


def counts_by_window(profile, widest=False):
    """Indexed by the number of steps in the near and far readings."""
    prefix = [0, *accumulate(profile)]
    length = len(profile)
    values = []
    for e in range(length):
        row = [e, prefix[e + 1], prefix[-1] - prefix[-2 - e]]
        if widest:
            row.append(max(prefix[i + e + 1] - prefix[i] for i in range(length - e)))
        values.append(row)
    return values


def profile_and_counts(depth):
    profile = np.bincount(depth).tolist()
    return profile, counts_by_window(profile)


def source_record(profile):
    return {'profile': profile, 'near, far, widest by e': counts_by_window(profile, widest=True)}


def difference_degree(profile):
    # The middle range omits the source and last count, using the greatest
    # steps in the observed part to locate that range.
    work = profile[1:-1]
    for degree in range(len(work)):
        if len(work) >= 2 and min(work) == max(work) and work[0] != 0:
            return degree
        work = [b - a for a, b in zip(work, work[1:])]
    return None


def extra_formula(m, round_):
    return [1, *(comb(k + m - 2, m - 2) for k in range(round_)), m - 1]


def starting_knot(growth, knot):
    while knot >= growth.n_knots[0]:
        (knot,) = growth.S.parents[knot]
    return knot


def check_ordered_sums(part, ends, to_ends, round_, m):
    """Reconstruct terms from the witnessed counts to the extra members."""
    other = sorted(set(range(part.shape[0])) - set(ends))
    sums = {i: tuple(int(x) for x in round_ - to_ends[:, i]) for i in other}
    expected = comb(round_ + m - 2, m - 1)
    if len(ends) != m or len(set(sums.values())) != expected or len(sums) != expected:
        return None
    for i, terms in sums.items():
        if min(terms) < 0 or sum(terms) != round_ - 1:
            return None
        neighbours = part.indices[part.indptr[i]:part.indptr[i + 1]]
        positive = sum(t > 0 for t in terms)
        if len(neighbours) != positive * (m - 1) + (positive == 1):
            return None
        for j in neighbours:
            if j in sums:
                if sum(abs(a - b) for a, b in zip(terms, sums[j])) != 2:
                    return None
            elif terms[ends.index(j)] != round_ - 1:
                return None
    return sums


def count_part(growth, round_, holder, part, knots, m, is_largest, is_intact, law):
    degree = np.diff(part.indptr)
    ends = np.flatnonzero(degree == 1).tolist()
    pure = {int(part.indices[part.indptr[e]]) for e in ends}
    to_ends = np.array([steps_from(part, e) for e in ends], dtype=np.int32)
    ordered_sums = check_ordered_sums(part, ends, to_ends, round_, m) if is_intact else None
    source_profiles = {}
    end_holder_profiles = {}
    end_holder_changes = Counter()
    holder_changes = Counter()
    end_pair_changes = Counter()
    end_pairs_by_start = Counter()
    source_degrees = Counter()
    exact_extras = []
    chain_ends = []
    dense_linear_checks = []
    balanced = None
    balance = {}
    profile_digest = hashlib.sha256()
    read_total = 0
    if law == 'L0':
        original_parents = {e: starting_knot(growth, int(knots[e])) for e in ends}
    for source, knot in enumerate(knots):
        witnessed_depth = steps_from(part, source)
        holder_depth = steps_from(holder, knot)[knots]
        wp, wc = profile_and_counts(witnessed_depth)
        hp, hc = profile_and_counts(holder_depth)
        profile_digest.update(json.dumps([int(knot), wp, wc, hp, hc], separators=(',', ':')).encode())
        read_total += len(wc) + len(hc)
        if balanced is None or len(wp) < balance['greatest steps'] + 1:
            balanced = source
            balance = {'knot': int(knot), 'greatest steps': len(wp) - 1, 'profile': wp}
        delta = holder_depth - 2 * witnessed_depth
        unique, multiplicity = np.unique(delta, return_counts=True)
        holder_changes.update(dict(zip(unique.tolist(), multiplicity.tolist())))
        if source in pure or source in ends:
            source_profiles[source] = wp
        if source not in ends:
            continue
        end_holder_profiles[source] = hp
        pairs = zip(witnessed_depth.tolist(), delta.tolist())
        end_holder_changes.update(f'{w}:{d}' for w, d in pairs)
        for target in ends:
            if target == source:
                continue
            difference = int(delta[target])
            end_pair_changes[difference] += 1
            if law == 'L0':
                p, q = original_parents[source], original_parents[target]
                end_pairs_by_start[f'{bool(holder[p, q])}:{difference}'] += 1
        d = difference_degree(wp)
        source_degrees['none' if d is None else str(d + 2)] += 1
        exact_extras.append(wp == extra_formula(m, round_) if m else None)
        chain_ends.append(all(n == f == e + 1 for e, n, f in wc))
        if law == 'L0' and m is None:
            dense_linear_checks.append([
                wp[2:-1] == [4 * (k - 1) for k in range(2, len(wp) - 1)],
                wp[4:-1] == [16 * (k - 2) for k in range(4, len(wp) - 1)],
            ])
    if ordered_sums is not None:
        balance['terms by extra name'] = ordered_sums[balanced]
        balance['farthest extra members'] = [
            int(knots[i]) for i in ends if to_ends[ends.index(i), balanced] == balance['greatest steps']
        ]
        terms = ordered_sums[balanced]
        rem = [term - min(terms) for term in terms]
        balance['near, far through the smallest term'] = []
        for e, near, far in counts_by_window(balance['profile'])[:min(terms) + 1]:
            near_expected = sum(comb(m - 1, j) * comb(m - 1 + j, j) * comb(e, j) for j in range(m))
            far_expected = sum(1 + comb(e - d + m - 2, m - 1) for d in rem if d <= e)
            balance['near, far through the smallest term'].append([e, near, far])
            if (near, far) != (near_expected, far_expected):
                raise ValueError((round_, law, balance, e, near_expected, far_expected))
    balance['windows with far greater than near'] = [
        [e, near, far] for e, near, far in counts_by_window(balance['profile']) if far > near
    ]
    raw_sources = {}
    if is_largest:
        for source in ends:
            end_name = f'extra {knots[source]}'
            raw_sources[end_name] = source_record(source_profiles[source])
            raw_sources[f'{end_name}, holder steps'] = source_record(end_holder_profiles[source])
        for source in sorted(pure):
            raw_sources[f'pure sum {knots[source]}'] = source_record(source_profiles[source])
        if len(knots) <= 4000:
            raw_sources[f'balanced {balance["knot"]}'] = source_record(balance['profile'])

    result = {
        'members': len(knots), 'source pairs under each reading': len(knots) ** 2,
        'source windows including both readings': read_total,
        'all source counts digest': profile_digest.hexdigest(),
        'extra knots': knots[ends].tolist(), 'm read from extra members': dict(source_degrees),
        'extras matching formula': [exact_extras.count(True), len(ends)] if m else None,
        'ordered sums reconstructed': ordered_sums is not None if is_intact else None,
        'holder minus twice witnessed steps, all source pairs': dict(holder_changes),
        'holder minus twice witnessed steps, pairs of different extras': dict(end_pair_changes),
        'pairs of different extras, starts share a distinction and step difference': dict(end_pairs_by_start),
        'ends with chain counts': [sum(chain_ends), len(ends)],
        'balanced': {k: v for k, v in balance.items() if k != 'profile'},
        'dense linear checks [row 3 form, row 4 form]': dense_linear_checks,
    }
    return result, raw_sources, end_holder_changes, chain_ends


def expected_p2(sources, m, round_):
    if not m or not sources:
        return None
    for name, v in sources.items():
        if not name.startswith('extra') or name.endswith('holder steps'):
            continue
        nf = v['near, far, widest by e']
        for e in range(1, round_ + 1):
            near = 1 + comb(e + m - 2, m - 1)
            far = comb(round_ + m - 2, m - 1) - comb(round_ - e + m - 2, m - 1) + m - 1
            if e >= len(nf) or nf[e][1:3] != [near, far]:
                return False
    return True


def recount(growth, start, law, row, round_, m):
    holder, witnessed, members = step_relations(growth, round_)
    n_parts, labels = connected_components(witnessed, directed=False)
    sets = [np.flatnonzero(labels == k) for k in range(n_parts)]
    sets.sort(key=lambda v: (-len(v), v[0]))
    parts, source_rows = [], {}
    raw_ends_read, raw_ends_matching = 0, 0
    for index, positions in enumerate(sets):
        part = witnessed[positions][:, positions]
        part.sort_indices()
        result, selected, end_changes, chains = count_part(
            growth, round_, holder, part, members[positions], m, index == 0, len(sets) == 1 and m is not None, law,
        )
        if index == 0:
            source_rows = selected
            raw_p5 = dict(end_changes)
        parts.append(result)
        raw_ends_read += len(chains[:2])
        raw_ends_matching += sum(chains[:2])
    checks = {
        'start': start, 'law': law, 'row': row, 'round': round_, 'm': m,
        'parts': n_parts, 'part sizes': [len(positions) for positions in sets][:6],
        'members in the largest part': parts[0]['members'],
        'extra members': len(parts[0]['extra knots']),
        'P5 holder minus twice witnessed, by witnessed steps': raw_p5,
        'P6 parts read from an end: near = far = e + 1': [raw_ends_matching, raw_ends_read],
        'sources': source_rows,
    }
    p2 = expected_p2(source_rows, m, round_) if parts[0]['extra knots'] else None
    if p2 is not None:
        checks['P2 every extra member, every e'] = p2
    return checks, parts


def ratio(m, s, e):
    profile = extra_formula(m, s + 1)
    _, near, far = counts_by_window(profile)[e]
    return Fraction(far, near)


def fixed_shares():
    result = {}
    for name, offset in (('e/(round-1)', 0), ('e/(greatest witnessed steps)', 2)):
        result[name] = []
        for e in (1, 2, 3, 10):
            s = 90 * e - offset
            value = ratio(3, s, e)
            result[name].append({'round': s + 1, 'e': e, 'exact': str(value), 'decimal': float(value)})
    a = Fraction(1, 90)
    result['m=3 exact fixed-share limit at 1/90'] = int((1 - (1 - a) ** 2) / a ** 2)
    a = Fraction(1, 10)
    result['m=4 exact fixed-share limit at 1/10'] = int((1 - (1 - a) ** 3) / a ** 3)
    result['rod count at one degree'] = 1 / tan(pi / 360)
    return result


def compare_raw(derived, raw):
    fields = (set(derived) | set(raw)) - {'p1', 'sources'}
    changes = sorted(k for k in fields if derived.get(k) != raw.get(k))
    for name in sorted(set(derived['sources']) | set(raw['sources'])):
        if derived['sources'].get(name) != raw['sources'].get(name):
            changes.append(name)
    return changes


def profile_inputs(growth, round_):
    # Cache only identical holdings, names and roster membership on the same
    # start. Each law is still grown independently through every frozen round.
    n = growth.n_knots[round_]
    payload = (growth.n_dist[round_], growth.members[round_], growth.S.places[:n], growth.S.parents[:n])
    return hashlib.sha256(repr(payload).encode()).hexdigest()


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--pilot', action='store_true')
    parser.add_argument('--output', type=Path, default=HERE / 'roster_counts.json')
    args = parser.parse_args()
    cap = 3 * 1024 ** 3
    resource.setrlimit(resource.RLIMIT_AS, (cap, cap))
    start_time = perf_counter()

    with gzip.open(RAW, 'rt') as stream:
        raw_rows = json.load(stream)
    keyed = {(r['start'], r['law'], r['round']): r for r in raw_rows}
    assert len(keyed) == len(raw_rows), 'duplicate keys in original rows'
    with CENSUS.open() as stream:
        census = json.load(stream)
    plans = [(f'census:{i}', row, rounds, m, census[i]['stars'])
             for row, ids, rounds, m in START_ROWS for i in ids]
    plans.append(('touching-5', 'five mutually sharing', (6, 9, 12), 5, five_knot_start()))
    stages, mismatches, growth_times = [], [], []
    p2, m_read, holder_extras_raw, holder_all, pairs_by_start = (Counter() for _ in range(5))
    other_denominators, widest_offsets, dense = Counter(), Counter(), Counter()
    selected_sources_checked = 0
    previous_start = None
    reuse = 0
    raw_pure_shifts = Counter()
    for (start, row, rounds, m, stars), law in product(plans, LAWS):
        if args.pilot:
            if law != 'L0' or start not in PILOT_ROUNDS:
                continue
            rounds = PILOT_ROUNDS[start]
        if start != previous_start:
            cached_counts = {}
            previous_start = start
        grow_start = perf_counter()
        growth = kwr.Grown(start, kwr.make_law(law), max(rounds), S=kwr.pm.from_stars(stars), parts_every_round=False)
        growth_time = perf_counter() - grow_start
        growth_times.append([start, law, max(rounds), round(growth_time, 3)])
        for round_ in rounds:
            stage_start = perf_counter()
            key = (start, law, round_)
            if not growth.reached(round_):
                mismatches.append([key, 'round not reached independently', growth.stop, growth.ended])
                continue
            holdings_key = (round_, profile_inputs(growth, round_))
            if holdings_key in cached_counts:
                saved, parts = cached_counts[holdings_key]
                expected = {**saved, 'law': law}
                reuse += 1
                reused_from = saved['law']
            else:
                expected, parts = recount(growth, start, law, row, round_, m)
                cached_counts[holdings_key] = expected, parts
                reused_from = None
            original = keyed.get(key)
            if original is None or 'not reached' in original:
                mismatches.append([key, 'original row missing or not reached'])
            elif (fields := compare_raw(expected, original)):
                mismatches.append([key, fields])
            selected_sources_checked += len(expected['sources'])
            stage = {k: expected[k] for k in ('start', 'row', 'law', 'round', 'm', 'P6 parts read from an end: near = far = e + 1')}
            stage['parts'] = parts
            stage['identical holdings and members already read under'] = reused_from
            stage['knots in history'] = growth.n_knots[round_]
            stage['recount seconds'] = round(perf_counter() - stage_start, 3)
            stage['raw P2'] = expected.get('P2 every extra member, every e')
            stages.append(stage)
            if m:
                p2[f'{law} {row} {stage["raw P2"]}'] += 1
            for part in parts:
                for value, freq in part['m read from extra members'].items():
                    m_read[f'{law} {row}, {len(parts)} parts, m read {value}'] += freq
                if law == 'L0':
                    for d, freq in part['holder minus twice witnessed steps, all source pairs'].items():
                        holder_all[d] += freq
                    pairs_by_start.update(part['pairs of different extras, starts share a distinction and step difference'])
                    for row3, row4 in part['dense linear checks [row 3 form, row 4 form]']:
                        dense[f'{row}: matches linear rule up to penultimate count'] += row3 if row == 'row 3' else row4
            if law == 'L0':
                for token, freq in expected['P5 holder minus twice witnessed, by witnessed steps'].items():
                    holder_extras_raw[int(token.split(':')[1])] += freq
                if m:
                    for name, src in expected['sources'].items():
                        if name.startswith('extra ') and not name.endswith('holder steps'):
                            nf = src['near, far, widest by e']
                            greatest = len(nf) - 1
                            for e, _, far, widest in nf[1:-1]:
                                preceding = nf[e + 1][2] - (m - 1)
                                other_denominators[str(preceding == widest)] += 1
                                if preceding != widest:
                                    widest_offsets[greatest - e] += 1
                                assert widest == max(far, preceding)
                    pure_sources = (src for name, src in expected['sources'].items() if name.startswith('pure sum '))
                    extra = next(src for name, src in expected['sources'].items()
                                 if name.startswith('extra ') and not name.endswith('holder steps'))
                    extra_windows = extra['near, far, widest by e']
                    for src in pure_sources:
                        pure_windows = src['near, far, widest by e']
                        greatest = len(pure_windows) - 1
                        for e, near, far, _ in pure_windows:
                            _, next_near, _, _ = extra_windows[e + 1]
                            _, _, prior_far, _ = extra_windows[e]
                            raw_pure_shifts[f'e={0 if e == 0 else "positive"}, near delta {near - next_near}'] += 1
                            raw_pure_shifts[f'D-e={greatest - e if greatest - e < 2 else "at least 2"}, far delta {far - prior_far}'] += 1
            if args.pilot:
                print(key, 'knots', stage['knots in history'], 'members', sum(p['members'] for p in parts),
                      'grow seconds', round(growth_time, 3), 'recount seconds', stage['recount seconds'], flush=True)
        if not args.pilot:
            print(start, law, 'recounted through', max(rounds), 'elapsed seconds', round(perf_counter() - start_time, 1), flush=True)

    checked_keys = {(r['start'], r['law'], r['round']) for r in stages}
    if not args.pilot:
        assert checked_keys == set(keyed), 'recounted stage keys differ from original stage keys'
    result = {
        'scope': 'Independent Part A recount of witnessed and holder steps, with holder paths in the history and targets in the source’s witnessed part. The P1 claim is checked separately.',
        'stages checked': len(stages), 'raw source rows compared': selected_sources_checked,
        'stages grown independently with identical holdings and membership reused for step counts': reuse,
        'members counted as sources under each reading, including identical stages': sum(
            p['members'] for stage in stages for p in stage['parts']
        ),
        'source pairs counted under each reading, including identical stages': sum(
            p['source pairs under each reading'] for stage in stages for p in stage['parts']
        ),
        'source windows computed under both readings, including identical stages': sum(
            p['source windows including both readings'] for stage in stages for p in stage['parts']
        ),
        'raw stage mismatches besides P1': mismatches,
        'stages': stages,
        'P2 counts': dict(p2), 'm read from each extra': dict(m_read),
        'L0 holder minus twice witnessed steps, original extra-source subset': dict(holder_extras_raw),
        'L0 holder minus twice witnessed steps, all ordered source pairs': dict(holder_all),
        'L0 different extra pairs, starting knots share a distinction and step difference': dict(pairs_by_start),
        'L0 widest-window ending before the greatest steps matches': dict(other_denominators),
        'L0 widest-window misses by greatest steps minus e': dict(widest_offsets),
        'L0 pure versus extra near and far shift': dict(raw_pure_shifts),
        'L0 dense extra profiles': dict(dense),
        'fixed-share arithmetic': fixed_shares(),
        'single process memory cap bytes': cap, 'recount seconds total': round(perf_counter() - start_time, 3),
        'peak resident MiB': round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1),
        'growth seconds by start, law and final round': growth_times,
    }
    if args.pilot:
        print(json.dumps({k: v for k, v in result.items() if k not in ('stages', 'growth seconds by start, law and final round')}, indent=1))
    else:
        with args.output.open('w') as stream:
            json.dump(result, stream, indent=1)
            stream.write('\n')


if __name__ == '__main__':
    main()
