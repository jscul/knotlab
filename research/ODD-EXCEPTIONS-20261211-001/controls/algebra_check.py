"""Exact characteristic-two identities and small duals on physical names."""

from collections import defaultdict
from itertools import combinations, product

from messages import Model, bit, e8, literal_counts, ownership, restrict


ZERO = frozenset()
ONE = frozenset((0,))


def add(*polynomials):
    result = set()
    for polynomial in polynomials:
        result.symmetric_difference_update(polynomial)
    return frozenset(result)


def squarefree_product(left, right):
    result = set()
    for a in left:
        for b in right:
            term = a | b
            if term in result:
                result.remove(term)
            else:
                result.add(term)
    return frozenset(result)


def selected_mask(word, names):
    return sum(1 << name for i, name in enumerate(names) if bit(word, i))


def value(poly, ones):
    return sum(not term & ~ones for term in poly) % 2


def indicators(monomial_rows, residual):
    """Expand original pinned tuple multiples as ordinary multilinear polynomials."""
    summed = set()
    highest, count = 0, 0
    for v, local_test, multiplier in monomial_rows:
        row = residual[v]
        local = sum(1 << name for name in row.names)
        for word in range(1 << len(row.names)):
            ones = selected_mask(word, row.names)
            if not value(local_test, ones):
                continue
            assert word not in row.allowed
            exterior = set()
            for term in multiplier:
                if term & local & ~ones == 0:
                    reduced = term & ~local
                    if reduced in exterior:
                        exterior.remove(reduced)
                    else:
                        exterior.add(reduced)
            if not exterior:
                continue
            assert all(term & local == 0 for term in exterior)
            highest = max(highest, len(row.names) + max(term.bit_count() for term in exterior))
            count += 1
            local_poly = {ones}
            for name in row.names:
                if not ones & (1 << name):
                    local_poly.update({term | (1 << name) for term in local_poly})
            # The two factors use disjoint names, so these are ordinary monomials.
            summed.symmetric_difference_update(term | local_term for term in exterior for local_term in local_poly)
    assert summed == ONE
    return {"degree_of_verified_original_indicator_identity": highest, "nonzero_tuple_multiples": count}


def visit_parts(vertices, graph, removed):
    for neighbor in sorted(graph[removed] & vertices):
        region = {neighbor}
        pending = [neighbor]
        while pending:
            current = pending.pop()
            added = graph[current] & vertices - region - {removed}
            region.update(added)
            pending.extend(added)
        yield neighbor, region


def balanced_identity(rules, pins):
    model = Model(rules)
    certificate, = model.certificates(pins)
    n = len(rules)
    residual = restrict(rules, pins)
    graph = defaultdict(set)
    forms = {}
    local = [ONE for _ in rules]
    for (v, b), label in certificate.items():
        graph[v].add(b)
        graph[b].add(v)
        form = frozenset(1 << name for name in model.group_names[v][b])
        forms[v, b] = form if label else form | ONE
        local[v] = squarefree_product(local[v], forms[v, b])
    rows = []

    def descend(vertices, multiplier):
        weight = sum(v < n for v in vertices)
        if weight == 0:
            return
        for center in sorted(vertices):
            parts = tuple(visit_parts(vertices, graph, center))
            if all(2 * sum(v < n for v in part) <= weight for _, part in parts):
                break
        else:
            raise AssertionError("no weighted centroid")
        if center < n:
            rows.append((center, local[center], multiplier))
            prefix = multiplier
            for block, remaining in parts:
                selector = squarefree_product(prefix, add(ONE, forms[center, block]))
                descend(remaining, selector)
                prefix = squarefree_product(prefix, forms[center, block])
        else:
            for holder, remaining in parts:
                descend(remaining, squarefree_product(multiplier, forms[holder, center]))

    descend(set(range(n + len(model.blocks))), ONE)
    assert len(rows) == n
    result = indicators(rows, residual)
    d = max(map(lambda row: len(row.names), residual))
    k = max(1, max(map(len, model.incident_blocks)))
    degree_bound = d + k * (n.bit_length() - 1)
    assert result["degree_of_verified_original_indicator_identity"] <= degree_bound
    omission_counts = [literal_counts(rules[:i] + rules[i + 1:], exterior=(), pins=pins)[0] for i in range(n)]
    assert all(omission_counts)
    return {**result, "stated_bound": degree_bound, "hidden_arity": d, "all_omissions_completable": True}


def sharp_tree(height):
    roster = [tuple(range(8))]
    pins = dict.fromkeys(roster[0][4:], 0)
    core, auxiliary = {(): 0}, {}

    def birth(use):
        start = max(roster[-1]) + 1
        roster.append((*use, *range(start, start + 6)))
        return len(roster) - 1

    for layer in range(height + 1):
        for path in product((0, 1), repeat=layer):
            current = roster[core[path]]
            fresh = current[2:] if path else current[:4]
            if layer == height:
                pins.update(zip(fresh, (1, 1, 0, 0, 0, 0)))
            else:
                for branch in (0, 1):
                    core[(*path, branch)] = birth(fresh[2 * branch:2 * branch + 2])
                if path:
                    auxiliary[path] = birth(fresh[4:])
                    pins.update(zip(roster[auxiliary[path]][2:], (1, 0, 0, 0, 0, 0)))
    return tuple(e8(row) for row in roster), core, auxiliary, pins


def upper_sharp(rules, core, auxiliary, pins, height):
    residual = restrict(rules, pins)

    def port(holder):
        return frozenset(1 << name for name in rules[holder].names[:2])

    rows = []

    def descend(path, multiplier):
        holder = core[path]
        incoming = port(holder) if path else ZERO
        if len(path) == height:
            rows.append((holder, add(ONE, incoming), multiplier))
            return
        left, right = (*path, 0), (*path, 1)
        left_port, right_port = port(core[left]), port(core[right])
        extra = port(auxiliary[path]) if path else ZERO
        local = squarefree_product(add(incoming, left_port, extra), right_port)
        rows.append((holder, local, multiplier))
        descend(left, multiplier)
        descend(right, squarefree_product(multiplier, add(incoming, left_port)))
        if path:
            rows.append((auxiliary[path], extra, squarefree_product(multiplier, right_port)))

    descend((), ONE)
    result = indicators(rows, residual)
    assert result["degree_of_verified_original_indicator_identity"] == height + 7
    return result


def lower_sharp(rules, core, auxiliary, pins, height):
    residual = restrict(rules, pins)
    predecessor_paths = tuple(product((0, 1), repeat=height - 1))
    points = (1 << len(predecessor_paths)) - 1
    full = (1 << points) - 1
    supports = {}
    for path, holder in core.items():
        if not path:
            continue
        x, y = rules[holder].names[:2]
        supports[x] = 0
        descendants = sum(1 << i for i, leaf_parent in enumerate(predecessor_paths) if leaf_parent[:len(path)] == path)
        supports[y] = sum(1 << word for word in range(points) if word & descendants == descendants)
    for holder in auxiliary.values():
        x, y = rules[holder].names[:2]
        supports[x] = supports[y] = 0
    assert set(supports) == {name for row in residual for name in row.names}
    assert full.bit_count() % 2 == 1
    threshold = height + 6
    tested = 0
    nonzero = []
    for holder, row in enumerate(residual):
        for word in range(1 << len(row.names)):
            if word in row.allowed:
                continue
            weight = full
            for i, name in enumerate(row.names):
                weight &= supports[name] if bit(word, i) else full ^ supports[name]
            if not weight:
                continue
            nonzero.append((holder, word))
            outside = sorted(set(supports) - set(row.names))
            for degree in range(threshold - len(row.names) + 1):
                for monomial in combinations(outside, degree):
                    values = weight
                    for name in monomial:
                        values &= supports[name]
                    assert values.bit_count() % 2 == 0
                    tested += 1
    assert [holder for holder, _ in nonzero] == [core[path] for path in predecessor_paths]
    return {"degree_excluded_by_exact_dual": threshold, "nonzero_corners_on_test_points": nonzero,
            "test_points": points, "products_with_nonzero_corner_tested": tested}


def sharp_identity(height):
    rules, core, auxiliary, pins = sharp_tree(height)
    model = Model(rules)
    assert set(model.exterior) == set(pins) and model.missing(pins) == 1
    upper = upper_sharp(rules, core, auxiliary, pins, height)
    lower = lower_sharp(rules, core, auxiliary, pins, height)
    if height == 2:
        assert literal_counts(rules, pins=pins) == [0]
    return {"height": height, "physical_knots": len(rules), "hidden_names": len(ownership(rules)) - len(pins),
            "internal_knots_with_both_constants_available": len(auxiliary), **upper, **lower}
