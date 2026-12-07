"""Compare the decisive common-right receipt against the unchanged paid enumeration."""

from argparse import ArgumentParser
from functools import partial
from itertools import product
import json
from pathlib import Path
from time import perf_counter
from unittest.mock import patch

from pysat.solvers import Cadical195

from fifth_fast_paid_job import EarlierWords, exact_only
from fourth_archive import RESULTS, ROOT, faithful_replay, file_sha, matched_width, object_sha, paid_search, read, save


PLAN = RESULTS / 'w100-s00-n640-C-topology_paid.json'
AUDIT = ROOT / 'research/FIFTH-JOIN-AND-CRITICAL-WEIGHT-20261206-001/paid_cost/right_eight.json'
OUTPUT = RESULTS / 'accelerated/common_right_bound.json.gz'
MISSING = (77, 92, 654)
WORDS = ('001', '110')
SUPPORT = ((77, 92, 646), (77, 92, 653), (646, 653, 654))


class EightRefusals(Exception):
    """The unchanged counter has already charged its last available payment."""


def check_gap(base, tape, refusal):
    laws = faithful_replay.menus.laws(tape)
    stage = base + laws
    assert refusal['birth'] == len(tape) == 24 and laws[-1] == SUPPORT[-1]
    assert MISSING not in stage and set(SUPPORT) <= set(stage)
    assert tuple(refusal['whole_stage']['triple']) == MISSING and refusal['whole_stage']['word'] == WORDS[0]
    for word in WORDS:
        with Cadical195(bootstrap_with=[tuple(s * (v + 1) for v in t) for t in stage[:-1] for s in (1, -1)]) as model:
            pins = [(v + 1) if bit == '1' else -(v + 1) for v, bit in zip(MISSING, word, strict=True)]
            assert model.solve(assumptions=pins)
            written = sum(1 << (lit - 1) for lit in model.get_model() if lit > 0)
            assert all(0 < sum(written >> v & 1 for v in row) < 3 for row in stage[:-1])
            model.append_formula([tuple(s * (v + 1) for v in laws[-1]) for s in (1, -1)])
            assert not model.solve(assumptions=pins)
        for hidden in product((0, 1), repeat=2):
            bits = dict(zip((*MISSING, 646, 653), tuple(map(int, word)) + hidden, strict=True))
            assert any(len({bits[v] for v in t}) == 1 for t in SUPPORT)


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('--output', default=OUTPUT, type=Path)
    dest = cli.parse_args().output
    assert not dest.exists()
    start = perf_counter()
    docket = read(PLAN)
    future = docket['future_paid_cases']
    nominated = [x['signed_position'] for x in future]
    assert all(row['source'] == future[0]['source'] and row['bank'] == future[0]['bank'] for row in future)
    for key in ('bank', 'source'):
        assert file_sha(ROOT / future[0][key]['file']) == future[0][key]['sha256']
    bank, topology = (read(ROOT / future[0][key]['file']) for key in ('bank', 'source'))
    base = tuple(map(tuple, bank['base']))
    specialist = read(AUDIT)
    certified = AUDIT.with_name(specialist['full_receipt'])
    assert file_sha(certified) == specialist['full_receipt_sha256']
    full = read(certified)
    assert object_sha(base) == topology['base_sha256'] == specialist['physical_lower_sha256']
    signed = [r for r in topology['fifth_signed'] if not r['failed']]
    assert len(signed) == 270 and len(topology['fifth_signed']) == 4096
    assert all(r['fourth_indices'][1] == 22603 and r['shared'] == [16, 1] for r in signed)
    assert set(nominated) <= {r['position'] for r in signed}
    right = topology['fourth_signed_reads']['22603']
    assert right['ordered_role_ids'] == [3537, 4064] and not right['failed_pre_top_criteria']
    assert object_sha(right) == specialist['right_fourth_sha256']
    proof = bank['roles'][4064]['proof']
    assert object_sha(proof) == specialist['second_third_sha256']
    bindings = {'bank_sha256': future[0]['bank']['sha256'], 'source_sha256': future[0]['source']['sha256']}
    assert list(bindings.values()) == [specialist['sealed_bank_sha256'], specialist['sealed_source_sha256']]
    engine = faithful_replay.search
    assert engine.BOUNDS['paid_top_per_panel'] == full['registered_paid_top_cap'] == 8
    assert engine.BOUNDS['raw_top_per_panel'] == full['registered_raw_top_cap']
    raw_positions, paid_slots, earlier = [], [], EarlierWords()
    original_top = engine.top_trials

    def observe_top(n, lower, parents, pins, shared, sign):
        assert lower == base
        for parent, expected in zip(parents, full['physical_parent_winners'], strict=True):
            assert object_sha(parent[0][0].moves) == object_sha(expected['tape'])
        actual_raw, actual_paid = engine.top_raw, engine.controls

        def raw(n, lower, proposal, shared):
            result = actual_raw(n, lower, proposal, shared)
            ordinal = len(raw_positions) + 1
            expected = full['ordered_raw_top_receipts'][ordinal - 1]
            assert ordinal == expected['rank'] and json.loads(json.dumps(proposal)) == expected['proposal']
            assert result['passes'] == expected['passes'] and result.get('failed_cut') == expected['failed_cut']
            assert result.get('stage') == expected['stage']
            assert result.get('width_above_both_parent_readings') == expected['raw_passing_width_gate']
            raw_positions.append({'rank': ordinal, 'stage': result.get('stage'),
                                  'physical_tape_sha256': object_sha(proposal['tape'])})
            return result

        def paid(n, lower, tape, axes, signs, interventions):
            slot = len(paid_slots) + 1
            expected = full['ordered_eight_paid_receipts'][slot - 1]
            assert slot == expected['slot'] and len(raw_positions) == expected['raw_rank']
            assert object_sha(tape) == expected['tape_sha256'] and list(axes) == expected['axes']
            receipt = actual_paid(n, lower, tape, axes, signs, interventions)
            assert not receipt['passes'] and (receipt['stage'], receipt['failed_role']) == ('literal', 'intact')
            assert all(p['whole_stage']['passes'] for p in receipt['literal']['intact']['trace'][:-1])
            refusal = receipt['literal']['intact']['first_refusal']
            check_gap(lower, tape, refusal)
            paid_slots.append({'slot': slot, 'raw_rank': len(raw_positions), 'first_refusal': refusal})
            if slot == engine.BOUNDS['paid_top_per_panel']:
                raise EightRefusals
            return receipt

        with patch.object(engine, 'top_raw', raw), patch.object(engine, 'controls', paid):
            return original_top(n, lower, parents, pins, shared, sign)

    with exact_only(earlier), patch.object(engine, 'top_trials', observe_top):
        try:
            chooser = partial(matched_width.paid_controls, faithful_replay.NativeReplay(base))
            paid_search.older_parent(bank, proof, bindings, chooser)
        except EightRefusals:
            pass
        else:
            raise AssertionError('the unchanged paid counter did not spend eight slots on refusals')
    assert [p['raw_rank'] for p in paid_slots] == [1, 5, 6, 7, 9, 12, 13, 14]
    assert len(raw_positions) == 14 and topology['fifth_routes_outside_signed_cap'] == 652
    receipt = {'source_plan_sha256': file_sha(PLAN), 'sealed_specialist_receipt_sha256': file_sha(AUDIT),
               'sealed_specialist_full_receipt_sha256': file_sha(certified),
               'physical_lower_sha256': object_sha(base), 'bindings': bindings,
               'right_fourth_index': 22603, 'right_fourth_sha256': object_sha(right),
               'right_fourth_roles': right['ordered_role_ids'], 'inner_third_refused': 4064,
               'inner_third_sha256': object_sha(proof), 'inherited_bounds': engine.BOUNDS,
               'raw_prefix': raw_positions, 'used_paid_slots': paid_slots, 'concrete_three_knot_obstruction': SUPPORT,
               'unwritten_ternary': MISSING, 'missing_after_last_write': WORDS,
               'decisive_independent_checks': ['CaDiCaL 1.9.5', 'exhaustive evaluation of the three-knot support'],
               'covered_all_signed_source_positions': [r['position'] for r in signed],
               'covered_nominated_positions': nominated, 'additional_signed_rows_covered': len(signed) - len(nominated),
               'unsigned_route_qualifiers_outside_the_signed_cutoff': topology['fifth_routes_outside_signed_cap'],
               'distinct_shared_right_searches': 1, 'fifth_level_offer_tests': 0, 'seconds': perf_counter() - start}
    save(dest, receipt)
    print(dest, file_sha(dest), len(signed), nominated, receipt['seconds'], flush=True)


if __name__ == '__main__':
    main()
