"""Verify the saved filler-pair obstructions by direct enumeration."""

import argparse
import gzip
import json
from itertools import combinations
from pathlib import Path
from time import perf_counter


def as_mask(items):
    return sum(1 << x for x in items)


def certificate_counts(laws, certificate):
    anchors = certificate['anchors']
    used = {v for b in anchors for v in b}
    names = {v for law in laws for v in law}
    law_masks = [as_mask(law) for law in laws]
    states = [int(s, 16) for s in certificate['complete_raw_witnesses']]
    forbidden = {pair for law in laws for pair in combinations(sorted(law), 2)}
    for state in states:
        assert 0 <= state <= as_mask(names)
        assert all((state & law) not in (0, law) for law in law_masks)
        assert (state & as_mask(anchors[0])).bit_count() > 1
        assert all((state & as_mask(b)).bit_count() < 2 for b in anchors[1:])

    blocks = []
    for candidate in combinations(sorted(names - used), 3):
        if forbidden.isdisjoint(combinations(candidate, 2)):
            block = as_mask(candidate)
            votes = as_mask(j for j, s in enumerate(states) if (s & block).bit_count() >= 2)
            blocks.append((block, votes))
    total = 0
    full = (1 << len(states)) - 1
    assert len(blocks) == certificate['structural_blocks']
    for i, (a, av) in enumerate(blocks):
        for b, bv in blocks[:i]:
            if a & b == 0:
                total += 1
                assert (av | bv) != full
    return dict(structurally_strict_fillers=len(blocks), disjoint_filler_pairs=total, verified_witnesses=len(states))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('inventory', type=Path)
    parser.add_argument('results', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    t = perf_counter()
    found = json.loads(args.results.read_text())
    targets = {tuple(row['key']) for row in found['rows']}
    raw = {}
    with gzip.open(args.inventory, 'rt') as stream:
        for entry in map(json.loads, stream):
            for key in map(tuple, entry['refs']):
                if key in targets:
                    assert key not in raw
                    raw[key] = entry['stage']
    bounds = []
    for row in found['rows']:
        for result in row['filler_pair_results']:
            if result['verdict'] == 'all filler pairs witnessed':
                counts = certificate_counts(raw[tuple(row['key'])], result)
                bounds.append(dict(key=row['key'], anchors=result['anchors'], placements=result['placements'], **counts))
    summary = dict(
        placements=sum(bound['placements'] for bound in bounds),
        independent_pair_checks=sum(bound['disjoint_filler_pairs'] for bound in bounds),
        certificates=bounds, seconds=round(perf_counter() - t, 3),
    )
    args.output.write_text(json.dumps(summary, indent=2) + '\n')
    print(json.dumps({k: summary[k] for k in ('placements', 'independent_pair_checks', 'seconds')}))


if __name__ == '__main__':
    main()
