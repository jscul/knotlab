"""Replay the finite connecting-pair menu on the certified ten-write C source."""

from argparse import ArgumentParser
from collections import Counter
import gzip
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from subprocess import check_output
import sys
from time import perf_counter

from pysat.solvers import Glucose4


FAMILY = Path(__file__).resolve().parent
ROOT = FAMILY.parents[2]
OUT = ROOT/'artifacts'/FAMILY.parent.name/FAMILY.name
SOURCE = 'artifacts/DEEPER-GROWN-JOINS-20261206-001C/DEEPER-GROWN-JOINS-20261206-001C-E001_grown_before_close/source.json.gz'
SOURCE_COMMIT = '5d443e51f824b423dbbb6c67ad71e6e4827462a6'
SOURCE_SHA = 'cade763a727ce3d20fabb68fc743c3c0ddf3e6b0ab1783ccd6df14e8ede51ebd'
LOWER = 'artifacts/GROWN-RECURSION-20261205-001J/GROWN-RECURSION-20261205-001J-E001_unselected/donors/group-0.json'
LOWER_COMMIT = 'da460c2d9ee8286ef9a3f38826939674cb9eb4f8'
LOWER_SHA = '95fa2e4840e10afc76158d7cd9f88467a3fe30242bfdb20663b45adb3fa0193b'
R, B, C, D = 11, 34, 35, 36
ORIGINAL = (1 << 27)-1

saved_path = sys.path[:]
try:
    sys.path.insert(0, str(ROOT/'research/DEEPER-GROWN-JOINS-20261206-001/recursive'))
    from paid import Refused, Tables, advance, cnf, compare, held_pairs, lift, pins, read, require, satisfies, shifted
finally:
    sys.path[:] = saved_path


def law(offer):
    return tuple(sorted((*offer[0], offer[1])))


def verify_blob(seal, path, digest):
    raw = check_output(['git', 'show', f'{seal}:{path}'], cwd=ROOT)
    require(sha256(raw).hexdigest() == digest, 'A source blob differs from its sealed content')
    return raw


def source():
    base = tuple(map(tuple, json.loads(verify_blob(LOWER_COMMIT, LOWER, LOWER_SHA))['base']))
    archive = json.loads(gzip.decompress(verify_blob(SOURCE_COMMIT, SOURCE, SOURCE_SHA)))['cases'][0]
    tape = tuple((tuple(p), z, f) for p, z, f in archive['steps'])
    require(len(tape) == 10 and tape[-2:] == (((27, 29), 33, True), ((29, 33), 32, False)), 'Wrong C source')
    return base, archive, tape, tuple(archive['axes']), tuple(archive['relation']['lost'])


def payers_of_r(base):
    held = held_pairs(base)
    return tuple((next(v for v in payer if v != R), payer, tuple(ids)) for payer, ids in held.items() if R in payer)


def roster(base, tape, omission):
    kind, idx = omission if omission else (None, None)
    return tuple(law for i, law in enumerate(base) if not (kind == 'lower' and idx == i)) + tuple(law(e) for j, e in enumerate(tape, 1) if not (kind == 'source' and idx == j))


def supports(base, archive, tape):
    roles = {'intact': None}
    roles.update((f'lower_{i}', ('lower', idx)) for i, idx in enumerate(archive['lower_cuts']))
    roles.update((f'source_{i}', ('source', age['retained_site_index']+1)) for i, age in enumerate(archive['matched_earlier'][:2]))
    return roles, {role: roster(base, tape, omission) for role, omission in roles.items()}


def tail_for(a):
    return ((tuple(sorted((R, a))), B, True), ((R, B), C, True), ((B, C), D, True))


def append(stage, tail, first=11):
    receipts = []
    for birth, spell in enumerate(tail, first):
        try:
            stage, receipt = advance(stage, spell, birth, 'retained_native_offer', ())
        except Refused as failure:
            return {'passes': False, 'steps': receipts, 'first_refusal': failure.row}
        receipts.append(receipt)
    return {'passes': True, 'steps': receipts, 'stage': stage}


def local_models(stage, measured, old_state):
    units = pins(tuple(range(27)), read(old_state, range(27))) + pins((33,), read(old_state, (33,)))
    hits = {}
    with Glucose4(bootstrap_with=cnf(stage)) as sat:
        for bits in product('01', repeat=len(measured)):
            word = ''.join(bits)
            if sat.solve(assumptions=units+pins(measured, word)):
                hits[word] = hex(sum(1 << (v-1) for v in sat.get_model() if v > 0))
    return hits


def expected_local(r, a):
    pairs = tuple(sorted(str(b)+str(c) for b, c in product((0, 1), repeat=2) if not (r == a == b or r == b == c)))
    trio = tuple(sorted(p+str(d) for p, d in product(pairs, (0, 1)) if not (int(p[0]) == int(p[1]) == d)))
    return pairs, trio


def old_model(archive, role, sign, *, before_close=False):
    if role == 'intact':
        record = archive['fixed_original'][sign]
        if before_close:
            return int(record['before'][sign[-1]], 16)
        old, = record['after'].values()
        return int(old, 16)
    old, = archive['individual_interventions'][role][sign]['outputs'].values()
    return int(old, 16)


def extend(code):
    r = (code >> R) & 1
    return code | ((1-r) << B) | (r << C)


def signed_details(archive, role, loss, a, actual, axes):
    cases = []
    for sign in loss:
        old = old_model(archive, role, sign)
        r, av = map(int, read(old, (R, a)))
        expected_pairs, expected_triples = expected_local(r, av)
        pairs = local_models(actual[:-1], (B, C), old)
        triples = local_models(actual, (B, C, D), old)
        require(tuple(pairs) == expected_pairs and tuple(triples) == expected_triples, 'Fixed-original connector table differs from its literal rows')
        same_pair = str(1-r)*2
        mixed = str(1-r)+str(r)
        require(same_pair+str(r) in triples and mixed+'0' in triples and mixed+'1' in triples, 'The same-original next use fails')
        expected_word = sign if role != 'intact' else sign[:-1]+str(1-int(sign[-1]))
        require(all(read(int(code, 16), axes) == expected_word for code in triples.values()), 'The attached pair loses the actual signed C state')
        with Glucose4(bootstrap_with=cnf(actual)) as eligible:
            both_free = eligible.solve(assumptions=pins(axes, expected_word)+pins((a,), str(1-r)))
            if both_free:
                changed = sum(1 << (v-1) for v in eligible.get_model() if v > 0)
                stronger = {'complete_original': hex(changed & ORIGINAL), 'fixed_pair_words': local_models(actual[:-1], (B, C), changed)}
            else:
                stronger = None
        cases.append({'cut_role': role, 'word': expected_word, 'complete_original': hex(old & ORIGINAL), 'r_a': str(r)+str(av),
                      'left_and_right_older_output_values': read(old, (29, 32)), 'older_grown_output_value': read(old, (33,)),
                      'before_next_fresh_pair_words': pairs, 'after_next_fresh_words': triples,
                      'same_sign_pair_and_forced_fresh': same_pair+str(r), 'mixed_pair_with_both_fresh_values': mixed,
                      'each_payer_distinction_varies_on_this_original': all(len({w[i] for w in pairs}) == 2 for i in (0, 1)),
                      'same_sign_as_r_possible': str(r)*2 in pairs, 'some_complete_original_with_both_payer_distinctions_free': stronger})
    return cases


def inherited_fork(prefix, event, age, tail, anchor, axes, expected, tables):
    return compare(prefix, event, age, tail, anchor, axes, expected, tables, {'true': (), 'fresh': ()})


def priced_signs(fork, archive, axes, loss, true_role, fresh_role, *, final=False, lift_through=()):
    for side, role in (('true', true_role), ('fresh', fresh_role)):
        if side not in fork.get('endpoints', {}):
            continue
        signed = []
        for w in loss:
            before_close = final and role == 'intact' and side == 'fresh'
            real = extend(old_model(archive, role, w, before_close=before_close))
            private = real
            for control in (*lift_through, fork):
                private = lift(private, control)
            obtained = read(private, fork['encoded_axes'])
            require(read(real, axes) == obtained and satisfies(private, fork['endpoints'][side]) and (private & ORIGINAL) == (real & ORIGINAL),
                    'A priced control cannot lift its real signed witness')
            signed.append({'word': obtained, 'complete_original': hex(real & ORIGINAL), 'physical_state': hex(private), 'real_state': hex(real)})
        fork['arms'][side]['signed'] = signed


def compact(fork):
    return {k: v for k, v in fork.items() if k != 'endpoints'}


def inherited_prices(base, archive, old_tape, tail, axes, loss, roles, starts, finishes, tables):
    top = {}
    earlier = {}
    nested = {}
    anchor = tuple(archive['matched_top']['common_anchor'])
    tail_numbered = tuple(enumerate(tail, 11))
    for role, after in finishes.items():
        pre = starts[role][:-1]
        before_old = append(pre, tail)
        if not before_old['passes']:
            top[role] = {'passes': False, 'literal_C_omission': before_old}
            continue
        fork = inherited_fork(pre, old_tape[-1], 10, tail_numbered, anchor, axes, {'true': after, 'fresh': before_old['stage']}, tables)
        priced_signs(fork, archive, axes, loss, role, role, final=True)
        top[role] = compact(fork)

    combined = old_tape+tail
    for role, identity in roles.items():
        if identity is None:
            continue
        kind, i = identity
        if kind == 'lower':
            item = archive['matched_earlier'][2+archive['lower_cuts'].index(i)]
            old = (tuple(item['true_lower_payer']), item['true_lower_third'], False)
            prefix = base[:i]+base[i+1:]
            age = 0
            require(law(old) == base[i], 'An earlier reinstallation uses the wrong original knot')
        else:
            item = next(x for x in archive['matched_earlier'][:2] if x['retained_site_index'] == i-1)
            prefix = base+tuple(map(law, old_tape[:i-1]))
            old, age = old_tape[i-1], i
        fork = inherited_fork(prefix, old, age, tuple(enumerate(combined[age:], age+1)), tuple(item['anchor']), axes,
                              {'true': finishes['intact'], 'fresh': finishes[role]}, tables)
        priced_signs(fork, archive, axes, loss, 'intact', role)
        earlier[role] = compact(fork)
        for variant, stage in fork.get('endpoints', {}).items():
            pivot = fork['private'][0]
            active = stage[:-4]
            unchanged_tail = tuple((j, shifted(e, pivot)) for j, e in tail_numbered)
            candidate = append(active, tuple(e for _, e in unchanged_tail))
            if not candidate['passes']:
                nested[f'{role}_{variant}'] = {'passes': False, 'literal_C_omission': candidate}
                continue
            verify = inherited_fork(active, shifted(old_tape[-1], pivot), 10, unchanged_tail, anchor, fork['encoded_axes'],
                                    {'true': stage, 'fresh': candidate['stage']}, tables)
            this_role = 'intact' if variant == 'true' else role
            priced_signs(verify, archive, axes, loss, this_role, this_role, final=True, lift_through=(fork,))
            nested[f'{role}_{variant}'] = compact(verify)
    return {'at_C_final': top, 'earlier': earlier, 'nested_C_final': nested,
            'passes': all(r['passes'] for d in (top, earlier, nested) for r in d.values())}


def introducing_diagnostics(start, extension):
    """Compensate each of the three introductions while keeping its real fresh name."""
    records = {}
    for i, offered in enumerate(extension):
        prefix = start+tuple(map(law, extension[:i]))
        age = 11+i
        pair, fresh_name, _ = offered
        private = fresh_name
        donor = R if R in pair else pair[0]
        common = append(prefix, ((pair, private, True),), first=age)
        require(common['passes'], 'The actual prior paid introduction must allow its same-spelling preparation')
        before = common['stage']
        # A single inserted distinction shifts real names by one. At this
        # point all payer names precede it, so the original pair stays fixed.
        real = (pair, private+1, offered[2])
        neutral = ((donor, private), private+1, True)
        remainder = tuple((tuple(v+1 if v >= private else v for v in pair), third+1 if third >= private else third, fresh)
                          for pair, third, fresh in extension[i+1:])
        modes = {}
        for label, introduce in (('true', real), ('fresh', neutral)):
            test = append(before, (introduce, *remainder), first=age)
            modes[label] = {k: v for k, v in test.items() if k != 'stage'}
        records[f'birth_{age}'] = {'private': private, 'real_shifted_fresh': private+1, 'sponsor': common['steps'], 'arms': modes}
    return records


def evaluate(base, archive, tape, axes, loss, a):
    roles, starts = supports(base, archive, tape)
    extension = tail_for(a)
    physical = {}
    terminal = {}
    for role, before in starts.items():
        row = append(before, extension)
        physical[role] = {k: v for k, v in row.items() if k != 'stage'}
        if not row['passes']:
            return {'status': 'refused', 'first_refusal_role': role, 'literal_payments': physical}
        terminal[role] = row['stage']
    tables = Tables()
    literal = {role: {str(13-n): tables.compare(after[:-n] if n else after, axes, starts[role], axes) for n in (2, 1, 0)}
               for role, after in terminal.items()}
    require(tuple(tables.unique[literal['intact']['13']['table']]['missing']) == tuple(sorted(loss)),
            'The exact registered C losses were not preserved')
    signed = {role: signed_details(archive, role, loss, a, after, axes) for role, after in terminal.items()}
    old = inherited_prices(base, archive, tape, extension, axes, loss, roles, starts, terminal, tables)
    status = 'usable' if old['passes'] else 'inherited_matched_refusal'
    return {'status': status, 'additional_offers': extension, 'literal_payments': physical, 'literal_C_projections': literal,
            'fixed_complete_originals': signed, 'inherited_matched_controls': old, 'whole_decoded_tables': tables.unique,
            'whole_table_comparisons': tables.comparisons,
            'only_new_next_payer_donors': held_pairs(terminal['intact'][:-1])[(B, C)],
            'fresh_introducing_diagnostics': introducing_diagnostics(starts['intact'], extension) if status == 'usable' else None}


def pilot(base, archive, tape, axes):
    stages = base+tuple(map(law, tape))
    books = Tables()
    anchor = tuple(archive['matched_top']['common_anchor'])
    comparison = inherited_fork(stages[:-1], tape[-1], 10, (), anchor, axes, {'true': stages, 'fresh': stages[:-1]}, books)
    require(comparison['passes'], 'Archived C comparison cannot replay on its own source')
    toy = append(((0, 1, 2),), (((0, 1), 3, True), ((0, 3), 4, True), ((3, 4), 5, True)), first=1)
    require(toy['passes'], 'Synthetic connecting growth fails the calibration')
    for fixed in ('001', '010', '100', '110'):
        r, a = map(int, fixed[:2])
        with Glucose4(bootstrap_with=cnf(toy['stage'])) as board:
            got = tuple(''.join(word) for word in product('01', repeat=3)
                        if board.solve(assumptions=pins((0, 1, 2), fixed)+pins((3, 4, 5), ''.join(word))))
        require(got == expected_local(r, a)[1], 'Synthetic ternary table disagrees')
    return {'archived_C_tables': sorted(x['size'] for x in books.unique.values()), 'synthetic_sign_conditions_checked': 4}


def main():
    ap = ArgumentParser(description=__doc__)
    ap.add_argument('--pilot', action='store_true')
    ap.add_argument('--design')
    args = ap.parse_args()
    started = perf_counter()
    base, archive, tape, axes, loss = source()
    if args.pilot:
        print(json.dumps({'pilot': pilot(base, archive, tape, axes), 'seconds': perf_counter()-started}))
        return
    require(args.design, 'A prospective candidate requires the released design seal')
    registration = f'research/{FAMILY.parent.name}/preregistration.md'
    raw_design = (ROOT/registration).read_bytes()
    commit = check_output(['git', 'rev-parse', args.design], cwd=ROOT, text=True).strip()
    verify_blob(commit, registration, sha256(raw_design).hexdigest())
    menu = tuple(sorted(payers_of_r(base)))
    results = []
    for rank, (a, payer, found) in enumerate(menu, 1):
        outcome = evaluate(base, archive, tape, axes, loss, a)
        results.append({'rank': rank, 'original_partner': a, 'payer': payer, 'original_donor_indices': found, **outcome})
        if outcome['status'] == 'usable':
            break
    evidence = {'registration': {'seal': commit, 'path': registration, 'sha256': sha256(raw_design).hexdigest()},
                'parent_links': {'C': (SOURCE_COMMIT, SOURCE, SOURCE_SHA), 'J': (LOWER_COMMIT, LOWER, LOWER_SHA)},
                'new_draws': 0, 'axes_and_old_losses': (axes, loss), 'names': (R, B, C, D), 'menu': menu,
                'stop': 'first_usable' if results[-1]['status'] == 'usable' else 'menu_exhausted', 'outcomes': results}
    path = OUT/'connecting.json.gz'
    data = json.dumps({'evidence': evidence, 'elapsed_seconds': perf_counter()-started}, separators=(',', ':')).encode()+b'\n'
    if path.exists():
        require(json.loads(gzip.decompress(path.read_bytes()))['evidence'] == json.loads(data)['evidence'], 'The reproducible evidence differs')
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        temp = path.with_suffix('.tmp')
        temp.write_bytes(gzip.compress(data, mtime=0))
        temp.replace(path)
    print(json.dumps({'path': str(path), 'sha256': sha256(path.read_bytes()).hexdigest(), 'seconds': perf_counter()-started,
                      'stopped': evidence['stop'], 'counts': Counter(row['status'] for row in results),
                      'winner': results[-1]['original_partner'] if evidence['stop'] == 'first_usable' else None}))


if __name__ == '__main__':
    main()
