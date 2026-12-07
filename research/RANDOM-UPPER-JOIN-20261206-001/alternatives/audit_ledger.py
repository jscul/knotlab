"""Check the emitted happy paths directly from their literal complete-state witnesses."""

from collections import Counter
from hashlib import sha256
from time import perf_counter

from pysat.solvers import Minisat22

import run_alternatives as runner
import same_payer_replay as replay


def witnesses(source, altered, axes, cases):
    base = source.base
    n = source.n
    measured = tuple(axes)
    before, after = tuple(base + replay.menus.laws(t) for t in (altered[:-1], altered))
    sums = Counter()

    def full_mask(bits, expected, stage):
        word = int(bits, 16)
        assert replay.faithful.realizes(stage, word)
        assert replay.menus.signed_word(word, measured) == expected
        sums['complete_measured_states'] += 1
        return word % (1 << n)

    raw = cases['raw']
    assert raw['table']['before_full'] and raw['table']['after_count'] == (1 << len(measured)) - 2
    for row in raw['signs']:
        own = int(row['original'], 16)
        assert full_mask(row['before'], row['word'], before) == own
        assert full_mask(row['after_sibling'], row['sibling_word'], after) == own
        for label, (lower, age) in raw['interventions'].items():
            cut_base = base if lower is None else base[:lower] + base[lower+1:]
            cut_tape = altered if age is None else altered[:age-1] + altered[age:]
            arm = cut_base + replay.menus.laws(cut_tape)
            witness = row['cuts'][label]
            original = full_mask(witness['crossed'], row['word'], arm)
            omitted = base[lower] if age is None else replay.menus.law(altered[age-1])
            assert not replay.faithful.realizes((omitted,), int(witness['crossed'], 16))
            if age is not None:
                assert original == int(witness['same_original'], 16)
                clauses = [tuple(sign * (v+1) for v in law) for law in before for sign in (1,-1)]
                settings = [(v+1) * (1 if original >> v & 1 else -1) for v in range(n)]
                settings.extend((v+1) * (1 if bit == '1' else -1) for v, bit in zip(measured, row['word'], strict=True))
                with Minisat22(bootstrap_with=clauses) as solver:
                    assert solver.solve(assumptions=settings)
                sums['same_original_at_preclosing_and_upper_omission'] += 1
    for label, (lower, age) in raw['interventions'].items():
        assert cases['paid']['literal'][label]['passes']
    return sums


def main():
    start = perf_counter()
    _, universe = runner.inputs()
    sources = runner.CHECKS
    ledger = runner.HERE/'comparisons.json.gz'
    totals = runner.HERE/'summary.json'
    document = replay.read(totals)
    assert document['receipts_sha256'] == replay.file_sha(ledger)
    rows = replay.read(ledger)
    assert {(r['lower_distinctions'], r['source_age'], r['extra_third'], r['old_or_fresh']=='fresh') for r in rows} == set(universe)
    verified = Counter()
    for r in rows:
        if r['verdict'] != 'harmless':
            continue
        source = sources[r['lower_distinctions']]
        age = r['source_age']
        extra = tuple(r['extra_move'][0]), r['extra_move'][1], r['extra_move'][2]
        tape, remap = replay.insertion(source.tape, age, *extra)
        assert tape == replay.moves(r['changed_actual_tape'])
        assert replay.chronology(source.base, tape) is None
        if source.root is None:
            axes = tuple(map(remap, source.leaves[0].axes))
        else:
            axes = tuple(map(remap, source.root['axes']))
        result = r['complete_target']
        assert result['preservation']['comparison_arms_carrying_extra'] == (50 if source.n == 47 else 82)
        verified.update(witnesses(source, tape, axes, result))
        verified['harmless_exact_tapes'] += 1
    receipt = runner.HERE/'audit.json'
    payload = {'bound_menu': runner.MENU_SHA, 'terminal_receipt_sha256': replay.file_sha(totals),
               'covered_receipt_sha256': document['receipts_sha256'], 'checked': verified,
               'seconds': perf_counter() - start}
    print(receipt, runner.save(receipt, payload), dict(verified), flush=True)


if __name__ == '__main__':
    main()
