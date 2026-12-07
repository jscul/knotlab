"""Enumerate physical pairings using the two directed route predicates."""

from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import islice

import numpy as np


@dataclass(frozen=True, slots=True)
class Panel:
    identity: tuple
    measured: int
    lower_cuts: int


def bits(items):
    result = 0
    for item in items:
        result |= 1 << item
    return result


def positions(mask):
    while mask:
        point = mask & -mask
        yield point.bit_length() - 1
        mask ^= point


def outer_panels(roles):
    result = []
    for index, role in enumerate(roles):
        proof = role['proof']
        measured = bits(v for v, _ in proof['signed_original_pins'])
        cuts = bits(row['lower_index'] for row in proof['cut_originals_hex'])
        assert cuts.bit_count() == 8
        result.append(Panel((index,), measured, cuts))
    return result


def materialize_fourths(roles, claims):
    menu = {}
    for other, (x, first, second) in claims:
        one, two = roles[first], roles[second]
        assert one.measured & two.measured == 1 << x and not one.lower_cuts & two.lower_cuts
        key = (first, second)
        assert key not in menu
        menu[key] = (Panel(key, one.measured | two.measured, one.lower_cuts | two.lower_cuts), x, other)
    return [menu[key] for key in sorted(menu)]


def masks_in_shared_group(geometry, shared, relevant, membership):
    d, dom = geometry.distances, geometry.calculate_dominators()
    columns = np.array(relevant)
    wanted = 1 << shared
    combined = {}
    for a in relevant:
        via_forward = d[a, shared] + d[shared, columns]
        via_reverse = d[columns, shared] + d[shared, a]
        bad_left = d[a, columns] != via_forward
        bad_right = d[columns, a] != via_reverse
        weak_left = weak_right = strong_left = strong_right = 0
        for j, b in enumerate(relevant):
            if bad_left[j]:
                weak_left |= membership[b]
            if bad_right[j]:
                weak_right |= membership[b]
            if not dom[a][b] & wanted:
                strong_left |= membership[b]
            if not dom[b][a] & wanted:
                strong_right |= membership[b]
        assert not (weak_left & ~strong_left or weak_right & ~strong_right)
        combined[a] = weak_left, weak_right, strong_left, strong_right
    return combined


def candidates(geometry, panels, *, limit=None, anchor=None):
    """Exact counts even when the ordered emitted route spellings are capped."""
    participants = defaultdict(list)
    for i, p in enumerate(panels):
        for shared in positions(p.measured):
            participants[shared].append(i)
    totals, output = Counter(), defaultdict(list)
    for shared, ids in sorted(participants.items()):
        if len(ids) < 2:
            continue
        local = [panels[i] for i in ids]
        shared_bit = 1 << shared
        private = [p.measured ^ shared_bit for p in local]
        membership, cuts = defaultdict(int), defaultdict(int)
        anchor_rows = 0
        for i, p in enumerate(local):
            row_bit = 1 << i
            for name in positions(private[i]):
                membership[name] |= row_bit
            for cause in positions(p.lower_cuts):
                cuts[cause] |= row_bit
            if p.identity == anchor:
                anchor_rows |= row_bit
        forbidden = masks_in_shared_group(geometry, shared, tuple(sorted(membership)), membership)
        blocked_axes, blocked_cuts = {}, {}
        later = (1 << len(local)) - 1
        for i, part in enumerate(local):
            later ^= 1 << i
            if private[i] not in blocked_axes:
                used = left = right = strong_left = strong_right = 0
                for name in positions(private[i]):
                    used |= membership[name]
                    a, b, c, d = forbidden[name]
                    left |= a
                    right |= b
                    strong_left |= c
                    strong_right |= d
                blocked_axes[private[i]] = used, left, right, strong_left, strong_right
            same, left, right, strong_left, strong_right = blocked_axes[private[i]]
            eligible = later & ~same
            totals['one_measured_original'] += eligible.bit_count()
            if not eligible:
                continue
            if part.lower_cuts not in blocked_cuts:
                repeated = 0
                for cause in positions(part.lower_cuts):
                    repeated |= cuts[cause]
                blocked_cuts[part.lower_cuts] = repeated
            eligible &= ~blocked_cuts[part.lower_cuts]
            totals['one_original_and_disjoint_lower_causes'] += eligible.bit_count()
            l, r = eligible & ~left, eligible & ~right
            ls, rs = eligible & ~strong_left, eligible & ~strong_right
            totals['weak_forward'] += l.bit_count()
            totals['weak_reverse'] += r.bit_count()
            totals['strict_forward'] += ls.bit_count()
            totals['strict_reverse'] += rs.bit_count()
            weak, strict = l & r, ls & rs
            assert not strict & ~weak
            local_anchors = later if part.identity == anchor else anchor_rows
            groups = (strict & local_anchors, (weak ^ strict) & local_anchors, strict & ~local_anchors, (weak ^ strict) & ~local_anchors)
            for label, selected in enumerate(groups):
                totals[('known_parent_strict', 'known_parent_weak_only', 'strict', 'weak_only')[label]] += selected.bit_count()
                count = limit - len(output[label]) if limit is not None else None
                output[label].extend((shared, ids[i], ids[j]) for j in islice(positions(selected), count))
    totals['both_directions'] = sum(totals[k] for k in ('known_parent_strict', 'known_parent_weak_only', 'strict', 'weak_only'))
    reached = [(tag, row) for tag in sorted(output) for row in output[tag]]
    if limit is not None:
        reached = reached[:limit]
    return dict(totals), reached
