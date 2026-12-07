"""Check the locality counterexample and complete-source lifts on a previously paid two-copy target."""
from collections import Counter
from itertools import combinations, product
from pathlib import Path
import gzip
import json
import sys
from time import perf_counter
from pysat.solvers import Cadical195
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RESEARCH = ROOT / 'research'
C = next((ROOT / 'artifacts/FIFTH-JOIN-TAIL-20261206-001C').glob('*E001*'))
D = next((ROOT / 'artifacts/FIFTH-JOIN-TAIL-20261206-001D').glob('*E001*'))
sys.path.insert(0, str(RESEARCH / 'ROUGH-WEAVE-20261206-001/referee'))
from local_check import Words
sys.path.insert(0, str(RESEARCH / 'FIFTH-JOIN-AND-CRITICAL-WEIGHT-20261206-001/referee'))
sys.path.insert(0, str(RESEARCH / 'ROUGH-CLOSING-WEIGHTS-20261206-001/referee'))
from literal_cover import cover

def read(p):
    return json.loads(gzip.decompress(p.read_bytes()) if p.suffix == '.gz' else p.read_bytes())

def bit(mask, v):
    return mask >> v & 1

def obeys(mask, rows):
    return all((len({bit(mask, v) for v in t}) == 2 for t in rows))

def cnf(rows):
    return [[s * (v + 1) for v in t] for t in rows for s in (-1, 1)]

def pins(coords, signs):
    return [(v + 1) * (2 * int(s) - 1) for v, s in zip(coords, signs, strict=True)]

def lower_add(state, tri):
    assert state.offered(tri, True), tri
    new = set(tri) - set(state.incident)
    if new:
        assert new == {len(state.incident)}
    else:
        singles = [e for e in combinations(tri, 2) if state.pairs[e] == 1]
        x, = set(singles[0]) & set(singles[1])
        assert len(singles) == 2
        assert {v for v in state.neighbors[x] if state.pairs[tuple(sorted((x, v)))] == 1} == set(tri) - {x}
    state.add(tri)
F = ((0, 1, 2), (1, 2, 3), (0, 2, 4), (0, 1, 5), (0, 4, 5), (1, 3, 5))

def disjoint_guard():
    st = Words(F[:1])
    close = (2, 3, 4)
    for row in F[1:-1]:
        lower_add(st, row)
    assert st.offered(close, True) and st.neighbors[3] & st.neighbors[4] == {2}
    def induced_and_offered_at(center):
        neighborhood = st.neighbors[center] | {center}
        return (sorted(row for row in st.rows if set(row) <= neighborhood),
                sorted(row for row in st.menu(True) if center in row))
    view, before_menu = induced_and_offered_at(2)
    assert 2 not in F[-1]
    lower_add(st, F[-1])
    assert not st.offered(close, True) and st.neighbors[3] & st.neighbors[4] == {2, 5}
    second_view, after_menu = induced_and_offered_at(2)
    assert second_view == view and set(before_menu) - {close} == set(after_menu)
    return {'growing_rows': F, 'center': 2, 'proposed': close, 'disjoint_from_center': F[-1],
            'common_neighbors_before': [2], 'after': [2, 5], 'unchanged_radius_one_view': view,
            'complete_touching_offers_before': before_menu, 'after_offers': after_menu}

def bad_strip():
    left = [(0, 1, 2), (0, 1, 3), (0, 2, 3)]
    entry = (2, 3)
    fresh = (2, 3, 4)

    def words(i, rows):
        names = range(max((max(t) for t in rows)) + 1)
        models = [a for a in range(1 << len(names)) if obeys(a, rows)]
        return {''.join((str(bit(a, v)) for v in i)) for a in models}
    assert sum((set(entry) <= set(t) for t in left)) == 1
    for tri in combinations(range(4), 3):
        assert len(words(tri, left)) == (6 if tri in left else 8)
    failures = sorted(set(map(''.join, product('01', repeat=3))) - words((0, 1, 4), left + [fresh]))
    assert failures == ['001', '110']
    strip = [(i, i + 1, i + 2) for i in range(2, 9)]
    assert not {'001', '110'} & words((0, 1, 4), left + strip) and {''.join((str(s) for s in vv)) for vv in product((0, 1), repeat=4)} == words((2, 3, 9, 10), strip)
    return {'faithful_before': left, 'singly_held_entry': entry, 'first_fresh': fresh, 'unwritten_obstruction': [0, 1, 4], 'missing_after_first_and_after_seven_strip_rows': failures, 'strip_four_endpoint_names': [2, 3, 9, 10], 'all_endpoint_words_possible': 16}

def all_upper_port_rows():
    entry = 33
    shared = 4
    name_anchors = {entry, shared}
    details = []
    for depth, m in ((3, 2), (5, 8)):
        folder = D / f'depth{depth}'
        whole = set()
        visited = Counter()

        def harvest(record):
            if isinstance(record, dict):
                for field, val in record.items():
                    if field == 'knot' and isinstance(val, list) and (len(val) == 3) and all((isinstance(v, int) for v in val)):
                        if name_anchors & set(val):
                            whole.add(tuple(sorted(val)))
                        visited['actual_writes'] += 1
                    elif field == 'stage' and isinstance(val, list):
                        for row in val:
                            if name_anchors & set(row):
                                whole.add(tuple(sorted(row)))
                        visited['complete_roster_occurrences'] += 1
                    else:
                        harvest(val)
            elif isinstance(record, list):
                for val in record:
                    harvest(val)
        for nd in range(2 * m - 1):
            r = read(folder / f'node{nd:02d}.json.gz')['receipt']
            w = r.get('winner', r)
            harvest(w['paid'])
            harvest(w.get('literal_serial_orders', []))
        star = sorted((q for q in whole if entry in q))
        assert star == [(4, 32, 33), (32, 33, 42)] and (4, 32, 42) not in whole
        details.append({'copies': m, 'accepted_node_receipts': 2 * m - 1, 'all_rows_with_33_in_all_compared_rosters': star, 'has_4_32_42': False, 'paid_record_occurrences': visited})
    return details

def planted_physical():
    frozen = read(C / 'depth3.json')
    base = [tuple(t) for t in frozen['lower']]
    upper = frozen['upper']
    order = frozen['rooted_source_order']
    state = Words(F[:1])
    for q in F[1:]:
        lower_add(state, q)
    assert state.pairs[2, 3] == 1
    mapping = {4: 2, 33: 3}
    target = []

    def write(row):
        unseen = [v for v in row if v not in mapping]
        assert len(unseen) <= 1
        if unseen:
            mapping[unseen[0]] = len(state.incident)
        new = tuple(sorted((mapping[v] for v in row)))
        lower_add(state, new)
        target.append(new)
    first = frozen['modules'][0]['lower_indices']
    assert first == list(range(54))
    for orig in order:
        write(base[orig])
    spoiler = tuple(sorted((mapping[35], mapping[44])))
    assert sorted((row for row in state.rows if set(spoiler) <= set(row))) == [tuple(sorted((mapping[v] for v in (30, 35, 44))))]
    spoiler_checks = 0
    for row in base[54:]:
        assert state.pairs[spoiler] == 1
        assert state.offered(tuple(sorted((*spoiler, len(state.incident)))), True)
        assert not {35, 44} & set(row)
        write(row)
        spoiler_checks += 1
    assert spoiler_checks == 56 and state.pairs[spoiler] == 1
    assert len(mapping) == 94 and len(state.incident) == 98 and (set.intersection({v for t in F for v in t}, set(mapping.values())) == {2, 3})
    actual = {tuple(sorted((mapping[v] for v in row))) for row in base}
    assert actual == set(target)
    for pay, v, f in upper:
        if f:
            mapping[v] = max(mapping.values()) + 1
        assert all((x in mapping for x in (*pay, v)))
    transport = lambda row: tuple(sorted((mapping[i] for i in row)))
    full = tuple(F) + tuple((transport(t) for t in base))
    rows = list(full)
    for p, z, f in upper:
        pay, third = (tuple((mapping[a] for a in p)), mapping[z])
        q = tuple(sorted((*pay, third)))
        active = {v for t in rows for v in t}
        assert any((set(pay) <= set(t) for t in rows)) and q not in rows
        if f:
            assert third == max(active) + 1
        else:
            assert third in active
        rows.append(q)
    nodes = read(D / 'depth3/node02.json.gz')['receipt']['winner']
    signed = nodes['raw']
    n = 98
    mask = (1 << n) - 1
    fits = [s for s in range(64) if obeys(s, F)]
    assert len(fits) > 0
    axes = [mapping[v] for v in frozen['axes']]
    all_results = []
    squares = []
    all_c0 = Counter()

    def lifted(value):
        y = int(value, 16)
        x = bit(y, 4)
        b = bit(y, 33)
        reference = next((v for v in fits if bit(v, 2) == 0 and bit(v, 3) == b ^ x))
        ex = reference ^ (63 if x else 0)
        assert obeys(ex, F) and (bit(ex, 2), bit(ex, 3)) == (x, b)
        if x == b:
            assert bit(ex, 1) == 1 - x
        built = ex | sum((bit(y, k) << v for k, v in mapping.items()))
        assert built % 64 == ex
        all_c0['equal_interface_forces_the_exterior_holder' if x == b else 'unequal_interface'] += 1
        return built
    for sign in signed['signs']:
        w = sign['word']
        before = lifted(sign['before'])
        after = lifted(sign['after_sibling'])
        assert before & mask == after & mask and obeys(before, rows[:-1]) and obeys(after, rows)
        assert ''.join((str(bit(before, v)) for v in axes)) == w
        assert ''.join(str(bit(after, v)) for v in axes) == sign['sibling_word'] == w[:-1] + str(1-int(w[-1]))
        square = sign['distinct_fixed_original_four_to_three']
        fixed = lifted(square['complete_original']) & mask
        assert fixed != before & mask
        outputs = [mapping[v] for v in nodes['proposal']['outputs']]
        third = mapping[nodes['proposal']['third']]
        square_words = {}
        for stage, physical in (('before', rows[:-1]), ('after', rows)):
            square_words[stage] = []
            for pair_word, sample in square[stage].items():
                if sample is None:
                    assert stage == 'after' and pair_word == w[-1] * 2
                    assert set(rows[-1]) == set(outputs) | {third}
                    continue
                model = lifted(sample)
                assert model & mask == fixed and obeys(model, physical)
                assert bit(model, third) == int(w[-1])
                assert ''.join(str(bit(model, v)) for v in outputs) == pair_word
                square_words[stage].append(pair_word)
        assert len(square_words['before']) == 4 and len(square_words['after']) == 3
        squares.append({'last_sign': w[-1], 'whole_sibling_original': hex(before & mask),
                        'whole_square_original': hex(fixed), 'output_words': square_words})
        for key, s in sign['cuts'].items():
            lo, up = signed['interventions'][key]
            index = len(F) + (lo if lo is not None else len(base) + up - 1)
            erased = rows[index]
            arm = rows[:index] + rows[index + 1:]
            state = lifted(s['crossed'])
            assert obeys(state, arm) and (not obeys(state, (erased,))) and (''.join((str(bit(state, v)) for v in axes)) == w)
            all_results.append([w, key, bit(state, 2), bit(state, 3), bit(state, 1)])
    missing = []
    precount = 0
    with Cadical195(bootstrap_with=cnf(rows)) as board, Cadical195(bootstrap_with=cnf(rows[:-1])) as pre:
        for w in product('01', repeat=len(axes)):
            pp = pins(axes, w)
            precount += pre.solve(assumptions=pp)
            if not board.solve(assumptions=pp):
                missing.append(''.join(w))
    assert precount == 4096 and missing == sorted(frozen['lost_words'])
    return {'exterior': F, 'interface_in_actual_history': [2, 3],
            'forced_exterior_holder_when_equal': 1, 'whole_lower_names': n,
            'whole_lower_knots': len(full), 'physical_spoiler_steps': spoiler_checks,
            'whole_paid_upper_births': len(upper), 'before_size': precount,
            'after_size': precount - len(missing), 'holes': missing,
            'all_signed_cut_tests': [{'word': w, 'cut': j, 'interface_and_exterior_holder': [a, b, c]}
                                     for w, j, a, b, c in all_results],
            'full_original_four_to_three': squares,
            'lifted_model_cases_with_repeats': all_c0, 'full_physical_ternary_cover': cover(rows)}
if __name__ == '__main__':
    t = perf_counter()
    print(json.dumps({'guard': disjoint_guard(), 'long_strip_control': bad_strip(), 'complete_historical_private_ternaries': all_upper_port_rows(), 'paid_target_on_constrained_exterior': planted_physical()}, indent=2))
    print(f'{perf_counter() - t:.2f} seconds', file=sys.stderr)
