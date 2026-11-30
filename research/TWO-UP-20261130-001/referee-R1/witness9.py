"""Check the proposed nonalternating nine-knot witness on every raw state.

Distinction i is bit i of the nonnegative raw state integer. A word on named
readings is printed in reading order, most significant first.
"""

import argparse
from collections import Counter
from contextlib import redirect_stdout
import gzip
from io import StringIO
from itertools import combinations, islice, product
import json
from pathlib import Path
from time import perf_counter

import numpy as np


HERE = Path(__file__).resolve().parent
WIDTH = 19
NAMES = ('X', "X'", 'Y', "Y'", 'Z', "Z'")
PROPOSED = (
    (((3, 4, 5), (11, 12, 13)), 'either'),
    (((5, 6, 7), (13, 14, 15)), 'either'),
    (((0, 4, 16), (9, 10, 11)), 'both'),
    (((2, 14, 17), (7, 8, 9)), 'both'),
    (((0, 1, 10), (6, 15, 16)), 'either'),
    (((2, 3, 12), (8, 17, 18)), 'either'),
)


def raw_mask(carrier):
    return sum(1 << d for d in carrier)


def agreement(states, carrier):
    m = raw_mask(carrier)
    selected = states & m
    return (selected == 0) | (selected == m)


def packed(values):
    return int.from_bytes(np.packbits(values, bitorder='little').tobytes(), 'little')


def table_columns(states, descriptors, pack):
    carriers = {carrier for pair, _ in descriptors for carrier in pair}
    raw = {c: agreement(states, c) for c in carriers}
    if pack:
        raw = {c: packed(v) for c, v in raw.items()}
    upper = [(raw[a] & raw[b] if op == 'both' else raw[a] | raw[b])
             for (a, b), op in descriptors]
    return raw, upper


def top_of(six):
    a, b, c, d, e, f = six
    return a & b, c | d, e | f


def words(columns):
    result = np.zeros(len(columns[0]), dtype=np.uint8)
    for col in columns:
        result <<= 1
        result |= col
    return result


def parts(whole, columns):
    cells = [whole]
    for column in columns:
        cells = [out for cell in cells for out in (cell & ~column, cell & column)]
    return cells


def pairs_free(codes):
    return all({tuple(w[x] for x in pair) for w in codes} == set(product('01', repeat=2))
               for pair in combinations(range(3), 2))


def counts_by_word(array, n):
    return {format(i, f'0{n}b'): int(count) for i, count in enumerate(
        np.bincount(array, minlength=1 << n)) if count}


def allow(maximum, multiplier=1):
    states = np.arange(maximum, dtype=np.uint32)
    if multiplier != 1:
        states = states * multiplier & ((1 << WIDTH) - 1)
    failures = np.zeros(maximum, dtype=np.uint16)
    for i in range(9):
        values = states >> (2 * i) & 7
        failures |= ((values == 0) | (values == 7)).astype(np.uint16) << i
    return states, failures


def catalogue():
    data = json.loads((HERE.parent / 'out' / 'twoup.json').read_text())['9']['patterns listed']
    original = []
    for row in data:
        assert all(sign == 1 for pair in row for _, sign in pair)
        original.append(tuple(sorted(tuple(sorted(tuple(c) for c, _ in pair)) for pair in row)))
    pairs = sorted({pair for pattern in original for pair in pattern})
    descriptors = [(pair, op) for pair in pairs for op in ('both', 'either')]
    assert len(original) == 6 and len(pairs) == 10 and len(descriptors) == 20
    return original, descriptors


def pool_knots(states, desc, original, limit=None):
    _, cols = table_columns(states, desc, True)
    if limit is None:
        assert len(set(cols)) == len(desc)
    whole = (1 << len(states)) - 1
    original_roles = {tuple(sorted(desc.index((p, 'both' if i == j else 'either'))
                                        for i, p in enumerate(pattern)))
                      for j in range(3) for pattern in original}
    knots = {}
    shortlist = set()
    raw, _ = table_columns(states, desc, True)
    tested = 0
    for triple in combinations(range(len(cols)), 3):
        if limit is not None and tested == limit:
            break
        tested += 1
        cells = parts(whole, [cols[i] for i in triple])
        missing = tuple(i for i, cell in enumerate(cells) if not cell)
        if len(missing) == 0 or len(missing) > 4:
            continue
        if not pairs_free([format(i, '03b') for i in range(8) if i not in missing]):
            continue
        knots[triple] = (cells, missing)
        both = [i for i in triple if desc[i][1] == 'both']
        if missing != (7,) or len(both) != 1:
            continue
        u, v = (cols[i] for i in triple if i not in both)
        if all(u & v & raw[carrier] for carrier in desc[both[0]][0]):
            shortlist.add(triple)
    return cols, knots, shortlist, original_roles, tested


def determining(truth, partitions):
    return [key for key, (cells, _) in partitions.items()
            if all(not (part & truth) or not (part & ~truth) for part in cells)]


def possible_variants(desc, shortlist):
    either = [i for i, d in enumerate(desc) if d[1] == 'either']
    both = [i for i, d in enumerate(desc) if d[1] == 'both']
    for x, y in product(combinations(either, 2), combinations(both, 2)):
        for z in combinations([i for i in either if i not in x], 2):
            assigned = [[i for i in x if tuple(sorted((i, j, k))) in shortlist] for j, k in product(y, z)]
            if all(assigned) and all([i] in assigned for i in x):
                yield x + y + z, assigned


def deletion_counts(failures, six, top, clauses):
    rows = []
    for i in range(9):
        new = failures == (1 << i)
        p, q, r = top
        ix = np.flatnonzero(new & p & q & r)
        rows.append({'source law': i, 'additional raw states': int(new.sum()),
                     'additional 111 raw states': len(ix), 'first raw 111': int(ix[0]) if len(ix) else None,
                     'additional 111 for each clause': [int((new & six[a] & six[b] & six[c]).sum())
                                                         for a, b, c in clauses]})
    return rows


def single_flips(allowed, top):
    states = np.flatnonzero(allowed)
    result = []
    for t in top:
        evidence = {}
        for d in range(WIDTH):
            other = states ^ (1 << d)
            ix = np.flatnonzero(allowed[other] & (t[states] != t[other]))
            if len(ix):
                i = ix[0]
                evidence[d] = [int(states[i]), int(other[i])]
        result.append(evidence)
    return result


def plain_readings(states, targets, pilot=False):
    whole = (1 << len(states)) - 1
    # A conjunction representing t can use only literals true throughout t=1.
    # Their intersection is the smallest conjunction superset of t. For OR,
    # apply the same criterion to the complement. Test unsigned and signed.
    rows = [{} for _ in targets]
    work = []
    for i, t in enumerate(targets):
        for op in ('both', 'either'):
            m = t if op == 'both' else whole ^ t
            for signed in (False, True):
                work.append([i, op, signed, m, whole, []])
    total = 0
    for size in (2, 3):
        for c in combinations(range(WIDTH), size):
            if pilot and total == 48:
                break
            total += 1
            v = packed(agreement(states, c))
            for item in work:
                _, op, signed, m, _, used = item
                for sign in ((1, -1) if signed else (1,)):
                    use_v = (sign == 1) == (op == 'both')
                    lit = v if use_v else whole ^ v
                    if not m & ~lit:
                        item[4] &= lit
                        used.append([c, sign])
    for i, op, signed, m, out, used in work:
        rows[i][f'{op}, {"signed" if signed else "positive"}'] = {
            'matches': m == out, 'all compatible literals': used,
            'false positives on target or complement': (out & ~m).bit_count()}
    return total, rows


def word_cell(columns, word, whole):
    result = whole
    for i, column in enumerate(columns):
        result &= column if word & (4 >> i) else ~column
    return result


def inner_certificates(raw, live, proposed, clauses, lower_catalogue):
    result = []
    solid = {tuple(sorted(row[:3])) for row in lower_catalogue}
    whole = (1 << len(live)) - 1
    for t in clauses:
        carrier_pairs = [proposed[i][0] for i in t]
        marginal = {c: packed(raw[c][live]) for pair in carrier_pairs for c in pair}
        lower = []
        for select in product(range(2), repeat=3):
            cs = [p[s] for p, s in zip(carrier_pairs, select)]
            image = parts(whole, [marginal[c] for c in cs])
            lower.append({'one member from each pair': list(select),
                          'missing words': [format(i, '03b') for i, v in enumerate(image) if not v],
                          'in raw stage bond census': tuple(sorted(map(raw_mask, cs))) in solid})
        fixed = [r for r in lower if r['missing words'] == ['111']]
        assignment = [[j for j in (0, 1) if any(r['one member from each pair'] == [i, j, k] for r in fixed)]
                      for i, k in product(range(2), repeat=2)]
        assignment_solid = [[j for j in (0, 1) if any(r['one member from each pair'] == [i, j, k]
                             and r['in raw stage bond census'] for r in fixed)] for i, k in product(range(2), repeat=2)]
        result.append({'upper clause': [NAMES[i] for i in t], 'eight lower triples': lower,
                       'possible true Y member for four X,Z member choices on measured seven-word lower relations': assignment,
                       'possible true Y member for same choices on raw stage bonds': assignment_solid,
                       'six carriers pairwise disjoint': all(set(a).isdisjoint(b) for a, b in combinations(
                           [c for p in carrier_pairs for c in p], 2))})
    return result


def raw_bond_tests(records, live, target_states, cols, flips):
    masks = sorted({v for a, b, c, _ in records for v in (a, b, c)})
    mask_carriers = {v: tuple(i for i in range(WIDTH) if v & 1 << i) for v in masks}
    lower_live = {m: packed(agreement(live, c)) for m, c in mask_carriers.items()}
    lower_target = {m: packed(agreement(target_states, c)) for m, c in mask_carriers.items()}
    whole = (1 << len(live)) - 1
    target_whole = (1 << len(target_states)) - 1
    needed = [raw_mask(s.keys()) for s in flips]
    tested = [0] * len(cols)
    determining_raw = [[] for _ in cols]
    implied = []
    still_possible = target_whole
    for a, b, c, missing in records:
        used = a | b | c
        candidates = [i for i, m in enumerate(needed) if m & used == m]
        if candidates:
            cells = parts(whole, [lower_live[v] for v in (a, b, c)])
            for i in candidates:
                tested[i] += 1
                if all(not (part & cols[i]) or not (part & ~cols[i]) for part in cells):
                    determining_raw[i].append([a, b, c, missing])
        # An assignment with top 111 which also permits the lower relation
        # suffices to refute the claim that this one raw bond explains it.
        where = [lower_target[v] for v in (a, b, c)]
        if not any(not (1 << w & missing) and word_cell(where, w, target_whole) for w in range(8)):
            implied.append([a, b, c, missing])
        if still_possible:
            for w in range(8):
                if (1 << w) & missing:
                    still_possible &= ~word_cell(where, w, target_whole)
    return {'bonds in file': len(records), 'raw carriers appearing in bonds': len(masks),
            'comparisons covering every single-flip distinction, X through Z prime followed by P,Q,R': tested,
            'determining raw bonds in same order': determining_raw,
            'single raw bonds whose exclusion suffices for top exclusion on unrestricted raw states': implied,
            'unrestricted raw top-111 states permitted by all catalogued raw bonds together': still_possible.bit_count(),
            'first such raw state': int(target_states[(still_possible & -still_possible).bit_length() - 1])
            if still_possible else None}


def minimum_cover(families, target_whole, bound, complete_at_bound):
    union = 0
    for value in families.values():
        union |= value
    if union != target_whole:
        return {'target raw states permitted by all listed constraints': (target_whole & ~union).bit_count()}
    for size in range(1, bound + 1):
        first = None
        count = 0
        for chosen in combinations(families, size):
            excluded = 0
            for x in chosen:
                excluded |= families[x]
            if excluded == target_whole:
                if first is None:
                    first = chosen
                count += 1
        if count:
            return {'minimum number of constraints': size, 'number at minimum': count, 'first': first}
    assert complete_at_bound is not None
    assert set(complete_at_bound).issubset(families)
    union = 0
    for entry in complete_at_bound:
        union |= families[entry]
    assert union == target_whole and len(complete_at_bound) == bound + 1
    return {'minimum number of constraints': bound + 1, 'one cover': complete_at_bound}


def exclude_on_raw(target_states, desc, knots, original_roles, found_ids):
    _, off_cols = table_columns(target_states, desc, True)
    tw = (1 << len(target_states)) - 1
    families = {}
    for triple, (_, missing) in knots.items():
        values = [off_cols[i] for i in triple]
        excluded = 0
        for w in missing:
            excluded |= word_cell(values, w, tw)
        families[triple] = excluded
    original = {t: v for t, v in families.items() if t in original_roles}
    return {'raw target states with no source law imposed': len(target_states),
            'cover by all upper K1-K3 restrictions': minimum_cover(families, tw, 3, found_ids),
            'cover by the 18 original pattern roles': minimum_cover(original, tw, len(original), None),
            'raw target states violating just each defining clause among the four': [
                (families[t] & ~(families[found_ids[(i+1) % 4]] | families[found_ids[(i+2) % 4]] |
                                  families[found_ids[(i+3) % 4]])).bit_count() for i, t in enumerate(found_ids)]}


def source_certificates(failed, six, top, clauses):
    masks = np.arange(1 << 9, dtype=np.uint16)
    result = {}
    targets = {','.join(NAMES[i] for i in t): six[t[0]] & six[t[1]] & six[t[2]] for t in clauses}
    targets['P,Q,R'] = top[0] & top[1] & top[2]
    for name, positive in targets.items():
        observed = np.unique(failed[positive])
        sufficient = {int(m) for m in masks if np.all(observed & m)}
        minimal = [m for m in sorted(sufficient) if all((m ^ (1 << i)) not in sufficient
                   for i in range(9) if m & 1 << i)]
        result[name] = [[i for i in range(9) if m & 1 << i] for m in minimal]
    return result


def agreement_closures(raw, allowed, solid, clauses):
    carriers = [c for pair, _ in PROPOSED for c in pair]
    assert len(set(carriers)) == 12
    # Use the twelve raw agreement values as independent Boolean inputs and
    # impose only the named lower projections in each comparison.
    free_inputs = np.arange(1 << 12, dtype=np.uint16)
    inputs = [((free_inputs >> (11 - i)) & 1).astype(bool) for i in range(12)]
    source = [packed(raw[c][allowed]) for c in carriers]
    source_whole = (1 << int(allowed.sum())) - 1
    six = [inputs[2*i] & inputs[2*i + 1] if read == 'both' else inputs[2*i] | inputs[2*i + 1]
           for i, (_, read) in enumerate(PROPOSED)]
    subsets = {name: np.ones(len(free_inputs), dtype=bool) for name in
               ('raw stage bonds among these twelve', 'any K1-K3 triple among these twelve',
                'all pair and triple projections among these twelve')}
    amount = Counter()
    for size in (2, 3):
        for t in combinations(range(12), size):
            image = parts(source_whole, [source[i] for i in t])
            available = [i for i, cell in enumerate(image) if cell]
            if len(available) == 1 << size:
                continue
            compatible = np.isin(words([inputs[i] for i in t]), available)
            all_case = 'all pair and triple projections among these twelve'
            subsets[all_case] &= compatible
            amount[all_case] += 1
            if size != 3 or not pairs_free([format(i, '03b') for i in available]):
                continue
            relation_case = 'any K1-K3 triple among these twelve'
            subsets[relation_case] &= compatible
            amount[relation_case] += 1
            raw_case = 'raw stage bonds among these twelve'
            if tuple(sorted(raw_mask(carriers[i]) for i in t)) in solid:
                subsets[raw_case] &= compatible
                amount[raw_case] += 1
    p, q, r = top_of(six)
    out = {}
    for name, valid in subsets.items():
        live_top111 = valid & p & q & r
        out[name] = {'constraints imposed': amount[name], 'allowed 12-reading words': int(valid.sum()),
                     'words with 111 on each of four middle clauses': [int((valid & six[a] & six[b] & six[c]).sum())
                                                                       for a, b, c in clauses],
                     'words with top 111': int(live_top111.sum()), 'first such word': next(
                         (format(int(w), '012b') for w in free_inputs[live_top111]), None),
                     'all top-111 12-reading words': [format(int(w), '012b') for w in free_inputs[live_top111]]}
    # Repeat on raw states while preserving the equality definitions even
    # with the nine source laws removed.
    raw_words = np.zeros(len(allowed), dtype=np.uint16)
    for c in carriers:
        raw_words = (raw_words << 1) | raw[c]
    for name, valid in subsets.items():
        ok = valid[raw_words]
        out[name]['raw states with top 111 after imposing only these constraints'] = int(
            (ok & (p & q & r)[raw_words]).sum())
    return {'carrier order for 12-reading words': carriers,
            'actual 12-reading words on source': len(np.unique(raw_words[allowed])),
            'actual 12-reading words without source laws': len(np.unique(raw_words)), 'comparisons': out}


def middle_variation(actual_six):
    live = {int(w, 2) for w in actual_six}
    results = {}
    for i, name in enumerate(NAMES):
        bit = 1 << (5 - i)
        partner = 1 << (5 - (i ^ 1))
        favourable = [w for w in live if not w & bit and (w ^ bit) in live and bool(w & partner) == (i < 2)]
        results[name] = {'pairs attaining different top values at fixed other five': len(favourable),
                         'first pair': [format(w, '06b') for w in (min(favourable), min(favourable) ^ bit)]
                         if favourable else None}
    return results


def extend_through_all_bonds(records, carriers, stronger_words, all_choices, *, pilot=False):
    """Treat each distinct agreement as a bit; preserve every raw bond clause.

    Return a full extension's true carrier masks for independent verification.
    If none of the four stronger words extends, use all possible choices from
    the eight stage bonds on these 12 bits before concluding entailment.
    """
    from pysat.solvers import Solver

    all_masks = sorted({m for a, b, c, _ in records for m in (a, b, c)})
    ids = {m: i + 1 for i, m in enumerate(all_masks)}
    frozen = [raw_mask(c) for c in carriers]
    clauses = []
    for a, b, c, missing in records:
        for w in range(8):
            if (1 << w) & missing:
                clauses.append([-ids[m] if (4 >> i) & w else ids[m] for i, m in enumerate((a, b, c))])
    trials = []
    with Solver(bootstrap_with=clauses) as solver:
        for pool in [stronger_words, [w for w in all_choices if w not in stronger_words]]:
            for word in pool:
                fixed = [ids[m] if v == '1' else -ids[m] for m, v in zip(frozen, word)]
                ok = solver.solve(assumptions=fixed)
                row = {'twelve agreement values': word, 'extends': ok}
                if ok:
                    true = {all_masks[v - 1] for v in solver.get_model() if v > 0}
                    assert ''.join('1' if m in true else '0' for m in frozen) == word
                    assert all(not (1 << (4 * (a in true) + 2 * (b in true) + (c in true))) & missing
                               for a, b, c, missing in records)
                    row['complete extension, true carrier masks and all others false'] = sorted(true)
                trials.append(row)
            if pilot or any(r['extends'] for r in trials):
                break
    return {'agreement bits in complete formula': len(all_masks), 'clauses': len(clauses),
            'all four residual words tested': not pilot, 'number tested': len(trials),
            'number of tested words with a verified full extension': sum(r['extends'] for r in trials),
            'trials': trials}


def laws_in_pool(states, failures, desc, knots):
    some = {t: [] for t in knots}
    every = {t: [] for t in knots}
    for j in range(9):
        extra = states[failures == 1 << j]
        _, cols = table_columns(extra, desc, True)
        all_extra = (1 << len(extra)) - 1
        for t, (_, missing) in knots.items():
            restored = [bool(word_cell([cols[i] for i in t], w, all_extra)) for w in missing]
            if any(restored):
                some[t].append(j)
            if all(restored):
                every[t].append(j)
    return {'number of necessary source laws per upper triple, any missing word reopens':
            dict(sorted(Counter(map(len, some.values())).items())),
            'triples gaining a previously missing word if any of the nine source laws is dropped':
            [t for t, ls in some.items() if len(ls) == 9],
            'triples made free by dropping any one of the nine source laws': [t for t, ls in every.items() if len(ls) == 9]}


def pilot(original, desc):
    start = perf_counter()
    sample, failures = allow(1 << 15, multiplier=251)
    live = sample[failures == 0]
    cols, _, _, _, tested = pool_knots(live, desc, original, limit=48)
    top = top_of([cols[desc.index(d)] for d in PROPOSED])
    total, _ = plain_readings(live, top, pilot=True)
    with gzip.open(HERE / 'recount_bonds_9.txt.gz', 'rt') as stream:
        raw_records = [tuple(map(int, line.split())) for line in islice(stream, 180)]
    raw_bond_tests(raw_records, live, sample[0:200], top, [{i: True for i in range(10)}] * 3)
    raw, six = table_columns(sample, PROPOSED, False)
    agreement_closures(raw, failures == 0, {tuple(r[:3]) for r in raw_records}, [(0, 2, 4)])
    source_certificates(failures, six, top_of(six), [(0, 2, 4)])
    # One of four cases, using the complete formula at the final configuration.
    with gzip.open(HERE / 'recount_bonds_9.txt.gz', 'rt') as stream:
        full_records = [tuple(map(int, line.split())) for line in stream]
    sat_start = perf_counter()
    sat_pilot = extend_through_all_bonds(full_records, [c for p, _ in PROPOSED for c in p],
                                         ['100100110001'], [], pilot=True)
    sat_elapsed = round(perf_counter() - sat_start, 4)
    return {'raw prefix': len(sample), 'allowed prefix': len(live), 'upper triples': tested,
            'flat carrier comparisons per screen': total, 'raw bonds': len(raw_records),
            'complete raw-bond formula one-case seconds': sat_elapsed,
            'one-case extension': sat_pilot['trials'][0]['extends'], 'seconds': round(perf_counter() - start, 4)}


def canonical_top(measured_counts):
    from knotlab.cli import main

    assert set(measured_counts) == {format(i, '03b') for i in range(7)}
    result = {}
    for c in 'PQR':
        output = StringIO()
        with redirect_stdout(output):
            status = main(['check', '--cnf', '~P ~Q ~R', '--loops', *[x for x in 'PQR' if x != c],
                           '--contact', c, '--json'])
        row = json.loads(output.getvalue())
        assert status == 0 and row['is_knot'] and set(row['allowed']) == set(measured_counts)
        result[c] = row['is_knot']
    return result


def run():
    original, desc = catalogue()
    timing = pilot(original, desc)
    print('Timing prefix', timing, flush=True)
    if args.pilot:
        return
    start = perf_counter()
    states, failed = allow(1 << WIDTH)
    allowed = failed == 0
    live = states[allowed]
    assert len(live) == 2 * 3 ** 9
    raw, six = table_columns(states, PROPOSED, False)
    top = top_of(six)
    cols, knots, shortlist, original_roles, tested = pool_knots(live, desc, original)
    whole = (1 << len(live)) - 1
    six_ids = [desc.index(d) for d in PROPOSED]
    six_cols = [cols[i] for i in six_ids]
    top_cols = top_of(six_cols)
    assert all(packed(a[allowed]) == b for a, b in zip(top, top_cols))
    found = [t for t in product((0, 1), (2, 3), (4, 5))
             if tuple(sorted(six_ids[i] for i in t)) in shortlist]
    assert len(found) == 4
    counts = counts_by_word(words(top)[allowed], 3)
    assert set(counts) == {format(i, '03b') for i in range(7)} and pairs_free(counts)
    variants = []
    for ids, assignments in possible_variants(desc, shortlist):
        candidate = top_of([cols[i] for i in ids])
        target_parts = parts(whole, candidate)
        drop = [bool(cols[i] & candidate[1] & candidate[2]) for i in ids[:2]]
        found_by = [determining(f, knots) for f in candidate]
        variants.append({'six in catalogue order': ids, 'clause assignments': assignments,
                         'top image size': sum(bool(c) for c in target_parts), 'dropping either X member opens 111': drop,
                         'determining shortlist triples': [len(set(ls) & shortlist) for ls in found_by],
                         'determining full-pool knots': found_by})
    top_by = [determining(t, knots) for t in top_cols]
    flips = single_flips(allowed, top)
    middle_flips = single_flips(allowed, six)
    flat_n, flat = plain_readings(live, top_cols)
    with gzip.open(HERE / 'recount_bonds_9.txt.gz', 'rt') as src:
        bond_records = [tuple(map(int, line.split())) for line in src]
    raw_target_states = states[top[0] & top[1] & top[2]]
    raw_tests = raw_bond_tests(bond_records, live, raw_target_states, six_cols + list(top_cols), middle_flips + flips)
    found_ids = [tuple(sorted(six_ids[i] for i in t)) for t in found]
    joint_controls = exclude_on_raw(raw_target_states, desc, knots, original_roles, found_ids)
    # Include changes to the six upper operations and to the three top inputs.
    inner_drop = {}
    for i, ((a, b), op) in enumerate(PROPOSED):
        cases = []
        for c in (a, b):
            modified = six.copy()
            modified[i] = raw[c]
            alternative = top_of(modified)
            cases.append({'retain carrier': c, 'top image': counts_by_word(words(alternative)[allowed], 3)})
        inner_drop[NAMES[i]] = cases
    top_drop = {}
    for j in range(3):
        for k in (0, 1):
            alternate = list(top)
            alternate[j] = six[2 * j + k]
            top_drop[NAMES[2 * j + k]] = counts_by_word(words(alternate)[allowed], 3)
    clause_rows = []
    for t in product((0, 1), (2, 3), (4, 5)):
        idx = tuple(sorted(six_ids[i] for i in t))
        row = {'in witness': t in found, 'upper readings': [NAMES[i] for i in t],
               'image': counts_by_word(words([six[i] for i in t])[allowed], 3),
               'one of the 18 original roles': idx in original_roles}
        a, b = PROPOSED[t[1]][0]
        row['111 counts retaining first or second agreement in the both'] = [
            int((allowed & six[t[0]] & raw[c] & six[t[2]]).sum()) for c in (a, b)]
        clause_rows.append(row)
    symbols = np.arange(64, dtype=np.uint32)
    free = [((symbols >> (5 - i)) & 1).astype(bool) for i in range(6)]
    breaks = np.zeros(64, dtype=np.uint8)
    for t, (a, b, c) in enumerate(found):
        breaks |= (free[a] & free[b] & free[c]).astype(np.uint8) << t
    abstract_top_words = words(top_of(free))
    two_clauses = []
    for a, y in product((0, 1), (2, 3)):
        if all((a, y, z) in found for z in (4, 5)):
            mixed = words([six[a], six[y], top[2]])
            two_clauses.append({'members': [NAMES[a], NAMES[y], 'Z or Z\''],
                                'actual three-reading counts': counts_by_word(mixed[allowed], 3),
                                'source laws whose deletion opens 111': [i for i in range(9) if np.any(
                                    (failed == 1 << i) & (mixed == 7))]})
    actual_six = counts_by_word(words(six)[allowed], 6)
    raw_keys = {tuple(sorted(row[:3])) for row in bond_records}
    closures = agreement_closures(raw, allowed, raw_keys, found)
    local = closures['comparisons']
    extensions = extend_through_all_bonds(bond_records, closures['carrier order for 12-reading words'],
        local['all pair and triple projections among these twelve']['all top-111 12-reading words'],
        local['raw stage bonds among these twelve']['all top-111 12-reading words'])
    record = {'input chain laws': [list(range(2 * i, 2 * i + 3)) for i in range(9)],
              'state count, all raw': len(states), 'state count, allowed': len(live),
              'upper descriptors from six original patterns': desc, 'candidate by catalogue index': six_ids,
              'candidate in named order': dict(zip(NAMES, PROPOSED)), 'upper values on source': actual_six,
              'upper values on raw states with all source laws removed': counts_by_word(words(six), 6),
              'upper words allowed by four clauses': [format(int(s), '06b') for s in symbols[breaks == 0]],
              'top words on abstract four-clause states': counts_by_word(abstract_top_words[breaks == 0], 3),
              'top words on all 64 free six-reading states': counts_by_word(abstract_top_words, 3),
              'six-reading words with top 111 after deleting each of the four clauses': [
                  [format(int(s), '06b') for s in symbols[(breaks == 1 << t) & (abstract_top_words == 7)]]
                  for t in range(4)],
              'eight upper triples, X choice then Y then Z': clause_rows,
              'two equivalent clauses after grouping the two Z choices': two_clauses,
              'raw certificate for each of the four upper clauses': inner_certificates(raw, live, PROPOSED, found, bond_records),
              'smallest source-law sets by inclusion': source_certificates(failed, six, top, found),
              'effect of varying just one of the six middle readings': middle_variation(actual_six),
              'closure of twelve chosen raw agreement readings': closures,
              'extensions to all raw-bond agreement bits': extensions,
              'source deletion across the entire upper pool': laws_in_pool(states, failed, desc, knots),
              'top words on actual states': counts, 'K1-K3 pair shadows': pairs_free(counts),
              'canonical check by contact of the measured seven-word relation': canonical_top(counts),
              'single source law deletions': deletion_counts(failed, six, top, found),
              'top image with one middle reading in place of each top': top_drop,
              'top image when one agreement replaces an inner both or either': inner_drop,
              'all upper triples in pool of 20': tested, 'K1-K3 triples': len(knots),
              'K1-K3 by allowed word count': dict(sorted(Counter(8 - len(missing) for _, missing in knots.values()).items())),
              'eligible one-both two-either seven-word clauses': len(shortlist),
              'determining upper K1-K3 triples for each top reading': top_by,
              'per-top raw single-flip certificates': flips, 'raw single-flip counts': list(map(len, flips)),
              'raw bond checks': raw_tests, 'per-middle-reading raw single-flip counts': list(map(len, middle_flips)),
              'individual or multiple upper constraints explaining top exclusion on raw assignments': joint_controls,
              'flat carrier pool': flat_n, 'one-operation flat representations': flat,
              'cover variants with a nonredundant X choice': variants,
              'timing prefix': timing, 'whole seconds': round(perf_counter() - start, 4)}
    (HERE / 'witness9.json').write_text(json.dumps(record, indent=2) + '\n')
    print(json.dumps({'actual words': counts, 'full pool': [tested, len(knots), len(shortlist)],
                      'determining triples': top_by, 'single flip counts': list(map(len, flips)),
                      'law 111': [r['additional 111 raw states'] for r in record['single source law deletions']],
                      'plain signed both or either': [[r['matches'] for r in entry.values()] for entry in flat],
                      'seconds': record['whole seconds']}), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pilot', action='store_true')
    args = parser.parse_args()
    run()
