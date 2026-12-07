"""Share the exact archived eight-role order with the sixteen-cause comparison."""

from argparse import ArgumentParser
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
import json
import sys
from time import perf_counter

from lower_frames import B_FAMILY, HERE, ROOT, file_sha, object_sha, read, rough_lower, dense_lower, save


PREVIOUS_CODE = ROOT / 'experiments/GROWN-LOWER-SUPPLY-20261206-001B' / B_FAMILY
startup_paths = sys.path[:]
try:
    sys.path.insert(0, str(PREVIOUS_CODE))
    from grouped_roles import ParentFeasibility
    from screen_supply import (
        FirstJoin, Parent, Section, first_source_rows, holds_pair, pair_donors,
        parents_digest, parents_on, public_window, variants_on,
    )
finally:
    sys.path[:] = startup_paths


@dataclass(slots=True)
class Inventory:
    source_catalogue: tuple
    parents: tuple
    variants: tuple
    provenance: dict


def catalogue_sources(board, n, *, all_public=True):
    donors = pair_donors(board.base)
    frame = public_window(tuple(donors), n, full_public=all_public)
    first, information = first_source_rows(board, donors, frame['pairs'], FirstJoin, holds_pair)
    return first, frame, information


def variant_sha(variants):
    hh = sha256()
    for row in variants:
        compact = [row.family, row.parent, row.replaced, row.pins, row.held_output]
        hh.update(json.dumps(compact, separators=(',', ':')).encode('ascii') + b'\n')
    return hh.hexdigest()


def build_roles(lower, *, all_public=True):
    t0 = perf_counter()
    with Section(lower.rows) as board:
        assert board.witness(()) is not None
        first, frame, source_counts = catalogue_sources(board, lower.n, all_public=all_public)
        t1 = perf_counter()
        parents, parent_counts = parents_on(ParentFeasibility(board), first)
        variants = variants_on(parents)
    t2 = perf_counter()
    return Inventory(first, parents, variants, lower.document() | {
        'source_counts': source_counts, 'parent_counts': parent_counts, 'public_frame': frame,
        'variant_counts_by_family': dict(Counter(row.family for row in variants)),
        'parents_sha256': parents_digest(parents), 'variants_sha256': variant_sha(variants),
        'code_sha256': {str((PREVIOUS_CODE / k).relative_to(ROOT)): file_sha(PREVIOUS_CODE / k)
                        for k in ('screen_supply.py', 'screen_catalogue.py', 'grouped_roles.py')},
        'elapsed_seconds': {'first_sources': t1 - t0, 'parents_and_variants': t2 - t1},
    })


def cache_path(roster_id):
    return HERE / 'roles' / f'{roster_id}.json.gz'


def save_inventory(inv, path):
    source_ids = {id(item): i for i, item in enumerate(inv.source_catalogue)}
    first = tuple((s.public, s.signs, s.feeds, s.cuts) for s in inv.source_catalogue)
    parents = tuple((tuple(source_ids[id(f)] for f in p.leaves), p.pins, tuple(sorted(p.public)),
                     p.cuts, tuple(sorted(p.footprint))) for p in inv.parents)
    data = inv.provenance | {'schema': 'ordered-original-eight-role-inventory-v1',
                             'first_sources': first, 'parents': parents,
                             'variant_order': 'screen_supply.variants_on in physical parent order'}
    save(path, data)


def load_inventory(path, lower=None):
    data = read(path)
    assert data.pop('schema') == 'ordered-original-eight-role-inventory-v1'
    assert object_sha(data['base']) == data['base_sha256']
    if lower is not None:
        assert data['base_sha256'] == object_sha(lower.rows)
        assert data['source_receipt']['sha256'] == lower.source['sha256']
    first = tuple(FirstJoin(tuple(public), tuple(map(tuple, signs)), tuple(map(tuple, feeds)), tuple(map(tuple, cuts)))
                  for public, signs, feeds, cuts in data.pop('first_sources'))
    ps = tuple(Parent(tuple(first[i] for i in slots), tuple(map(tuple, pins)), frozenset(public), tuple(cuts), frozenset(names))
               for slots, pins, public, cuts, names in data.pop('parents'))
    variants = variants_on(ps)
    assert parents_digest(ps) == data['parents_sha256'] and variant_sha(variants) == data['variants_sha256']
    assert Counter(row.family for row in variants) == data['variant_counts_by_family']
    return Inventory(first, ps, variants, data)


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('--rough', type=int, choices=range(16))
    cli.add_argument('--size', type=int, choices=(47, 80, 81), required=True)
    cli.add_argument('--out', type=lambda p: HERE / p)
    a = cli.parse_args()
    lower = dense_lower(a.size) if a.rough is None else rough_lower(a.rough, a.size)
    inv = build_roles(lower)
    out = a.out or cache_path(lower.name)
    save_inventory(inv, out)
    print(lower.name, len(inv.parents), len(inv.variants), out, file_sha(out), inv.provenance['elapsed_seconds'])


if __name__ == '__main__':
    main()
