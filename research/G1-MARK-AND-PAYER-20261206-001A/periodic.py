"""Independent transport and complete-language audit of the registered two-ended order."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path
from struct import iter_unpack
from time import perf_counter

from controls import STRIPS, coordinate_write, save
from exception import (
    EXCEPTION, FRESH, HERE, LANGUAGE, Law, Roster, SEED, archived_rosters,
    digest, gate, new_offer, read, row_hash,
)
from grow import canonicalize


BOTTOM = -5
TOP = 7
BUFFER = 11
# The two ends are alternated. Forty extensions leave a centre wider than
# two buffers on each side, while staying within the registered limit of fifty.
EXTENSIONS = 40


def view_invariant(rows, payer):
    counts = Counter(v for row in rows for v in row)
    neighbors = defaultdict(set)
    for row in rows:
        for a, b in combinations(row, 2):
            neighbors[a].add(b)
            neighbors[b].add(a)
    # No name within nine steps can have a knot truncated by radius ten.
    reach = set(payer)
    ring = reach
    for _ in range(9):
        ring = set().union(*(neighbors[v] for v in ring)) - reach
        reach |= ring
    return tuple(sorted(counts[v] for v in payer)), sum(counts[v] == 1 for v in reach)


def dictionary_invariants(law):
    rows_by_kind = {}
    for code in law.base.positive:
        numbers = tuple(v for (v,) in iter_unpack('>H', code))
        rows = tuple(zip(numbers[1::3], numbers[2::3], numbers[3::3], strict=True))
        assert len({v for t in rows for v in t}) == numbers[0]
        kind, count = view_invariant(rows, (0, 1))
        rows_by_kind.setdefault(kind, Counter())[count] += 1
    assert sum(sum(counts.values()) for counts in rows_by_kind.values()) == 461
    return rows_by_kind


def coordinate_rows(lo, hi, phases):
    out = []
    for x, y in product(range(lo, hi), range(BOTTOM, TOP)):
        out.extend((( (x,y), (x+1,y), (x+1,y+1) ),
                    ( (x,y), (x,y+1), (x+1,y+1) )))
    for y, dy, phase in zip((BOTTOM, TOP), (-1, 1), phases, strict=True):
        out.extend(((x,y), (x+1,y), (x + (dy == 1),y+dy))
                   for x in range(lo, hi) if x % 2 == phase)
    return tuple(out)


def board_from_coordinates(rows):
    seed_positions = ((0, 0), (1, 0), (1, 1))
    all_positions = sorted({position for t in rows for position in t}.difference(seed_positions))
    q = {position:v for v, position in enumerate((*seed_positions, *all_positions))}
    raw = tuple(sorted(tuple(sorted(q[position] for position in t)) for t in rows))
    board = Roster(raw)
    assert board.develop()[1] == {v: position for position, v in q.items()}
    return board, q


def side_addresses(phases):
    for y, dy, x in zip((BOTTOM, TOP), (-1,1), phases, strict=True):
        l = (x,y)
        r = (x+1,y)
        tip = (x+(dy == 1),y+dy)
        yield 'left_tip', (l,tip)
        yield 'right_tip', (r,tip)
        yield 'unpaid_old_pair', (r,(x+2,y))


def side_tests(phases, laws, counts):
    # No side boundary rooted here can see either of the artificially
    # finite ends: each co-knotted step changes x by at most one.
    board, names = board_from_coordinates(coordinate_rows(-30, 30, phases))
    whole = gate(board)
    views = []
    for role, locations in side_addresses(phases):
        payer = tuple(sorted(names[p] for p in locations))
        assert len(board.owners[payer]) == 1
        near = board.local(payer)
        assert min(min(p[0] + 30, 30 - p[0]) for p in locations) > 10
        rooted = canonicalize(near, payer)
        kind, leaf_count = view_invariant(near, payer)
        assert kind == tuple(sorted(board.count[v] for v in payer))
        if role == 'unpaid_old_pair':
            assert kind == (4, 4)
        else:
            assert kind == (1, 4)
        relevant = counts.get(kind, {})
        excludes_by_count = not relevant or leaf_count > max(relevant)
        assert (new_offer(board, payer) is None) and rooted.key not in laws.base.positive
        assert excludes_by_count
        views.append({'role': role, 'locations': locations, 'endpoint_counts': kind,
                      'local_leaves_within_nine': leaf_count,
                      'closest_original_donor_by_count': max(relevant) if relevant else None,
                      'exact_absent_rooted_key': rooted.key.hex()})
    return {'phases': phases, 'views': views, 'whole_gate_of_finite_check': whole}


def only_offer(rows, law, payer, *, exception):
    board = Roster(rows)
    if exception:
        chosen = new_offer(board, payer)
        assert chosen is not None
        assert canonicalize(board.local(payer), payer).key not in law.base.positive
        return chosen.knot, FRESH, EXCEPTION
    view = canonicalize(board.local(payer), payer)
    old_third, source = law.base.positive[view.key]
    if old_third != FRESH:
        old_third, = {v for labels in view.maps for v, image in labels.items() if image == old_third}
    assert board.action_by_link(payer) == old_third
    third = board.n if old_third == FRESH else old_third
    row = tuple(sorted((*payer, third)))
    assert board.legality(payer, row) is None
    return row, old_third, source


def physical_write(rows, names, law, payer_locations, third_location, fresh, *, exception):
    payer = tuple(sorted(names[v] for v in payer_locations))
    assert (third_location not in names) == fresh
    expected_name = len(names) if fresh else names[third_location]
    row, third, reason = only_offer(rows, law, payer, exception=exception)
    assert (third == FRESH) == fresh and set(row) == {*payer, expected_name}
    board = Roster(tuple(sorted((*rows, row))))
    if fresh:
        names[third_location] = expected_name
    assert board.develop()[1] == {v: p for p, v in names.items()}
    whole = gate(board)
    assert not whole['development_collisions']
    return board.rows, {'payer': payer, 'knot': row, 'positions': (*payer_locations, third_location),
                       'third_is_fresh': fresh, 'reason': reason, 'whole_gate': whole,
                       'roster_sha256': row_hash(board.rows)}


def old_template(law, rows):
    transcript = read(STRIPS)['trials'][0]['transcript']
    start = rows
    for line in transcript[:24]:
        start, _ = coordinate_write(start, law, line)
    template = []
    for line in transcript[24:]:
        payer_at = tuple(map(tuple, line['payer']))
        board = Roster(start)
        positions = board.develop()[1]
        payer = tuple(sorted(v for v, p in positions.items() if p in payer_at))
        template.append((line, set(tuple(sorted(positions[v] for v in t)) for t in board.local(payer))))
        start, _ = coordinate_write(start, law, line)
    return start, template


def completion_control(base):
    """Fix the actual past and bind the transported reference future at 312."""
    old = next(rows for spec, rows in archived_rosters(312) if spec['written'] == 312)
    toward_reference = {(x + 1, y): v for v, (x, y) in Roster(old).develop()[1].items()}
    relabel = {v: toward_reference[p] for v, p in Roster(base).develop()[1].items()}
    assert len(relabel) == len(set(relabel.values())) == 182
    assert {tuple(sorted(relabel[v] for v in row)) for row in base} == set(old)


def translated_step(rows, names, law, line, view, end, direction):
    def move(pos):
        x,y = pos
        if direction == 1:
            return end + x - 7, y
        return end - x + 7, TOP + BOTTOM - y

    payer_at = tuple(map(move,line['payer']))
    payer = tuple(sorted(names[p] for p in payer_at))
    roster = Roster(rows)
    assert min(direction * (p[0] - end) for p in payer_at) >= 0
    pos = {v: p for p, v in names.items()}
    assert {tuple(sorted(pos[v] for v in t)) for t in roster.local(payer)} == {
        tuple(sorted(map(move, t))) for t in view
    }
    return physical_write(rows, names, law, payer_at, move(line['third_position']),
                          line['kind'] == 'fresh', exception=False)


def bridge_from_actual_start(base, template, law, phases, mature):
    rows = base
    names = {position: v for v, position in Roster(base).develop()[1].items()}
    lo, hi = -5, 8
    prior_decorations = set()
    extensions = []
    for step in range(EXTENSIONS):
        direction = 1 if step % 2 == 0 else -1
        end = hi if direction == 1 else lo
        writes = []
        for line, view in template:
            rows, evidence = translated_step(rows, names, law, line, view, end, direction)
            writes.append(evidence)
        if direction == 1:
            hi += 1
        else:
            lo -= 1
        decorations = []
        for y, dy, phase in zip((BOTTOM, TOP), (-1, 1), phases, strict=True):
            for x in range(lo + BUFFER, hi - BUFFER):
                key = (x,y)
                if x % 2 != phase or key in prior_decorations:
                    continue
                payer_at = (key, (x+1,y))
                third_at = (x + (dy == 1), y + dy)
                rows, evidence = physical_write(rows, names, law, payer_at, third_at, True,
                                               exception=True)
                assert min(third_at[0] - lo, hi - third_at[0]) >= BUFFER
                decorations.append(evidence)
                prior_decorations.add(key)
        extensions.append({'rectangle_bounds': (lo, hi), 'inherited_end': writes, 'new_side': decorations})
    assert (lo, hi) == (-25, 28)
    after = Roster(rows)
    mature_at_actual_root = []
    for panel in mature['views']:
        loc = tuple(map(tuple, panel['locations']))
        payer = tuple(sorted(names[p] for p in loc))
        view = canonicalize(after.local(payer), payer)
        assert view.key.hex() == panel['exact_absent_rooted_key'] and len(after.owners[payer]) == 1
        mature_at_actual_root.append({'physical_payer': payer, 'role': panel['role'], 'locations': loc,
                                      'local_key_hex': view.key.hex()})
    gate_after = gate(after)
    _, places = after.develop()
    once = sorted(v for v, p in places.items() if p[1] not in range(BOTTOM, TOP + 1))
    assert once and {after.count[v] for v in once} == {1}
    return {'extensions': extensions, 'phase': phases, 'sha256': row_hash(rows),
            'whole_after': gate_after, 'decorations': len(prior_decorations),
            'one_knot_names': once, 'mature_certificates_on_same_actual_roster': mature_at_actual_root}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, default=HERE / 'periodic.json.gz')
    args = parser.parse_args()
    start = perf_counter()
    law = Law()
    frozen = read(HERE / 'controls.json.gz')
    writes = [tuple(item['written_knot']) for item in frozen['source_control']]
    source = tuple(sorted([SEED, *writes]))
    assert len(source) == 264
    base, routine = old_template(law, source)
    completion_control(base)
    counts = dictionary_invariants(law)
    phases = [(0,0), (0,1), (1,0), (1,1)]
    mature = [side_tests(phase, law, counts) for phase in phases]
    first, *_ = mature
    actual = bridge_from_actual_start(base, routine, law, phases[0], first)
    result = {
        'control_sha256': digest(HERE / 'controls.json.gz'), 'language_sha256': digest(LANGUAGE),
        'original_dictionary_by_endpoint_counts': [
            {'endpoint_counts': kind, 'complete_degree_one_within_radius_nine': count,
             'donor_classes': amount} for kind, group in sorted(counts.items())
            for count, amount in sorted(group.items())
        ],
        'mature_four_phases': mature,
        'literal_seed_and_band_path': actual,
        'templates_proved': {
            'maximum_horizontal_step': 1, 'buffer_minimum': BUFFER, 'radius': 10,
            'repeat_end_words': ('east', 'west'), 'retire_end_payers_as_each_end_advances': True,
            'only_eventual_single_payer_types': [(1,4), (4,4)],
            'maximum_native_degree_after_maturation_at_tips': 1,
            'weakly_fair_infinite_order_fails_six_regular_target': True,
        },
        'seconds': perf_counter() - start,
    }
    destination = args.out
    save(destination, result)
    for phase in mature:
        print(phase['phases'], [(v['role'], v['endpoint_counts'], v['local_leaves_within_nine'],
                                 v['closest_original_donor_by_count']) for v in phase['views']])
    print('Physical end:', actual['whole_after'], 'decorations:', actual['decorations'])
    print(destination, digest(destination), result['seconds'])


if __name__ == '__main__':
    main()
