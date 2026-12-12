"""Direct E8 readings, complete menus, and simultaneous group accounting."""

from dataclasses import dataclass
from decimal import Decimal, getcontext
from functools import lru_cache
from itertools import combinations, product
from pathlib import Path
from random import Random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "LIVE-READING-20261211-001/replay"))
from diagram import Diagram, occurrences, physical_read


SEED = tuple(range(1, 9))
WEIGHTS = (0, 1, 3, 5, 7, 8)
getcontext().prec = 48
Q = Decimal(1) / 4
EPS = Decimal("1e-42")


class E8(Diagram):
    def physical_knot(self, names):
        assert len(set(names)) == 8
        return self.weight(names, WEIGHTS)


def coefficients(lam):
    values = {2: Decimal(0)}
    for s in range(3, 7):
        values[s] = s * (1 + 2 * values[s - 1]) / (lam + 2 * s)
    return values


def root_and_weights():
    left, right = Decimal(3), Decimal(4)
    for _ in range(160):
        mid = (left + right) / 2
        if coefficients(mid)[6] > 1:
            left = mid
        else:
            right = mid
    lam = (left + right) / 2
    aa = coefficients(lam)
    assert abs(aa[6] - 1) < EPS
    aa[6] = Decimal(1)
    return lam, aa


LAM, A = root_and_weights()


def witness_between_corners(dd, root, a, b, diag, different=False):
    """Look for a word on the other names without constructing either conditioned table."""
    @lru_cache(maxsize=None)
    def search(left, right):
        while dd.nodes[left][0] in (a, b):
            v, z, o = dd.nodes[left]
            left = o if v == b and diag else z
        while dd.nodes[right][0] in (a, b):
            v, z, o = dd.nodes[right]
            right = o if v == a or not diag else z
        if left <= 1 and right <= 1:
            return left != right if different else left == right == 1
        if not different and 0 in (left, right):
            return False
        v, lz, lo = dd.nodes[left]
        w, rz, ro = dd.nodes[right]
        if v < w:
            rz = ro = right
        if w < v:
            lz = lo = left
        return search(lz, rz) or search(lo, ro)

    found = search(root, root)
    search.cache_clear()
    return found


def can_meet(dd, root, a, b):
    return any(witness_between_corners(dd, root, a, b, diag) for diag in (0, 1))


def project(dd, root, delete):
    for name in sorted(delete):
        root = dd.hide(root, name)
    return root


def menu_factors(dd, allowed, names, groups):
    missing = dd.negate(allowed)
    links = {a: set() for a in names}
    for a, b in combinations(sorted(names), 2):
        if can_meet(dd, missing, a, b):
            links[a].add(b)
            links[b].add(a)
    menus = {}
    remaining = set(names)
    while remaining:
        name = min(remaining)
        complete = frozenset({name} | links[name])
        assert len(complete) > 1 and complete <= remaining
        assert all(links[n] == complete - {n} for n in complete)
        menus[complete] = project(dd, missing, names - complete)
        remaining.difference_update(complete)
    assert dd.all(menus.values()) == missing
    for group in groups:
        assert sum(set(group) <= menu for menu in menus) == 1
        assert dd.both(missing, dd.negate(dd.weight(group, range(1, len(group))))) == 0
        for a, b in zip(group, group[1:]):
            assert not witness_between_corners(dd, missing, a, b, 1, different=True)
    return menus


def fresh(roster, pair):
    first = max(roster[-1]) + 1
    return (*pair, *range(first, first + 6))


def label_update(groups, used, new):
    children, separate = [], []
    for group in groups:
        rest = tuple(n for n in group if n not in used)
        if len(rest) == len(group) - 2:
            continue
        if len(rest) == 2:
            separate.append(frozenset(rest))
        else:
            children.append(rest)
    children.append(new)
    return tuple(children), tuple(separate)


def weight(menu, groups):
    pieces = [g for g in groups if set(g) <= menu]
    return sum(A[len(g)] for g in pieces) + Q * (len(menu) - sum(map(len, pieces)))


@dataclass
class World:
    roster: tuple
    dd: E8
    allowed: int
    names: frozenset
    groups: tuple
    menus: dict

    def prospective(self, pair, check_raw=False):
        a, b = pair
        assert a != b and set(pair) <= self.names
        dd = E8()
        previous = self.dd.copy_to(self.allowed, dd)
        new = fresh(self.roster, pair)
        root = project(dd, dd.both(previous, dd.physical_knot(new)), pair)
        names = self.names - set(pair) | set(new[2:])
        if check_raw:
            assert root == physical_read(dd, (*self.roster, new), names)
        return dd, root, names, new

    def birth(self, pair, check_raw=False):
        dd, result, names, new = self.prospective(pair, check_raw)
        assert result not in (0, 1) and all(dd.hide(result, n) == 1 for n in names)
        groups, releases = label_update(self.groups, pair, new[2:])
        menus = menu_factors(dd, result, names, groups)
        assert all(g in menus for g in releases)
        old_menu, = (c for c in self.menus if set(pair) <= c)
        unmodified = self.menus.keys() - {old_menu}
        assert unmodified <= menus.keys()
        for c in unmodified:
            assert self.dd.copy_to(self.menus[c], dd) == menus[c]
        children = menus.keys() - unmodified
        assert children and set().union(*children) == (old_menu - set(pair) | set(new[2:]))
        roster = (*self.roster, new)
        assert set(names) == {n for n, degree in occurrences(roster).items() if degree == 1}
        return World(roster, dd, result, names, groups, menus), children, releases


def start():
    dd = E8()
    allowed = dd.physical_knot(SEED)
    names = frozenset(SEED)
    return World((SEED,), dd, allowed, names, (), menu_factors(dd, allowed, names, ()))


def cells(menu, groups):
    whole = [g for g in groups if set(g) <= menu]
    tracked = set().union(*whole)
    return sorted([*whole, *((n,) for n in menu - tracked)])


def audit_drift(world, check_raw=False):
    f = sum(weight(c, world.groups) ** 2 for c in world.menus)
    probability = Decimal(0)
    expected = Decimal(0)
    reports = []
    for menu in world.menus:
        c = len(menu)
        v = weight(menu, world.groups)
        assert c * Decimal("0.1") <= v <= c * Q
        copied = cells(menu, world.groups)
        candidates = [(g, h, len(g) * len(h)) for g, h in combinations(copied, 2)]
        candidates += [(g, g, len(g) * (len(g) - 1) // 2) for g in copied if len(g) > 1]
        pairs = c * (c - 1) // 2
        summed_delta = summed_provisional = summed_square = 0
        missed_correction = missed_square = Decimal(0)
        counts = {"same_group": 0, "one_release": 0, "two_releases": 0, "previously_separated_pair": 0}
        for g, h, multiplicity in candidates:
            pair = (g[0], h[1] if g == h else h[0])
            new, children, releases = world.birth(pair, check_raw)
            d = sum(weight(child, new.groups) for child in children if child not in releases) - v
            dg, dh = (A[len(x)] - A[len(x) - 1] if len(x) > 1 else Q for x in (g, h))
            provisional = 1 - dg - dh
            correction = 2 * dg - A[len(g)] + Q * (len(g) - 2) if g == h else 0
            assert abs(d - provisional - correction) < EPS
            difference = sum(weight(k, new.groups) ** 2 for k in new.menus) - f
            square_bound = (v + d) ** 2 - v ** 2 + len(releases) * Q
            assert difference <= square_bound + EPS
            missed_correction = max(missed_correction, d - provisional)
            missed_square = max(missed_square, difference - square_bound + len(releases) * Q)
            assert (d >= -2) and (d <= 2)
            summed_delta += multiplicity * d
            summed_provisional += multiplicity * provisional
            summed_square += multiplicity * difference
            counts["same_group"] += multiplicity * (g == h)
            counts["one_release"] += multiplicity * (len(releases) == 1)
            counts["two_releases"] += multiplicity * (len(releases) == 2)
            counts["previously_separated_pair"] += multiplicity * (c == 2)
        assert sum(x[2] for x in candidates) == pairs
        untracked = sum(len(g) == 1 for g in copied)
        assert abs(summed_provisional / pairs - (LAM * (v - untracked * Q) + untracked * 2 * Q) / c) < EPS
        assert summed_delta / pairs <= (LAM * v + 20) / c
        assert summed_square / pairs <= 2 * LAM * v * v / c + 15
        expected += c * summed_square / (len(world.names) * pairs)
        probability += Decimal(c) / len(world.names)
        reports.append({"menu_size": c, "weight": float(v), "group_sizes": sorted(len(g) for g in copied),
                        "physical_pair_choices": pairs, "checked_actual_alternatives": len(candidates),
                        "largest_correction_to_provisional_D": float(missed_correction),
                        "largest_square_cost_missed_if_omitting_releases": float(missed_square),
                        "conditional_expected_delta_square": float(summed_square / pairs), **counts})
    assert abs(probability - 1) < EPS
    assert expected <= 2 * LAM * f / len(world.names) + 15
    return {"knots": len(world.roster), "visible": len(world.names), "square_sum": float(f),
            "expected_delta": float(expected), "drift_upper_with_explicit_slack": float(2 * LAM * f / len(world.names) + 15),
            "menus": reports}


def renamed(dd, root, mapping):
    done = {0: 0, 1: 1}
    for index in dd.reachable(root):
        at, low, high = dd.nodes[index]
        var = dd.node(mapping.get(at, at), 0, 1)
        done[index] = dd.either(dd.both(dd.negate(var), done[low]), dd.both(var, done[high]))
    return done[root]


def exchange(world, g, h):
    mapping = dict(zip(g + h, h + g))
    assert renamed(world.dd, world.allowed, mapping) == world.allowed
    first = world.birth((g[0], h[1]), True)[0]
    other = world.birth((h[0], g[1]), True)[0]
    assert renamed(other.dd, first.dd.copy_to(first.allowed, other.dd), mapping) == other.allowed
    old_pair = tuple(n for n in g if n != g[0])
    first = first.birth(old_pair, True)[0]
    other = other.birth(tuple(mapping[n] for n in old_pair), True)[0]
    root = first.dd.copy_to(first.allowed, other.dd)
    assert renamed(other.dd, root, mapping) == other.allowed
    expected = {frozenset(mapping.get(n, n) for n in c) for c in first.menus}
    assert expected == other.menus.keys()
    return {"permutation": mapping, "rewritten_inputs": [x[:2] for x in other.roster[-2:]],
            "original_inputs": [x[:2] for x in first.roster[-2:]], "identical_missing_tables_after_transport": True}


def bags_check(roster, bags, parents, pinned):
    for row, bag in zip(roster, bags):
        assert set(row) <= bag
    for name in occurrences(roster):
        present = {i for i, bag in enumerate(bags) if name in bag}
        assert sum(i in present and par in present for i, par in enumerate(parents)) == len(present) - 1
    return {"bag_parents": parents, "max_bag_size": max(map(len, bags)),
            "max_after_final_exterior_pins": max(len(b - pinned) for b in bags)}


def tapes(pilot):
    current = start()
    audit = [audit_drift(current, True)]
    u = current.birth((1, 2), True)[0]
    v = u.birth((3, 9), True)[0]
    if pilot:
        audit.append(audit_drift(v, True))
        return {"chosen_prefixes": audit}
    w = v.birth((10, 15), True)[0]
    q = w.birth((11, 16), True)[0]
    before = q.birth((17, 21), True)[0]
    groups = [g for g in before.groups if len(g) == 3]
    assert len(groups) == 2
    permutation = exchange(before, *groups)
    audit.append(audit_drift(before, True))
    both, _, releases = before.birth((groups[0][0], groups[1][1]), True)
    assert len(releases) == 2
    audit.append(audit_drift(both, True))
    sampled = start()
    rng = Random(418)
    sample = []
    bags = [set(SEED)]
    tree_parents = [-1]
    source_bag = {frozenset(SEED): 0}
    for _ in range(10):
        x = rng.choice(sorted(sampled.names))
        menu, = (c for c in sampled.menus if x in c)
        y = rng.choice(sorted(menu - {x}))
        sampled, child_menus, _ = sampled.birth((x, y), len(sampled.roster) <= 7)
        tree_parents.append(source_bag.pop(menu))
        source_bag.update({child: len(bags) for child in child_menus})
        bags.append(menu | set(sampled.roster[-1][2:]))
        if len(sampled.roster) in (6, 9):
            sample.append(audit_drift(sampled))
    return {"chosen_prefixes": audit, "double_release_roster": both.roster, "permutation_replay": permutation,
            "name_first_seed": 418, "actual_name_first_tape": sampled.roster, "chosen_sampled_states": sample,
            "menu_lineage_bags": bags_check(sampled.roster, bags, tree_parents, sampled.names)}
