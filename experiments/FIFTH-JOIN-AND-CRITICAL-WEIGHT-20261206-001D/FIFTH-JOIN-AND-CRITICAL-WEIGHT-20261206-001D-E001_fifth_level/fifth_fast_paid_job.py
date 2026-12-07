"""Use the same paid census with an exact compiled ternary witness checker."""

from contextlib import contextmanager
from pathlib import Path
import sys
from time import perf_counter
from unittest.mock import patch

from pysat.solvers import Minisat22

import fifth_paid_job as old
from fourth_archive import RESULTS, ROOT, faithful_replay, file_sha, matched_width, object_sha, paid_search, read, save


ADAPTER = ROOT / 'research/FIFTH-JOIN-AND-CRITICAL-WEIGHT-20261206-001/paid_cost'
ADAPTER_HASHES = {'fast_ternary.py': 'f892074aa4446b90ee15367faa23a37f35e3519ebc4e3b035517f4e230911256',
                  'ternary_cover.cpp': 'b2e88a0573281040d0c8f8be04131271c41eac5949b9a696406a34b03a8aa8ef'}
VERIFIED = RESULTS / 'paid/first_verified.json'
ACCEL = RESULTS / 'accelerated'
active_plan = 'w100-s00-n640-C-topology_paid.json'


class EarlierWords:
    def __init__(self):
        self.rows = {}

    def record(self, stage, knot, move):
        identity = (stage, knot)
        if identity in self.rows:
            return
        clauses = tuple(tuple(sign * (v + 1) for v in row) for row in stage for sign in (1, -1))
        allowed = []
        with Minisat22(bootstrap_with=clauses) as sat:
            for sign in (-1, 1):
                pins = tuple(sign * (v + 1) for v in knot)
                assert sat.solve(assumptions=pins), (move, 'an equal word was already missing')
                state = sum(1 << (v - 1) for v in sat.get_model() if v > 0)
                assert faithful_replay.realizes(stage, state)
                assert all((state >> v & 1) == (sign > 0) for v in knot)
                allowed.append(hex(state))
        self.rows[identity] = {'prefix_sha256': object_sha(stage), 'physical_knot': knot, 'payer': move['payer'],
                               'both_equal_words_existed': True,
                               'words_and_full_states': dict(zip(('000', '111'), allowed, strict=True))}

    def trace(self, stage, trace):
        for row in trace:
            knot = tuple(row['knot'])
            if not row['fresh']:
                self.record(stage, knot, row)
            stage += (knot,)
        return stage

    def literal(self, check):
        def wrapped(replay, tape, signs, cuts):
            result = check(replay, tape, signs, cuts)
            if result['passes']:
                for label, paid in result['literal'].items():
                    i, _ = cuts.get(label, (None, None))
                    base = replay.base if i is None else replay.base[:i] + replay.base[i+1:]
                    assert self.trace(base, paid['trace']) == paid['stage']
            return result
        return wrapped

    def matched(self, check):
        def wrapped(n, prefix, marking, age, tail, anchor, axes, targets, models, earlier):
            result = check(n, prefix, marking, age, tail, anchor, axes, targets, models, earlier)
            if result['passes']:
                base = self.trace(prefix, result['sponsors'])
                for label, paid in result['arms'].items():
                    assert self.trace(base, paid['trace']) == result['endpoints'][label]
            return result
        return wrapped


def load_gate():
    assert all(file_sha(ADAPTER / name) == value for name, value in ADAPTER_HASHES.items())
    sys.path.insert(0, str(ADAPTER))
    try:
        import fast_ternary
    finally:
        sys.path.remove(str(ADAPTER))
    return fast_ternary


@contextmanager
def exact_only(earlier_words):
    gate = load_gate()
    gate.TRACE.clear()
    with (patch.object(faithful_replay, 'exact_gate', gate.exact_gate),
          patch.object(matched_width, 'verified_cuts', earlier_words.literal(matched_width.verified_cuts)),
          patch.object(matched_width, 'compare_fork', earlier_words.matched(matched_width.compare_fork))):
        yield gate


def setup(params):
    global active_plan
    active_plan = params.get('plan', active_plan)
    assert Path(active_plan).name == active_plan and active_plan.endswith('.json')
    assert file_sha(RESULTS / active_plan) == params['plan_sha256']


def cases():
    for payload in read(RESULTS / active_plan)['future_paid_cases']:
        yield payload['case'], payload


def run(case, row):
    if VERIFIED.exists() and read(VERIFIED)['case'] != case:
        return {'status': 'unopened_after_first_witness', 'witness': read(VERIFIED)['case']}
    start = perf_counter()
    earlier = EarlierWords()
    part = ACCEL / 'partial' / case
    old_fourth, old_third = old.as_paid, paid_search.older_parent
    third_number = fourth_number = 0

    def paid_fourth(*args):
        nonlocal fourth_number
        status, result = old_fourth(*args)
        fourth_number += 1
        save(part / f'fourth-{fourth_number}.json.gz', {'actually_paid': status is not None, 'bound_real_role': args[0],
                                                      'scientific_result': result})
        return status, result

    def paid_third(*args):
        nonlocal third_number
        status, result = old_third(*args)
        third_number += 1
        save(part / f'third-{third_number}.json.gz', {'actually_paid': status is not None, 'scientific_result': result})
        return status, result

    with (exact_only(earlier) as local,
          patch.object(old, 'RESULTS', ACCEL), patch.object(old, 'MARKER', ACCEL / 'paid/first_verified.json'),
          patch.object(old, 'as_paid', paid_fourth), patch.object(paid_search, 'older_parent', paid_third)):
        result = old.run(case, row)
    notes = ACCEL / 'paid' / f'{case}-prebirths.json.gz'
    save(notes, {'literal_old_word_observations': list(earlier.rows.values()), 'unchanged_case': row,
                 'complete_ternary_checks': local.TRACE, 'fast_python_sha256': file_sha(ADAPTER / 'fast_ternary.py'),
                 'fast_cpp_sha256': file_sha(ADAPTER / 'ternary_cover.cpp'), 'seconds': perf_counter() - start})
    combined = result | {'signed_prebirth_certificate': str(notes.relative_to(ROOT)),
                         'signed_prebirth_sha256': file_sha(notes), 'authenticated_old_birth_prefixes': len(earlier.rows)}
    if combined['status'] == 'fully_paid_fifth_level':
        assert not VERIFIED.exists()
        save(VERIFIED, combined)
    return combined
