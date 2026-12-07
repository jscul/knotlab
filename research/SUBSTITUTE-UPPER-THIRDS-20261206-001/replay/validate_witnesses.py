"""Independently read the signed cases and reconstruct all saved paid forks."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations, product
import gzip
import json
from time import perf_counter

from pysat.solvers import Glucose4, Minisat22

from run_fixed_suffix import save
from substitution import Case, HERE, fixed_tape, laws, manifest, object_sha, prior


def parse(trace):
    return tuple(trace['payer']), trace['third'], trace['fresh']


stage_digest = lru_cache(maxsize=8_192)(object_sha)


def check_rows(base, trace, expected=None):
    rows = tuple(base)
    written = set(rows)
    seen = {v for row in rows for v in row}
    payers = defaultdict(list)
    for index, knot in enumerate(rows):
        for pair in combinations(knot, 2):
            payers[pair].append(index)
    if expected is not None:
        assert [parse(row) for row in trace] == list(expected)
    for row in trace:
        payer, third, fresh = parse(row)
        knot = tuple(sorted((*payer, third)))
        assert payer in payers and third not in payer and knot not in written and tuple(row['knot']) == knot
        assert ((third == max(seen) + 1 and third not in seen) if fresh else third in seen)
        assert row['payer_indices'] == payers[payer]
        for pair in combinations(knot, 2):
            payers[pair].append(len(rows))
        rows += (knot,)
        written.add(knot)
        seen.add(third)
        assert row['stage_sha256'] == stage_digest(rows)
    return rows


def direct_read(stage, state, axes, word):
    state = int(state, 16)
    assert all(len({state >> v & 1 for v in row}) == 2 for row in stage)
    assert ''.join(str(state >> v & 1) for v in axes) == word
    return state


def clauses(rows):
    return [[(v + 1) * sign for v in row] for row in rows for sign in (1, -1)]


def accepts(board, axes, word):
    return board.solve(assumptions=[(v + 1) * (1 if bit == '1' else -1)
                                    for v, bit in zip(axes, word, strict=True)])


def order_rows(rows):
    return sorted(tuple(sorted(row)) for row in rows)


@lru_cache(maxsize=1_024)
def slots(prior_stage, current_stage, axes, misses):
    before = clauses(prior_stage)
    after = clauses(current_stage)
    with Minisat22(bootstrap_with=before) as pre, Minisat22(bootstrap_with=after) as post:
        for choice in product('01', repeat=len(axes)):
            word = ''.join(choice)
            assert accepts(pre, axes, word)
            assert accepts(post, axes, word) == (word not in misses)
    with Glucose4(bootstrap_with=after) as post:
        assert all(not accepts(post, axes, word) for word in misses)


def encode(row, pivot):
    return tuple(v + 2 if v >= pivot else v for v in row)


def real_rows(rows, pivot):
    return order_rows(tuple(v - 2 if v > pivot + 1 else v for v in row)
                      for row in rows if pivot not in row and pivot + 1 not in row)


def strip_private(state, pivot):
    return ((state >> (pivot + 2)) << pivot) | (state & ((1 << pivot) - 1))


def both_arms(n, fork, prefix, reference, neutral_reference, axes, earlier=None):
    private, second = fork['private']
    assert (private, second) == (max(v for row in prefix for v in row) + 1, private + 1)
    a, b = fork['anchor']
    z = fork['lift_opposite_real_names'][1]
    assert a < b < n and fork['lift_opposite_real_names'][0] == a
    assert tuple(fork['encoded_axes']) == encode(axes, private)
    start = check_rows(prefix, fork['sponsors'], (((a, b), private, True), ((a, private), second, True)))
    for a_bit, b_bit, z_bit in product((0, 1), repeat=3):
        p_bit, q_bit = 1 - a_bit, 1 - z_bit
        assert len({a_bit,b_bit,p_bit}) == len({a_bit,p_bit,q_bit}) == len({p_bit,q_bit,z_bit}) == 2
    endpoints = {}
    for tag, target in (('true', reference), ('fresh', neutral_reference)):
        arm = fork['arms'][tag]
        assert fork['passes'] and arm['passes'] and arm['exact_projected_all_real_states']
        chronological = arm['trace']
        assert not chronological[0]['fresh'] and chronological[0]['third'] == z
        pay = fork['reinstall_payer'] if tag == 'true' else [private, second]
        assert chronological[0]['payer'] == pay
        end = check_rows(start, chronological)
        assert real_rows(end, private) == order_rows(target)
        assert all(row['whole_private_gate']['passes'] for row in chronological)
        physical_fresh_intros = [tuple(row['knot']) for row in chronological if row['fresh']]
        assert all(private not in row and second not in row for row in physical_fresh_intros)
        for lift in arm['lifted']:
            state = direct_read(end, lift['private_full_state'], encode(axes, private), lift['word'])
            decoded = strip_private(state, private)
            if earlier is not None:
                decoded = strip_private(decoded, earlier)
            assert decoded == int(lift['state'], 16)
            assert decoded % (1 << n) == int(lift['same_origins'], 16)
        assert len(arm['lifted']) == 2
        endpoints[tag] = end
    return endpoints


def audit(n, base, tape, axis, raw, paid):
    before = base + laws(tape[:-1])
    after = before + laws(tape[-1:])
    signed = raw['signs']
    losses = {row['word'] for row in signed}
    assert len(losses) == 2 and all(w.translate(str.maketrans('01','10')) in losses for w in losses)
    slots(before, after, axis, frozenset(losses))
    counts = Counter({'independent_full_tables': 1})
    for row in signed:
        old = direct_read(before, row['before'], axis, row['word'])
        new = direct_read(after, row['after_sibling'], axis, row['sibling_word'])
        if row.get('after_witness_same_original', True):
            assert old % (1 << n) == new % (1 << n) == int(row['original'],16)
            assert sum(a != b for a, b in zip(row['word'],row['sibling_word'], strict=True)) == 1
    assert paid['passes'] and paid['whole_state_extension_proof']
    assert check_rows(base, paid['literal']['intact']['trace'], tape) == after
    counts['literal_trajectories'] += 1
    for label, arm in paid['literal'].items():
        stage = tuple(map(tuple, arm['stage']))
        if label != 'intact':
            lower, birth = raw['interventions'][label]
            starting = base if lower is None else base[:lower] + base[lower + 1:]
            retained = tape if birth is None else tape[:birth - 1] + tape[birth:]
            assert check_rows(starting, arm['trace'], retained) == stage
            omitted, = set(after) - set(stage)
            assert omitted == tuple(arm['omitted_row'])
            counts['literal_trajectories'] += 1
            for row in signed:
                cut = row['cuts'][label]
                state = direct_read(stage, cut['crossed'], axis, row['word'])
                assert len({state >> v & 1 for v in omitted}) == 1
                if birth is not None:
                    fixed = int(cut['same_original'], 16)
                    assert state % (1 << n) == fixed
                    with Glucose4(bootstrap_with=clauses(before)) as board:
                        pins = [v + 1 if fixed >> v & 1 else -v - 1 for v in range(n)]
                        units = [v + 1 if b == '1' else -v - 1 for v,b in zip(axis,row['word'],strict=True)]
                        assert board.solve(assumptions=pins + units)
                counts['signed_literal_returns'] += 1
        both_arms(n, paid['final_forks'][label], stage[:-1], stage, stage[:-1], axis)
        counts['private_comparison_arms'] += 2

    for label, (lower, birth) in raw['interventions'].items():
        stage = tuple(map(tuple, paid['literal'][label]['stage']))
        fork = paid['earlier_forks'][label]
        prefix = base[:lower] + base[lower+1:] if lower is not None else base + laws(tape[:birth-1])
        endpoints = both_arms(n, fork, prefix, after, stage, axis)
        counts['private_comparison_arms'] += 2
        for kind, ending in endpoints.items():
            both_arms(n, paid['nested_forks'][label + '_' + kind], ending[:-1], ending, ending[:-1],
                      encode(axis, fork['private'][0]), earlier=fork['private'][0])
            counts['private_comparison_arms'] += 2
    assert counts['private_comparison_arms'] == paid['decoded_comparisons']
    return counts


def directional(n, base, tape, proposal, raw):
    """Check each signed 4→3 on a different complete original and parent reimposition."""
    older = base + laws(tape[:-1])
    later = base + laws(tape)
    outputs = tuple(proposal['outputs'])
    third = proposal['third']
    cuts = raw['interventions']
    counts = Counter()
    for index, row in enumerate(raw['signs']):
        sign = proposal['sign'] ^ index
        square = row['distinct_fixed_original_four_to_three']
        fixed = int(square['complete_original'], 16)
        assert fixed != int(row['original'], 16)
        for a, b in product('01', repeat=2):
            selected = tuple((name, int(bit)) for name, bit in zip(outputs + (third,), a + b + str(sign), strict=True))
            pins = [v + 1 if fixed >> v & 1 else -v - 1 for v in range(n)]
            pins += [v + 1 if bit else -v - 1 for v, bit in selected]
            wanted = a + b
            with Glucose4(bootstrap_with=clauses(older)) as pre, Glucose4(bootstrap_with=clauses(later)) as post:
                assert pre.solve(assumptions=pins)
                kept = post.solve(assumptions=pins)
                assert kept == (wanted != str(sign) * 2) == (square['after'][wanted] is not None)
            for stage, model in ((older, square['before'][wanted]), (later, square['after'][wanted])):
                if model is not None:
                    word = wanted + str(sign)
                    fixed_model = direct_read(stage, model, outputs + (third,), word)
                    assert fixed_model % (1 << n) == fixed
        counts['directional_same_input_squares'] += 1
        for label, evidence in row['cuts'].items():
            if 'nominal_parent' not in evidence:
                continue
            lower, birth = cuts[label]
            starting = base if lower is None else base[:lower] + base[lower+1:]
            retained = tape if birth is None else tape[:birth-1] + tape[birth:]
            parent = proposal['parents'][evidence['nominal_parent']]
            crossed = tuple(1 - sign if i == evidence['nominal_parent'] else sign for i in range(2))
            expected = ''.join(map(str, crossed)) + str(sign)
            direct_read(starting + laws(retained), evidence['crossed'], outputs + (third,), expected)
            exclusions = [tuple(v + 1 if b == '0' else -v - 1 for v, b in zip(parent['axes'], word, strict=True))
                          for word in parent['losses']]
            with Glucose4(bootstrap_with=clauses(starting + laws(retained)) + exclusions) as board:
                assert not accepts(board, proposal['axes'], row['word'])
            counts['no_parent_word_bypass'] += 1
    return counts


def grades(intended_only):
    name = 'intended_controls.json.gz' if intended_only else 'signed.jsonl.gz'
    with gzip.open(HERE / name, 'rt') as stream:
        if intended_only:
            yield from json.load(stream)
        else:
            for line in stream:
                yield json.loads(line)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--intended-only', action='store_true')
    args = parser.parse_args()
    start = perf_counter()
    cases = manifest()[1]
    sources = prior.sources()
    if args.intended_only:
        cases = tuple(case for case in cases if case.intended)
    totals, rows = Counter(), []
    for case, row in zip(cases, grades(args.intended_only), strict=True):
        assert Case(**row['case']) == case
        source = sources[case.n]
        tape, displaced = fixed_tape(source, case)
        assert case.intended == (displaced in source.base + laws(tape))
        seen = set()
        for group, basis in (('affected_paid', row.get('paid_affected_constituents', ())),
                             ('end_causal_paid', row.get('end_causal_paid', ())),
                             ('end_unrelated_paid', row.get('end_unrelated_paid', ()))):
            for witness in basis:
                axes = tuple(witness['axes'])
                proof = witness.get('verified') or witness
                paid = proof['paid']
                raw = proof['raw']
                local = group == 'affected_paid'
                scope = prior.isolated(source, tape, None, lambda v: v)[0][(case.age - 1) // 10].moves if local else tape
                signature = object_sha((scope, axes, raw, tuple(paid['literal'])))
                if signature in seen:
                    continue
                seen.add(signature)
                counts = audit(source.n, source.base, scope, axes, raw, paid)
                if source.n == 139 and group != 'affected_paid':
                    proposal = proof.get('proposal') or source.root
                    counts.update(directional(source.n, source.base, scope, proposal, raw))
                totals.update(counts)
                rows.append({'case': row['case'], 'group': group, 'axes': axes,
                             'physical_sha256': object_sha(scope), 'counts': dict(counts)})
    name = 'intended_witness_checks.json' if args.intended_only else 'witness_checks.json'
    save(name, {'checks': rows, 'total': dict(totals), 'seconds': perf_counter() - start})


if __name__ == '__main__':
    main()
