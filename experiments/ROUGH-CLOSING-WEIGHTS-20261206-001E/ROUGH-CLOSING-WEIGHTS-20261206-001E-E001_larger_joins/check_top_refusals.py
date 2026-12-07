"""Separate the two literal outcomes hidden in a reached signed-pair refusal."""

from argparse import ArgumentParser
from collections import Counter
from pathlib import Path

from pysat.solvers import Minisat22

from earlier import ARTIFACTS, file_sha, object_sha, read, save
from job import paths


def state_on(stage, pins):
    clauses = [tuple(s * (v + 1) for v in row) for row in stage for s in (1, -1)]
    with Minisat22(bootstrap_with=clauses) as board:
        assumptions = tuple((1 if bit else -1) * (v + 1) for v, bit in pins.items())
        if not board.solve(assumptions=assumptions):
            return None
        positive = {v - 1 for v in board.get_model() if v > 0}
    assert all(len({v in positive for v in row}) == 2 for row in stage)
    assert all((v in positive) == bit for v, bit in pins.items())
    return hex(sum(1 << v for v in positive))


def verify(receipt):
    paid = read(receipt)
    cell = receipt.parent.name
    source_file, outer_file = paths(cell)
    assert paid['bindings'] == {'bank_sha256': file_sha(source_file), 'docket_sha256': file_sha(outer_file)}
    bank = read(source_file)
    lower = tuple(map(tuple, bank['base']))
    assert bank['base_sha256'] == object_sha(lower)

    tried, totals = [], Counter()
    for item in paid.get('raw_attempts', ()):
        if item.get('raw', {}).get('stage') != 'top_signed_pair_absence_or_premature_loss':
            continue
        p = item['proposal']
        tape = p['tape']
        upper = tuple(tuple(sorted((*pay, v))) for pay, v, _ in tape)
        rows = []
        for word in p['losses']:
            signs = dict(zip(p['axes'], map(int, word), strict=True))
            old_pins = {v: bit for v, bit in signs.items() if v != p['third']}
            parent_only = state_on(lower + upper[:-2], old_pins)
            before = state_on(lower + upper[:-1], signs)
            after = state_on(lower + upper, signs)
            if before is None:
                totals['old_original_word_absent_after_both_parent_tapes' if parent_only is None
                       else 'old_original_word_live_but_new_sign_absent_before_closing'] += 1
            elif after is not None:
                totals['proposed_signed_word_survives_actual_closing'] += 1
            else:
                totals['proposed_signed_word_actually_lost'] += 1
            rows.append({'word': word, 'after_both_parent_tapes': parent_only, 'before_closing': before,
                         'after_closing': after})
        assert any(r['before_closing'] is None or r['after_closing'] is not None for r in rows)
        tried.append({'new_payer_then_closing': tape[-2:], 'axes': p['axes'], 'signed_states': rows})
    expected = paid.get('counts', {}).get('top_signed_pair_absence_or_premature_loss', 0)
    assert len(tried) == expected
    return {'paid_receipt': str(receipt.relative_to(ARTIFACTS)), 'paid_sha256': file_sha(receipt),
            'only_previously_issued_spellings': True, 'signed_row_counts': totals, 'proofs': tried}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--cell', required=True)
    parser.add_argument('--rank', required=True, type=int)
    args = parser.parse_args()
    assert Path(args.cell).name == args.cell
    receipt = ARTIFACTS / 'paid' / args.cell / f'{args.rank:04d}.json.gz'
    result = verify(receipt)
    path = ARTIFACTS / 'calibration' / f'{args.cell}-{args.rank:04d}-signed-refusals.json.gz'
    save(path, result)
    print(path, file_sha(path), result['signed_row_counts'], flush=True)


if __name__ == '__main__':
    main()
