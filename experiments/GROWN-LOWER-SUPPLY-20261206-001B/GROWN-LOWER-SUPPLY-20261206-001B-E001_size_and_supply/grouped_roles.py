"""Group exact signed supply queries without collapsing physical spellings."""

from argparse import ArgumentParser
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from functools import lru_cache
import json
from math import comb
from pathlib import Path
import resource
from time import perf_counter

from screen_supply import (FirstJoin, Section, describe_parent, digest, first_source_rows, flags, holds_pair, indices,
                           joined_masks, lower_roster, pair_donors, parents_on, public_window, raw_blocks, read_input,
                           require, signed_states, source_snapshot, variants_on, write_output)


FAMILIES = ('A', 'C')
KINDS = ('AA', 'AC', 'CC')
ORDER = ('CC', 'AC', 'AA')


def masks(pins):
    zero = one = 0
    for name, bit in pins:
        if bit:
            one |= 1 << name
        else:
            zero |= 1 << name
    return zero, one


def pins_from(zero, one):
    return tuple((n, (one >> n) & 1) for n in indices(zero | one))


class ParentFeasibility:
    """The stock parent constructor uses only presence, never the full model."""

    def __init__(self, board):
        self.base = board.base
        self.sat = board.board
        self.intact = board.guards
        self.cut = tuple(tuple(-guard if i == omission else guard for i, guard in enumerate(board.guards))
                         for omission in range(len(board.guards)))

    def witness(self, values, omitted=None):
        if values is None:
            return None
        active = self.intact if omitted is None else self.cut[omitted]
        return True if self.sat.solve(assumptions=[*active, *(v+1 if b else -(v+1) for v, b in values)]) else None


class Cohorts:
    """Cache feasibility, constructing a complete model only for a certificate."""

    def __init__(self, board):
        self.ref = board
        self.board = board.board
        self.row_names = tuple(sum(1 << n for n in law) for law in board.base)
        self.guards = board.guards
        self.without = tuple(tuple(-g if i == cut else g for i, g in enumerate(board.guards)) for cut in range(len(board.guards)))
        self.intact = lru_cache(maxsize=262144)(self._intact)
        self.release = lru_cache(maxsize=262144)(self._release)

    def _has(self, zero, one, active):
        if zero & one:
            return False
        return self.board.solve(assumptions=[*active, *(-(v+1) for v in indices(zero)), *(v+1 for v in indices(one))])

    def _intact(self, zero, one):
        return self._has(zero, one, self.guards)

    def _release(self, zero, one, cut):
        if zero & one:
            return False
        row = self.row_names[cut]
        active = self.without[cut]
        return self._has(zero | row, one, active) or self._has(zero, one | row, active)

    def model(self, zero, one, cut=None):
        if cut is None:
            return self.ref.witness(pins_from(zero, one))
        row = self.row_names[cut]
        for z, o in ((zero | row, one), (zero, one | row)):
            if (z & o) == 0:
                witness = self.ref.witness(pins_from(z, o), cut)
                if witness is not None:
                    return witness
        return None


class MeasuredGroup:
    """Physical members of one measured signed setting and public-name list."""

    def __init__(self, key, ids, variants, parents):
        pins, public = key
        self.pins = pins
        self.public = public
        self.ids = tuple(ids)
        self.zero, self.one = masks(pins)
        self.names = frozenset(v for v, _ in pins)
        active = [0, 0]
        by_cut = defaultdict(int)
        by_bundle = defaultdict(lambda: [0, 0])
        c_jobs = defaultdict(int)
        family_number = {'A': 0, 'C': 1}
        for off, variant_id in enumerate(ids):
            bit = 1 << off
            v = variants[variant_id]
            family = family_number[v.family]
            p = parents[v.parent]
            active[family] |= bit
            physical_cuts = tuple(sorted(p.cuts))
            by_bundle[physical_cuts][family] |= bit
            for cut in physical_cuts:
                by_cut[cut] |= bit
            if v.family == 'C':
                for slot, cut in enumerate(p.cuts):
                    role = p.leaves[slot//2]
                    own = role.feeds[slot%2][1]
                    cross = role.feeds[1-slot%2][1]
                    c_jobs[(cut, own, cross)] |= bit
        self.active = tuple(active)
        self.mass = tuple(v.bit_count() for v in active)
        self.by_cut = dict(by_cut)
        self.by_bundle = tuple((bundle, tuple(bits)) for bundle, bits in by_bundle.items())
        self.a_jobs = tuple(sorted(((cut, blob & active[0]) for cut, blob in by_cut.items() if blob & active[0]),
                                  key=lambda row: (-row[1].bit_count(), row[0])))
        self.c_jobs = tuple(sorted(c_jobs.items(), key=lambda row: (-row[1].bit_count(), row[0])))

    def cut_forbidden(self, cuts):
        missing = 0
        for cut in cuts:
            missing |= self.by_cut.get(cut, 0)
        return missing

    def viable(self, zero, one, cohorts):
        left, right = self.active
        for cut, population in self.a_jobs:
            if left & population and not cohorts.release(zero, one, cut):
                left &= ~population
        for (cut, own, cross), population in self.c_jobs:
            if right & population and not cohorts.release(zero | (1 << own), one | (1 << cross), cut):
                right &= ~population
        return left, right

    def before(self, index):
        at = bisect_left(self.ids, index)
        return (1 << at)-1


def groups_of(parents, variants):
    buckets = defaultdict(list)
    for i, v in enumerate(variants):
        require(v.held_output == 0, 'A normalized parent has the wrong output sign')
        p = parents[v.parent]
        buckets[(v.pins, tuple(sorted(p.public)))].append(i)
    return tuple(MeasuredGroup(key, ids, variants, parents) for key, ids in buckets.items())


def family_products(l, r):
    a, c = l
    b, d = r
    return a*b, a*d+c*b, c*d


def disjoint_counts(g, h, available_g=None, available_h=None):
    left = g.active if available_g is None else available_g
    right = h.active if available_h is None else available_h
    if not (left[0] | left[1]) or not (right[0] | right[1]):
        return 0, 0, 0
    if g.by_cut.keys().isdisjoint(h.by_cut):
        return family_products(tuple(m.bit_count() for m in left), tuple(m.bit_count() for m in right))
    if len(g.by_bundle) > len(h.by_bundle):
        g, h, left, right = h, g, right, left
    aa = ac = cc = 0
    for cuts, (a_bits, c_bits) in g.by_bundle:
        la, lc = (a_bits & left[0]).bit_count(), (c_bits & left[1]).bit_count()
        if la or lc:
            permitted = ~h.cut_forbidden(cuts)
            ra, rc = (permitted & right[0]).bit_count(), (permitted & right[1]).bit_count()
            aa += la*ra
            ac += la*rc+lc*ra
            cc += lc*rc
    return aa, ac, cc


class Matching:
    def __init__(self, groups):
        self.groups = groups
        self.shared = defaultdict(int)
        self.named = defaultdict(int)
        self.signed = defaultdict(int)
        self.totals_by_shared = defaultdict(lambda: [0, 0])
        for number, group in enumerate(groups):
            stamp = 1 << number
            for v, b in group.pins:
                self.named[v] |= stamp
                self.signed[v, b] |= stamp
                if v in group.public:
                    self.shared[v, b] |= stamp
                    total = self.totals_by_shared[v, b]
                    total[0] += group.mass[0]
                    total[1] += group.mass[1]

    def public_counts(self):
        result = Counter()
        for (v, b), (a, c) in self.totals_by_shared.items():
            for kind, total in zip(KINDS, (comb(a, 2), a*c, comb(c, 2)), strict=True):
                result[kind+'_public_group_comparisons'] += total
                result['public_group_comparisons'] += total
            if b == 0:
                result['opposite_relative_public_group_comparisons'] += (a+c)*sum(self.totals_by_shared.get((v, 1), (0, 0)))
        return result

    def overlap_mask(self, group, shared):
        hits = 0
        for v in group.names-{shared}:
            hits |= self.named[v]
        return hits

    def incompatible(self, group, old_rows):
        """Other groups that would pin one original written row to one sign."""
        bad = 0
        for row in old_rows:
            z, o = group.zero & row, group.one & row
            if (z == 0) == (o == 0):
                continue
            bits = row ^ (z or o)
            sign = int(bool(o))
            if bits == 0:
                raise ValueError('A measured parent alone violates a written knot')
            remainder = iter(indices(bits))
            covers = self.signed[next(remainder), sign]
            for v in remainder:
                covers &= self.signed[v, sign]
            bad |= covers
        return bad

    def comparisons(self, first, group):
        for name in group.public:
            value = int(bool(group.one & (1 << name)))
            nonoverlap = ~self.overlap_mask(group, name)
            for sign in (0, 1):
                other = self.shared[name, value ^ sign] & nonoverlap
                other >>= first+1
                for offset in indices(other):
                    yield (name, value), first+1+offset, sign

    def edge_counts(self):
        aligned = opposite = 0
        for i, g in enumerate(self.groups):
            for name in g.public:
                value = int(bool(g.one & (1 << name)))
                clear = ~self.overlap_mask(g, name)
                aligned += ((self.shared[name, value] & clear) >> (i+1)).bit_count()
                opposite += ((self.shared[name, value ^ 1] & clear) >> (i+1)).bit_count()
        return aligned, opposite


def raw_counts(counts, prefix, result):
    counts[prefix+'raw_eight_distinct'] += sum(result)
    for kind, n in zip(KINDS, result, strict=True):
        counts[prefix+kind+'_raw_eight_distinct'] += n


def first_direction(g, h, left, right, variants, parents, kind):
    for off in indices(left[0] | left[1]):
        physical = g.ids[off]
        family = variants[physical].family
        if family not in kind:
            continue
        right_family = kind[1] if family == kind[0] else kind[0]
        allowed = right[FAMILIES.index(right_family)] & ~h.cut_forbidden(parents[variants[physical].parent].cuts)
        first = bisect_right(h.ids, physical)
        bits = allowed >> first
        if bits:
            return physical, h.ids[first+(bits & -bits).bit_length()-1]
    return None


def first_for(g, h, left, right, variants, parents, kind):
    options = (first_direction(g, h, left, right, variants, parents, kind),
               first_direction(h, g, right, left, variants, parents, kind))
    return min(candidate for candidate in options if candidate is not None)


def exact_rank(matching, variants, parents, target, counts):
    sort_kind, label, vi, vj = target
    kind = ORDER[sort_kind]
    family_index = KINDS.index(kind)
    passed = sum(counts[k+'_raw_eight_distinct'] for k in ORDER[:sort_kind])
    for index, g in enumerate(matching.groups):
        for token, j, opposite in matching.comparisons(index, g):
            if opposite or token > label:
                continue
            h = matching.groups[j]
            count = disjoint_counts(g, h)[family_index]
            if token < label:
                passed += count
                continue
            left_filter = ~g.before(vi)
            right_filter = ~h.before(vi)
            after = disjoint_counts(g, h, tuple(v & left_filter for v in g.active), tuple(v & right_filter for v in h.active))
            passed += count-after[family_index]
            for k, other in ((g, h), (h, g)):
                p = bisect_left(k.ids, vi)
                if p >= len(k.ids) or k.ids[p] != vi:
                    continue
                family = variants[vi].family
                other_family = kind[1] if family == kind[0] else kind[0]
                mask = other.active[FAMILIES.index(other_family)] & ~other.cut_forbidden(parents[variants[vi].parent].cuts)
                interval = other.before(vj) & ~other.before(vi+1)
                passed += (mask & interval).bit_count()
    return passed+1


def certificate(rank, kind, shared, i, j, zero, one, variants, parents, cohorts, root_id, width):
    rows = [(variants[v], parents[variants[v].parent]) for v in (i, j)]
    witnesses = []
    for v, p in rows:
        for slot, cut in enumerate(p.cuts):
            z, o = zero, one
            if v.family == 'C':
                role = p.leaves[slot//2]
                z |= 1 << role.feeds[slot%2][1]
                o |= 1 << role.feeds[1-slot%2][1]
            state = cohorts.model(z, o, cut)
            require(state is not None, 'A grouped eight-cut certificate has no complete model')
            row = {'lower_index': cut, 'states_hex': signed_states(state, width)}
            if v.family == 'A':
                replaced = v.replaced
                old = dict(p.pins)[replaced]
                allowed = tuple(b for b in (0, 1) if cohorts.release(z | ((1 << replaced) if b == 0 else 0),
                                                                           o | ((1 << replaced) if b == 1 else 0), cut))
                row['replaced_original_sensitivity'] = {'name': replaced, 'old_sign': old, 'possible_return_values': allowed,
                                                         'old_sign_possible_in_a_return': old in allowed, 'used_for_qualification': False}
            witnesses.append(row)
    full = cohorts.model(zero, one)
    require(full is not None and len({v['lower_index'] for v in witnesses}) == 8, 'Invalid grouped intact or eight-cut witness')
    fixed = pins_from(zero, one)
    original_word = ''.join(str(b) for _, b in fixed)
    h1, h2 = ({h for s in row.leaves for _, h in s.feeds} for _, row in rows)
    return {'rank': rank, 'case_id': f'{root_id}-eight-{rank:08d}', 'family': kind, 'shared_public': shared,
            'signed_original_pins': fixed, 'relative_sign': 1, 'complete_originals_hex': signed_states(full, width),
            'signed_original_words': [original_word, original_word.translate(str.maketrans('01', '10'))],
            'signed_output_values': [[0, 0], [1, 1]], 'cut_originals_hex': witnesses,
            'parents': [describe_parent(v, p) for v, p in rows],
            'original_footprints_intersection': sorted(rows[0][1].footprint & rows[1][1].footprint),
            'earlier_hidden_names_intersection': sorted(h1 & h2), 'physical_variant_indices': (i, j)}


def first_certificate(winner, groups, variants, parents, cohorts, counts, root_id, width):
    key, zero, one = winner
    kind_id, shared, i, j = key
    rank = exact_rank(groups, variants, parents, key, counts)
    require(1 <= rank <= counts['raw_eight_distinct'], 'The ordered grouped witness does not lie in the original menu')
    return certificate(rank, ORDER[kind_id], shared, i, j, zero, one, variants, parents, cohorts, root_id, width)


def proper_original_diagnostic(candidate, cohorts, base):
    names = tuple(v for v, _ in candidate['signed_original_pins'])
    known = next((law for law in base if set(law) <= set(names)), None)
    if known:
        return {'status': 'incomplete_proper_original_subpanel', 'axes': names, 'written_knot_inside': known, 'forbidden_partial_word': '000'}
    width = len(names)
    for w in range(1 << (width-1)):
        word = format(w, f'0{width}b')
        z, o = masks(zip(names, map(int, word), strict=True))
        if not cohorts.intact(z, o):
            return {'status': 'incomplete_proper_original_subpanel', 'axes': names, 'forbidden_word': word}
    return {'status': 'complete_original_only_projection', 'axes': names, 'normal_sign_assignments_checked': 1 << (width-1)}


def first_bits(bits, keep):
    if keep <= 0:
        return 0
    if bits.bit_count() <= keep:
        return bits
    lower, upper = 0, bits.bit_length()
    while lower < upper:
        mid = (lower+upper)//2
        if (bits & ((1 << mid)-1)).bit_count() >= keep:
            upper = mid
        else:
            lower = mid+1
    return bits & ((1 << lower)-1)


def ordered_handoff(board, parents, variants, root_id, n, limit, raw_prefix=None):
    """Keep original raw-rank order while evaluating right-hand measured groups in blocks."""
    grouped = groups_of(parents, variants)
    membership = [None]*len(variants)
    for group, member in enumerate(grouped):
        for offset, physical in enumerate(member.ids):
            membership[physical] = group, offset

    def place(ids, local):
        return sum(1 << ids[i] for i in indices(local))

    @lru_cache(maxsize=256)
    def global_members(group):
        return sum(1 << i for i in grouped[group].ids)

    cohorts = Cohorts(board)

    @lru_cache(maxsize=32768)
    def retained(left, right):
        a, b = grouped[left], grouped[right]
        zero, one = a.zero | b.zero, a.one | b.one
        if not cohorts.intact(zero, one):
            return None
        own, cross = a.viable(zero, one, cohorts), b.viable(zero, one, cohorts)
        return own[0] | own[1], cross[0] | cross[1]

    counts = Counter()
    selected = []
    raw_masks = joined_masks(parents, variants)
    for kind in ORDER:
        for shared, first, block in raw_blocks(parents, variants, raw_masks, ordered_kind=kind):
            initial = counts['signed_candidates_checked']
            if raw_prefix is not None:
                block = first_bits(block, raw_prefix-initial)
                if not block:
                    break
            size = block.bit_count()
            remaining = block
            passing = 0
            li, off = membership[first]
            while remaining:
                second = (remaining & -remaining).bit_length()-1
                ri, _ = membership[second]
                section = remaining & global_members(ri)
                remaining ^= section
                keep = retained(li, ri)
                if keep is None:
                    counts['signed_intact_refused'] += section.bit_count()
                    continue
                counts['signed_intact'] += section.bit_count()
                if (keep[0] >> off) & 1:
                    passing |= section & place(grouped[ri].ids, keep[1])
            counts['signed_candidates_checked'] += size
            found = passing.bit_count()
            counts['signed_cuts_pass'] += found
            for second in indices(passing):
                if len(selected) == limit:
                    break
                ri, _ = membership[second]
                a, b = grouped[li], grouped[ri]
                rank = initial + size - (block >> second).bit_count() + 1
                row = certificate(rank, kind, shared, first, second, a.zero | b.zero, a.one | b.one,
                                  variants, parents, cohorts, root_id, n)
                row['proper_original_projection_separate_diagnostic'] = proper_original_diagnostic(row, cohorts, board.base)
                selected.append(row)
                print(json.dumps({'stage': 'ordered_signed_witness', 'roster': root_id, 'rank': rank, 'family': kind,
                                  'original_projection': row['proper_original_projection_separate_diagnostic']['status']}), flush=True)
            if len(selected) == limit or (raw_prefix is not None and counts['signed_candidates_checked'] == raw_prefix):
                break
        if len(selected) == limit or (raw_prefix is not None and counts['signed_candidates_checked'] == raw_prefix):
            break
    counts['signed_cuts_refused'] = counts['signed_intact']-counts['signed_cuts_pass']
    counts['signed_passes_saved'] = len(selected)
    counts['distinct_intact_cofactor_queries'] = cohorts.intact.cache_info().misses
    counts['distinct_omission_cofactor_queries'] = cohorts.release.cache_info().misses
    counts['prefix_is_complete_through_rank'] = counts['signed_candidates_checked']
    return dict(counts), selected


class OriginalPanels:
    """Remember an explicit missing subword as an obstruction for larger panels."""

    def __init__(self, cohorts):
        self.cohorts = cohorts
        self.results = {}
        self.cores = {}

    def check(self, names):
        if names in self.results:
            return self.results[names]
        axes = tuple(indices(names))
        for smaller, lost in self.cores.items():
            if names & smaller == smaller:
                row = {'status': 'incomplete_original_panel', 'forbidden_original_pins': lost, 'subsumed': True}
                break
        else:
            row = None
            for w in range(1 << (len(axes)-1)):
                word = format(w, f'0{len(axes)}b')
                z, o = masks(zip(axes, map(int, word), strict=True))
                if self.cohorts.intact(z, o):
                    continue
                # A remembered Boolean answer may not be the one solved most
                # recently. Recreate exactly these assumptions before using a core.
                require(not self.cohorts._has(z, o, self.cohorts.guards), 'A remembered original obstruction is not reproducible')
                core = self.cohorts.board.get_core() or ()
                signed = {abs(p)-1: int(p > 0) for p in core if abs(p) <= self.cohorts.ref.width}
                if signed:
                    z, o = masks(tuple(sorted(signed.items())))
                for v in tuple(indices(z | o)):
                    bit = ~(1 << v)
                    if not self.cohorts.intact(z & bit, o & bit):
                        z &= bit
                        o &= bit
                missing = pins_from(z, o)
                require(bool(missing) and not self.cohorts.intact(z, o), 'A lower obstruction loses its signature')
                self.cores[z | o] = missing
                row = {'status': 'incomplete_original_panel', 'forbidden_original_pins': missing, 'subsumed': False}
                break
            if row is None:
                row = {'status': 'complete_original_panel', 'normal_sign_assignments_checked': 1 << (len(axes)-1)}
        self.results[names] = row
        return row


def structural_ranks(targets, variants, parents):
    requested = defaultdict(list)
    for tag, (order, label, vi, vj) in enumerate(targets):
        requested[order, label, vi].append((tag, vj))
    maps = joined_masks(parents, variants)
    before = 0
    ranks = [None]*len(targets)
    for k, kind in enumerate(ORDER):
        for shared, i, block in raw_blocks(parents, variants, maps, ordered_kind=kind):
            for tag, vj in requested.pop((k, shared, i), ()):
                require((block >> vj) & 1, 'The grouped certificate is absent from the registered raw block')
                ranks[tag] = before + block.bit_count() - (block >> vj).bit_count()+1
            if not requested:
                return ranks
            before += block.bit_count()
    raise ValueError('A grouped certificate has no registered raw rank')


def proper_handoff(board, parents, variants, root_id, n, limit=1, excluded=(), family_order=False):
    """Exhaust only group edges whose original union contains no written knot."""
    groups = groups_of(parents, variants)
    matching = Matching(groups)
    cohorts = Cohorts(board)
    panels = OriginalPanels(cohorts)
    counts = Counter()
    profiles = []
    signed = []
    chosen = set(excluded)
    names = tuple(g.zero | g.one for g in groups)
    own_bad = sum(1 << i for i, owner in enumerate(names) if any(owner & row == row for row in cohorts.row_names))
    original_bad = lru_cache(maxsize=2048)(lambda index: panel_conflicts(index, names, own_bad, matching, cohorts.row_names))
    miss = lru_cache(maxsize=2048)(lambda index: matching.incompatible(groups[index], cohorts.row_names))
    family_presence = tuple(sum(1 << i for i, g in enumerate(groups) if g.mass[f]) for f in (0, 1))
    started = perf_counter()
    identified = []
    for family in (ORDER if family_order else (None,)):
        family_slot = None if family is None else KINDS.index(family)
        for index, g in enumerate(groups):
            if (own_bad >> index) & 1:
                continue
            allowed_families = family_partners(family, g.mass, family_presence)
            if not allowed_families:
                continue
            blocked, sign_blocks = original_bad(index), miss(index)
            for shared in g.public:
                value = int(bool(g.one & (1 << shared)))
                allowed = matching.shared[shared, value] & allowed_families & ~matching.overlap_mask(g, shared) & ~blocked
                for offset in indices(allowed >> (index+1)):
                    j = index+1+offset
                    counts['aligned_group_edges_without_a_written_original_triple'] += 1
                    require(((sign_blocks >> j) & 1) == 0, 'A written row survives the original-only filter')
                    other = groups[j]
                    z, o = g.zero | other.zero, g.one | other.one
                    if not cohorts.intact(z, o):
                        continue
                    left, right = g.viable(z, o, cohorts), other.viable(z, o, cohorts)
                    good = disjoint_counts(g, other, left, right)
                    passed = sum(good) if family_slot is None else good[family_slot]
                    if not passed:
                        continue
                    counts['signed_parent_group_pairs'] += 1
                    counts['signed_spellings_in_these_groups'] += passed
                    panel = names[index] | names[j]
                    profiles.append((index, j, (shared, value), good, panel, family))
                    if panel in chosen:
                        continue
                    measured = panels.check(panel)
                    if measured['status'] != 'complete_original_panel':
                        continue
                    kind = family or next(k for k in ORDER if good[KINDS.index(k)])
                    a, b = first_for(g, other, left, right, variants, parents, kind)
                    identified.append(((ORDER.index(kind), (shared, value), a, b), z, o, panel, measured))
                    chosen.add(panel)
                    print(json.dumps({'stage': 'fully_free_original_panel', 'roster': root_id, 'family': kind,
                                      'read': tuple(indices(panel)), 'variant_ids': (a, b), 'new_panels': len(identified)}), flush=True)
                    if len(identified) == limit:
                        break
                if len(identified) == limit:
                    break
            if index % 256 == 0:
                print(json.dumps({'stage': 'original_panels_only', 'roster': root_id, 'family': family, 'group': index, 'groups': len(groups),
                                  'signed_settings': counts['signed_parent_group_pairs'], 'unsigned_panels': len(panels.results),
                                  'seconds': perf_counter()-started}), flush=True)
            if len(identified) == limit:
                break
        if len(identified) == limit:
            break
    certificates = []
    if identified:
        ranks = structural_ranks([v[0] for v in identified], variants, parents)
        for rank, ((kind_order, shared, a, b), z, o, panel, measured) in zip(ranks, identified, strict=True):
            case = certificate(rank, ORDER[kind_order], shared, a, b, z, o, variants, parents, cohorts, root_id, n)
            case['proper_original_projection_separate_diagnostic'] = measured | {'axes': tuple(indices(panel))}
            certificates.append(case)
    for panel, outcome in sorted(panels.results.items()):
        signed.append({'id': panel, 'axes': tuple(indices(panel)), **outcome})
    counts['distinct_unsigned_original_panels'] = len(signed)
    counts['distinct_subsuming_original_obstructions'] = len(panels.cores)
    counts['signed_passes_saved'] = len(certificates)
    tables = {'signed_group_settings': profiles, 'unsigned_original_panels': signed,
              'group_index_definition': 'groups_of: first occurrence in original variants_on order',
              'original_panels_exhausted': len(identified) < limit, 'panel_order': ORDER if family_order else 'group_then_shared_public',
              'new_panel_limit': limit, 'earlier_unsigned_panels_excluded': tuple(tuple(indices(panel)) for panel in sorted(excluded))}
    return dict(counts), certificates, tables


def family_partners(family, mass, presence):
    if family is None:
        return -1
    if family in ('AA', 'CC'):
        i = FAMILIES.index(family[0])
        return presence[i] if mass[i] else 0
    return (presence[1] if mass[0] else 0) | (presence[0] if mass[1] else 0)


def panel_conflicts(index, names, own_bad, matching, rows):
    blocked = own_bad
    for row in rows:
        if row & names[index]:
            remainder = iter(indices(row & ~names[index]))
            containing = matching.named[next(remainder)]
            for v in remainder:
                containing &= matching.named[v]
            blocked |= containing
    return blocked


def evaluate(board, parents, variants, root_id, n):
    beginning = perf_counter()
    grouped = groups_of(parents, variants)
    matching = Matching(grouped)
    aligned_edges, opposite_edges = matching.edge_counts()
    print(json.dumps({'stage': 'grouped_population', 'roster': root_id, 'groups': len(grouped), 'aligned_group_edges': aligned_edges,
                      'opposite_group_edges': opposite_edges, 'elapsed_seconds': perf_counter()-beginning}), flush=True)
    loop_started = perf_counter()
    counts = matching.public_counts()
    cohorts = Cohorts(board)
    singles = set()
    winning = None
    no_simple_obstruction = None
    for i, g in enumerate(grouped):
        bad = matching.incompatible(g, cohorts.row_names)
        for token, j, opposite in matching.comparisons(i, g):
            other = grouped[j]
            prefix = 'opposite_relative_' if opposite else ''
            counts[prefix+'measured_group_pairs'] += 1
            counts[prefix+'sole_shared_measured_public'] += sum(g.mass)*sum(other.mass)
            raw = disjoint_counts(g, other)
            raw_counts(counts, prefix, raw)
            number = sum(raw)
            if not number:
                continue
            counts[prefix+'group_pairs_with_raw_eight'] += 1
            if opposite:
                continue
            zero, one = g.zero | other.zero, g.one | other.one
            singles.add(zero | (one << n))
            counts['signed_candidates_checked'] += number
            if ((bad >> j) & 1) or not cohorts.intact(zero, one):
                counts['joint_original_violates_written_row'] += number if ((bad >> j) & 1) else 0
                counts['signed_intact_refused'] += number
                continue
            counts['group_pairs_with_intact'] += 1
            counts['signed_intact'] += number
            left, right = g.viable(zero, one, cohorts), other.viable(zero, one, cohorts)
            successes = disjoint_counts(g, other, left, right)
            counts['signed_cuts_refused'] += number-sum(successes)
            if not any(successes):
                continue
            counts['group_pairs_with_signed_eight'] += 1
            counts['signed_cuts_pass'] += sum(successes)
            has_subrow = any((zero | one) & row == row for row in cohorts.row_names)
            if has_subrow:
                counts['signed_pass_but_incomplete_written_original_subpanel'] += sum(successes)
            for kind, members in zip(KINDS, successes, strict=True):
                if not members:
                    continue
                counts[kind+'_signed_cuts_pass'] += members
                order = ORDER.index(kind)
                earliest = (order, token)
                relevant = winning is None or earliest <= winning[0][:2]
                alternative = not has_subrow and (no_simple_obstruction is None or earliest <= no_simple_obstruction[0][:2])
                if relevant or alternative:
                    key = (*earliest, *first_for(g, other, left, right, variants, parents, kind))
                    if relevant and (winning is None or key < winning[0]):
                        winning = key, zero, one
                    if alternative and (no_simple_obstruction is None or key < no_simple_obstruction[0]):
                        no_simple_obstruction = key, zero, one
        if i+1 == len(grouped) or (i+1) % 256 == 0:
            print(json.dumps({'stage': 'grouped_signed', 'roster': root_id, 'groups_done': i+1, 'total_groups': len(grouped),
                              'group_edges_done': counts['measured_group_pairs']+counts['opposite_relative_measured_group_pairs'],
                              'total_group_edges': aligned_edges+opposite_edges, 'loop_seconds': perf_counter()-loop_started,
                              'raw_eight_aligned_so_far': counts['raw_eight_distinct'], 'signed_so_far': counts['signed_cuts_pass']}), flush=True)
    counts['unique_measured_signed_groups'] = len(grouped)
    counts['distinct_aligned_joint_settings_at_eight'] = len(singles)
    counts['wrong_measured_overlap'] = counts['public_group_comparisons'] - counts['sole_shared_measured_public']
    counts['reused_lower_cause'] = counts['sole_shared_measured_public'] - counts['raw_eight_distinct']
    counts['opposite_relative_wrong_measured_overlap'] = counts['opposite_relative_public_group_comparisons']-counts['opposite_relative_sole_shared_measured_public']
    counts['opposite_relative_direct_closing_polarity_mismatch'] = counts['opposite_relative_sole_shared_measured_public']
    counts['signed_unopened'] = counts['raw_eight_distinct']-counts['signed_candidates_checked']
    counts['distinct_intact_cofactor_queries'] = cohorts.intact.cache_info().misses
    counts['distinct_omission_cofactor_queries'] = cohorts.release.cache_info().misses
    require(counts['measured_group_pairs'] == aligned_edges and counts['opposite_relative_measured_group_pairs'] == opposite_edges
            and counts['signed_unopened'] == 0 and counts['signed_candidates_checked'] == counts['signed_intact_refused']+counts['signed_intact']
            and counts['signed_intact'] == counts['signed_cuts_refused']+counts['signed_cuts_pass'], 'Grouped counts fail to partition the menu')
    certificates = []
    for mark in (winning, no_simple_obstruction):
        if mark is None or (certificates and mark == winning):
            continue
        record = first_certificate(mark, matching, variants, parents, cohorts, counts, root_id, n)
        record['proper_original_projection_separate_diagnostic'] = proper_original_diagnostic(record, cohorts, board.base)
        certificates.append(record)
    return dict(counts), certificates


def main():
    ap = ArgumentParser(description=__doc__)
    ap.add_argument('--input', type=Path, required=True)
    ap.add_argument('--activation', required=True)
    ap.add_argument('--target', required=True)
    ap.add_argument('--compare', type=Path)
    ap.add_argument('--handoff-limit', type=int)
    ap.add_argument('--raw-prefix-limit', type=int)
    ap.add_argument('--proper-handoff', action='store_true')
    ap.add_argument('--proper-limit', type=int, default=1)
    ap.add_argument('--exclude-panels', type=Path)
    ap.add_argument('--output', type=Path, required=True)
    args = ap.parse_args()
    require(args.raw_prefix_limit is None or (args.handoff_limit is not None and args.raw_prefix_limit > 0), 'An ordered handoff needs a positive raw prefix')
    require(args.output.name.startswith('grouped_') and args.output.suffixes[-2:] == ['.json', '.gz'], 'Use an owned grouped receipt path')
    overall = perf_counter()
    base, n, root_id, binding = source_snapshot(args.input, args.activation, args.target)
    base = lower_roster(base)
    donors = pair_donors(base)
    window = public_window(tuple(donors), n)
    with Section(base) as board:
        sources, first_counts = first_source_rows(board, donors, window['pairs'], FirstJoin, holds_pair)
        first_elapsed = perf_counter()-overall
        print(json.dumps({'stage': 'first_sources', 'roster': root_id, 'rows': len(sources), 'seconds': first_elapsed}), flush=True)
        parents, parent_counts = parents_on(ParentFeasibility(board), sources)
        variants = variants_on(parents)
        second = perf_counter()
        print(json.dumps({'stage': 'parents', 'roster': root_id, 'rows': len(parents), 'variants': len(variants),
                          'seconds': second-overall, 'peak_rss_kib': resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}), flush=True)
        extra = {}
        if args.proper_handoff:
            require(args.handoff_limit is None, 'Choose an ordered signed or a proper-original handoff')
            counts, certificates, extra = proper_handoff(board, parents, variants, root_id, n)
        elif args.handoff_limit is None:
            counts, certificates = evaluate(board, parents, variants, root_id, n)
        else:
            require(0 < args.handoff_limit <= 8, 'Use one to eight ordered candidates for a handoff')
            counts, certificates = ordered_handoff(board, parents, variants, root_id, n, args.handoff_limit, args.raw_prefix_limit)
    finishes = perf_counter()
    timings = {'first_sources': first_elapsed, 'parents': second-overall-first_elapsed, 'grouped': finishes-second, 'all': finishes-overall}
    report = {'schema_version': 1, 'roster_id': root_id, 'base': base, 'base_sha256': digest(base), 'n': n, 'source_receipt': binding, 'public_pair_frame': window,
              'first_source_counts': first_counts, 'parent_counts': parent_counts, 'candidate_variants': dict(Counter(v.family for v in variants)),
              'counts': counts, 'ordered_certificates': certificates, 'new_draws': 0, 'native_upper_writes': 0,
              'timing_seconds': timings, 'peak_rss_kib': resource.getrusage(resource.RUSAGE_SELF).ru_maxrss, **extra}
    if args.handoff_limit is not None or args.proper_handoff:
        from screen_validate import check_positive
        scope = 'proper_original_grouped_diagnostic' if args.proper_handoff else 'exact_original_order_grouped_handoff_prefix'
        report.update(passing_candidates=certificates, fully_classified_signed_menu=False, scope=scope,
                      raw_growth_draws=0, native_upper_candidates_opened=0, handoff_raw_prefix_limit=args.raw_prefix_limit)
        for row in certificates:
            check_positive(report, row)
    if args.compare:
        old, old_hash = read_input(args.compare)
        require(old['base_sha256'] == report['base_sha256'] and old['fully_classified_signed_menu'], 'Reference cell is not this completed baseline')
        common = tuple(k for k in old['counts'] if not (k.startswith('distinct_') or k == 'signed_passes_saved'))
        for k in common:
            require(old['counts'][k] == counts.get(k, 0), f'The grouped count disagrees with the closed serial receipt at {k}')
        report['closed_serial_agreement'] = {'path': str(args.compare), 'sha256': old_hash, 'fields_checked': common}
    result = write_output(args.output, report)
    print(json.dumps({'roster': root_id, 'sha256': result, 'counts': counts, 'timing_seconds': timings,
                      'certificate_ranks': [x['rank'] for x in certificates], 'peak_rss_kib': report['peak_rss_kib']}), flush=True)


if __name__ == '__main__':
    main()
