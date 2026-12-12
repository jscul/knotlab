"""Check the strict reader's chronology and physical ancestry on every holder-choice branch."""

import argparse
from collections import Counter, defaultdict
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
from pathlib import Path


source = Path(__file__).resolve().parents[1] / "selection" / "read.py"
spec = spec_from_file_location("interruption_reader", source)
reader = module_from_spec(spec)
spec.loader.exec_module(reader)


def add(rows, pair):
    last = max(n for row in rows for n in row)
    return rows + [(*pair, *range(last + 1, last + 7))]


def names(rows):
    occurrences = defaultdict(list)
    for i, row in enumerate(rows):
        for n in row:
            occurrences[n].append(i)
    return {n: sites[0] for n, sites in occurrences.items() if len(sites) == 1}


def descendants(rows):
    origin = {}
    ancestry = []
    for i, row in enumerate(rows):
        parents = {origin[n] for n in row if n in origin}
        ancestry.append(parents.union(*(ancestry[p] for p in parents)))
        for n in row:
            origin.setdefault(n, i)
    return ancestry


def trace(rows, h_parents, first=None):
    result = reader.unique(reversed(rows))
    reported = result["comparisons"]
    if reported:
        latest = (rows[-2][2:], rows[-1][2:])
        assert reported == {latest}
        previous, newest = len(rows) - 2, len(rows) - 1
        ancestors = descendants(rows)
        if first is None:
            assert {7, 8} <= ancestors[previous]
            assert len(rows) - 10 in (3, 4, 5)
            first = (previous, newest)
        else:
            r, t = first
            assert all(r in ancestors[k] and t not in ancestors[k] for k in (previous, newest))
            used = {n for row in rows[t + 1:] for n in row[:2]}
            assert all(used.intersection(rows[k][2:]) for k in first)
            actual_extra_expected = h_parents not in ((1, 1), (3, 3))
            assert all((9 in ancestors[k]) == actual_extra_expected for k in (r, previous, newest))
            assert not result["offers"] and 8 <= len(rows) - 10 <= 10
            if h_parents == (5, 6):
                assert {7, 8, 9} <= ancestors[r]
            yield len(rows) - 10
            return
    live = names(rows)
    parts = defaultdict(set)
    for pair in combinations(sorted(live), 2):
        part = tuple(sorted(live[n] for n in pair))
        parts[part].add(pair)
    assert result["offers"] and len(rows) < 20
    for part in parts.values():
        chosen = result["offers"] & part
        if chosen:
            assert chosen == part
            yield from trace(add(rows, min(chosen)), h_parents, first)


def main(pilot):
    rows = [tuple(range(1, 9))]
    for pair in ((1, 2), (3, 9), (4, 5), (10, 11), (6, 15), (7, 8), (33, 39), (34, 40)):
        rows = add(rows, pair)
    partition = defaultdict(list)
    live = names(rows)
    for pair in combinations(sorted(live), 2):
        who = tuple(sorted(live[n] for n in pair))
        if 3 in who and who != (3, 3):
            continue
        swapped = tuple(sorted(15 - i if i in (7, 8) else i for i in who))
        partition[min(who, swapped)].append(pair)
    assert len(partition) == 23 and sum(map(len, partition.values())) == 576
    cases = [(k, p) for k, p in partition.items() if not pilot or k == (5, 6)]
    counts, paths = Counter(), Counter()
    for who, pairs in cases:
        lengths = list(trace(add(rows, min(pairs)), who))
        assert len(set(lengths)) == 1
        counts[lengths[0]] += 1
        paths.update(lengths)
    print("cases by recovery length", sorted(counts.items()))
    print("holder-choice paths by recovery length", sorted(paths.items()))
    y_double = 30 * (30**2 + 2 * 30 * 32) * 30 * 14**2 * 62**2
    twin_cross = 30 * (30**2 * 62 // 2) * 30 * 14**2 * 62**2
    opening_cross = 30 * 30 * 30**3 * 14**2 * 62**2
    print("Y double, twin cross, opening cross", y_double, twin_cross, opening_cross)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    main(parser.parse_args().pilot)
