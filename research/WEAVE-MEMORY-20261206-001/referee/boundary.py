"""Exact boundary-word quotient for the primary six-closing guards; independent of the roster engine."""

from argparse import ArgumentParser
from collections import Counter
from itertools import combinations
import json
from time import process_time


DIRECTIONS = ((1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1))
SEED = (1, 1, 1)


def rotations(t):
    for s in (t, t[::-1]):
        for i in range(len(s)):
            yield s[i:] + s[:i]


def canonical(t):
    return min(rotations(t))


def developed(t):
    direction = 0
    x, y = 0, 0
    coords = []
    for i in range(len(t)):
        coords.append((x, y))
        dx, dy = DIRECTIONS[direction]
        x, y = x + dx, y + dy
        direction = (direction + 3 - t[(i + 1) % len(t)]) % 6
    assert (x, y, direction) == (0, 0, 0) and sum(3 - k for k in t) == 6
    return coords


def menu(t, strict, priority, guard):
    n = len(t)
    fresh = []
    closed = []
    for i in range(n):
        for kind in ('fresh', 'close'):
            j = i if kind == 'fresh' else (i - 1) % n
            seq = t[j:] + t[:j]
            if kind == 'fresh':
                a, b = seq[:2]
                new = (a + 1, 1, b + 1) + seq[2:]
            else:
                a, center, b = seq[:3]
                if center != 5:
                    continue
                new = (a + 1, b + 1) + seq[3:]
            if max(a, b) >= (5 if strict else 6):
                continue
            if guard and any(a >= 5 and b >= 5 for a, b in zip(new, new[1:] + new[:1])):
                continue
            (fresh if kind == 'fresh' else closed).append((i, new))
    centers = {i for i, _ in closed}
    choices = [('close', i, new) for i, new in closed]
    choices.extend(('fresh', i, new) for i, new in fresh
                   if not (priority == 'global' and centers)
                   and not (priority == 'local' and centers.intersection((i, (i + 1) % n))))
    return choices


def defects(t, guard):
    coords = developed(t)
    repeated = [p for p, k in Counter(coords).items() if k > 1]
    patterns = set(zip(t, t[1:] + t[:1], t[2:] + t[:2]))
    return {'open six': 6 in t, 'two adjacent fives': any(a == b == 5 for a, b, _ in patterns),
            'developed collision': bool(repeated),
            'trapped 4,5,4': guard and (4, 5, 4) in patterns,
            'trapped 5,4,5': guard and (5, 4, 5) in patterns}


def realize(history):
    ring, rows, count = (0, 1, 2), [(0, 1, 2)], [1, 1, 1]
    for kind, i in history:
        # Physical names select a replay spelling only when the unlabelled count word ties.
        ring = min(rotations(ring), key=lambda s: (tuple(count[v] for v in s), s))
        j = i if kind == 'fresh' else (i - 1) % len(ring)
        ring = ring[j:] + ring[:j]
        if kind == 'fresh':
            a, b = ring[:2]
            c = len(count)
            count.append(0)
            ring = (a, c, b) + ring[2:]
        else:
            a, c, b = ring[:3]
            ring = (a, b) + ring[3:]
        row = tuple(sorted((a, c, b)))
        rows.append(row)
        for v in row:
            count[v] += 1
    ordered = min(rotations(ring), key=lambda s: (tuple(count[v] for v in s), s))
    coords = developed(tuple(count[v] for v in ordered))
    return {'rows': rows, 'boundary': ordered, 'counts': [count[v] for v in ordered],
            'boundary_aliases': [[ordered[i], ordered[j]] for i, j in combinations(range(len(ordered)), 2)
                                 if coords[i] == coords[j]]}


def scan(strict, priority, guard, limit):
    started = process_time()
    layer = {SEED: ()}
    levels, first = [], {}
    for knots in range(1, limit + 1):
        nxt = {}
        totals = Counter()
        for t, path in layer.items():
            choices = menu(t, strict, priority, guard)
            flags = defects(t, guard)
            flags['no births anywhere'] = not choices
            for flag, yes in flags.items():
                if yes:
                    totals[flag] += 1
                    if flag not in first:
                        first[flag] = {'knots': knots, 'births_after_seed': knots - 1,
                                       'menu': len(choices), **realize(path)}
            if knots < limit:
                for kind, i, new in choices:
                    key = canonical(new)
                    if key not in nxt:
                        nxt[key] = path + ((kind, i),)
        levels.append({'knots': knots, 'boundary_words': len(layer), 'flags': dict(totals)})
        layer = nxt
    return {'strict': strict, 'priority': priority, 'no_adjacent_fifths': guard,
            'levels': levels, 'first': first, 'cpu_seconds': round(process_time() - started, 4)}


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument('--knots', type=int, required=True)
    p.add_argument('--full', action='store_true')
    p.add_argument('--strict', action='store_true')
    p.add_argument('--priority', default='local', choices=('none', 'local', 'global'))
    p.add_argument('--guard', action='store_true')
    a = p.parse_args()
    if a.full:
        out = [scan(s, p, g, a.knots) for s in (False, True) for p in ('none', 'local') for g in (False, True)]
    else:
        out = scan(a.strict, a.priority, a.guard, a.knots)
    print(json.dumps(out, indent=2))


if __name__ == '__main__':
    main()
