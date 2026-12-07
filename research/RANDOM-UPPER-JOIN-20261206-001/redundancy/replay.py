"""Replay the installed writes on their physical names without splitting at the shared triple."""

from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import sys
from time import perf_counter

from pysat.solvers import Glucose4

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'research/FIFTH-JOIN-AND-CRITICAL-WEIGHT-20261206-001/paid_cost'))
from fast_ternary import exact_gate


def clauses(rows):
    return [clause for row in rows for clause in
            ([v + 1 for v in row], [-v - 1 for v in row])]


def admissible(state, row):
    return len({(state >> v) & 1 for v in row}) == 2


def model_number(model):
    return sum(1 << (literal - 1) for literal in model if literal > 0)


def recorded_payers(old_rows, writes):
    held = {pair for row in old_rows for pair in combinations(row, 2)}
    for write in writes:
        if tuple(write['payer']) not in held:
            return False
        held.update(combinations(write['row'], 2))
    return True


def physical_template(interface, order, start):
    names = dict(zip((0, 2, 3), interface, strict=True))
    first_fresh = max(max(t) for t in start) + 1
    result = []
    for row in order:
        for v in row:
            if v not in names:
                names[v] = first_fresh
                first_fresh += 1
        result.append(tuple(sorted(names[v] for v in row)))
    return result


def check_literal_cover(rows, states):
    """Count covered triples from the saved full assignments and their bit complements."""
    names = sorted({name for row in rows for name in row})
    written = set(rows)
    columns = {name: sum(((state >> name) & 1) << i for i, state in enumerate(states))
               for name in names}
    mask = (1 << len(states)) - 1
    checked = 0
    for a, b, c in combinations(names, 3):
        different_b = columns[a] ^ columns[b]
        different_c = columns[a] ^ columns[c]
        assert (different_b & different_c) and (different_b & ~different_c) and (different_c & ~different_b)
        has_uniform = bool(mask & ~(different_b | different_c))
        assert has_uniform == ((a, b, c) not in written)
        checked += 1
    return checked


def main():
    began = perf_counter()
    attachment = HERE / 'attachment.json'
    record = json.loads(attachment.read_text())
    sources = record['source_sha256']
    for name, digest in sources.items():
        assert sha256((ROOT / name).read_bytes()).hexdigest() == digest
    source_name, = (name for name in sources if name.startswith('artifacts/'))
    start = [tuple(t) for t in json.loads((ROOT / source_name).read_text())['source_module']['base']]
    cumulative = record['cumulative']
    copies = [row for row in cumulative['attachments'] if row['status'] == 'added']
    writes = [w for row in copies for w in row['twelve_paid_writes']]
    assert recorded_payers(start, writes)
    full = list(start)
    uniform_before = []
    with Glucose4(bootstrap_with=clauses(start)) as solver:
        for write in writes:
            row = tuple(write['row'])
            assert row not in full and set(write['payer']) <= set(row)
            assert solver.solve(assumptions=[-v - 1 for v in row])
            state = model_number(solver.get_model())
            assert all(admissible(state, t) for t in full)
            assert all(((state >> v) & 1) == 0 for v in row)
            uniform_before.append(hex(state))
            for clause in clauses([row]):
                solver.add_clause(clause)
            full.append(row)

    # Every mixed word required earlier is witnessed at the final stage.
    # Every eventually-written triple also has both uniform words right up
    # to its own birth, as the prebirth states above and their complements show.
    final_gate, states = exact_gate(full)
    assert final_gate['passes'] and all(all(admissible(s, t) for t in full) for s in states)
    checked_triples = check_literal_cover(full, states)
    assert checked_triples == final_gate['total_ternary_projections']
    failed_orientations = Counter()
    for entry in record['single_template_attachment_six_possible_orientations']:
        for choice in entry['identifications']:
            if not choice['faithful']:
                cert = choice['certificate']
                pins = [(v + 1) * (2*b - 1) for v, b in
                        zip(cert['physical_names'], cert['physical_word'], strict=True)]
                rows = physical_template(choice['interface_order'], record['rerooted_order'], start)
                with Glucose4(bootstrap_with=clauses(start + rows)) as solver:
                    assert not solver.solve(assumptions=pins)
                failed_orientations[len(cert['exterior_names'])] += 1

    retained_cuts = []
    paid_and_faithful_cuts = []
    for row in cumulative['individual_origin_omissions']:
        if row['redundant']:
            continue
        i = row['original_index']
        cut_rows = full[:i] + full[i+1:]
        state = int(row['uniform_zero_witness'], 16)
        assert all(admissible(state, t) for t in cut_rows) and not admissible(state, full[i])
        retained_cuts.append(i)
        if recorded_payers(start[:i] + start[i+1:], writes):
            paid_and_faithful_cuts.append(i)

    # The intact cover still supplies all other ternary words after removal.
    # The signed counterstate restores the two uniform words on the erased row.
    assert retained_cuts == paid_and_faithful_cuts
    result = dict(
        source_sha256=sources,
        attachment_sha256=sha256(attachment.read_bytes()).hexdigest(),
        exact_endpoint=final_gate,
        literal_ternary_projections_checked_from_saved_states_and_complements=checked_triples,
        recorded_paid_writes_checked=len(writes),
        prebirth_uniform_word='000; complement gives 111',
        prebirth_uniform_full_states_in_write_order_hex=uniform_before,
        bad_orientations_whose_missing_word_was_rechecked=dict(failed_orientations),
        ordinary_upper_payers_and_whole_gates_surviving_individual_lower_omission=paid_and_faithful_cuts,
        physical_rosters_checked_by_final_cover_and_prebirth_states=len(writes)+1,
        seconds=round(perf_counter()-began, 5),
    )
    (HERE / 'replay.json').write_text(json.dumps(result, indent=2) + '\n')
    print(len(full), final_gate['active_names'], final_gate['total_ternary_projections'],
          len(states), len(writes), len(retained_cuts), round(perf_counter() - began, 3))


if __name__ == '__main__':
    main()
