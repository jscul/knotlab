"""Fixed archive attachment. No draws, proposal search, or mutable shared input."""

from argparse import ArgumentParser
from collections import Counter
from functools import lru_cache
from hashlib import sha256
from itertools import combinations, permutations, product
import json
from pathlib import Path
import subprocess
from time import perf_counter

from pysat.solvers import Minisat22

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TEMPLATE = ROOT / 'research/PAIR-TOWER-20261202-001/referee-R1/dependence_counts.json'
MODULE = ROOT / ('artifacts/FIFTH-JOIN-TAIL-20261206-001C/'
                 'FIFTH-JOIN-TAIL-20261206-001C-E001_native_modules/module.json')
INTERFACE = (0, 2, 3)
IWORDS = tuple(w for w in product((0, 1), repeat=3) if len(set(w)) == 2)
ALL = (1 << len(IWORDS)) - 1


def clauses(rows):
    return [[s * (v + 1) for v in row] for row in rows for s in (1, -1)]


def literals(names, word):
    return [(v + 1) * (2 * b - 1) for v, b in zip(names, word, strict=True)]


def word(state, names):
    return tuple((state >> i) & 1 for i in names)


def permitted(state, rows):
    return all(len(set(word(state, t))) > 1 for t in rows)


def table(rows):
    return [s for s in range(1024) if permitted(s, rows)]


def local_faith(rows):
    names = sorted(set().union(*map(set, rows)))
    states = table(rows)
    for t in combinations(names, 3):
        actual = {word(s, t) for s in states}
        expected = set(IWORDS if t in rows else product((0, 1), repeat=3))
        if actual != expected:
            return False
    return True


def shared_pair(row, earlier):
    pairs = set(combinations(row, 2))
    available = sorted(p for p in pairs if any(set(p) <= set(t) for t in earlier))
    return available[0] if available else None


def route(rows):
    """Prefer the source order after moving the target to the start."""
    remaining = tuple(t for t in rows if t != INTERFACE)

    @lru_cache(None)
    def faithful(prefix):
        return local_faith(tuple(rows[i] for i in prefix))

    def legal(t, done):
        past = [INTERFACE, *done]
        idx = tuple(sorted(rows.index(r) for r in [*past, t]))
        return shared_pair(t, past) and faithful(idx)

    if all(legal(t, remaining[:i]) for i, t in enumerate(remaining)):
        return list(remaining), 'archived_order_after_rerooting'

    @lru_cache(None)
    def continuation(done):
        if len(done) == len(remaining):
            return ()
        for t in sorted(set(remaining).difference(done)):
            if legal(t, done):
                tail = continuation(tuple(sorted((*done, t))))
                if tail is not None:
                    return (t, *tail)
        return None

    answer = continuation(())
    assert answer is not None
    return list(answer), 'lexicographically_first_paid_faithful_order'


def conditional_inside(rows):
    states = table(rows)
    assert {word(s, INTERFACE) for s in states} == set(IWORDS)
    assert local_faith(rows)
    shared = set(INTERFACE)
    signatures = {1: {}, 2: {}}
    for size in signatures:
        for ns in combinations(range(10), size):
            if set(ns) <= shared:
                continue
            for bits in product((0, 1), repeat=size):
                found = {word(s, INTERFACE) for s in states if word(s, ns) == bits}
                mask = sum(1 << i for i, w in enumerate(IWORDS) if w in found)
                assert mask
                signatures[size].setdefault(mask, (ns, bits))
                if size == 1 and mask != ALL:
                    missing = [w for w in IWORDS if w not in found]
                    assert any(len({w[i] for w in missing}) == 1 for i in range(3))
    return signatures


def conditional_outside(rows, interface):
    """Exact singletons and all pairs that could force an interface bit."""
    available = sorted(set().union(*map(set, rows)).difference(interface))
    inside = set(interface)
    candidates = {tuple(v for v in t if v not in inside)
                  for t in rows if len(inside.intersection(t)) == 1}
    groups = {1: [(v,) for v in available], 2: sorted(candidates)}
    signatures = {1: {}, 2: {}}
    with Minisat22(bootstrap_with=clauses(rows)) as sat:
        for size, ns_list in groups.items():
            for ns in ns_list:
                for bits in product((0, 1), repeat=size):
                    pins = literals(ns, bits)
                    mask = sum(1 << i for i, w in enumerate(IWORDS)
                               if sat.solve(assumptions=pins + literals(interface, w)))
                    assert mask
                    signatures[size].setdefault(mask, (ns, bits))
    return signatures


def classify(signatures, tangles, ascending_interface, oriented):
    reindex = tuple(ascending_interface.index(v) for v in oriented)
    for private_size in (1, 2):
        for old_mask, old in signatures[3 - private_size].items():
            old_words = {tuple(w[j] for j in reindex) for i, w in enumerate(IWORDS)
                         if old_mask & (1 << i)}
            actual = sum(1 << i for i, w in enumerate(IWORDS) if w in old_words)
            for mask, local in tangles[private_size].items():
                if not mask & actual:
                    return {'exterior_names': old[0], 'exterior_word': old[1],
                            'template_names': local[0], 'template_word': local[1],
                            'exterior_interface_mask': actual, 'template_interface_mask': mask}
    return None


def install(earlier, oriented, order):
    naming = dict(zip(INTERFACE, oriented, strict=True))
    largest = max(max(t) for t in earlier)
    records = []
    for t in order:
        old = [v for v in t if v in naming]
        assert len(old) >= 2
        for v in t:
            if v not in naming:
                largest += 1
                naming[v] = largest
        physical = tuple(sorted(naming[v] for v in t))
        previous = earlier + [tuple(row['row']) for row in records]
        payer = shared_pair(physical, previous)
        assert payer and physical not in previous
        records.append({'row': physical, 'payer': payer})
    return naming, records


def canonical(rows, private, check):
    text = '; '.join(' '.join(('' if s == 1 else '-') + 'x' + str(v) for v in t)
                      for t in rows for s in (1, -1))
    cm = ['.venv/bin/python', '-B', '-m', 'knotlab', 'check', '--cnf', text,
          '--loops', 'x0', 'x2', '--contact', 'x3', '--witnesses',
          *('x' + str(v) for v in private), '--json']
    import os
    env = dict(os.environ, PYTHONPATH='tools')
    result = subprocess.run(cm, cwd=ROOT, env=env, capture_output=True, text=True)
    d = json.loads(result.stdout)
    assert d['is_knot'] == check, d
    return d


def run(pilot):
    before = perf_counter()
    rows = [tuple(t) for t in json.loads(TEMPLATE.read_text())['order']]
    assert rows[3] == INTERFACE
    core = [rows[i] for i in [2, 5, 6, 7, 10, 11, 12]]
    after_cut = [t for t in rows if t != INTERFACE]
    assert {word(s, INTERFACE) for s in table(core)} == set(IWORDS)
    assert set(table(rows)) == set(table(after_cut))
    order, origin = route(rows)
    tangles = conditional_inside(rows)
    start = [tuple(t) for t in json.loads(MODULE.read_text())['source_module']['base']]
    assert len(start) == 54 and set().union(*map(set, start)) == set(range(47))
    work = []
    for i, t in enumerate(start[:1] if pilot else start):
        sig = conditional_outside(start, t)
        identifications = []
        for oriented in permutations(t):
            failure = classify(sig, tangles, t, oriented)
            row = {'interface_order': oriented, 'faithful': failure is None}
            if failure:
                row['certificate'] = failure
                naming, tape = install(start, oriented, order)
                physical = start + [w['row'] for w in tape]
                ns = list(failure['exterior_names']) + [naming[v] for v in failure['template_names']]
                w = list(failure['exterior_word']) + list(failure['template_word'])
                with Minisat22(bootstrap_with=clauses(physical)) as solver:
                    assert not solver.solve(assumptions=literals(ns, w))
                row['certificate'].update(physical_names=ns, physical_word=w)
            identifications.append(row)
        work.append({'original_index': i, 'original': t, 'identifications': identifications})
    counts = [sum(a['faithful'] for a in r['identifications']) for r in work]
    result = {'source_sha256': {str(p.relative_to(ROOT)): sha256(p.read_bytes()).hexdigest()
                                for p in (TEMPLATE, MODULE)},
              'target_local': INTERFACE, 'source_order': rows, 'rerooted_order': order,
              'order_choice': origin, 'sufficient_core': core,
              'single_template_attachment_six_possible_orientations': work,
              'numbers_of_passing_orientations': dict(sorted(Counter(counts).items())),
              'orientations_passing': sum(counts), 'originals_with_passing_orientation':
                  sum(n > 0 for n in counts), 'seconds_individual': round(perf_counter() - before, 5)}
    if not pilot:
        census = canonical(after_cut, tuple(sorted(set(range(10)).difference(INTERFACE))), True)
        result['canonical_redundant_original_after_literal_removal'] = census
        result['canonical_symmetric_four_odd_rows'] = symmetric_check()
    return result, start, tangles, order


def symmetric_check():
    # In the requested naming the three opposite pairs are (0,5), (2,4), (3,1).
    even, odd = [], []
    for choices in product((0, 1), repeat=3):
        r = tuple(sorted(pair[j] for pair, j in zip(((0, 5), (2, 4), (3, 1)), choices, strict=True)))
        (odd if sum(choices) % 2 else even).append(r)
    def states(rows):
        return {v for v in range(64) if permitted(v, rows)}
    all_rows = even + odd
    assert all(states([r for r in all_rows if r != missing]) == states(all_rows) for missing in all_rows)
    assert states(odd) == states(all_rows)
    return {'odd': odd, 'forced_even': even, 'satisfying_assignments': len(states(odd)),
            'every_seven_imply_the_eighth': True,
            'canonical_original_NAE_from_only_odd_rows': canonical(odd, (1, 4, 5), True)}


def cumulative(start, tangles, order, individual, limit):
    accumulated = list(start)
    rows = []
    before = perf_counter()
    for i, t in enumerate(start):
        if perf_counter() - before >= limit:
            break
        passed_standalone = [tuple(a['interface_order']) for a in individual[i]['identifications']
                             if a['faithful']]
        if not passed_standalone:
            rows.append({'original_index': i, 'status': 'no_embedding_even_in_the_lower'})
            continue
        sig = conditional_outside(accumulated, t)
        attempts = []
        for oriented in passed_standalone:
            reason = classify(sig, tangles, t, oriented)
            if reason:
                attempts.append({'interface_order': oriented, 'missing': reason})
                continue
            naming, additions = install(accumulated, oriented, order)
            accumulated.extend(tuple(r['row']) for r in additions)
            rows.append({'original_index': i, 'status': 'added',
                         'interface_order': oriented, 'earlier_failures': attempts,
                         'names_by_local': naming, 'twelve_paid_writes': additions})
            break
        else:
            rows.append({'original_index': i, 'status': 'no_embedding_now', 'checks': attempts})
    witnesses = []
    with Minisat22(bootstrap_with=clauses(accumulated[len(start):])) as solver:
        for i, t in enumerate(start):
            possible = solver.solve(assumptions=literals(t, (0, 0, 0)))
            state = (hex(sum(1 << (j-1) for j in solver.get_model() if j > 0))
                     if possible else None)
            witnesses.append({'original_index': i, 'upper_alone_implies_row': not possible,
                              'upper_alone_uniform_zero_witness': state})
    individual_deletions = []
    for i, t in enumerate(start):
        with Minisat22(bootstrap_with=clauses(accumulated[:i] + accumulated[i+1:])) as solver:
            possible = solver.solve(assumptions=literals(t, (0, 0, 0)))
            state = (hex(sum(1 << (j-1) for j in solver.get_model() if j > 0))
                     if possible else None)
            individual_deletions.append({'original_index': i, 'redundant': not possible,
                                         'uniform_zero_witness': state})
    return {'order': 'original identity, then lexicographic boundary identification',
            'nominal_seconds_cap': limit, 'screen_seconds': round(perf_counter()-before, 5),
            'checked': len(rows), 'attachments': rows, 'semantic_upper_alone': witnesses,
            'individual_origin_omissions': individual_deletions,
            'end_names': 1 + max(max(t) for t in accumulated),'end_rows':len(accumulated)}


if __name__ == '__main__':
    ap = ArgumentParser()
    ap.add_argument('--pilot', action='store_true')
    ap.add_argument('--seconds', type=int, default=30)
    args = ap.parse_args()
    result, start, tangles, order = run(args.pilot)
    print('Individual', result['originals_with_passing_orientation'],
          result['orientations_passing'], result['seconds_individual'], flush=True)
    if not args.pilot:
        result['cumulative'] = cumulative(start, tangles, order,
            result['single_template_attachment_six_possible_orientations'], args.seconds)
        result['earlier_eligible_joins'] = 'not adjudicated'
        (HERE / 'attachment.json').write_text(json.dumps(result, separators=(',', ':')) + '\n')
        print('Cumulative',result['cumulative']['checked'],
              Counter(r['status'] for r in result['cumulative']['attachments']),flush=True)
