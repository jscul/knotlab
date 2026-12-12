"""Ordinary coefficient checks for the block parity identity in sign variables."""

from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import cache
from math import comb

from messages import Model, bit, components, literal_counts, restrict


ONE = {(): F(1)}
HALF = F(1, 2)


def monomial(names, weight=1):
    return {tuple(sorted(names)): F(weight)} if weight else {}


def add(*polynomials):
    output = defaultdict(F)
    for poly in polynomials:
        for term, value in poly.items():
            output[term] += value
    return {term: value for term, value in output.items() if value}


def scale(poly, value):
    return {term: coefficient * value for term, coefficient in poly.items() if coefficient * value}


def multiply(left, right):
    answer = defaultdict(F)
    for a, x in left.items():
        for b, y in right.items():
            answer[tuple(sorted((*a, *b)))] += x * y
    return {term: coeff for term, coeff in answer.items() if coeff}


def product(items):
    out = ONE
    for item in items:
        out = multiply(out, item)
    return out


def minus_one(poly):
    return add(ONE, scale(poly, -1))


def reduce_term(term):
    return tuple(name for name, power in sorted(Counter(term).items()) if power % 2)


def specialize_multiplier(poly, local):
    kept = []
    for term, value in poly.items():
        outside = tuple(n for n in term if n not in local)
        exponent = sum(local[n] for n in term if n in local)
        kept.append(monomial(reduce_term(outside), value * (-1)**exponent))
    return add(*kept)


@cache
def translated_term(term):
    """Expand s=1−2x with repetitions retained."""
    expanded = ONE
    for name, degree in Counter(term).items():
        expanded = multiply(expanded, {(name,) * j: F(comb(degree, j) * (-2)**j)
                                       for j in range(degree + 1)})
    return expanded


def translated(poly):
    return add(*(scale(translated_term(term), value) for term, value in poly.items()))


def sign_indicator(names, word):
    return product(scale(add(ONE, monomial((n,), (-1)**bit(word, i))), HALF)
                   for i, n in enumerate(names))


def bool_indicator(names, word):
    return product(monomial((n,)) if bit(word, i) else minus_one(monomial((n,)))
                   for i, n in enumerate(names))


def sign_axiom(name):
    return add(monomial((name, name)), scale(ONE, -1))


def bool_axiom(name):
    return add(monomial((name, name)), monomial((name,), -1))


def corrections(discrepancy):
    """Return explicit ordinary multipliers for s_e²−1, by telescoping each term."""
    accum, residue = defaultdict(lambda: defaultdict(F)), defaultdict(F)
    for term, value in discrepancy.items():
        counts = Counter(term)
        for name in sorted(counts):
            while counts[name] >= 2:
                counts[name] -= 2
                shorter = tuple(sorted(counts.elements()))
                accum[name][shorter] += value
        rest = tuple(sorted(counts.elements()))
        residue[rest] += value
    assert all(not c for c in residue.values())
    return {n: {m: c for m, c in poly.items() if c} for n, poly in accum.items() if any(poly.values())}


def branch_ports(rules, model, pins, enumerate_physically):
    """Derive the block labels from each actual side, with an ordinary-parity shortcut."""
    port = {}
    residual = restrict(rules, pins)
    for v in range(model.n):
        rest = tuple(w for w in range(model.n) if w != v)
        branches = [tuple(rest[j] for j in component) for component in components(tuple(rules[w] for w in rest))]
        for b, names in model.group_names[v].items():
            branch, = [branch for branch in branches if any(names[0] in rules[w].names for w in branch)]
            if enumerate_physically:
                counts = literal_counts(tuple(rules[w] for w in branch), exterior=names, pins=pins)
                allowed = tuple(word for word, count in enumerate(counts) if count)
                choices = {word.bit_count() % 2 for word in allowed}
                label, = choices
                assert len(allowed) == 2**(len(names) - 1)
            else:
                local = [{code.bit_count() % 2 for code in residual[w].allowed} for w in branch]
                assert all(len(options) == 1 and len(residual[w].allowed) == 2**(len(residual[w].names) - 1)
                           for w, options in zip(branch, local))
                label = sum(next(iter(options)) for options in local) % 2
            port[v, b] = label
    for b, holders in enumerate(model.block_holders, model.n):
        assert sum(port[v, b] for v in holders) % 2 == (len(holders) - 1) % 2
    return port, residual


def separated(nodes, links, center):
    for adjacent in sorted(links[center] & nodes):
        component = {adjacent}
        waiting = [adjacent]
        while waiting:
            old = waiting.pop()
            unseen = links[old] & nodes - component - {center}
            component.update(unseen)
            waiting.extend(unseen)
        yield adjacent, component


def block_identity_multipliers(model, u, z, priority=None):
    """Centroid selectors in the physical sign variables, before any reduction."""
    n = model.n
    linked = defaultdict(set)
    multipliers = {}
    for v, b in model.links:
        linked[v].add(b)
        linked[b].add(v)

    def descend(nodes, outer):
        weight = sum(v < n for v in nodes)
        if not weight:
            return
        for center in sorted(nodes):
            parts = tuple(separated(nodes, linked, center))
            if all(sum(v < n for v in part) * 2 <= weight for _, part in parts):
                break
        else:
            raise AssertionError(("missing centroid", nodes))
        if priority is not None and center >= n:
            parts = tuple(sorted(parts, key=lambda part: priority[part[0]]))
        outside = outer
        if center < n:
            multipliers[center] = outer
            for b, region in parts:
                descend(region, multiply(outside, minus_one(z[center, b])))
                outside = multiply(outside, z[center, b])
        else:
            for v, region in parts:
                descend(region, multiply(outside, z[v, center]))
                outside = multiply(outside, u[v, center])

    descend(set(range(n + len(model.blocks))), ONE)
    assert sorted(multipliers) == list(range(n))
    return multipliers


def terms_count(poly):
    return len(poly)


def max_degree(poly):
    return max(map(len, poly), default=0)


def rows_and_multipliers(rules, pins, enumerate_physically=True, priority=None):
    assert all(rule.k2() for rule in rules)
    model = Model(rules)
    assert set(pins) == set(model.exterior) and model.missing(pins) == 1
    labels, residual = branch_ports(rules, model, pins, enumerate_physically)
    u = {(v, b): monomial(model.group_names[v][b], -(-1)**value) for (v, b), value in labels.items()}
    z = {port: scale(minus_one(variable), HALF) for port, variable in u.items()}
    if priority is not None:
        priority = {v: at for at, v in enumerate(priority)}
    multipliers = block_identity_multipliers(model, u, z, priority)
    rows = []
    for v, rule in enumerate(residual):
        groups = [tuple(rule.names.index(n) for n in model.group_names[v][b]) for b in model.incident_blocks[v]]
        forbidden = []
        for word in range(1 << len(rule.names)):
            if all(sum(bit(word, i) for i in group) % 2 == labels[v, b] for group, b in zip(groups, model.incident_blocks[v])):
                assert word not in rule.allowed
                forbidden.append(sign_indicator(rule.names, word))
                pins_local = {name: bit(word, i) for i, name in enumerate(rule.names)}
                rows.append((rule.names, word, multipliers[v], pins_local))
        assert add(*forbidden) == product(z[v, b] for b in model.incident_blocks[v])
    return rows, {"ports": len(labels), "blocks": len(model.blocks), "holders": model.n, "physical_indicators": len(rows)}


def raw_coefficients(rows, translated_check=False):
    factors = [multiply(m, sign_indicator(ns, w)) for ns, w, m, _ in rows]
    summed = add(*factors)
    repair = corrections(minus_one(summed))
    axiom_products = [multiply(p, sign_axiom(n)) for n, p in repair.items()]
    assert add(summed, *axiom_products) == ONE
    answer = {"tuple_multiplier_occurrences": sum(terms_count(p) for _, _, p, _ in rows),
              "square_axiom_multiplier_occurrences": sum(map(terms_count, repair.values())),
              "expanded_products_occurrences": sum(len(p) for p in (*factors, *axiom_products)),
              "ordinary_degree": max(map(max_degree, (*factors, *axiom_products)), default=0)}
    if translated_check:
        assert all(translated(sign_indicator(ns, w)) == bool_indicator(ns, w) for ns, w, _, _ in rows)
        boolean = [translated(m) for _, _, m, _ in rows]
        correction = {n: scale(translated(p), 4) for n, p in repair.items()}
        terms = [multiply(coef, bool_indicator(ns, w)) for coef, (ns, w, _, _) in zip(boolean, rows)]
        terms.extend(multiply(p, bool_axiom(n)) for n, p in correction.items())
        assert add(*terms) == ONE
        answer["translated_boolean"] = {"tuple_multiplier_occurrences": sum(map(len, boolean)),
                                         "boolean_axiom_multiplier_occurrences": sum(map(len, correction.values())),
                                         "expanded_products_occurrences": sum(map(len, terms)),
                                         "ordinary_degree": max(map(max_degree, terms), default=0)}
    return answer, summed, repair


def squarefree_coefficients(rows, expand_example=False):
    polynomials = [specialize_multiplier(m, local) for _, _, m, local in rows]
    factors = []
    for co, (ns, word, _, _) in zip(polynomials, rows):
        assert all(set(term).isdisjoint(ns) for term in co)
        factors.append(multiply(co, sign_indicator(ns, word)))
    assert add(*factors) == ONE
    mono = all(len(p) <= 1 for p in polynomials)
    answer = {"ordinary_degree": max(map(max_degree, factors), default=0),
              "sign_multiplier_occurrences": sum(map(len, polynomials)),
              "largest_sign_multiplier_support": max(map(max_degree, polynomials), default=0),
              "sign_multipliers_are_monomials": mono}
    if mono:
        answer["boolean_multiplier_occurrences"] = sum(1 << len(term) for poly in polynomials for term in poly)
        if expand_example:
            assert sum(len(translated(p)) for p in polynomials) == answer["boolean_multiplier_occurrences"]
    return answer
