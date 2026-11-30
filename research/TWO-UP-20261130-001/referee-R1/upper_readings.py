"""Test the archived pair readings on every allowed state of each bare chain."""

import argparse
import gzip
import json
import os
import subprocess
import sys
from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path
from time import perf_counter

import numpy as np


HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
ROOT = STUDY.parents[1]


def chain_states(length, omitted=None):
    """Fix distinction zero to zero. Each ordinary extension has three choices."""
    states = np.array([0], dtype=np.uint32)
    for i in range(length):
        same = states >> (2 * i)
        place = 1 << (2 * i + 1)
        # Pairs of new values are encoded loose place first (low bit).
        equal = 3 * same
        options = (0, 1, 2, 3) if i == omitted else (1, 2, 3)
        states = np.concatenate([states + (equal ^ d) * place for d in options])
    return states


def cells(mask, values):
    parts = [mask]
    for value in values:
        parts = [piece for part in parts for piece in (part & ~value, part & value)]
    return parts


def mask_of(carrier):
    return sum(1 << d for d in carrier)


def group_mask(pair):
    return mask_of(pair[0]) | mask_of(pair[1])


def truth(states, carriers):
    result = {}
    for carrier in carriers:
        mask = mask_of(carrier)
        selected = states & mask
        result[carrier] = int.from_bytes(
            np.packbits((selected == mask) | (selected == 0), bitorder="little").tobytes(), "little"
        )
    return result


def pairs_of(pattern):
    for pair in pattern:
        assert all(sign == 1 for carrier, sign in pair)
        yield tuple(sorted(tuple(carrier) for carrier, sign in pair))


def pair_columns(values, pairs):
    return {(p, op): (values[p[0]] & values[p[1]] if op == 'both' else values[p[0]] | values[p[1]])
            for p in pairs for op in ('both', 'either')}


def pattern_roles(patterns):
    for pattern in patterns:
        for choose in range(3):
            yield [(pair, 'both' if i == choose else 'either') for i, pair in enumerate(pattern)]


def alternatives_of_four(triples):
    """Four triples on six distinct readings, each two sharing exactly one."""
    neighbors = {t: set() for t in triples}
    for a, b in combinations(sorted(triples), 2):
        if len(set(a) & set(b)) == 1:
            neighbors[a].add(b)
    for a in sorted(triples):
        for b in neighbors[a]:
            common = neighbors[a] & neighbors[b]
            for c in common:
                for d in common & neighbors[c]:
                    count = Counter(a + b + c + d)
                    if len(count) == 6 and set(count.values()) == {2}:
                        yield a, b, c, d


def semantic_search(functions, descriptors, whole, readings, generating):
    """Permit any exact one-both/two-either clause with disjoint raw carriers inside it."""
    candidates = set()
    counts = Counter()
    pattern_sets = []
    for choice in combinations(range(len(descriptors)), 3):
        ds = [descriptors[i] for i in choice]
        if sum(op == 'both' for _, op in ds) != 1:
            continue
        counts['one both and two either'] += 1
        masks = [group_mask(p) for p, _ in ds]
        if any(x & y for x, y in combinations(masks, 2)):
            continue
        counts['three disjoint raw supports'] += 1
        vs = [functions[i] for i in choice]
        image = cells(whole, vs)
        if image[-1] or not all(image[:-1]):
            continue
        counts['exactly seven words'] += 1
        (x, y), _ = next(d for d in ds if d[1] == 'both')
        left, right = [functions[i] for i in choice if descriptors[i][1] == 'either']
        if not (left & right & readings[x] and left & right & readings[y]):
            continue
        candidates.add(choice)
    for family in alternatives_of_four(candidates):
        used = sorted(set().union(*map(set, family)))
        count_both = sum(descriptors[i][1] == 'both' for i in used)
        assert count_both == 2
        pattern_sets.append({'indices': family, 'explicit_inner_relations': sum(t in generating for t in family)})
    return {'counts': dict(counts), 'both members needed': len(candidates),
            'with alternating lower certificates': len(candidates & generating),
            'four alternating upper clauses': len(pattern_sets),
            'certificate distribution': dict(Counter(p['explicit_inner_relations'] for p in pattern_sets)),
            'first families': pattern_sets[:2]}


def essential(states, descriptor, all_bits):
    pair, op = descriptor
    def calculate(s):
        values = []
        for carrier in pair:
            m = mask_of(carrier)
            values.append(((s & m) == 0) | ((s & m) == m))
        return values[0] & values[1] if op == 'both' else values[0] | values[1]
    # Complement-invariance lets us compare an unnormalized flip directly.
    for d in pair[0] + pair[1]:
        flipped = states ^ (1 << d)
        usable = np.ones(len(states), dtype=bool)
        for i in range((all_bits.bit_length() - 1) // 2):
            if 2*i <= d <= 2*i + 2:
                bits = (flipped >> (2*i)) & 7
                usable &= (bits != 0) & (bits != 7)
        if not np.any(usable & (calculate(states) != calculate(flipped))):
            return False
    return True


def check_locality(n, states, whole, descriptors, columns):
    path = HERE / f'recount_bonds_{n}.txt.gz'
    with gzip.open(path, 'rt') as src:
        bonds = np.loadtxt(src, dtype=np.uint32, ndmin=2)
    covers = bonds[:, 0] | bonds[:, 1] | bonds[:, 2]
    tested, determined = 0, []
    needed_masks = {}
    for descriptor in descriptors:
        support = group_mask(descriptor[0])
        assert essential(states, descriptor, (1 << (2*n + 1)) - 1)
        indices = np.flatnonzero((support & covers) == support)
        tested += len(indices)
        for idx in indices:
            cs = []
            for m in map(int, bonds[idx, :3]):
                if m not in needed_masks:
                    c = tuple(d for d in range(2*n+1) if m >> d & 1)
                    needed_masks[m] = truth(states, [c])[c]
                cs.append(needed_masks[m])
            if not any(piece & columns[descriptor] and piece & ~columns[descriptor] for piece in cells(whole, cs)):
                determined.append([descriptor, list(map(int, bonds[idx, :3]))])
    return {'catalogued bonds': len(bonds), 'function-bond comparisons': len(bonds)*len(descriptors),
            'comparisons covering all essential distinctions': tested, 'determining bonds': determined}


def upper(n, patterns, *, locality):
    all_pairs = sorted({p for pat in patterns for p in pat})
    carriers = {c for p in all_pairs for c in p}
    roles = list(pattern_roles(patterns))
    law_sets = [[] for _ in roles]
    for i in range(n):
        states = chain_states(n, omitted=i)
        values = truth(states, carriers)
        columns = pair_columns(values, all_pairs)
        for j, (a, b, c) in enumerate(roles):
            if columns[a] & columns[b] & columns[c]:
                law_sets[j].append(i)
    states = chain_states(n)
    assert len(states) == 3 ** n
    whole = (1 << len(states)) - 1
    values = truth(states, carriers)
    columns = pair_columns(values, all_pairs)
    descriptors = sorted(columns)
    duplicate = defaultdict(list)
    for d in descriptors:
        duplicate[columns[d]].append(d)
    complements = sum((whole ^ v) in duplicate for v in duplicate) // 2
    relations = set()
    positions = {d: i for i, d in enumerate(descriptors)}
    images, leaves, drops, sources = Counter(), Counter(), Counter(), Counter()
    for pattern in patterns:
        needed = [tuple(i for i, bits in enumerate(cells(whole, [values[p[x]] for p, x in zip(pattern, slots)])) if not bits)
                  for slots in product(range(2), repeat=3)]
        sources[tuple(sorted(Counter(needed).items()))] += 1
    for role, laws in zip(roles, law_sets):
        vs = [columns[d] for d in role]
        images[' '.join(format(i, '03b') for i, piece in enumerate(cells(whole, vs)) if piece)] += 1
        x, y = next(p for p, op in role if op == 'both')
        left, right = [columns[d] for d in role if d[1] == 'either']
        drops[int(bool(left & right & values[x])) + int(bool(left & right & values[y]))] += 1
        leaves[len(laws)] += 1
        relations.add(tuple(sorted(positions[d] for d in role)))
    # Independently reconstruct the eight-consecutive-knot copies and every allowed extension.
    shape = set()
    for start in range(n-7):
        base = (((3,4,5),(11,12,13)), ((0,1,10),(6,15,16)), ((7,8,9),(2,14)))
        outside = [x for x in range(2*n+1) if x < 2*start or x > 2*start+16]
        for extra in [None] + outside:
            shifted = []
            for pair in base:
                cs = []
                for carrier in pair:
                    c = tuple(x+2*start for x in carrier)
                    cs.append(tuple(sorted((*c,extra))) if len(c)==2 and extra is not None else c)
                shifted.append(tuple(sorted(cs)))
            shape.add(tuple(sorted(shifted)))
    result = {'raw states': 2*len(states), 'patterns': len(patterns),
              'patterns reconstructed from eight consecutive knots plus optional outside distinction':
                  len(shape & set(patterns)), 'catalogue equals this construction': shape==set(patterns),
              'distinct pairs': len(all_pairs), 'upper truth tables': len(duplicate),
              'equalities from different descriptors': [group for group in duplicate.values() if len(group)>1],
              'complement pairs': complements,
              'roles': len(roles), 'upper images': images, 'restored by dropping 0, 1 or 2 members': drops,
              'individual laws needed per role': leaves,
              'source triple missing-word distributions (integer codes)': {str(k): v for k,v in sources.items()},
              'different triples supplied by the catalogued roles': len(relations),
              'pairs of such upper relations by number of shared truth functions':dict(Counter(
                  len(set(a)&set(b)) for a,b in combinations(relations,2))),
              'four alternating upper relations from these triples, permitting overlap': sum(1 for _ in alternatives_of_four(relations))}
    assert len(columns) == len(duplicate), 'Repeat the alternating search on truth-table equivalence classes'
    result['semantic alternative from these same upper functions'] = semantic_search(
        [columns[d] for d in descriptors], descriptors, whole, values, relations)
    if locality:
        result['all lower bonds'] = check_locality(n, states, whole, descriptors, columns)
    return result


def growth_control():
    prior = STUDY.parent / 'RING-BOND-20261127-001' / 'referee-R1'
    sys.path.insert(0, str(STUDY.parent / 'NAE-LAYER-20261127-001' / 'referee-R1'))
    from growth_rule import advance
    rows = json.loads((prior / 'ring_growth.json').read_text())['results']
    support = ((0,1,3),(1,2,4),(0,2,5))
    def as_sets(s):
        return tuple(map(frozenset, s))
    for i, row in enumerate(rows):
        assert as_sets(support) == as_sets(row['supports'])
        if i+1 < len(rows):
            support = advance(support).supports
    old = json.loads((prior / 'layer_witness.json').read_text())
    laws = old['source_knots_not_all_equal']
    assert advance(laws).status == 'closed'
    states = np.arange(1 << old['raw_distinctions'], dtype=np.uint32)
    for law in laws:
        m = mask_of(law)
        states = states[(states & m != 0) & (states & m != m)]
    carriers = list(map(tuple, old['lower_carriers_in_A0_A1_B0_B1_C0_C1_order']))
    vals = truth(states, carriers)
    lower = cells((1<<len(states))-1, [vals[c] for c in carriers])
    assert len(states) == old['allowed_source_states']
    assert [piece.bit_count() for piece in lower] == [old['source_state_counts_by_lower_word'].get(format(i,'06b'),0) for i in range(64)]
    upper_cols = [~(vals[a] ^ vals[b]) for a, b in zip(carriers[::2], carriers[1::2])]
    image = [format(i,'03b') for i,v in enumerate(cells((1<<len(states))-1, upper_cols)) if v]
    return {'earlier ring support rows reproduced': len(rows), 'older twelve-knot closed witness states':len(states),
            'six-reading words':sum(bool(x) for x in lower),'upper agreement words':image}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--pilot', action='store_true')
    ap.add_argument('--locality', action='store_true')
    args = ap.parse_args()
    raw = json.loads((STUDY / 'out/twoup.json').read_text())
    start = perf_counter()
    patterns = {n:[tuple(sorted(pairs_of(p))) for p in raw[str(n)]['patterns listed']] for n in (8,9,10,11)}
    pilot = upper(8, patterns[8], locality=args.locality)
    elapsed = perf_counter()-start
    if args.pilot:
        print(json.dumps({'pilot seconds': elapsed, 'eight-knot roles': pilot['roles']}))
        return
    record = {'pilot seconds on eight knots': elapsed, 'chains': {8:pilot}}
    for n in (9,10,11):
        record['chains'][n] = upper(n, patterns[n],locality=args.locality)
    record['previous growth and closed witness'] = growth_control()
    run = subprocess.run([sys.executable,'-B','-m','knotlab','check','--cnf','~A ~B ~C','--loops','A','B',
                          '--contact','C','--json'], check=True,capture_output=True,text=True,
                         env={**os.environ, 'PYTHONPATH':str(ROOT/'tools')})
    record['canonical check for measured seven-word image'] = json.loads(run.stdout)
    assert record['canonical check for measured seven-word image']['is_knot']
    record['elapsed seconds'] = perf_counter()-start
    if not args.locality:
        print(json.dumps(record,indent=2))
        return
    path = HERE / 'upper_locality.json'
    path.write_text(json.dumps(record,indent=2)+'\n')
    print(path.name, round(record['elapsed seconds'],2))


if __name__ == '__main__':
    main()
