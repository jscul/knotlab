"""Read every paid one-birth option wholly on the actual part's six marked originals."""

from argparse import ArgumentParser
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import sys
from time import monotonic

from pysat.solvers import Cadical195

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PAID = next((ROOT / 'experiments/FIFTH-JOIN-TAIL-20261206-001D').glob('*-E001_*'))
sys.path.insert(0, str(PAID))
from verify_upper import OLD_SCREEN, faithful, original


def words(stage, axes):
    rows = [[sign * (v + 1) for v in row] for row in stage for sign in (-1, 1)]
    with Cadical195(bootstrap_with=rows) as solver:
        return [''.join(map(str, bits)) for bits in product((0, 1), repeat=len(axes))
                if solver.solve(assumptions=[(v+1)*(2*b-1) for v,b in zip(axes,bits,strict=True)])]


def main(first):
    start = monotonic()
    base, _ = original()
    source = next((ROOT / 'proofs/FIFTH-JOIN-TAIL-20261206-001P').glob('*/base_interface.json'))
    record = json.loads(source.read_text())
    axes = tuple(record['axes'][:-1])
    target = {w[:-1] for w in record['controls']}
    n = 1 + max(map(max, base))
    pairs = {p for knot in base for p in combinations(knot, 2)}
    proposals = list(combinations(axes, 3))
    before = words(base, axes)
    assert len(before) == 64 and len(pairs) == 100 and n == 47
    native = faithful.NativeReplay(base)
    results = []
    mass = Fraction()
    same_target = Fraction()
    for tri in (proposals[:1] if first else proposals):
        payers = [p for p in combinations(tri, 2) if p in pairs]
        if not payers or tri in base:
            results.append({'knot': tri, 'payers': payers, 'reason': 'unpaid or already present'})
            continue
        prob = Fraction(9 * len(payers), 10 * len(pairs) * n)
        payer = payers[0]
        third, = set(tri) - set(payer)
        got = native.replay(((payer, third, False),))
        if not got['passes']:
            refusal = got['first_refusal']
            results.append({'knot': tri, 'payers': payers, 'passes': False, 'refusal': refusal})
            continue
        after = words(base + (tri,), axes)
        lost = sorted(set(before) - set(after))
        assert after and len(after) < 64
        mass += prob
        if target <= set(lost):
            same_target += prob
        results.append({'knot': tri, 'payers': payers, 'passes': True,
                        'raw_mass': str(prob), 'after_word_count': len(after),
                        'lost_original_words': lost, 'forbidden_original_inputs_including_target': sorted(target & set(lost)),
                        'actual_certificate': got['trace'][0]})
    receipt = {'source': str(OLD_SCREEN.relative_to(ROOT)), 'source_sha256': sha256(OLD_SCREEN.read_bytes()).hexdigest(),
               'source_marks': str(source.relative_to(ROOT)), 'source_marks_sha256': sha256(source.read_bytes()).hexdigest(),
               'names': n, 'held_pairs': len(pairs), 'measured_originals': axes,
               'two_old_inputs_for_observed_signed_loss': sorted(target), 'before_word_count': len(before), 'tested': len(results),
               'rows': results,'all_three_measured_first_draw_blocking_mass': str(mass),
               'first_draw_mass_removing_both_actual_original_inputs': str(same_target),
               'elapsed_seconds': round(monotonic() - start, 5)}
    print({k: v for k, v in receipt.items() if k in ('tested','all_three_measured_first_draw_blocking_mass','first_draw_mass_removing_both_actual_original_inputs','elapsed_seconds')})
    if not first:
        (HERE/'original_words.json').write_text(json.dumps(receipt, indent=2) + '\n')


if __name__ == '__main__':
    parser = ArgumentParser()
    parser.add_argument('--first', action='store_true')
    main(parser.parse_args().first)
