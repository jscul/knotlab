"""Read the served outputs from the paid parents on the nominated original word."""

from itertools import product

from pysat.solvers import Minisat22

from faithful_replay import menus, realizes


def indicated_output(parent, original_count, original_pins):
    assert parent.output >= original_count and parent.axes.count(parent.output) == 1
    original_positions = tuple((j, v) for j, v in enumerate(parent.axes) if v != parent.output)
    assert original_positions and all(v < original_count and v in original_pins for _, v in original_positions)
    lost, = (word for word in parent.losses if all(int(word[j]) == original_pins[v] for j, v in original_positions))
    lost_output = int(lost[parent.axes.index(parent.output)])
    return {'output': parent.output, 'parent_missing_word': lost, 'output_value': 1 - lost_output}


def signed_output_table(stage, outputs, original_pins):
    assert len(set(outputs)) == 2 and set(outputs).isdisjoint(original_pins)
    clauses = [tuple(sign * (v + 1) for v in knot) for knot in stage for sign in (1, -1)]
    result = []
    with Minisat22(bootstrap_with=clauses) as board:
        for complement in (0, 1):
            cases = {}
            pinned = {name: bit ^ complement for name, bit in original_pins.items()}
            for letters in product((0, 1), repeat=2):
                assignment = pinned | dict(zip(outputs, letters, strict=True))
                assumptions = tuple((1 if bit else -1) * (v + 1) for v, bit in assignment.items())
                word = ''.join(map(str, letters))
                if board.solve(assumptions=assumptions):
                    model = sum(1 << (v - 1) for v in board.get_model() if v > 0)
                    assert realizes(stage, model)
                    assert all(model >> name & 1 == val for name, val in assignment.items())
                    cases[word] = hex(model)
                else:
                    cases[word] = None
            result.append({'complement': complement, 'pair_words': cases})
    return result


def supported_words(signed_rows):
    return tuple(frozenset(word for word, state in row['pair_words'].items() if state is not None) for row in signed_rows)


def parent_readings(n, base, parents, original_pins):
    readings = tuple(indicated_output(parent, n, original_pins) for parent in parents)
    actual = tuple(row['output_value'] for row in readings)
    expected = tuple(''.join(str(bit ^ c) for bit in actual) for c in (0, 1))
    tables = []
    for serial_order in ((0, 1), (1, 0)):
        tape, information = menus.together(parents, serial_order, n)
        outputs = tuple(info['output'] for info in information)
        table = signed_output_table(base + menus.laws(tape), outputs, original_pins)
        words = supported_words(table)
        assert all(w <= {e} for w, e in zip(words, expected, strict=True))
        tables.append({'serial_order': serial_order, 'outputs': outputs, 'signs': table, 'both_words_reached': all(words)})
    assert tables[0]['both_words_reached'] == tables[1]['both_words_reached']
    return {'individual_readings': readings, 'expected_output_words': expected, 'serial_orders': tables,
            'both_words_reached': tables[0]['both_words_reached'], 'agreed': len(set(actual)) == 1,
            'top_output_sign': actual[0] if len(set(actual)) == 1 else None}
