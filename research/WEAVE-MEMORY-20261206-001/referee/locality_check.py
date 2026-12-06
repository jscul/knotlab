"""Two physically reachable growth stages with the identical induced two-step payer view."""

from itertools import chain
import json

from physical import gate, menu, structure


def view(rows, radius):
    reached = {0, 1}
    for _ in range(radius):
        reached.update(set(chain.from_iterable(t for t in rows if reached.intersection(t))))
    return sorted(reached), [t for t in rows if reached.issuperset(t)]


def check():
    base = [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 5), (0, 5, 6), (5, 6, 7),
            (6, 7, 8), (6, 8, 9), (8, 9, 10), (9, 10, 11), (9, 11, 12)]
    histories = (base, base + [(9, 12, 13)])
    for strict in (True, False):
        for i, t in enumerate(histories[1][1:], 1):
            assert t in menu(histories[1][:i], strict, 'local', True)
    assert view(base, 2) == view(histories[1], 2)
    assert view(base, 3) != view(histories[1], 3)
    results = []
    for k, rows in enumerate(histories):
        fresh = max(max(t) for t in rows) + 1
        old = (0, 1, 6)
        allowed = menu(rows, False, 'local', True)
        assert (old in allowed) == (k == 0)
        assert ((0, 1, fresh) in allowed) == (k == 1)
        results.append({'rows': rows, 'counts': structure(rows)[3], 'allowed_states': gate(rows),
                        'can_close_016': old in allowed, 'can_write_fresh_on_01': (0, 1, fresh) in allowed,
                        'strict_can_close_016': old in menu(rows, True, 'local', True)})
    return {'common_radius_two_view': view(base, 2), 'prefixes': results}


if __name__ == '__main__':
    print(json.dumps(check(), indent=2))
