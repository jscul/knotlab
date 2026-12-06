"""Paid controls on the fixed two-copy supply, with exact decoded tables."""

from argparse import ArgumentParser
from collections import Counter
from functools import lru_cache
import gzip
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import sys
from time import perf_counter

from pysat.solvers import Glucose4

from check import CASE, ROOT, fixture, laws


sys.path.insert(0, str(ROOT/'research/GROWN-RECURSION-20261205-001R/independent'))
from grown_controls import held_pairs, native_gate


HERE = Path(__file__).resolve().parent
ORIGINAL_COUNT = 53
REAL_WIDTH = 68
FINAL_ANCHOR = (4, 12)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def hash_blob(blob):
    return sha256(blob).hexdigest()


def digest(rows):
    return hash_blob(json.dumps(rows, separators=(',', ':')).encode())


def cnf(stage):
    return [[sense*(n+1) for n in law] for law in stage for sense in (1, -1)]


def read(code, axes):
    return ''.join(str(code >> n & 1) for n in axes)


def pins(axes, word):
    return [n+1 if bit == '1' else -n-1 for n, bit in zip(axes, word, strict=True)]


def satisfies(code, stage):
    return all(read(code, law) not in ('000', '111') for law in stage)


def rename(axes, pivot):
    return tuple(v+2 if v >= pivot else v for v in axes)


def shifted(offer, pivot):
    pair, third, fresh = offer
    return rename(pair, pivot), rename((third,), pivot)[0], fresh


@lru_cache(maxsize=2048)
def gate(stage, private):
    return native_gate(stage, only=private)


class Refused(Exception):
    def __init__(self, row):
        self.row = row


def advance(stage, offer, age, role, private=None):
    pair, third, fresh = offer
    law = tuple(sorted((*pair, third)))
    active = {v for knot in stage for v in knot}
    donors = held_pairs(stage).get(pair, [])
    typed = third == max(active)+1 if fresh else third in active
    failure = 'pair_unavailable' if not donors else 'third_type' if not typed else 'repeated_knot' if law in stage else None
    row = {'birth': age, 'role': role, 'payer': pair, 'third': third, 'fresh': fresh, 'knot': law, 'payer_indices': donors}
    if failure:
        raise Refused(row | {'failure': failure})
    advanced = stage+(law,)
    if private is not None:
        checked = gate(tuple(sorted(advanced)), private)
        row['native'] = checked
        if not checked['passes']:
            raise Refused(row | {'failure': 'whole_stage_missing_word'})
    return advanced, row | {'stage_sha256': digest(advanced)}


class Tables:
    def __init__(self):
        self.computed = {}
        self.unique = {}
        self.comparisons = 0

    def project(self, stage, axes):
        key = tuple(sorted(stage)), axes
        if key in self.computed:
            return self.computed[key]
        width = len(axes)
        total = 1 << width
        valid = bytearray(total)
        with Glucose4(bootstrap_with=cnf(stage)) as board:
            for i in range(total//2):
                result = board.solve(assumptions=pins(axes, format(i, f'0{width}b')))
                valid[i] = valid[i ^ (total-1)] = result
        data = bytes(valid)
        key_id = hash_blob(data)
        self.computed[key] = key_id
        self.unique[key_id] = {'size': sum(data), 'width': width,
                               'missing': tuple(format(i, f'0{width}b') for i, x in enumerate(data) if not x),
                               'hash_encoding': 'one byte 0/1 per word in numeric order'}
        return key_id

    def compare(self, actual, encoded_axes, expected, axes):
        real = self.project(expected, axes)
        private = self.project(actual, encoded_axes)
        self.comparisons += 1
        if real != private:
            raise Refused({'failure': 'decoded_table_disagreement', 'actual_table': private, 'expected_table': real})
        return {'encoded_axes': encoded_axes, 'decoded_axes': axes, 'table': real, 'entire_table_compared': True}


def lift(code, info):
    """Insert the private names and choose their two values explicitly."""
    p, q = info['private']
    a, third = info['lift_opposite_real_names']
    low = code & ((1 << p)-1)
    high = (code ^ low) << 2
    return low | high | ((1-((code >> a) & 1)) << p) | ((1-((code >> third) & 1)) << q)


def lift_evidence(state, stages, controls, axis_order):
    code = state['state']
    for fork in controls:
        code = lift(code, fork)
    target = stages[-1]
    require(satisfies(code, target), 'The recorded canonical private lift does not realize a signed state')
    require(read(code, axis_order) == state['word'], 'The physical signed witness decodes to another word')
    require(code & ((1 << ORIGINAL_COUNT)-1) == state['state'] & ((1 << ORIGINAL_COUNT)-1), 'Private anticipation changed an original')
    return {'word': state['word'], 'fixed_original': hex(code & ((1 << ORIGINAL_COUNT)-1)),
            'decoded_real_state': hex(state['state']), 'physical_state': hex(code), 'route': state['route']}


def compare(prefix, marked, age, tail, anchor, axes, expected, tables, models, earlier_lifts=()):
    """Insert one true/fresh fork at its recorded place and replay its exact tail."""
    p = max(n for law in prefix for n in law)+1
    q = p+1
    require(anchor[1] < ORIGINAL_COUNT and 11 not in anchor, 'A matched anchor must be local and original')
    require(marked[1] < p and not marked[2], 'This matched method erases an old-name knot')
    require(set(anchor).isdisjoint(set(axes) | set(marked[0]) | {marked[1]}), 'A clean anchor intersects the paid comparison roles')
    info = {'anchor': anchor, 'private': (p, q), 'lift_opposite_real_names': (anchor[0], marked[1]), 'mark_age': age}
    encoded = rename(axes, p)
    pre = prefix
    prep = []
    try:
        for witness, local_private in (((anchor, p, True), (p,)), (((anchor[0], p), q, True), (p, q))):
            pre, step = advance(pre, witness, age, 'private_sponsor', local_private)
            prep.append(step)
    except Refused as failure:
        return info | {'passes': False, 'sponsors': prep, 'first_refusal': failure.row}
    arms = {}
    endpoints = {}
    for kind, offered in (('true', marked), ('fresh', ((p, q), marked[1], False))):
        stage = pre
        tape = []
        try:
            stage, receipt = advance(stage, offered, age, kind, (p, q))
            tape.append(receipt)
            for later_age, real in tail:
                mapped = shifted(real, p)
                stage, step = advance(stage, mapped, later_age, 'retained_actual_offer', (p, q))
                tape.append(step | {'actual_real_payer': real[0], 'actual_real_third': real[1]})
            decoded = tuple(law for law in stage if p not in law and q not in law)
            target = tuple(rename(law, p) for law in expected[kind])
            require(tuple(sorted(decoded)) == tuple(sorted(target)), 'Erasing the private names changes a real row')
            projected = tables.compare(stage, encoded, expected[kind], axes)
        except Refused as failure:
            arms[kind] = {'passes': False, 'chronology': tape, 'first_refusal': failure.row}
            continue
        terminal = tuple(lift_evidence(m, (stage,), (*earlier_lifts, info), encoded) for m in models[kind])
        arms[kind] = {'passes': True, 'chronology': tape, 'projection': projected, 'signed_witnesses': terminal,
                      'stage_sha256': digest(stage)}
        endpoints[kind] = stage
    return info | {'passes': all(a['passes'] for a in arms.values()), 'sponsors': prep, 'arms': arms, 'encoded_axes': encoded, 'endpoints': endpoints}


def sample_rows(signed, role, retain_final):
    """Lift real signed witnesses at their already verified original inputs."""
    result = []
    for row in signed:
        word = row['word']
        if role == 'intact':
            if not retain_final:
                result.append({'word': word, 'state': int(row['before'][word[-1]], 16), 'route': 'same_original_earlier_word'})
            other, = row['after']
            result.append({'word': word[:-1]+other, 'state': int(row['after'][other], 16), 'route': 'intact_same_original_sibling'})
        else:
            state, = row['repairs'][role].values()
            result.append({'word': word, 'state': int(state, 16), 'route': 'individual_same_word_return'})
    return result


def lower_candidate(index, base, donor, maps):
    local = index % 31
    selected = donor['matched_earlier'][2+donor['lower_cuts'].index(local)]
    namespace = maps[index//31]
    anchor = tuple(sorted(namespace[v] for v in selected['anchor']))
    pair = tuple(sorted(namespace[v] for v in selected['true_lower_payer']))
    third = namespace[selected['true_lower_third']]
    require(tuple(sorted((*pair, third))) == base[index], 'The previous paid reinstallation belongs to another original knot')
    return anchor, (pair, third, False)


def actual_prefix(base, tape, deleted_lower=None, deleted_birth=None):
    stage = tuple(k for i, k in enumerate(base) if i != deleted_lower)
    receipt = []
    for at, offer in enumerate(tape, 1):
        if at == deleted_birth:
            continue
        stage, row = advance(stage, offer, at, 'literal_actual_offer')
        receipt.append(row)
    return stage, receipt


def source_snapshot():
    blob = CASE.read_bytes()
    raw = (HERE/'two_copies.json').read_bytes()
    real = json.loads(raw)
    parent = json.loads(gzip.decompress(blob))['cases'][0]
    base, tape, axes, signs, lower, xy, maps = fixture()
    require(len(base) == 62 and len(tape) == 22 and len(axes) == 12 and tape[-2:] == (((55, 59), 67, True), ((59, 67), 66, False)),
            'Unexpected source or expanded top')
    require(real['tape'] == json.loads(json.dumps(tape)) and tuple(real['expected_signed_holes']) == signs and
            tuple(real['axes']) == axes and len(real['prefixes']) == len(tape), 'Saved signed source tape does not bind this fixture')
    refs = {'certified_C_source': {'path': str(CASE.relative_to(ROOT)), 'sha256': hash_blob(blob)},
            'two_copy_real_receipt': {'path': str((HERE/'two_copies.json').relative_to(ROOT)), 'sha256': hash_blob(raw)},
            'two_copy_fixture': {'path': str((HERE/'check.py').relative_to(ROOT)), 'sha256': hash_blob((HERE/'check.py').read_bytes())}}
    return refs, real, parent, base, tape, axes, signs, lower, xy, maps


def real_histories(base, tape, roles, real):
    stage_by_role = {}
    histories = {}
    for name, omission in roles.items():
        dropped_lower, dropped_birth = omission
        full, trace = actual_prefix(base, tape, dropped_lower, dropped_birth)
        stage_by_role[name] = full
        if name != 'intact':
            gone = base[dropped_lower] if dropped_lower is not None else laws((tape[dropped_birth-1],))[0]
            first, = real['signed'][0]['repairs'][name].values()
            witness = int(first, 16)
            require(satisfies(witness, full) and not satisfies(witness, (gone,)), 'A literal cut does not free its unwritten triple')
            gate_basis = {'terminal_omission_frees_both_monochromes_by_global_complement': gone, 'terminal_model': first,
                          'other_native_words_inherited_from': 'intact_prefix_witnesses'}
        else:
            require(all(r['exact_ternary_projections'] > 0 for r in real['prefixes']), 'Missing certified reference ternary gates')
            gate_basis = {'prior_checked_ternary_prefixes': [r['exact_ternary_projections'] for r in real['prefixes']]}
        histories[name] = {'offers': trace, 'reference_gate': gate_basis}
    return stage_by_role, histories


def compact(result):
    return {k: v for k, v in result.items() if k != 'endpoints'}


def measure(pilot=False):
    started = perf_counter()
    refs, real, donor, base, tape, axes, signs, lowers, outputs, maps = source_snapshot()
    role = {'intact': (None, None), 'parent_0': (None, 10), 'parent_1': (None, 20)}
    role.update((f'lower_{i}', (i, None)) for i in lowers)
    stages, actual = real_histories(base, tape, role, real)
    tables = Tables()
    signed = real['signed']
    final, historical, nested = {}, {}, {}
    final_roles = ('intact', 'parent_1') if pilot else tuple(role)
    earlier_roles = (f'lower_{lowers[0]}', 'parent_1') if pilot else tuple(k for k in role if k != 'intact')
    end = len(tape)
    for name in final_roles:
        full = stages[name]
        expected = {'true': full, 'fresh': full[:-1]}
        models = {'true': sample_rows(signed, name, True), 'fresh': sample_rows(signed, name, False)}
        final[name] = compact(compare(full[:-1], tape[-1], end, (), FINAL_ANCHOR, axes, expected, tables, models))
    for name in earlier_roles:
        remove_lower, remove_birth = role[name]
        expected = {'true': stages['intact'], 'fresh': stages[name]}
        variants = {'true': 'intact', 'fresh': name}
        models = {kind: sample_rows(signed, key, True) for kind, key in variants.items()}
        if remove_lower is not None:
            prefix = base[:remove_lower]+base[remove_lower+1:]
            age = 0
            anchor, paid = lower_candidate(remove_lower, base, donor, maps)
        else:
            age = remove_birth
            side = int(name == 'parent_1')
            anchor = tuple(sorted(maps[side][k] for k in donor['matched_top']['common_anchor']))
            prefix = base+laws(tape[:age-1])
            paid = tape[age-1]
        tail = tuple(enumerate(tape[age:], age+1))
        earlier = compare(prefix, paid, age, tail, anchor, axes, expected, tables, models)
        historical[name] = compact(earlier)
        if not earlier['passes']:
            continue
        final_mapped = shifted(tape[-1], earlier['private'][0])
        for kind, stage in earlier['endpoints'].items():
            key = variants[kind]
            target = {'true': stage, 'fresh': stage[:-1]}
            models_nested = {'true': sample_rows(signed, key, True), 'fresh': sample_rows(signed, key, False)}
            next_top = compare(stage[:-1], final_mapped, end, (), FINAL_ANCHOR, earlier['encoded_axes'], target, tables,
                               models_nested, earlier_lifts=(earlier,))
            nested[f'{name}_{kind}'] = compact(next_top)
    grouped = {'final_literal_forks': final, 'earlier_paid_forks': historical, 'nested_final_forks': nested}
    counts = {k: {'attempted': len(v), 'passed': sum(x['passes'] for x in v.values())} for k, v in grouped.items()}
    all_known = all(v['attempted'] == v['passed'] for v in counts.values())
    expected = (2, 2, 4) if pilot else (11, 10, 20)
    complete = all_known and tuple(v['passed'] for v in counts.values()) == expected
    denominators = Counter(size['size'] for size in tables.unique.values())
    return {'pilot': pilot, 'complete': complete, 'seconds': perf_counter()-started, 'source_hashes': refs,
            'axes': axes, 'signed_losses': signs, 'outputs': outputs, 'original_width': ORIGINAL_COUNT, 'real_width': REAL_WIDTH,
            'new_draws': 0, 'counts': counts, 'real_literal_authorities': actual, **grouped,
            'decoded_tables': tables.unique, 'distinct_decoded_table_sizes': denominators,
            'whole_decoded_table_pairwise_comparisons': tables.comparisons, 'sat_decoded_rosters': len(tables.computed)}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--pilot', action='store_true')
    args = parser.parse_args()
    result = measure(args.pilot)
    if not args.pilot:
        path = HERE/'paid.json'
        data = json.dumps(result, indent=2, allow_nan=False).encode()+b'\n'
        if path.exists():
            old = json.loads(path.read_bytes())
            old.pop('seconds')
            new = json.loads(data)
            new.pop('seconds')
            require(old == new, 'Reproduced depth-three priced receipt differs')
        else:
            temp = path.with_suffix('.tmp')
            temp.write_bytes(data)
            temp.replace(path)
    summary = {k: result[k] for k in ('pilot', 'complete', 'seconds', 'counts', 'distinct_decoded_table_sizes',
                                       'whole_decoded_table_pairwise_comparisons', 'sat_decoded_rosters')}
    if not result['complete']:
        for group in ('final_literal_forks', 'earlier_paid_forks', 'nested_final_forks'):
            for key, trial in result[group].items():
                if not trial['passes']:
                    bad = {side: arm['first_refusal'] for side, arm in trial.get('arms', {}).items() if not arm['passes']}
                    summary['first_failure'] = {'role': key, 'anchor': trial['anchor'], 'private': trial['private'],
                                                'prep': trial.get('first_refusal'), 'arms': bad}
                    break
    print(json.dumps(summary, separators=(',', ':')))


if __name__ == '__main__':
    main()
