"""Independent raw-menu reconstruction using the archived World implementation."""

from collections import Counter
from itertools import combinations

from calibrate import archived_module, archived_world


ARCHIVED = archived_module()


def full_menu(frame, rule, *, exact_words=False):
    """Literal payers and all old thirds; local decisions never use canonical keys."""
    world = archived_world(ARCHIVED, frame)
    boundary = sorted(world.pairs(1))
    candidates = {tuple(sorted((a, b, z))) for a, b in boundary for z in range(frame.n + 1) if z not in (a, b)}
    before_cycles = {v for v in range(frame.n) if world.link_components(v)[2]}
    native_counts = Counter(v for t in world.knots for v in t)
    closers = set()
    keep = {}
    for t in sorted(candidates):
        passed = ARCHIVED.legal(world, t, 'disc')
        world.V = frame.n
        if not passed or any(native_counts[v] >= 6 for v in t):
            continue
        world.add(t)
        closed = {v for v in t if world.link_components(v)[2]}
        after_counts = native_counts + Counter(t)
        if any(after_counts[v] != 6 for v in closed) or (
                rule.strict and any(after_counts[v] == 6 and v not in closed for v in t)):
            world.remove(t)
            world.V = frame.n
            continue
        after_open_fives = {v for v, count in after_counts.items() if count >= 5 and v not in before_cycles | closed}
        pairs = world.pairs(1) if rule.adjacency == 'boundary' else world.pairs()
        blocked = rule.no_fifths and any({a,b} <= after_open_fives for a,b in pairs)
        # The even-patch theorem supplies the exact gate for all reached legal
        # candidates. The witness replay additionally resolves it in Minisat.
        if (not blocked or rule.readiness == 'primitive') and exact_words:
            assert ARCHIVED.faithful(world, 'NAE')
        world.remove(t)
        world.V = frame.n
        if not blocked or rule.readiness == 'primitive':
            closers.update(closed)
        if not blocked:
            keep[t] = tuple(sorted(closed))
    for t in tuple(keep):
        if not keep[t] and ((rule.priority == 'global' and closers) or (
                rule.priority == 'local' and closers.intersection(t))):
            del keep[t]
    return keep
