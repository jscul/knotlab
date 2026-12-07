"""An exact overlap obstruction on the already scored 64-payer frame."""

from collections import defaultdict
from hashlib import sha256
from time import perf_counter
import json

from earlier import ARTIFACTS, FirstJoin, Section, canonical, file_sha, holds_pair, pair_donors, read, save
from job import lower_input, paths
from recovery_fast_job import short_rows


def overlap_bound(firsts):
    by_sign = defaultdict(set)
    for i, row in enumerate(firsts):
        for pin in row.signs:
            by_sign[pin].add(i)
    shapes = defaultdict(set)
    old_types = defaultdict(set)
    for i, a in enumerate(firsts):
        partners = set.union(*(by_sign[p] for p in a.signs))
        for j in sorted(k for k in partners if k > i):
            b = firsts[j]
            if len(set(a.public) & set(b.public)) != 1:
                continue
            public = set(a.public) | set(b.public)
            measured = set(a.measured + b.measured)
            if len(measured) not in (3, 4) or measured & public:
                continue
            pins = canonical((*a.signs, *b.signs, *((name, 1) for name in measured)))
            if pins is None or {h for _, h in a.feeds+b.feeds} & dict(pins).keys():
                continue
            # Preserve every possible source, even if it later fails a complete
            # original query or cannot supply four different lower omissions.
            universe = public | measured
            panels = [universe, *(universe - {q} for q in sorted(measured))]
            masks = tuple(sum(1 << v for v in row) for row in panels)
            for key in (*a.signs, *b.signs):
                old_types[key].add(tuple(sorted(public)))
                shapes[key].update(masks)
    totals = []
    for key, rows in sorted(shapes.items()):
        x, _ = key
        indices = defaultdict(int)
        unique = tuple(sorted(rows))
        for j, m in enumerate(unique):
            for v in range(m.bit_length()):
                if v != x and m >> v & 1:
                    indices[v] |= 1 << j
        whole = (1 << len(unique)) - 1
        potential = 0
        example = None
        for i, m in enumerate(unique):
            excluded = 0
            for v, panel_members in indices.items():
                if m >> v & 1:
                    excluded |= panel_members
            still = (whole ^ ((1 << (i + 1)) - 1)) & ~excluded
            potential += still.bit_count()
            if still and example is None:
                j = (still & -still).bit_length() - 1
                example = (hex(m), hex(unique[j]))
        totals.append({'public_sign': key, 'number_of_possible_original_panels': len(unique),
                       'prior_public_name_sets': sorted(old_types[key]),
                       'number_of_pairs_in_overlap_overapproximation': potential,
                       'first_possible_nonrefuted_masks': example})
    return totals


def main():
    start = perf_counter()
    lower = lower_input(800, 160)
    issued, _ = paths('w800-n160-r64')
    prior = read(issued)
    assert prior['base_sha256'] == lower.source['base_sha256']
    donors = pair_donors(lower.rows)
    public = tuple(sorted(donors))
    selected = tuple(public[r] for r in prior['recovery_as_bounded_subframe']['opened_payer_ranks'])
    with Section(lower.rows) as board:
        old, count = short_rows(board, donors, selected, FirstJoin, holds_pair)
    assert len(old) == prior['recovery_as_bounded_subframe']['retained_first_sources']
    t = overlap_bound(old)
    n = sum(x['number_of_pairs_in_overlap_overapproximation'] for x in t)
    result = {'prior_recovery_bank_sha256': file_sha(issued), 'held_public_pairs': len(public), 'enrolled_public_pairs': len(selected),
              'source_digest': sha256(json.dumps([(s.public, s.feeds, s.signs, s.cuts) for s in old], separators=(',', ':')).encode()).hexdigest(),
              'one_measured_overlap_shape_upper_bound': n, 'groups': t,
              'whole_bounded_subframe_excluded': n == 0, 'seconds': perf_counter()-start}
    out = ARTIFACTS / 'calibration/w800-n160-r64-overlap-obstruction.json'
    save(out, result)
    print(out, file_sha(out), 'structural upper bound', n, 'elapsed', result['seconds'], flush=True)


if __name__ == '__main__':
    main()
