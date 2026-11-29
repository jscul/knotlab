"""Exhaustive K1–K3 and part checks on two samples of small meeting patterns."""

import argparse
from collections import Counter
from dataclasses import dataclass
from heapq import heapify, heappop, heappush
from itertools import combinations, count
import json
from pathlib import Path
from random import Random


def indexes(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def submasks(mask):
    subset = mask
    while True:
        yield subset
        if subset == 0:
            return
        subset = (subset - 1) & mask


@dataclass(frozen=True)
class Pattern:
    real_knots: int
    holders: tuple

    @property
    def all_knots(self):
        return (2 << self.real_knots) - 1

    @property
    def all_distinctions(self):
        return (1 << len(self.holders)) - 1

    def adjacency(self, allowed):
        adj = [0] * (self.real_knots + 1)
        for i in indexes(allowed):
            u, v = self.holders[i]
            adj[u] |= 1 << v
            adj[v] |= 1 << u
        return adj

    def incidence(self):
        holds = [0] * self.real_knots
        for i, (u, v) in enumerate(self.holders):
            holds[u] |= 1 << i
            if v < self.real_knots:
                holds[v] |= 1 << i
        return holds

    def cut_and_inside(self, selected):
        cut = inside = 0
        for i, (u, v) in enumerate(self.holders):
            contains_u, contains_v = (selected >> u) & 1, (selected >> v) & 1
            if contains_u != contains_v:
                cut |= 1 << i
            elif contains_u:
                inside |= 1 << i
        return cut, inside


def grow_component(adj, scope, start):
    joined, pending = 0, start
    while pending:
        next_bit = pending & -pending
        joined |= next_bit
        pending = (pending | adj[next_bit.bit_length() - 1]) & scope & ~joined
    return joined


def components(adj, scope):
    while scope:
        joined = grow_component(adj, scope, scope & -scope)
        yield joined
        scope ^= joined


def original_draw(rng):
    """Reconstruct the recorded proposals and validity filters for coverage accounting."""
    for proposals in count(1):
        n = rng.randint(3, 6)
        width = rng.randint(n + 2, 13)
        holders = []
        for _ in range(width):
            if rng.random() < 0.3:
                holders.append((rng.randrange(n), n))
            else:
                holders.append(tuple(sorted(rng.sample(range(n), 2))))
        pattern = Pattern(n, tuple(holders))
        meetings = [h for h in holders if h[1] != n]
        if len(set(meetings)) != len(meetings):
            continue
        if min(mask.bit_count() for mask in pattern.incidence()) < 3:
            continue
        adj = pattern.adjacency(pattern.all_distinctions)
        if grow_component(adj, pattern.all_knots, 1) == pattern.all_knots:
            return pattern, proposals


def fresh_draw(rng, n):
    """Propose shared distinctions first, then fill the minimum arities and add loose ones."""
    for proposals in count(1):
        probability = rng.choice((0.25, 0.5, 0.75))
        shared = [pair for pair in combinations(range(n), 2) if rng.random() < probability]
        degree = Counter(k for meeting in shared for k in meeting)
        loose = [(k, n) for k in range(n) for _ in range(max(0, 3 - degree[k]))]
        budget = 13 - len(shared) - len(loose)
        if budget < int(not loose):
            continue
        extra = rng.randint(int(not loose), budget)
        loose.extend((rng.randrange(n), n) for _ in range(extra))
        holders = shared + loose
        rng.shuffle(holders)
        pattern = Pattern(n, tuple(holders))
        adj = pattern.adjacency(pattern.all_distinctions)
        if grow_component(adj, pattern.all_knots, 1) == pattern.all_knots:
            return pattern, proposals


class PackedStates:
    """Bit number x stores the truth value for the assignment encoded by x."""

    def __init__(self, width):
        self.width = width
        self.all_distinctions = (1 << width) - 1
        self.all_rows = (1 << (1 << width)) - 1
        self.positive = []
        for i in range(width):
            stride = 1 << i
            column = ((1 << stride) - 1) << stride
            for power in range(i + 1, width):
                column |= column << (1 << power)
            self.positive.append(column)
        self.negative = [self.all_rows ^ col for col in self.positive]

    def erase_one(self, rows, i):
        return (rows | (rows >> (1 << i))) & self.negative[i]

    def project(self, rows, erase):
        for i in indexes(erase):
            rows = self.erase_one(rows, i)
        return rows

    def individually_constrained(self, rows):
        """One projection per retained set, with omitted assignment bits set to zero."""
        tables = [0] * (self.all_distinctions + 1)
        constrained = bytearray(len(tables))
        tables[-1] = rows
        for fixed in range(self.all_distinctions, -1, -1):
            if fixed != self.all_distinctions:
                omitted = self.all_distinctions ^ fixed
                bit = omitted & -omitted
                tables[fixed] = self.erase_one(tables[fixed | bit], bit.bit_length() - 1)
            constrained[fixed] = tables[fixed].bit_count() < 1 << fixed.bit_count()
        return constrained

    def one_knot(self, incident):
        sees_zero = sees_one = 0
        for i in indexes(incident):
            sees_one |= self.positive[i]
            sees_zero |= self.negative[i]
        return sees_zero & sees_one


def raw_truth_tables(incident, width):
    """Enumerate whole assignments with integer values at each knot."""
    nae = bytearray((1 << width) // 8)
    parity = bytearray(len(nae))
    for assignment in range(1 << width):
        ones = [assignment & at for at in incident]
        index, bit = divmod(assignment, 8)
        if all(0 < observed < at for observed, at in zip(ones, incident)):
            nae[index] |= 1 << bit
        if all(observed.bit_count() % 2 == 0 for observed in ones):
            parity[index] |= 1 << bit
    return int.from_bytes(nae, 'little'), int.from_bytes(parity, 'little')


def canonical_sets(constrained, nonempty):
    if not nonempty:
        return set()
    return {
        fixed for fixed in range(1, len(constrained))
        if constrained[fixed] and all(not constrained[fixed ^ (1 << i)] for i in indexes(fixed))
    }


def combine_knot_tables(tables, incident):
    real = (1 << len(incident)) - 1
    part_holds = [0] * (real + 1)
    part_rows = [tables.all_rows] * (real + 1)
    rows_at = [tables.one_knot(at) for at in incident]
    for selected in range(1, real + 1):
        bit = selected & -selected
        k = bit.bit_length() - 1
        part_holds[selected] = part_holds[selected ^ bit] | incident[k]
        part_rows[selected] = part_rows[selected ^ bit] & rows_at[k]
    return part_holds, part_rows


def tree_colours(pattern, adj, part, free, incident):
    """Return the colour-one knots exactly when the tree criterion predicts failure."""
    if part >> pattern.real_knots or free.bit_count() != part.bit_count() - 1:
        return None
    one, zero = 0, part & -part
    pending = zero
    while pending:
        bit = pending & -pending
        new = adj[bit.bit_length() - 1] & ~(one | zero)
        if zero & bit:
            one |= new
        else:
            zero |= new
        pending = (pending ^ bit) | new
    for i in indexes(incident & ~free):
        u, v = pattern.holders[i]
        ends = (1 << u) | (1 << v)
        if ends & part == ends and (ends & one).bit_count() == 1:
            return None
    return one


def check_parts(pattern, tables, incident, direct_constrained):
    """Compare the global and partwise decisions of K1, using exact local truth tables."""
    tally = Counter()
    real = (1 << pattern.real_knots) - 1
    part_holds, part_rows = combine_knot_tables(tables, incident)
    by_parts = bytearray(len(direct_constrained))
    using_outside_lemma = bytearray(len(direct_constrained))
    fails_at = {}
    for fixed in range(len(direct_constrained)):
        free = tables.all_distinctions ^ fixed
        adj = pattern.adjacency(free)
        for part in components(adj, pattern.all_knots):
            tally['parts'] += 1
            scope = part & real
            local = part_holds[scope]
            local_free = local & free
            projected = tables.project(part_rows[scope], local_free)
            denied = (1 << (tables.width - local_free.bit_count())) - projected.bit_count()
            colouring = tree_colours(pattern, adj, part, local_free, local)
            assert bool(denied) == (colouring is not None), (pattern, fixed, part)
            if part > real:
                tally['outside parts'] += 1
                assert not denied
            if not denied:
                continue
            # Each colour gives one forbidden assignment on the incident fixed distinctions.
            tally['failing parts'] += 1
            tally['failing parts with a knot having no fixed distinctions'] += any(
                not (incident[k] & fixed) for k in indexes(scope)
            )
            local_fixed = local & fixed
            ones = sum(1 << i for i in indexes(local_fixed)
                       if any(colouring >> k & 1 for k in pattern.holders[i]))
            assert local_fixed and denied == 2 << (tables.width - local.bit_count())
            assert not (projected >> ones) & 1
            assert not (projected >> (ones ^ local_fixed)) & 1
            by_parts[fixed] = 1
            using_outside_lemma[fixed] |= part <= real
            fails_at.setdefault(fixed, []).append(part)
    assert by_parts == direct_constrained == using_outside_lemma
    return tally, by_parts, using_outside_lemma, fails_at


def candidate_sets(pattern, bonds):
    """Read cuts by enumeration, and read candidate bonds by two independent listings."""
    real = (1 << pattern.real_knots) - 1
    whole_adj = pattern.adjacency(pattern.all_distinctions)
    cuts = {}
    from_listed_meetings, from_colourings = set(), set()
    tally = Counter()
    for selected in range(1, real + 1):
        if grow_component(whole_adj, selected, selected & -selected) != selected:
            continue
        cut, inside = pattern.cut_and_inside(selected)
        rest = pattern.all_knots ^ selected
        outside_joined = grow_component(whole_adj, rest, 1 << pattern.real_knots) == rest
        cuts[selected] = (cut, outside_joined)

        for fixed_inside in submasks(inside):
            free_inside = inside ^ fixed_inside
            adj = pattern.adjacency(free_inside)
            if grow_component(adj, selected, selected & -selected) == selected:
                fixed = cut | fixed_inside
                if fixed in bonds:
                    from_listed_meetings.add(fixed)

        candidate_distinctions = []
        for colour in submasks(selected ^ (selected & -selected)):
            crossing, _ = pattern.cut_and_inside(colour)
            tree = crossing & inside
            if tree.bit_count() != selected.bit_count() - 1:
                continue
            adj = pattern.adjacency(tree)
            if grow_component(adj, selected, selected & -selected) == selected:
                fixed = cut | (inside ^ tree)
                candidate_distinctions.append(fixed)
                if fixed in bonds:
                    from_colourings.add(fixed)
        tally['joined sets'] += 1
        if len(candidate_distinctions) > 1:
            tally['joined sets with more than one tree-rule candidate'] += 1
        if candidate_distinctions:
            assert len({fixed in bonds for fixed in candidate_distinctions}) == 1, (pattern, selected)
    assert from_listed_meetings == from_colourings == bonds
    return cuts, from_listed_meetings, from_colourings, tally


def paths_meeting_members(adj, places, u, v):
    """All simple real-knot paths avoiding the two members themselves."""
    scope = ((1 << len(places)) - 1) ^ (1 << u) ^ (1 << v)
    starts, ends = adj[u] & scope, adj[v] & scope

    def extend(path, remaining, cost):
        k = path[-1]
        if ends >> k & 1:
            yield cost, path
            return
        for next_k in indexes(adj[k] & remaining):
            yield from extend(path + (next_k,), remaining ^ (1 << next_k), cost + places[next_k] - 2)

    for k in indexes(starts):
        yield from extend((k,), scope ^ (1 << k), places[k] - 2)


def archived_tie_choice(adj, places, u, v):
    """Reproduce the archived member-search tie order without calling the archived reader."""
    scope = ((1 << len(places)) - 1) ^ (1 << u) ^ (1 << v)
    heap = [(places[k] - 2, k, (k,)) for k in indexes(adj[u] & scope)]
    heapify(heap)
    best = {k: cost for cost, k, _ in heap}
    while heap:
        cost, k, path = heappop(heap)
        if best[k] != cost:
            continue
        if adj[v] >> k & 1:
            return cost, path
        for next_k in indexes(adj[k] & scope):
            total = cost + places[next_k] - 2
            if next_k not in best or total < best[next_k]:
                best[next_k] = total
                heappush(heap, (total, next_k, path + (next_k,)))
    return None, ()


def minimum_size(distinctions):
    return min((fixed.bit_count() for fixed in distinctions), default=None)


def check_pairs(pattern, incident, nae, parity, cuts, listed, coloured, record):
    tally = Counter()
    short_readings = Counter()
    loose_holders = sorted({u for u, v in pattern.holders if v == pattern.real_knots})
    places = [at.bit_count() for at in incident]
    adj = pattern.adjacency(pattern.all_distinctions)
    for u, v in combinations(loose_holders, 2):
        tally['all loose-holder pairs'] += 1

        def hits_both(fixed):
            return bool(fixed & incident[u] and fixed & incident[v])

        nae_min = minimum_size(fixed for fixed in nae if hits_both(fixed))
        parity_for_pair = [fixed for fixed in parity if hits_both(fixed)]
        par_min = minimum_size(parity_for_pair)
        canonical_parity_min = minimum_size(fixed for fixed in parity_for_pair if fixed.bit_count() >= 3)
        cut_min = minimum_size(cut for cut, _ in cuts.values() if hits_both(cut))
        assert cut_min == par_min
        assert all(joined for cut, joined in cuts.values() if hits_both(cut) and cut.bit_count() == cut_min)
        assert nae_min is None or (par_min is not None and par_min <= nae_min)
        assert minimum_size(fixed for fixed in listed if hits_both(fixed)) == nae_min
        assert minimum_size(fixed for fixed in coloured if hits_both(fixed)) == nae_min
        tally['parity minima of one distinction'] += par_min == 1
        tally['parity minima of two distinctions'] += par_min == 2
        if par_min is not None and par_min < 3:
            gap = (par_min, canonical_parity_min, nae_min)
            short_readings[str(gap)] += 1
            reverses = nae_min is not None and (canonical_parity_min is None or canonical_parity_min > nae_min)
            tally['pairs where the canonical parity lower bound reverses'] += reverses
            kind = 'example of reversed canonical parity lower bound' if reverses else 'example of short parity minimum'
            if kind not in record:
                def minimum_witness(fixed_sets, size):
                    return next((list(indexes(fixed)) for fixed in sorted(fixed_sets) if fixed.bit_count() == size), None)

                record[kind] = {
                    'holders': pattern.holders, 'outside': pattern.real_knots, 'members': [u, v],
                    'least cut size': cut_min, 'canonical parity minimum size': canonical_parity_min,
                    'NAE minimum size': nae_min,
                    'short parity witness': minimum_witness(parity_for_pair, par_min),
                    'canonical parity witness': minimum_witness(parity_for_pair, canonical_parity_min),
                    'NAE witness': minimum_witness((fixed for fixed in nae if hits_both(fixed)), nae_min),
                }

        w, chosen = archived_tie_choice(adj, places, u, v)
        paths = list(paths_meeting_members(adj, places, u, v))
        assert w == min((cost for cost, _ in paths), default=None)
        if w is not None:
            assert (w, chosen) in paths
            for cost, path in paths:
                if cost != w:
                    continue
                cut, rest_joined = cuts[sum(1 << k for k in path)]
                assert hits_both(cut) and cut.bit_count() == w + 2
                tally['tied cheapest paths'] += 1
                if rest_joined:
                    assert cut in nae and nae_min <= w + 2
                    tally['cheapest paths whose rest was joined'] += 1
                else:
                    tally['cheapest paths whose rest was disconnected'] += 1
                    tally['cheapest paths with disconnected rest whose cuts were knots'] += cut in nae

        if nae_min is None:
            tally['pairs omitted before the archived reader comparisons because no NAE bond exists'] += 1
            tally['omitted no-bond pairs with finite W'] += w is not None
            tally['omitted no-bond pairs with a parity bond'] += par_min is not None
        else:
            tally['pairs eligible for both archived modes of the tree-rule reader'] += 1
            tally['archived parity comparisons with one distinction'] += par_min == 1
            tally['archived parity comparisons with two distinctions'] += par_min == 2
            if w is None:
                tally['pairs omitted by the archived bounded reader because W is undefined'] += 1
            elif not cuts[sum(1 << k for k in chosen)][1]:
                tally['pairs omitted by the archived bounded reader because the chosen rest is disconnected'] += 1
            else:
                tally['pairs eligible for both archived modes of the bounded reader'] += 1
        if w is not None and (nae_min is None or nae_min > w + 2):
            kind = 'undefined NAE minimum with finite W' if nae_min is None else 'finite NAE minimum above W + 1'
            tally[kind] += 1
            record.setdefault(kind, {'holders': pattern.holders, 'outside': pattern.real_knots, 'members': [u, v],
                                     'W': w, 'chosen path': chosen, 'NAE size': nae_min, 'parity size': par_min})
    return tally, short_readings


def scan(pattern, record, short_readings=None):
    tables = PackedStates(len(pattern.holders))
    incident = pattern.incidence()
    nae_rows, parity_rows = raw_truth_tables(incident, tables.width)
    if not nae_rows:
        return Counter({'patterns with no allowed NAE state': 1})
    nae_constrained = tables.individually_constrained(nae_rows)
    parity_constrained = tables.individually_constrained(parity_rows)
    nae = canonical_sets(nae_constrained, bool(nae_rows))
    parity = canonical_sets(parity_constrained, bool(parity_rows))
    tally, by_parts, using_outside_lemma, fails_at = check_parts(pattern, tables, incident, nae_constrained)
    assert nae == canonical_sets(by_parts, bool(nae_rows)) == canonical_sets(using_outside_lemma, bool(nae_rows))
    for fixed in nae:
        assert len(fails_at[fixed]) == 1
        selected, = fails_at[fixed]
        cut, inside = pattern.cut_and_inside(selected)
        assert cut == (fixed & ~inside)
        assert fixed.bit_count() == cut.bit_count() + inside.bit_count() - selected.bit_count() + 1
    cuts, listed, coloured, structural_tally = candidate_sets(pattern, nae)
    tally.update(structural_tally)
    pair_tally, short_scope = check_pairs(pattern, incident, nae, parity, cuts, listed, coloured, record)
    tally.update(pair_tally)
    if short_readings is not None:
        short_readings.update(short_scope)
    tally['patterns with an allowed NAE state'] += 1
    tally['NAE states'] += nae_rows.bit_count()
    tally['fixed sets including the empty set'] += 1 << tables.width
    tally['NAE knots'] += len(nae)
    tally['parity minimal constrained sets'] += len(parity)
    return tally


def outside_control(pattern, fixed, values, tally):
    """Check fixed values directly by projecting the knots in the outside part."""
    free = pattern.all_distinctions ^ fixed
    adj = pattern.adjacency(free)
    outside = grow_component(adj, pattern.all_knots, 1 << pattern.real_knots)
    tables = PackedStates(len(pattern.holders))
    incident = pattern.incidence()
    allowed = tables.all_rows
    local = 0
    for k in indexes(outside & ((1 << pattern.real_knots) - 1)):
        allowed &= tables.one_knot(incident[k])
        local |= incident[k]
        mask = fixed & incident[k]
        if mask == 0:
            tally['outside control knots needing both values'] += 1
        elif values & mask in (0, mask):
            tally['outside control knots needing one value'] += 1
        else:
            tally['outside control knots with no unmet need'] += 1
    projected = tables.project(allowed, local & free)
    assert (projected >> values) & 1, (pattern, fixed, values, outside)
    tally['outside control parts'] += 1
    tally['outside control parts containing at least one real knot'] += outside.bit_count() > 1


def run_sample(seed, draw, patterns, controls):
    rng = Random(seed)
    tally, control_tally, short_readings = Counter(), Counter(), Counter()
    roster = Counter()
    examples = {}
    for number in range(patterns):
        pattern, proposals = draw(rng, number)
        tally['pattern proposals including rejections'] += proposals
        tally.update(scan(pattern, examples, short_readings))
        roster[f'{pattern.real_knots} knots, {len(pattern.holders)} distinctions'] += 1
    for number in range(controls):
        pattern, proposals = draw(rng, number)
        control_tally['outside control proposals including rejections'] += proposals
        fixed = sum(1 << i for i in range(len(pattern.holders)) if rng.random() < 0.5)
        values = sum(rng.randrange(2) << i for i in indexes(fixed))
        outside_control(pattern, fixed, values, control_tally)
    for label in ('patterns with no allowed NAE state', 'cheapest paths whose rest was disconnected',
                  'pairs omitted by the archived bounded reader because the chosen rest is disconnected',
                  'undefined NAE minimum with finite W', 'finite NAE minimum above W + 1'):
        tally.setdefault(label, 0)
    return {'seed': seed, 'patterns by size': dict(roster), 'pattern checks': dict(tally),
            'outside checks': dict(control_tally),
            'short readings by (least cut size, canonical parity minimum size, NAE minimum size)': dict(short_readings),
            'examples': examples}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pilot', action='store_true', help='Stop after four patterns and 25 controls per stream.')
    args = parser.parse_args()
    patterns, controls = (4, 25) if args.pilot else (150, 2000)
    original = run_sample(20261129, lambda rng, _: original_draw(rng), patterns, controls)
    print('Archived draw stream', original['pattern checks'], original['outside checks'], flush=True)
    fresh = run_sample(3178291, lambda rng, k: fresh_draw(rng, 3 + k % 4), patterns, controls)
    print('Independent draw stream', fresh['pattern checks'], fresh['outside checks'], flush=True)
    if not args.pilot:
        output = Path(__file__).with_name('pattern_checks.json')
        output.write_text(json.dumps({'archived draw stream': original, 'independent draw stream': fresh},
                                     indent=2, sort_keys=True) + '\n')


if __name__ == '__main__':
    main()
