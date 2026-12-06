"""Literal global-priority witnesses and the six possible physical monochrome bootstraps."""

from itertools import combinations, permutations
import json

from physical import develop, gate, menu, structure


def chain():
    rows = [(0, 1, 2)]
    a, b, c = rows[0]
    prefixes = []
    for step in range(16):
        counts = structure(rows)[3]
        assert max(counts.values()) <= 4
        exact = menu(rows, True, 'global', True)
        assert all(t[-1] == max(counts) + 1 for t in exact)
        collision = develop(rows)
        assert bool(collision) == (step == 15)
        prefixes.append({'knots': len(rows), 'max_count': max(counts.values()), 'menu_size': len(exact),
                         'allowed_states': gate(rows), 'aliases': collision})
        if step == 15:
            break
        if step % 3 == 0:
            a, b = a, c
        else:
            a, b = c, b
        c += 1
        row = tuple(sorted((a, b, c)))
        assert row in exact
        rows.append(row)
    return {'rows': rows, 'prefixes': prefixes}


N = ((1, 0), (1, 1), (0, 1), (-1, 0), (-1, -1), (0, -1))


def tag(p):
    return tuple(i % 3 for i in p)


def add(a, b):
    return tuple(i + j for i, j in zip(a, b))


def bootstrap():
    effective = {'A': (0, 0), 'B': (1, 0), 'C': (1, 1), 'D': (0, 1), 'E': (2, 0), 'F': (2, 1)}
    checked = []
    for a, b, c in permutations(range(3)):
        d, f, e = 3, 4, 5
        ids = dict(zip('ABCDFE', (a, b, c, d, f, e)))
        real = {ids[k]: v for k, v in effective.items()}
        rows = [tuple(sorted(ids[k] for k in face)) for face in ('ABC', 'ACD', 'BCF', 'BEF')]
        tags = {v: ((0, 0) if v < 3 else tag(p)) for v, p in real.items()}
        assert set(rows[1]) & set(rows[0]) == {a, c} and set(rows[2]) & set(rows[0]) == {b, c}
        assert set(rows[3]) & set(rows[2]) == {b, f}
        assert all(rows[j] in menu(rows[:j], True, 'none', False) for j in (1, 2, 3))
        before = [gate(rows[:j]) for j in (1, 2, 3, 4)]
        for j in (3, 4):
            p = rows[:j]
            s, = [s for s in p if all(tags[x] == (0, 0) for x in s)]
            marked = {tags[w]: set(t) & set(s) for t in p for w in set(t) - set(s) if len(set(t) & set(s)) == 2}
            da, fb = marked[0, 1], marked[2, 1]
            assert da - fb == {a} and fb - da == {b} and da & fb == {c}
        checked.append({'seed_roles_ABC': (a, b, c), 'births': rows, 'binary_states': before})
    for v in ('B', 'C'):
        assert {add(effective[v], d) for d in N if tag(add(effective[v], d)) == (0, 0)} == {(0, 0)}
    assert all(tag(d) != (0, 0) for d in N)
    third = {}
    for k, l in combinations('ABC', 2):
        left, right = effective[k], effective[l]
        common = {add(left, d) for d in N} & {add(right, d) for d in N}
        outside, = common - {effective[j] for j in 'ABC'}
        third[k + l] = {'location': outside, 'raw_residue': tag(outside)}
    assert {k: v['raw_residue'] for k, v in third.items()} == {'AB': (0, 2), 'AC': (0, 1), 'BC': (2, 1)}
    return {'physical_steps': checked, 'full_mesh_outside_partner': third}


if __name__ == '__main__':
    print(json.dumps({'global_chain': chain(), 'bootstrap': bootstrap()}, indent=2))
