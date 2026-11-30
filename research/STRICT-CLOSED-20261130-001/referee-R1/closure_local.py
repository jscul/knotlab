"""Check the six-knot extension argument and the meaning of a counted census stage."""
import argparse
from collections import Counter, defaultdict
from itertools import combinations, product
import json
from pathlib import Path
from time import perf_counter
import networkx as nx

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parents[1] / 'CLOSED-BY-CUTS-20261127-001/referee-R1'


def meeting_type(stage):
    counts = Counter()
    for i, j in combinations(range(len(stage)), 2):
        count = len(stage[i] & stage[j])
        if count:
            counts[i, j] = count
    rep = nx.Graph()
    rep.add_nodes_from(range(len(stage)))
    rep.add_weighted_edges_from((i, j, n) for (i, j), n in counts.items())
    key = tuple(sorted((len(k), rep.degree(i)) for i, k in enumerate(stage)))
    return key, rep


def check_local(stage, names, allowed):
    failures, stricter = [], []
    for i, k in enumerate(stage):
        mask = sum(1 << x for x in k)
        seen = {s & mask for s in allowed}
        total = 1 << len(k)
        if len(seen) == total - 2:
            continue
        stricter.append(i)
        if any(len({value & ~(1 << x) for value in seen}) != total // 2 for x in k):
            failures.append(i)
    return failures, stricter


def unread_check(stage, names, allowed):
    blocks = [frozenset(b) for b in combinations(sorted(names), 3)
              if all(len(set(b) & k) <= 1 for k in stage)]
    cases = missed = failed_two = 0
    example = None
    for bs in combinations(blocks, 3):
        if len(set.union(set(), *bs)) != 9:
            continue
        unread = sorted(names.difference(*bs))
        # Up to one chosen 1 per read block gives exactly the 64 words of majority 000.
        words = [sum(1 << x for x in choice if x is not None)
                 for choice in product(*[(None, *b) for b in bs])]
        for x in unread:
            cases += 1
            feasible = [s for s in words if s | (1 << x) in allowed]
            if not feasible:
                missed += 1
                example = (sorted(unread), x, list(map(sorted, bs)))
            if not any(s.bit_count() <= 2 for s in feasible):
                failed_two += 1
    return cases, missed, failed_two, example


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pilot', action='store_true')
    pilot = parser.parse_args().pilot
    start = perf_counter()
    all_rows = json.loads((PREVIOUS / 'growth_stages.json').read_text())
    subset = [r for r in all_rows if r['law'] == 'arity_floor']
    if pilot:
        subset = [r for r in subset if r['census_id'] in (17, 61, 3052, 6851)]
    kinds = defaultdict(list)
    match = nx.algorithms.isomorphism.numerical_edge_match('weight', 1)
    tally = Counter()
    errors = []
    lost = []
    for r in subset:
        stage = list(map(set, r['supports']))
        names = set.union(*stage)
        rename = {x: i for i, x in enumerate(sorted(names))}
        stage = [{rename[x] for x in k} for k in stage]
        names = set(rename.values())
        key, rep = meeting_type(stage)
        if not any(nx.is_isomorphic(rep, old, edge_match=match) for old in kinds[key]):
            kinds[key].append(rep)
        masks = [sum(1 << x for x in k) for k in stage]
        allowed = {s for s in range(1 << len(names)) if all(s & m not in (0, m) for m in masks)}
        failures, stricter = check_local(stage, names, allowed)
        tally.update({'stages': 1, 'imposed laws': len(stage), 'supports failing a one-place erasure': len(failures),
                      'stages with a failed support': int(bool(failures)), 'stages with extra missing local words': int(bool(stricter)),
                      'six-knot stages': int(len(stage) == 6)})
        if failures:
            lost.append({'census_entry': r['census_id'], 'supports': failures})
        if len(stage) == 6:
            cases, missed, failed_two, example = unread_check(stage, names, allowed)
            tally.update({'six-knot strict triples times individual unread distinctions': cases,
                          'no extension with just this unread distinction set to one': missed,
                          'no extension with at most two ones across the three read blocks': failed_two})
            if example:
                errors.append((r['census_id'], example))
    tally['unmarked stage classes'] = sum(map(len, kinds.values()))
    output = dict(tally=tally, failed_supports=lost, isolated_unread_counterexamples=errors,
                  seconds=perf_counter()-start)
    if not pilot:
        older = json.loads((PREVIOUS / 'closure_supports.json').read_text())
        assert tally['unmarked stage classes'] == older['unmarked_classes']
        assert tally['supports failing a one-place erasure'] == older['displayed_which_fail_projection']
        (HERE / 'closure_local.json').write_text(json.dumps(output, indent=2) + '\n')
    print(dict(tally), output['seconds'])


if __name__ == '__main__':
    main()
