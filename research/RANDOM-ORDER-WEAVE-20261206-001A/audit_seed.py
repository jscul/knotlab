"""Independently check the earliest finite stop without quotienting payers or histories."""

from collections import Counter
from fractions import Fraction
from functools import cache
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
from time import perf_counter

import networkx as nx

from search import HERE, SEED, digest, rational, read, save


def legacy_reader():
    path = HERE.parent / 'GROWN-ORDER-20261206-001A' / 'verify.py'
    spec = spec_from_file_location('prior_independent_incidence_reader', path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


CHECK = legacy_reader()


def accepted_projection(rows, n):
    full, columns = CHECK.PHYSICAL.truth_columns(n)
    allowed = full
    for a, b, c in rows:
        allowed &= ~(columns[a][0] & columns[b][0] & columns[c][0]
                     | columns[a][1] & columns[b][1] & columns[c][1])
    knots = set(rows)
    for triple in combinations(range(n), 3):
        a, b, c = triple
        if not allowed & columns[a][0] & columns[b][1] & columns[c][1]:
            return False
        if not allowed & columns[a][0] & columns[b][1] & columns[c][0]:
            return False
        if not allowed & columns[a][0] & columns[b][0] & columns[c][1]:
            return False
        if triple not in knots and not allowed & columns[a][0] & columns[b][0] & columns[c][0]:
            return False
    return True


@cache
def menu(rows):
    structural = CHECK.PHYSICAL.structure(rows)
    assert structural is not None
    owners, closed, _, counts = structural
    assert all((degree == 6) == (v in closed) and degree <= 6 for v, degree in counts.items())
    assert accepted_projection(rows, len(counts))
    dictionary, size = CHECK.bound_views()
    assert size == 461
    paid = []
    audits = []
    for pair, pair_rows in sorted(owners.items()):
        if len(pair_rows) != 1:
            continue
        graph = CHECK.graph(CHECK.local(rows, pair), pair)
        shortlist = dictionary.get(CHECK.exact_refinement(graph), ())
        targets = set()
        actual_keys = []
        for source, key, action in shortlist:
            matcher = nx.algorithms.isomorphism.GraphMatcher(source, graph, node_match=lambda a, b: a == b)
            before = len(targets)
            for mapping in matcher.isomorphisms_iter():
                target = -1 if action == -1 else mapping['name', action][1]
                targets.add(target)
            if len(targets) > before:
                actual_keys.append(key)
        is_exception = all(counts[v] == 3 for v in pair)
        if is_exception:
            assert not targets
            targets = {-1}
        assert len(targets) <= 1
        legal = []
        for target in targets:
            mapped = len(counts) if target == -1 else target
            row = tuple(sorted((*pair, mapped)))
            if row in rows or len(set(row)) != 3:
                continue
            successor = tuple(sorted((*rows, row)))
            structure = CHECK.PHYSICAL.structure(successor)
            if structure is None:
                continue
            _, cycles, _, refs = structure
            if any((amount == 6) != (p in cycles) or amount > 6 for p, amount in refs.items()):
                continue
            if accepted_projection(successor, len(refs)):
                legal.append((pair, target, row))
        paid.extend(legal)
        audits.append({'payer': pair, 'endpoint_counts': [counts[p] for p in pair],
                       'unlikely_keys_requiring_literal_isomorphism': len(shortlist),
                       'candidate_old_key_hex': actual_keys, 'added_three_three': is_exception,
                       'physically_legal': legal})
    return tuple(paid), audits


def main():
    start = perf_counter()
    source = HERE / 'bfs' / 'ABC.json.gz'
    proof = read(source)
    known = proof['earliest_terminal']
    stop_at = known['terminal']['whole_gate']['knots']
    assert stop_at == 11
    population = [((SEED,), Fraction(1), Fraction(1))]
    panels = []
    for size in range(1, stop_at + 1):
        children = []
        raw_defects = 0
        terminal_mass = Fraction(0)
        row_terminal_mass = Fraction(0)
        for rows, p, row_p in population:
            options, _ = menu(rows)
            if not options:
                raw_defects += 1
                terminal_mass += p
                row_terminal_mass += row_p
                continue
            if size == stop_at:
                continue
            multiplicities = Counter(write for _, _, write in options)
            for _, _, write in options:
                raw = tuple(sorted((*rows, write)))
                children.append((raw, p / len(options), row_p / (len(multiplicities) * multiplicities[write])))
        assert sum(p for _, p, _ in population) == 1
        assert sum(p for _, _, p in population) == 1
        panels.append({'written_knots': size, 'paid_histories': len(population),
                       'literal_rosters': len(set(rows for rows, _, _ in population)),
                       'terminal_histories': raw_defects, 'terminal_mass': rational(terminal_mass),
                       'row_uniform_terminal_mass': rational(row_terminal_mass)})
        assert bool(raw_defects) == (size == stop_at)
        population = children
    assert panels[-1]['terminal_mass'] == proof['layers'][-1]['terminal_probability']
    physical = tuple(map(tuple, known['terminal']['roster']))
    options, rejected = menu(physical)
    assert not options and len(rejected) == 11
    assert all(not rec['candidate_old_key_hex'] and not rec['added_three_three'] for rec in rejected)

    chosen = (SEED,)
    counts = []
    for act in known['paid_tail']:
        option = (tuple(act['payer']), act['third'], tuple(act['knot']))
        options, _ = menu(chosen)
        assert option in options
        assert len(options) == act['menu_size']
        chosen = tuple(sorted((*chosen, option[-1])))
        counts.append(len(options))
    assert chosen == physical
    out = HERE / 'seed_audit.json.gz'
    result = {'same_seed_terminal_sha256': known['terminal']['sha256'],
              'input_frontier_sha256': digest(source), 'reached_layer_counts': panels,
              'minimum_witness_menu_sizes': counts, 'minimum_witness_terminal_payers': rejected,
              'source_classes': 461, 'unique_literal_menus_recomputed': menu.cache_info().currsize,
              'seconds': perf_counter() - start}
    save(out, result)
    print(panels[-1], result['unique_literal_menus_recomputed'], out, digest(out), result['seconds'])


if __name__ == '__main__':
    main()
