"""Explain each registered single deletion on the six-pin reading, keeping the entire grown roster."""

import json
from pathlib import Path
import subprocess

from pysat.card import CardEnc, EncType
from pysat.solvers import Cadical195


FAMILY = Path(__file__).resolve().parent
ROOT = FAMILY.parents[2]
OUT = ROOT / 'artifacts' / FAMILY.parent.name / FAMILY.name
BASELINE_SEAL = 'bf89fceca2944ad22658bb967f318895b69c15c7'
ORIGINAL_WIDTH = 27


def signed(name, bit):
    return name + 1 if bit else -name - 1


def read_state(solver, fixed, knots, width):
    if not solver.solve(assumptions=fixed):
        return None
    state = sum(1 << (v - 1) for v in solver.get_model() if 0 < v <= width)
    assert all(((state >> (abs(lit) - 1)) & 1) == (lit > 0) for lit in fixed)
    assert all(len({(state >> v) & 1 for v in knot}) == 2 for knot in knots)
    return state


def nearest_original(cnf, stage, pins, reading, anchor, width):
    """Return one full state at the least number of changed original names."""
    optional = [i for i in range(ORIGINAL_WIDTH) if i not in pins]
    changes = [signed(i, 1 - ((anchor >> i) & 1)) for i in optional]
    for bound in range(len(changes) + 1):
        limit = CardEnc.atmost(changes, bound=bound, top_id=width, encoding=EncType.seqcounter)
        with Cadical195(bootstrap_with=cnf + limit.clauses) as solver:
            state = read_state(solver, reading, stage, width)
        if state is not None:
            original = state & ((1 << ORIGINAL_WIDTH) - 1)
            difference = [i for i in range(ORIGINAL_WIDTH) if (original ^ anchor) >> i & 1]
            assert difference and len(difference) == bound
            return {'full_state': hex(state), 'original': f'0x{original:07x}',
                    'changed_original_names': difference, 'minimum_changes_from_anchor': bound}
    raise ValueError('A signed release already observed could not be reproduced.')


def additional_originals(cnf, stage, pins, removed, width):
    """Project new states on the complete original input, once per word."""
    originals = set()
    with Cadical195(bootstrap_with=cnf) as solver:
        for value in (0, 1):
            assumptions = pins + [signed(i, value) for i in removed]
            while (state := read_state(solver, assumptions, stage, width)) is not None:
                word = state & ((1 << ORIGINAL_WIDTH) - 1)
                originals.add(word)
                solver.add_clause([signed(i, 1 - ((word >> i) & 1)) for i in range(ORIGINAL_WIDTH)])
    return [f'0x{word:07x}' for word in sorted(originals)]


def run():
    path = OUT / 'actual/selection.json'
    raw = subprocess.check_output(['git', 'show', f'{BASELINE_SEAL}:{path.relative_to(ROOT)}'], cwd=ROOT)
    selection = json.loads(raw)
    base, births = selection['base'], selection['births']
    support = selection['support']
    assert len(base) == 33 and len(births) == 446 and selection['rank'] == 1
    assert selection['triple_order'] == [157, 75, 156] and selection['licensed_signs'] == [1, 0]
    width = 1 + max(max(k) for k in base + births)
    rows = []
    for cut, removed in enumerate(base):
        stage = base[:cut] + base[cut + 1:] + births
        cnf = [[signed(v, sign) for v in knot] for knot in stage for sign in (1, 0)]
        signed_rows = []
        with Cadical195(bootstrap_with=cnf) as solver:
            for anchor, t in zip(selection['anchors'], selection['licensed_signs'], strict=True):
                pins = [signed(i, (anchor >> i) & 1) for i in support]
                violated = []
                for value in (0, 1):
                    state = read_state(solver, pins + [signed(i, value) for i in removed], stage, width)
                    if state is not None:
                        violated.append({'value_on_removed_knot': value, 'state': hex(state)})
                opposite = read_state(solver, pins + [signed(157, 1 - t)], stage, width)
                equal = pins + [signed(75, t), signed(156, t)]
                released = read_state(solver, equal, stage, width)
                if opposite is not None:
                    assert violated and len({(opposite >> i) & 1 for i in removed}) == 1
                closest = None
                if released is not None:
                    assert opposite is not None and ((released >> 157) & 1) == 1 - t
                    closest = nearest_original(cnf, stage, support, equal, anchor, width)
                    model = int(closest['full_state'], 16)
                    assert len({(model >> i) & 1 for i in removed}) == 1
                signed_rows.append({'anchor': f'0x{anchor:07x}', 'reference_157': t,
                                    'violations': violated,
                                    'new_original_words': additional_originals(cnf, stage, pins, removed, width)
                                    if violated else [],
                                    'state_with_opposite_157': None if opposite is None else hex(opposite),
                                    'closest_releasing_original': closest})
        rows.append({'starting_index_zero_based': cut, 'omitted_knot': removed, 'bins': signed_rows})

    def collect(field):
        result = []
        for row in rows:
            first, second = row['bins']
            assert bool(first[field]) == bool(second[field])
            if first[field]:
                result.append(row['starting_index_zero_based'])
        return result

    return {'baseline_seal': BASELINE_SEAL, 'support': support, 'declared_port_order': selection['triple_order'],
            'omissions_allowing_any_new_state_in_bin': collect('violations'),
            'omissions_allowing_opposite_physical_157': collect('state_with_opposite_157'),
            'omissions_restoring_equal_reading': collect('closest_releasing_original'),
            'rows': rows}


if __name__ == '__main__':
    result = run()
    target = OUT / 'single_deletion_effects.json'
    data = json.dumps(result, indent=2) + '\n'
    if target.exists() and target.read_text() != data:
        raise ValueError(f'Replay disagrees with {target}')
    target.write_text(data)
    for key in ('omissions_allowing_any_new_state_in_bin', 'omissions_allowing_opposite_physical_157',
                'omissions_restoring_equal_reading'):
        print(key, result[key])
