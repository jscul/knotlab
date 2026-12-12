"""Exact pair moments under the uniform measure on complete physical assignments."""

from collections import Counter, defaultdict
from fractions import Fraction
from functools import cache
from itertools import combinations, combinations_with_replacement, product
from math import comb, prod


FORBIDDEN = frozenset((2, 4))


@cache
def incidence(rows):
    users = defaultdict(list)
    for holder, row in enumerate(rows):
        for name in row:
            users[name].append(holder)
    assert all(1 <= len(sites) <= 2 for sites in users.values())
    distinct = tuple(tuple(sorted(name for name in row if len(users[name]) == 1)) for row in rows)
    links = Counter(tuple(holders) for holders in users.values() if len(holders) == 2)
    return distinct, tuple(sorted(links.items()))


def accept(weight):
    return weight not in FORBIDDEN


@cache
def local_moments(private, hidden_ones):
    ordinary = sum(comb(private, count) for count in range(private + 1) if accept(count + hidden_ones))
    sign = 0
    if private >= 1:
        sign = sum(comb(private - 1, count) * (accept(count + hidden_ones) - accept(count + hidden_ones + 1))
                   for count in range(private))
    co_sign = 0
    if private >= 2:
        co_sign = sum(comb(private - 2, count) * (accept(count + hidden_ones) - 2 * accept(count + hidden_ones + 1)
                                                  + accept(count + hidden_ones + 2))
                      for count in range(private - 1))
    return ordinary, sign, co_sign


def exact_moments(rows):
    private, hidden = incidence(rows)
    visible_pairs = [(left, right) for left, right in combinations_with_replacement(range(len(rows)), 2)
                     if private[left] and private[right] and (left != right or len(private[left]) >= 2)]
    total = 0
    moments = dict.fromkeys(visible_pairs, 0)
    marginal_signs = [0] * len(rows)
    hidden_assignments = 0
    profiles = Counter()
    for local_counts in product(*(range(count + 1) for _, count in hidden)):
        pinned = [0] * len(rows)
        multiplicity = 1
        for ((first, second), repetitions), chosen in zip(hidden, local_counts, strict=True):
            pinned[first] += chosen
            pinned[second] += chosen
            multiplicity *= comb(repetitions, chosen)
        profiles[tuple(pinned)] += multiplicity
        hidden_assignments += multiplicity
    for pinned, multiplicity in profiles.items():
        local = [local_moments(len(private[owner]), pinned[owner]) for owner in range(len(rows))]
        count = multiplicity * prod(site[0] for site in local)
        if not count:
            continue
        total += count
        for left, right in visible_pairs:
            ways, sign, both = local[left]
            if left == right:
                moments[(left, right)] += count // ways * both
            else:
                other_ways, other_sign, _ = local[right]
                moments[(left, right)] += count // (ways * other_ways) * sign * other_sign
        for index, (ways, sign, _) in enumerate(local):
            marginal_signs[index] += count // ways * sign
    assert total and not any(marginal_signs)
    assert hidden_assignments == 1 << sum(count for _, count in hidden)
    return total, moments, hidden_assignments, len(profiles)


def expanded_correlations(rows, total, moments):
    private, _ = incidence(rows)
    by_name = {name: holder for holder, names in enumerate(private) for name in names}
    return {(first, second): Fraction(moments[tuple(sorted((by_name[first], by_name[second])))], total)
            for first, second in combinations(sorted(by_name), 2)}


def brute_moments(rows):
    private, _ = incidence(rows)
    name_count = max(name for row in rows for name in row) + 1
    masks = [sum(1 << name for name in row) for row in rows]
    pair_table = {}
    for left, right in combinations_with_replacement(range(len(rows)), 2):
        if left == right and len(private[left]) >= 2:
            pair_table[left, right] = private[left][:2]
        elif left != right and private[left] and private[right]:
            pair_table[left, right] = (private[left][0], private[right][0])
    underlying = 0
    values = dict.fromkeys(pair_table, 0)
    visible = tuple(sorted(name for names in private for name in names))
    visible_words = set()
    for assignment in range(1 << name_count):
        if all(accept((assignment & mask).bit_count()) for mask in masks):
            underlying += 1
            visible_words.add(tuple(assignment >> name & 1 for name in visible))
            for owners, (x, y) in pair_table.items():
                values[owners] += 1 if ((assignment >> x) ^ (assignment >> y)) & 1 == 0 else -1
    slot = {name: index for index, name in enumerate(visible)}
    uniform_visible = {owners: Fraction(sum(1 if word[slot[x]] == word[slot[y]] else -1 for word in visible_words),
                                        len(visible_words)) for owners, (x, y) in pair_table.items()}
    return underlying, values, len(visible_words), uniform_visible, 1 << name_count


def constant_expansion(rows, omit_single_visible_terms=False):
    """Independent odd-or-constant expansion, where every maker has at least two visible names."""
    private, hidden = incidence(rows)
    minimum = 1 if omit_single_visible_terms else 2
    assert all(len(names) >= minimum for names in private)
    signatures = dict.fromkeys(combinations_with_replacement(range(len(rows)), 2), 0)
    negative = dict.fromkeys(range(len(rows)), 0)
    total = 0
    for constants in range(1 << len(rows)):
        odd = {site for site in range(len(rows)) if constants >> site & 1 == 0}
        connected = {site: {site} for site in range(len(rows)) if site not in odd}
        for (first, second), _ in hidden:
            if first not in odd and second not in odd:
                component = connected[first] | connected[second]
                for member in component:
                    connected[member] = component
        component_of = {site: min(component) for site, component in connected.items()}
        odd_links = sum(repetitions for (first, second), repetitions in hidden if first in odd and second in odd)
        count = 1 << (len(set(component_of.values())) + odd_links + sum(len(private[site]) - 1 for site in odd))
        total += count
        for first, second in signatures:
            if first in component_of and second in component_of and component_of[first] == component_of[second]:
                signatures[first, second] += count
            elif first == second and first in odd and len(private[first]) == 2:
                touching = [(right if left == first else left, repetitions)
                            for (left, right), repetitions in hidden if first in (left, right)]
                if any(site in odd for site, _ in touching):
                    continue
                tallied = Counter()
                for site, repetitions in touching:
                    tallied[component_of[site]] += repetitions
                if not any(times % 2 for times in tallied.values()):
                    signatures[first, first] -= count
                    negative[first] += count
    return total, signatures, negative
