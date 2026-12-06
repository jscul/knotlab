"""Direct point-permutation test on small physical views, independent of flag traversal."""

from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations, permutations
import json

from history import readings


def ball(rows, payer, radius):
    reached = set(payer)
    for _ in range(radius):
        more = {v for t in rows if reached.intersection(t) for v in t}
        if more <= reached:
            break
        reached.update(more)
    local = tuple(sorted(t for t in rows if reached.issuperset(t)))
    assert reached == {v for t in local for v in t}
    return tuple(sorted(reached)), local


@lru_cache(maxsize=32768)
def canonical(names, rows, payer, ordered):
    """Only isomorphism-invariant degree classes prune the brute physical permutations."""
    degree = Counter(v for t in rows for v in t)
    classes = defaultdict(list)
    for u in names:
        if u not in payer:
            classes[degree[u]].append(u)
    blocks = [tuple(classes[key]) for key in sorted(classes)]
    inverse = [list(payer)] if ordered else [list(payer), list(reversed(payer))]
    for block in blocks:
        inverse = [part + list(tail) for part in inverse for tail in permutations(block)]
    best, maps = None, []
    for seq in inverse:
        labels = {u: i for i, u in enumerate(seq)}
        key = tuple(sorted(tuple(sorted(labels[v] for v in t)) for t in rows))
        if best is None or key < best:
            best, maps = key, []
        if key == best:
            maps.append(labels)
    return best, maps


def small(roles, limit=8, radius=10, ordered=False):
    groups = defaultdict(list)
    candidate_count = 0
    for rows, candidates, wanted, _ in readings(roles, limit):
        for p in candidates:
            for payer in ([p, p[::-1]] if ordered else [p]):
                ns, ts = ball(rows, payer, radius)
                key, maps = canonical(ns, ts, payer, ordered)
                if p not in wanted:
                    image = (-2,)
                elif wanted[p] is None:
                    image = (-1,)
                else:
                    assert wanted[p] in ns
                    image = tuple(sorted({f[wanted[p]] for f in maps}))
                groups[key].append((len(rows), payer, image))
                candidate_count += 1
    mixed = [g for g in groups.values() if len({i[2] for i in g}) > 1]
    active_off = [g for g in groups.values() if any(i[2] == (-2,) for i in g)
                  and any(i[2] != (-2,) for i in g)]
    mixed_action = [g for g in groups.values() if len({i[2] for i in g if i[2] != (-2,)}) > 1]
    ambiguous = [g for g in groups.values() if any(len(i[2]) > 1 for i in g)]
    return {'observations': candidate_count, 'classes': len(groups), 'inconsistent_classes':len(mixed),
            'active_off_classes':len(active_off), 'incompatible_enabled_actions':len(mixed_action),
            'nonfixed_old_classes':len(ambiguous),
            'max_automorphic_old_count': max((len(i[2]) for g in groups.values() for i in g), default=0)}


def primary_examples():
    all_examples = []
    for roles in permutations(range(3)):
        a, b, c = roles
        d, f = 3, 4
        frames = list(readings(roles, 3))
        example = []
        for idx, moves, intended, wrong in ((1, ((b, d),), (a, b), (a, d)),
                                            (2, ((a, b), (d, f)), (b, f), (a, d))):
            rows, candidates, wanted, names = frames[idx]
            sigma = dict(zip(names, names))
            for s, t in moves:
                sigma[s], sigma[t] = t, s
            assert {tuple(sorted(sigma[v] for v in row)) for row in rows} == set(rows)
            assert tuple(map(sigma.__getitem__, intended)) == wrong
            assert tuple(sorted(intended)) in wanted and tuple(sorted(wrong)) not in wanted
            assert all(tuple(sorted(p)) in candidates for p in (intended, wrong))
            for r in range(1, 11):
                lhs = ball(rows, intended, r)
                rhs = ball(rows, wrong, r)
                assert set(map(sigma.__getitem__, lhs[0])) == set(rhs[0])
                assert {tuple(sorted(sigma[v] for v in t)) for t in lhs[1]} == set(rhs[1])
                for ordered in (False, True):
                    assert canonical(*lhs, intended, ordered)[0] == canonical(*rhs, wrong, ordered)[0]
            words = [''.join(map(str, [(z >> v) & 1 for v in names])) for z in range(1 << len(names))
                     if all(len({(z >> v) & 1 for v in t}) == 2 for t in rows)]
            assert {''.join(w[sigma[v]] for v in names) for w in words} == set(words)
            example.append({'knots':rows, 'whole_permutation':sigma, 'active_ordered':intended,
                            'inactive_ordered':wrong, 'all_active':sorted(wanted), 'all_singly_held':candidates,
                            'canonical_tables_same_radii':list(range(1,11)), 'binary_words':words})
        all_examples.append({'roles':roles, 'witnesses':example})
    return all_examples


if __name__ == '__main__':
    simple = [{str(r):small(role, radius=r) for r in range(1, 11)} for role in permutations(range(3))]
    ordered = [{str(r):small(role, radius=r, ordered=True) for r in (1, 2, 10)}
               for role in permutations(range(3))]
    assert all(x == simple[0] for x in simple) and all(x == ordered[0] for x in ordered)
    print(json.dumps({'through_knots':8,'unordered_one_spelling':simple[0], 'ordered_one_spelling':ordered[0],
                      'agreed_spelling_counts':len(simple),'whole_witnesses':primary_examples()}, indent=2))
