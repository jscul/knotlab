"""Squarefree coefficient rows and exact elimination over a prime field."""

from itertools import combinations


def names(mask):
    result = []
    while mask:
        first = mask & -mask
        result.append(first.bit_length())
        mask ^= first
    return result


def mask_of(indices):
    return sum(1 << (index - 1) for index in indices)


def plus(row, key, value, prime):
    total = (row.get(key, 0) + value) % prime
    if total:
        row[key] = total
    else:
        row.pop(key, None)


def add(row, other, factor, prime):
    for key, value in other.items():
        plus(row, key, factor * value, prime)


def expand(local, word, mult, prime):
    """Expand the product directly, identifying x*x with x."""
    poly = {mult: 1}
    for place, bit in zip(local, word):
        out = {} if bit else poly.copy()
        for key, coefficient in poly.items():
            plus(out, key | (1 << (place - 1)), coefficient if bit else -coefficient, prime)
        poly = out
    return poly


def products(local_rules, width, bound, costs=None):
    for i, (local, excluded) in enumerate(local_rules):
        cost = len(local) if costs is None else costs[i]
        if cost > bound:
            continue
        others = sorted(set(range(1, width + 1)) - set(local))
        for degree in range(min(len(others), bound - cost) + 1):
            for multiplying in combinations(others, degree):
                mult = mask_of(multiplying)
                for word in excluded:
                    yield i, word, mult


class LeafReduction:
    """Remove exactly the available rows of each opposite terminal pair."""

    def __init__(self, rules, skipped, bound, prime):
        self.pairs = []
        for i in skipped:
            local, words = rules[i]
            assert len(local) == 2 and set(words) == {(0, 0), (1, 1)}
            self.pairs.append((i, *(1 << (name - 1) for name in local)))
        self.bound = bound
        self.prime = prime

    def reduce(self, row, difference=None):
        for i, x, y in self.pairs:
            other = {}
            pair = x | y
            for m, coefficient in row.items():
                held = m & pair
                if held == pair:
                    # xy*m is the forbidden 11 indicator times m.
                    if difference is not None:
                        plus(difference, (i, (1, 1), m ^ pair), coefficient, self.prime)
                elif held == y and m.bit_count() < self.bound:
                    # y*m - (1-x)*m is (indicator(11)-indicator(00))*m.
                    leftover = m ^ y
                    plus(other, leftover, coefficient, self.prime)
                    plus(other, leftover | x, -coefficient, self.prime)
                    if difference is not None:
                        plus(difference, (i, (1, 1), leftover), coefficient, self.prime)
                        plus(difference, (i, (0, 0), leftover), -coefficient, self.prime)
                else:
                    plus(other, m, coefficient, self.prime)
            row = other
        return row


class Elimination:
    def __init__(self, prime):
        self.prime = prime
        self.basis = {}
        self.history = []

    def insert(self, row, label):
        edits = {}
        while row:
            pivot = max(row)
            leading = row[pivot]
            if pivot in self.basis:
                index, earlier = self.basis[pivot]
                add(row, earlier, -leading, self.prime)
                edits[index] = -leading
            else:
                scale = pow(leading, -1, self.prime)
                normal = {m: c * scale % self.prime for m, c in row.items()}
                self.basis[pivot] = (len(self.history), normal)
                self.history.append((label, scale, edits))
                return

    def certificate(self):
        if 0 not in self.basis:
            # Free moments other than 1 are zero. Earlier monomials determine each pivot moment.
            dual = {0: 1}
            for pivot in sorted(self.basis):
                _, row = self.basis[pivot]
                value = -sum(c * dual.get(m, 0) for m, c in row.items() if m != pivot) % self.prime
                if value:
                    dual[pivot] = value
            return False, dual

        weights = {self.basis[0][0]: 1}
        identity = {}
        for index in reversed(range(len(self.history))):
            coefficient = weights.get(index, 0)
            if coefficient:
                label, scale, edits = self.history[index]
                coefficient = coefficient * scale % self.prime
                plus(identity, label, coefficient, self.prime)
                add(weights, edits, coefficient, self.prime)
        return True, identity


def serialize(identity):
    return [[i, "".join(map(str, row)), names(mult), c] for (i, row, mult), c in sorted(identity.items())]


def verify_identity(identity, rules, bound, prime, costs=None):
    result = {}
    for (i, word, mult), weight in identity.items():
        local, forbidden = rules[i]
        assert word in forbidden and not (mask_of(local) & mult)
        cost = len(local) if costs is None else costs[i]
        assert cost + mult.bit_count() <= bound
        add(result, expand(local, word, mult, prime), weight, prime)
    assert result == {0: 1}


def row_from(rules, triple, prime):
    i, word, mult = triple
    return expand(rules[i][0], word, mult, prime)


def exact(rules, width, degree, prime, costs=None):
    basis = Elimination(prime)
    generated = 0
    for label in products(rules, width, degree, costs):
        basis.insert(row_from(rules, label, prime), label)
        generated += 1
        if 0 in basis.basis:
            break
    positive, witness = basis.certificate()
    report = {"degree": degree, "prime": prime, "positive": positive,
              "generated_rows": generated, "rank_of_rows_examined": len(basis.basis)}
    if positive:
        verify_identity(witness, rules, degree, prime, costs)
        report["identity"] = serialize(witness)
    else:
        assert witness[0] == 1
        for label in products(rules, width, degree, costs):
            original = row_from(rules, label, prime)
            assert sum(c * witness.get(m, 0) for m, c in original.items()) % prime == 0
        report["functional_on_monomials"] = [[names(m), c] for m, c in sorted(witness.items())]
    return report
