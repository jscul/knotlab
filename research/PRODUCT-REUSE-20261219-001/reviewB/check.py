"""Physical eight-place checks and a finite check of the coloring argument."""

import argparse
from functools import cache
from itertools import combinations, product
import json
from random import Random
import resource
import sys
from time import perf_counter


def slots(i):
    return 63 << (8+6*i)


def families(cross, downstream):
    def quartet(a, b, c, d, switch):
        return [(a, c), (d, b)] if switch else [(a, b), (d, c)]
    # Both anchors are fixed, and each treatment spends the same four names.
    return ([(0, 1)] + quartet(2, 3, 8, 9, cross)
            + quartet(14, 15, 20, 21, downstream))


def build(pairs):
    living = set(range(8))
    rows = [255]
    for i, (a, b) in enumerate(pairs):
        assert {a, b} <= living and a != b
        living = (living-{a,b}) | set(range(8+6*i, 14+6*i))
        rows.append(slots(i) | (1 << a) | (1 << b))
    return sorted(living), rows


def restore(current, orientations, pairs):
    w = current
    for i in reversed(range(len(pairs))):
        a, b = pairs[i]
        t = (orientations >> i) & 1
        first = 1 ^ t ^ ((w & slots(i)).bit_count() % 2)
        w |= (first << a) | (t << b)
    return tuple([w & 255] + [(w & slots(i)) >> (8+6*i) for i in range(len(pairs))])


def pack(w, actual_names):
    return sum(((w >> i) & 1) << a for i, a in enumerate(actual_names))


def physical(w, assignments, rows):
    single = 0
    multiple_possible = False
    for assigned in assignments:
        x = w | assigned
        exceptions = 0
        for i, mask in enumerate(rows):
            bits = x & mask
            if bits.bit_count() % 2:
                continue
            if bits not in (0, mask):
                break
            exceptions |= 1 << i
        else:
            assert exceptions
            multiple_possible = True
            if exceptions.bit_count() == 1:
                single |= exceptions
    assert bool(single) == multiple_possible
    return single


def constant_tests(rows, living):
    """Derive the deleted-holder parity tests directly on the physical name sets."""
    exterior = sum(1 << a for a in living)
    tests = []
    for h, here in enumerate(rows):
        others = set(range(len(rows))) - {h}
        incident = []
        while others:
            seen = {others.pop()}
            reached = set(seen)
            while reached:
                nxt = {b for a in reached for b in others if rows[a] & rows[b]}
                others -= nxt
                seen |= nxt
                reached = nxt
            variable_mask = 0
            fixed_offset = len(seen) % 2
            boundary = 0
            for i in seen:
                variable_mask |= rows[i] & exterior
                boundary ^= (rows[i] & here).bit_count() % 2
            incident.append((variable_mask, fixed_offset, boundary))
        tests.append((here & exterior, incident))
    return tests


def local_failures(w, tests):
    bad = 0
    for h, (direct, cuts) in enumerate(tests):
        for b in (0,1):
            if (direct & w) != b * direct:
                continue
            if all(((w & region).bit_count() % 2) ^ fixed == b * slope for region, fixed, slope in cuts):
                bad |= 1 << h
    return bad


def span(values):
    current = {0}
    for x in values:
        current |= {y ^ x for y in current}
    return current


def basis_indices(vectors):
    current = {0}
    indices = []
    for i, x in enumerate(vectors):
        if x not in current:
            indices.append(i)
            current |= {y ^ x for y in current}
    return indices


def test_family(short, observations):
    arms = list(product((0,1), repeat=1 if short else 2))
    schedules = {s: (families(s[0], 0)[:3] if short else families(*s)) for s in arms}
    t = len(schedules[arms[0]])
    living = build(schedules[arms[0]])[0]
    all_masks = (1 << (8+6*t))-1
    free = [i for i in range(all_masks.bit_length()) if i not in living]
    assignments = [pack(i, free) for i in range(2**len(free))]
    rng = Random(614712)
    words = [rng.getrandbits(len(living)) for _ in range(observations)]
    full = (1 << len(living))-1
    words += [0, full, full//3, (full//3) << 1]
    words += [1 << i for i in range(len(living))] + [full ^ (1 << i) for i in range(len(living))]
    # At this global total a legal reading needs a constant exception.
    current = sorted({pack(x ^ ((x.bit_count() ^ t) & 1), living) for x in words})
    common_q = {}
    pair_columns = {}
    columns = {}
    observed = {}
    for s, pairs in schedules.items():
        now, rows = build(pairs)
        assert now == living
        local = constant_tests(rows, living)
        zero = restore(0, 0, pairs)
        cols = [tuple(x ^ y for x, y in zip(restore(0, 1 << i, pairs), zero))
                for i in range(t)]
        for i, (p, col) in enumerate(zip(pairs, cols)):
            key = i, tuple(p)
            assert pair_columns.setdefault(key, col) == col
        columns[s] = cols
        subspaces = [span(col[h] for col in cols) for h in range(t+1)]
        failures = []
        for w in current:
            q = restore(w, 0, pairs)
            assert common_q.setdefault(w, q) == q
            prediction = sum((1 << h) for h in range(t+1)
                             if q[h] in subspaces[h] or q[h] ^ (255 if h==0 else 63) in subspaces[h])
            assert prediction == physical(w, assignments, rows) == local_failures(w, local)
            failures.append(prediction)
        observed[s] = failures
    # Quantifiers of the freezing proof on the finite set of observed words.
    kept = {s: frozenset(i for i, f in enumerate(flags) if not f) for s, flags in observed.items()}
    assert min(map(len, kept.values())) > 0
    minimal = min(arms, key=lambda a:len(kept[a]))
    pins = {}
    certificates = {}
    varying = {i for i in range(t) if len({schedules[z][i] for z in arms}) > 1}
    for s in arms:
        cover = list(range(t+1))
        for h in list(cover):
            others = [i for i in cover if i!=h]
            mask = sum(1 << i for i in others)
            if all(not f or f & mask for f in observed[s]):
                cover = others
        pinned = {i for h in cover for i in basis_indices([col[h] for col in columns[s]]) if i in varying}
        certificate = tuple((i, schedules[s][i][1]) for i in sorted(pinned))
        assert certificates.setdefault(certificate, kept[s]) == kept[s]
        for s1 in arms:
            if all(schedules[s1][i][1] == b for i,b in certificate):
                assert kept[s1] <= kept[s]
                if s == minimal:
                    assert kept[s1] == kept[s]
        pins[s] = (cover, sorted({(i-1)//2 for i in pinned}))
    return dict(arms=len(arms), births=t, words=len(current), assignments=len(assignments),
                allowed_without_any_exception=0,
                old_predicate_checks=(t+1)*len(arms)*len(current),
                kept_counts=[len(kept[s]) for s in arms], distinct_observed_tables=len(set(kept.values())),
                different_certificates=len(certificates), varying_companion_slots=len(varying),
                minimal_observed_cover=pins[minimal][0], pinned_switches=pins[minimal][1])


@cache
def shapes(leaves):
    if leaves == 1:
        return ((),)
    return tuple((a,b) for i in range(1, leaves) for a in shapes(i) for b in shapes(leaves-i))


def color_check(tree):
    child = {}
    edges = {}
    points = {}
    def walk(node, path, parent_point, edge_color):
        edges[path] = edge_color
        child[path] = [path + (j,) for j in range(len(node))]
        if not node:
            return
        point = (parent_point+1)%3
        points[path] = point
        for j, below in enumerate(node):
            # Alternate the two non-parent point colors on its branching children.
            next_point = (point+1+j%2)%3
            walk(below, path+(j,), (next_point-1)%3, (edge_color+1+j%2)%3)
    walk(tree, (), 2, 0)
    leaves = [v for v, successors in child.items() if not successors]
    for labels, link in ((points, False),(edges, True)):
        for node, color in labels.items():
            regions = [node] if link else child[node]
            for start in regions:
                assert any(v[:len(start)] == start
                           and all(labels.get(v[:k]) != color for k in range(len(node)+1, len(v)+1))
                           for v in leaves)


def color_cases(size):
    total = 0
    for n in range(1, size+1):
        for tree in shapes(n):
            color_check(tree)
            total += 1
    wide = tuple(((),()) for _ in range(24))
    for tree in (wide, ((),wide), (wide,wide), (wide,(wide,wide))):
        color_check(tree)
        total += 1
    return total


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--pilot', action='store_true')
    options = parser.parse_args()
    cap = 1024**3
    resource.setrlimit(resource.RLIMIT_AS, (cap, cap))
    start=perf_counter()
    report = dict(short=test_family(True, 128 if options.pilot else 512),
                  ranked_tree_checks=color_cases(4 if options.pilot else 7))
    if not options.pilot:
        report['serial']=test_family(False, 512)
    print(json.dumps(report, indent=2))
    print(f'{perf_counter() - start:.4f} seconds; peak RSS {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss} KiB',
          file=sys.stderr)
