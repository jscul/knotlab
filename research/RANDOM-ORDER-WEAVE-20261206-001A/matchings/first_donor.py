#!/usr/bin/env python3
"""Find inherited offers below the pure-exception path bounds by inverse matching."""

import gzip
import json
import sys
from collections import Counter, defaultdict, deque
from dataclasses import dataclass
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from struct import iter_unpack
from time import perf_counter


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from native import CHANGED, EXCEPTION, FRESH, LANGUAGE, SEED, NativeLaw, Roster, raw_action, row_hash


BOUNDS = {'BE78': 6, 'AD78': 6, 'top280': 14, 'right284': 14}


def pair(a, b):
    return (a, b) if a < b else (b, a)


def pairs(rows):
    index = defaultdict(list)
    for row in rows:
        for p in combinations(row, 2):
            index[p].append(row)
    assert max(map(len, index.values())) <= 2
    return index


def reached_rows(start, owners):
    seen, todo = {start}, [start]
    while todo:
        for p in combinations(todo.pop(), 2):
            for row in owners[p]:
                if row not in seen:
                    seen.add(row)
                    todo.append(row)
    return seen


@dataclass(slots=True)
class Cut:
    root: tuple
    first: tuple
    rows: tuple
    names: frozenset
    owners: dict
    slots: frozenset
    mandatory: tuple | None
    root_counts: tuple
    connected: bool


def radius(board, roots):
    depths = dict.fromkeys(roots, 0)
    frontier = deque(roots)
    while frontier:
        u = frontier.popleft()
        if depths[u] < 10:
            for v in board.graph[u]:
                if v not in depths:
                    depths[v] = depths[u] + 1
                    frontier.append(v)
    return depths


def make_cut(board, original_slots, root, mandatory=None):
    depths = radius(board, root if mandatory is None else root[:1])
    rows = [t for t in board.rows if set(t) <= depths.keys()]
    if mandatory is not None:
        rows.append(tuple(sorted((*mandatory, board.n))))
    owners = pairs(rows)
    (first,) = owners[root]
    names = frozenset(v for row in rows for v in row)
    assert names == set(depths) | (set() if mandatory is None else {board.n})
    slots = frozenset(e for e in original_slots if min(depths.get(v, 11) for v in e) <= 9
                      and (e != root if mandatory is None else not set(e) & set(mandatory)))
    assert all(len(owners[e]) == 1 for e in slots)
    counts = Counter(v for row in rows for v in row)
    return Cut(root, first, tuple(rows), names, owners, slots, mandatory,
               tuple(counts[v] for v in root), len(reached_rows(first, owners)) == len(rows))


@dataclass(slots=True)
class Donor:
    key: str
    rows: tuple
    first: tuple
    owners: dict
    root_counts: tuple
    names: int
    third: int


def read_donors():
    with gzip.open(LANGUAGE, 'rt') as stream:
        active = json.load(stream)['allowed_third_images']
    index = defaultdict(list)
    for key, (third,) in active.items():
        n, *values = [value for value, in iter_unpack('>H', bytes.fromhex(key))]
        rows = tuple(zip(values[::3], values[1::3], values[2::3], strict=True))
        owners = pairs(rows)
        (first,) = owners[(0, 1)]
        assert len(reached_rows(first, owners)) == len(rows)
        index[len(rows), n].append(Donor(key, rows, first, owners,
           tuple(sum(v in row for row in rows) for v in (0, 1)), n, third))
    assert sum(map(len, index.values())) == 461
    return index


def embed(cut, donor, flip):
    a, b = cut.root
    c = sum(cut.first) - a - b
    mapping = {a: flip, b: 1 - flip, c: sum(donor.first) - 1}
    used_names = set(mapping.values())
    traversed = {cut.first}
    matched = {donor.first}
    pending = [(cut.first, donor.first)]
    while pending:
        source, image = pending.pop()
        for p in combinations(source, 2):
            for other in cut.owners[p]:
                if other in traversed:
                    continue
                q = pair(*(mapping[v] for v in p))
                choices = donor.owners[q]
                if len(choices) < 2:
                    return None
                target = choices[0] if choices[1] == image else choices[1]
                assert image in choices
                if target in matched:
                    return None
                v, w = sum(other) - sum(p), sum(target) - sum(q)
                if v in mapping:
                    if mapping[v] != w:
                        return None
                elif w in used_names:
                    return None
                else:
                    mapping[v] = w
                    used_names.add(w)
                traversed.add(other)
                matched.add(target)
                pending.append((other, target))
    assert len(traversed) == len(cut.rows) and mapping.keys() == cut.names
    inverse = {v: u for u, v in mapping.items()}
    extras = {}
    used_old = set(cut.mandatory or ())
    for row in donor.rows:
        if row in matched:
            continue
        leaf = set(row) - inverse.keys()
        if len(leaf) != 1:
            return None
        (new,) = leaf
        if new in extras:
            return None
        e = tuple(sorted(inverse[v] for v in row if v != new))
        if e not in cut.slots or used_old.intersection(e):
            return None
        extras[new] = e
        used_old.update(e)
    assert len(inverse) + len(extras) == donor.names
    return inverse, extras


def old_starts():
    with gzip.open(CHANGED / 'controls.json.gz', 'rt') as stream:
        control = json.load(stream)
    for name, item in zip(BOUNDS, control['old_endpoints'], strict=True):
        opening = control['source_control'][:len(item['common_knots']) - 1] + item['history']
        rows = tuple(sorted((SEED, *(tuple(action.get('knot', action.get('written_knot'))) for action in opening))))
        assert row_hash(rows) == item['rows_sha256']
        yield name, Roster(rows)


def verify(board, law, cut, donor, fit):
    inverse, additional = fit
    picked = set(additional.values())
    if cut.mandatory is not None:
        picked.add(cut.mandatory)
    assert len({v for e in picked for v in e}) == 2 * len(picked)
    assert all(e in board.boundary and all(board.count[v] == 3 for v in e) for e in picked)
    synthetic_leaf = board.n
    actual_leaves = {}
    trace = []
    for e in sorted(picked):
        options = law.menu(board)
        (option,) = [o for o in options.offers if o.payer == e and o.source == EXCEPTION]
        assert option.third == FRESH and option.knot == (*e, board.n)
        actual_leaves[e] = board.n
        trace.append({'write': raw_action(option), 'before': board.m, 'full_menu_counts': options.summary})
        board = Roster(board.child(option.knot))
    transport = dict(inverse)
    transport.update({d: actual_leaves[e] for d, e in additional.items()})
    if cut.mandatory is not None:
        transport = {d: actual_leaves[cut.mandatory] if d in inverse and v == synthetic_leaf else v
                     for d, v in transport.items()}
    payer = pair(transport[0], transport[1])
    third = FRESH if donor.third == FRESH else transport[donor.third]
    assert set(board.local(payer)) == {tuple(sorted(transport[v] for v in row)) for row in donor.rows}
    options = law.menu(board)
    inherited = [o for o in options.offers if o.payer == payer and o.third == third and o.source != EXCEPTION]
    if not inherited:
        return None
    (offer,) = inherited
    return {'exceptions': len(picked), 'exception_path': trace, 'donor_key_hex': donor.key,
            'canonical_donor_names_to_physical': transport, 'nominated_inherited_offer': raw_action(offer),
            'roster_sha256_at_offer': row_hash(board.rows), 'full_menu_counts_at_offer': options.summary}


def study(board, law, donors, limit):
    initial = law.menu(board)
    original_slots = tuple(o.payer for o in initial.offers if o.source == EXCEPTION)
    assert not initial.summary['earlier_payments'] and not initial.summary['faithfulness_refusals']
    assert set(original_slots) == {e for e in board.boundary if all(board.count[v] == 3 for v in e)}
    cuts = [make_cut(board, original_slots, p) for p in board.boundary]
    cuts += [make_cut(board, original_slots, (v, board.n), e) for e in original_slots for v in e]
    stats = Counter({'old_paying_roots': len(board.boundary), 'new_paying_roots': 2 * len(original_slots),
                     'disconnected_core_roots': sum(not c.connected for c in cuts)})

    for depth in range(limit):
        for cut in cuts:
            extra = depth - (cut.mandatory is not None)
            if not cut.connected or not 0 <= extra <= len(cut.slots):
                continue
            for donor in donors[len(cut.rows) + extra, len(cut.names) + extra]:
                stats['donors_of_matching_size'] += 1
                for flip in (0, 1):
                    rooted = donor.root_counts[flip], donor.root_counts[1 - flip]
                    changes = [b - a for a, b in zip(cut.root_counts, rooted, strict=True)]
                    if any(c not in (0, 1) for c in changes) or (cut.mandatory is not None and changes[1]):
                        continue
                    stats['oriented_embeddings_tried'] += 1
                    fitted = embed(cut, donor, flip)
                    if fitted is not None:
                        stats['matching_disjoint_leaf_cuts'] += 1
                        receipt = verify(board, law, cut, donor, fitted)
                        if receipt is not None:
                            assert receipt['exceptions'] == depth
                            return {'minimum': depth, 'complete_through': depth - 1, 'stats': dict(stats), 'receipt': receipt}
                        stats['native_refusals'] += 1
    assert not stats['native_refusals']
    return {'minimum': None, 'complete_through': limit - 1, 'stats': dict(stats)}


def main():
    start = perf_counter()
    law = NativeLaw()
    donors = read_donors()
    panels = {}
    for label, board in old_starts():
        panels[label] = study(board, law, donors, BOUNDS[label])
        print(json.dumps({'start': label, **panels[label]}), flush=True)
    output = {'inherited_dictionary_sha256': sha256(LANGUAGE.read_bytes()).hexdigest(), 'bound_exclusive': BOUNDS,
              'frozen_commit': '95d942294e', 'four_starts': panels}
    (HERE / 'first_donor.json').write_text(json.dumps(output, separators=(',', ':'), sort_keys=True) + '\n')
    print(json.dumps({'seconds': round(perf_counter() - start, 5)}))


if __name__ == '__main__':
    main()
