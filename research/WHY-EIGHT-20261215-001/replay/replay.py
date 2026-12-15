#!/usr/bin/env python3
"""Exact finite replacement replay, using only the Python standard library."""

import argparse
from collections import Counter, defaultdict
from decimal import Decimal, localcontext
from fractions import Fraction
from functools import cached_property
from itertools import combinations_with_replacement, product
from math import comb, prod


class Logical:
    """Partial replacement in one opening, indexed by counts of old payer types."""

    def __init__(self, opening, sizes, paid=None):
        self.opening = opening
        self.original = sizes
        self.opening_parity = int(opening == 'first')
        self.types = tuple(combinations_with_replacement(range(len(sizes)), 2))
        self.paid = (0,) * len(self.types) if paid is None else paid
        self.axes = len(sizes)
        self.old = list(sizes)
        self.counts = [[0] * self.axes for _ in range(self.axes)]
        for (a, b), count in zip(self.types, self.paid):
            self.old[a] -= count
            self.old[b] -= count
            self.counts[a][b] = count
        assert min(self.old) >= 0
        self.caps = tuple(self.old) + self.paid
        self.strides = tuple(prod(cap + 1 for cap in self.caps[:i]) for i in range(len(self.caps)))
        self.step = sum(self.paid)
        self.population = sum(self.old) + 6 * self.step

    def add(self, which):
        paid = list(self.paid)
        paid[which] += 1
        return Logical(self.opening, self.original, tuple(paid))

    def _word_missing(self, word):
        old = word[:self.axes]
        odd = dict(zip(self.types, word[self.axes:]))
        if sum(word) % 2 != self.opening_parity:
            return False
        can_be_constant = [
            count in (0, rem) and not odd[a, a]
            for a, (count, rem) in enumerate(zip(old, self.old))
        ]
        if self.opening != 'within':
            return not any(can_be_constant)
        if can_be_constant[1] or can_be_constant[2]:
            return False
        if not can_be_constant[0]:
            return True
        if self.counts[1][2]:
            return False  # A B-C paid pair freely changes the old B parity.
        ab = self.counts[0][1]
        if not self.old[0] and ab % 2:
            return False  # Either constant A letter is possible and changes B parity.
        a_letter = int(old[0] > 0)
        return (old[1] + odd[1, 1] + odd[0, 1] + ab * a_letter) % 2 == 0

    @cached_property
    def words(self):
        possible = product(*(range(cap + 1) for cap in reversed(self.caps)))
        packed = bytearray((prod(cap + 1 for cap in self.caps) + 7) // 8)
        for position, word_reversed in enumerate(possible):
            if self._word_missing(word_reversed[::-1]):
                packed[position // 8] |= 1 << (position % 8)
        return int.from_bytes(packed, byteorder='little')

    @cached_property
    def representatives(self):
        """Actual site representatives, with all six sites of an issue sharing one parity."""
        old = [(a, place, -1) for a, count in enumerate(self.old) for place in range(count)]
        issued = [(a, block, place) for a, count in enumerate(self.paid, self.axes)
                  for block in range(count) for place in range(6)]
        return old + issued

    @staticmethod
    def _canonical(sites):
        """Retain only simultaneous equivalences among parity atoms or surviving bits."""
        atoms = defaultdict(dict)
        signature = []
        for axis, block, _ in sites:
            signature.append((axis, atoms[axis].setdefault(block, len(atoms[axis]))))
        return tuple(signature)

    @cached_property
    def _cache(self):
        return {}

    @cached_property
    def _masks(self):
        return {}

    def _mask(self, atoms_by_axis):
        scatter = tuple(sorted(atoms_by_axis.items()))
        if scatter not in self._masks:
            total = prod(cap + 1 for cap in self.caps)
            mask = (1 << total) - 1
            for axis, count in scatter:
                stride = self.strides[axis]
                period = stride * (self.caps[axis] + 1)
                top = stride * (self.caps[axis] + 1 - count)
                pattern = ((1 << total) - 1) // ((1 << period) - 1)
                mask &= pattern * ((1 << top) - 1)
            self._masks[scatter] = mask
        return self._masks[scatter]

    def witness(self, sites):
        """Test a paid pair or the four possible even flips on three named sites."""
        assert len(sites) == len(set(sites)) in (2, 3)
        signature = self._canonical(sites)
        if signature not in self._cache:
            unique_atoms = tuple(dict.fromkeys(signature))
            atoms_by_axis = Counter(axis for axis, block in unique_atoms)
            mask = self._mask(atoms_by_axis)
            selected = tuple(1 << unique_atoms.index(atom) for atom in signature)
            flips = [0, selected[0] ^ selected[1]]
            if len(sites) == 3:
                flips += [selected[0] ^ selected[2], selected[1] ^ selected[2]]
            offsets = tuple(sum(self.strides[axis] for i, (axis, block) in enumerate(unique_atoms)
                                if assignment & (1 << i))
                            for assignment in range(1 << len(unique_atoms)))
            self._cache[signature] = any(
                self._can_flip(mask, offsets, word, flips)
                for word in range(len(offsets))
            )
        return self._cache[signature]

    def _can_flip(self, mask, offsets, word, flips):
        for flip in flips:
            mask &= self.words >> offsets[word ^ flip]
            if not mask:
                return False
        return True

    def assert_opening(self):
        """Check the opening against literal existential joins on binary words."""
        primitive = {word for word in range(256) if word.bit_count() in (2, 4, 6)}

        def project(missing, count, payers):
            rest = tuple(i for i in range(count) if i not in payers)
            successor = set()
            for old in range(1 << len(rest)):
                unchanged = sum(((old >> index) & 1) << site for index, site in enumerate(rest))
                for fresh in range(64):
                    allowed = False
                    for x, y in product(range(2), repeat=2):
                        full_old = unchanged | (x << payers[0]) | (y << payers[1])
                        full_new = fresh | (x << 6) | (y << 7)
                        if full_old not in missing and full_new not in primitive:
                            allowed = True
                            break
                    if not allowed:
                        successor.add(old | (fresh << len(rest)))
            return successor

        literal = project(primitive, 8, (0, 1))
        if self.opening != 'first':
            pair = (0, 1) if self.opening == 'within' else (0, 6)
            literal = project(literal, 12, pair)
        if self.opening == 'within':
            # The opening formula puts the second issue before the first issue.
            literal = {(word & 15) | ((word & (63 << 4)) << 6) | ((word & (63 << 10)) >> 6)
                       for word in literal}
        modeled = set()
        starts = tuple(sum(self.original[:i]) for i in range(self.axes))
        for word in range(1 << self.population):
            counts = tuple(((word >> start) & ((1 << size) - 1)).bit_count()
                           for start, size in zip(starts, self.original))
            if self._word_missing(counts + self.paid):
                modeled.add(word)
        assert literal == modeled
        return len(literal)

    def degree(self, site):
        return sum(self.witness((site, other)) for other in self.representatives if other != site)

    def old_moves(self):
        for which, (a, b) in enumerate(self.types):
            multiplicity = comb(self.old[a], 2) if a == b else self.old[a] * self.old[b]
            if not multiplicity:
                continue
            u = (a, 0, -1)
            v = (b, int(a == b), -1)
            if self.witness((u, v)):
                yield which, Fraction(2 * multiplicity, self.population * self.degree(u))

    def parts(self):
        unseen = set(self.representatives)
        parts = []
        while unseen:
            first = unseen.pop()
            partners = {site for site in unseen if self.witness((first, site))}
            part = partners | {first}
            assert all(self.degree(site) == len(part) - 1 for site in part)
            parts.append(len(part))
            unseen -= partners
        return tuple(sorted(parts))

    def profile(self):
        result = Counter()
        for which, (a, b) in enumerate(self.types):
            multiplicity = comb(self.old[a], 2) if a == b else self.old[a] * self.old[b]
            if multiplicity:
                result[self.add(which).parts()] += multiplicity
        return result

    def diagnostic(self):
        assert not any(self.old)
        total = Fraction()
        mass = Fraction()
        for a, count_a in enumerate(self.paid, self.axes):
            if not count_a:
                continue
            u = (a, 0, 0)
            degree = self.degree(u)
            for b, count_b in enumerate(self.paid, self.axes):
                if b < a or not count_b:
                    continue
                if a == b:
                    pairs = [(15 * count_a, (a, 0, 1))]
                    if count_a >= 2:
                        pairs.append((36 * comb(count_a, 2), (a, 1, 0)))
                else:
                    pairs = [(36 * count_a * count_b, (b, 0, 0))]
                for multiplicity, v in pairs:
                    if not self.witness((u, v)):
                        continue
                    weight = Fraction(2 * multiplicity, self.population * degree)
                    size = 6 + sum(self.witness((u, v, w)) for w in self.representatives
                                   if w not in (u, v))
                    total += weight * Fraction(30, (self.population + 4) * (size - 1))
                    mass += weight
        assert mass == 1
        return total


def logical_replacement(opening, sizes, steps):
    states = {(0,) * (len(sizes) * (len(sizes) + 1) // 2): Fraction(1)}
    path_counts = []
    for _ in range(steps):
        following = defaultdict(Fraction)
        for paid, mass in states.items():
            state = Logical(opening, sizes, paid)
            for which, weight in state.old_moves():
                following[state.add(which).paid] += mass * weight
        states = following
        path_counts.append(len(states))
    replaced = sum(states.values())
    if 2 * steps == sum(sizes):
        joined = sum(mass * Logical(opening, sizes, paid).diagnostic() for paid, mass in states.items())
        return replaced, joined / replaced, path_counts
    return replaced, None, path_counts


def sibling_moves(state, old_only):
    """Parts are tuples of pairs (live sibling group size, still old)."""
    population = sum(size for part in state for size, old in part)
    for position, part in enumerate(state):
        size = sum(size for size, old in part)
        for a, b in combinations_with_replacement(range(len(part)), 2):
            a_size, a_old = part[a]
            b_size, b_old = part[b]
            if old_only and not (a_old and b_old):
                continue
            multiplicity = comb(a_size, 2) if a == b else a_size * b_size
            if not multiplicity:
                continue
            siblings = []
            split = []
            for index, (prior_size, old) in enumerate(part):
                newly_spent = (index == a) + (index == b)
                remaining = prior_size - newly_spent
                if newly_spent and remaining == 2:
                    split.append(((remaining, old),))
                elif remaining:
                    siblings.append((remaining, old))
            siblings.append((6, False))
            new_size = sum(group_size for group_size, old in siblings)
            successor = tuple(sorted(state[:position] + state[position + 1:] + tuple(split)
                                     + (tuple(sorted(siblings)),)))
            yield successor, Fraction(2 * multiplicity, population * (size - 1)), new_size, multiplicity


def sibling_opening(sizes):
    return (tuple(sorted((size, True) for size in sizes)),)


def sibling_profile(sizes):
    result = Counter()
    for successor, _, _, count in sibling_moves(sibling_opening(sizes), False):
        result[tuple(sorted(sum(size for size, old in part) for part in successor))] += count
    return result


def sibling_replacement(sizes, steps):
    states = {sibling_opening(sizes): Fraction(1)}
    path_counts = []
    for _ in range(steps):
        following = defaultdict(Fraction)
        for state, mass in states.items():
            for successor, weight, _, _ in sibling_moves(state, True):
                following[successor] += mass * weight
        states = following
        path_counts.append(len(states))
    replaced = sum(states.values())
    if 2 * steps == sum(sizes):
        population = 6 * steps
        joined = Fraction()
        for state, prefix_mass in states.items():
            total_window_mass = Fraction()
            for _, weight, new_size, _ in sibling_moves(state, False):
                total_window_mass += weight
                joined += prefix_mass * weight * Fraction(30, (population + 4) * (new_size - 1))
            assert total_window_mass == 1
        return replaced, joined / replaced, path_counts
    return replaced, None, path_counts


def binary_information(posteriors, diagnostics):
    def entropy(probability):
        p = Decimal(probability.numerator) / Decimal(probability.denominator)
        return -sum(q * q.ln() for q in (p, 1 - p) if q) / Decimal(2).ln()

    with localcontext() as context:
        context.prec = 55
        average = sum(weight * diagnostic for weight, diagnostic in zip(posteriors, diagnostics))
        information = entropy(average) - sum(
            Decimal(weight.numerator) / Decimal(weight.denominator) * entropy(diagnostic)
            for weight, diagnostic in zip(posteriors, diagnostics)
        )
        return information


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--pilot', type=int, help='Stop short of the full replacement gap')
    parser.add_argument('--extra', action='store_true', help='Use n=1, m=7 instead')
    parser.add_argument('--literal-opening', action='store_true', help='Check the opening by direct truth tables')
    args = parser.parse_args()
    openings = {'first': (6, 6)} if args.extra else {'within': (4, 6, 6), 'cross': (5, 5, 6)}
    priors = {'within': Fraction(5, 11), 'cross': Fraction(6, 11), 'first': Fraction(1)}
    for model in ('sibling', 'logical'):
        evidence = {}
        diagnostics = []
        profiles = {}
        for opening, sizes in openings.items():
            steps = args.pilot if args.pilot is not None else sum(sizes) // 2
            if model == 'sibling':
                replaced, diagnostic, states = sibling_replacement(sizes, steps)
                profiles[opening] = sibling_profile(sizes)
            else:
                replaced, diagnostic, states = logical_replacement(opening, sizes, steps)
                current = Logical(opening, sizes)
                if args.literal_opening:
                    print('literal missing count', opening, current.assert_opening(), flush=True)
                profiles[opening] = current.profile()
            evidence[opening] = replaced
            diagnostics.append(diagnostic)
            event = 'P(E)' if args.pilot is None else 'P(only opening names spent so far)'
            print(model, opening, 'states', states, event, replaced, float(replaced),
                  'P(D | E)', diagnostic, None if diagnostic is None else float(diagnostic), flush=True)
            print('next size profiles', sorted(profiles[opening].items()), flush=True)
        mass = sum(priors[opening] * probability for opening, probability in evidence.items())
        posteriors = {opening: priors[opening] * probability / mass for opening, probability in evidence.items()}
        print(model, 'total mass', mass, 'posterior opening',
              {opening: str(probability) for opening, probability in posteriors.items()}, flush=True)
        if args.pilot is None:
            print(model, 'bits from D given E', binary_information(posteriors.values(), diagnostics), flush=True)


if __name__ == '__main__':
    main()
