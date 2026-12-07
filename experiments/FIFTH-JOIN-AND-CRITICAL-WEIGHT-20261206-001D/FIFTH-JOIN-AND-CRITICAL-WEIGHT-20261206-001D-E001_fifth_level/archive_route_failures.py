"""Record one exact directed refusal each way for every reached saved 320 pair."""

from collections import defaultdict
from itertools import product
from time import perf_counter

from fifth_routes import bits, positions
from fourth_archive import DirectedCosts, PREVIOUS, RESULTS, file_sha, object_sha, read, save


def blocked(d, x, source, target):
    for u, v in product(source, target):
        direct, via = int(d[u, v]), int(d[u, x] + d[x, v])
        if direct != via:
            assert direct < via
            return u, v, direct, via
    return None


def main():
    start = perf_counter()
    topology = RESULTS / 'sources/w100-n320-topology.json.gz'
    document = read(topology)
    bank = read(PREVIOUS / 'sources/w100-n320-bank.json.gz')
    geometry = DirectedCosts(tuple(map(tuple, bank['base'])))
    assert object_sha(bank['base']) == document['base_sha256']
    roles = document['fourth_role_spellings']
    buckets, by_measured, by_cut = defaultdict(int), defaultdict(int), defaultdict(int)
    sought = tuple(document['known_fourth_role_ids'])
    axes = [bits(row['axes']) for row in roles]
    cuts = [bits(row['actual_cut_indices']) for row in roles]
    for i, (a, c) in enumerate(zip(axes, cuts, strict=True)):
        for v in positions(a):
            buckets[v] |= 1 << i
            by_measured[v] |= 1 << i
        for k in positions(c):
            by_cut[k] |= 1 << i
    ledger, use_w, uncut_w, old_sizes = [], 0, 0, 0
    for x, block in sorted(buckets.items()):
        rest = block
        for i in positions(block):
            rest ^= 1 << i
            own = tuple(positions(axes[i] ^ (1 << x)))
            matches = rest
            for v in own:
                matches &= ~by_measured[v]
            old_sizes += matches.bit_count()
            involving = tuple(roles[i]['role_ids']) == sought
            uncut_w += matches.bit_count() if involving else sum(tuple(roles[j]['role_ids']) == sought for j in positions(matches))
            for c in positions(cuts[i]):
                matches &= ~by_cut[c]
            for j in positions(matches):
                other = tuple(positions(axes[j] ^ (1 << x)))
                left, right = blocked(geometry.distances, x, own, other), blocked(geometry.distances, x, other, own)
                assert left is not None and right is not None
                with_w = involving or tuple(roles[j]['role_ids']) == sought
                use_w += with_w
                ledger.append((x, i, j, with_w, left, right))
    compact = document['fifth_geometry']
    assert old_sizes == compact['one_measured_original'] == 97_979
    assert len(ledger) == compact['one_original_and_disjoint_lower_causes'] == 32_051
    assert len({(i, j) for _, i, j, *_ in ledger}) == len(ledger)
    write = RESULTS / 'sources/w100-n320-route-failures.json.gz'
    save(write, {'source_topology_sha256': file_sha(topology), 'same_distinct_physical_pairings': len(ledger),
                 'one_shared_before_cut_requirements': old_sizes, 'with_paid_W_only_shared': uncut_w,
                 'with_paid_W_and_32_distinct_causes': use_w,
                 'columns': ['shared_original', 'left_physical_index', 'right_physical_index', 'includes_W',
                             'first_left_right_cost_failure', 'first_right_left_cost_failure'],
                 'cost_failure_columns': ['u', 'v', 'least_cost', 'cost_via_shared'], 'rows': ledger,
                 'seconds': perf_counter()-start})
    print(write, file_sha(write), 'W with one shared / with disjoint 32', uncut_w, use_w, 'seconds', perf_counter()-start, flush=True)


if __name__ == '__main__':
    main()
