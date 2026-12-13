"""Physical replay of a one-zero restriction with three balanced branches."""

import argparse
import importlib.util
import json
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path


HERE = Path(__file__).resolve().parent
COUNTS = HERE.parents[1] / "TWO-COUNTS-20261212-001"
TAPE = ((1, 2), (3, 9), (4, 10), (5, 21), (11, 27), (15, 16), (17, 39), (18, 45), (40, 51), (41, 57))
PAID = (6, 42)
PORT_REVERSALS = (1, 0, 1)
HALF = Fraction(1, 2)
TWO_THIRDS = Fraction(2, 3)


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


FIRST = load("two_count_physical_reference", COUNTS / "first/check.py")
ORIENTATION = load("two_count_orientation_rule", COUNTS / "orientation/check.py")
components = ORIENTATION.components
pair = FIRST.pair


def trace(tape):
    state = FIRST.POLICY.seed()
    receipts = []
    for n, inputs in enumerate(tape):
        state, _, receipt = FIRST.write(state, inputs, n)
        receipts.append(receipt)
    return state, receipts


def predict(table, paid):
    """Read a component in the three balanced branch case from named (d,u)."""
    acting, = (c for c in components(table.names, lambda i, j: table.value(i, j)[0] < HALF)
               if set(paid) <= set(c))
    classes = components(acting, lambda i, j: table.value(i, j)[0] == 0)
    overlaps = ORIENTATION.predict(table.names, table.values)
    h = {p: 2 * (row.equal_overlap + row.unequal_overlap) for p, row in overlaps.items()}
    weights = []
    for group in classes:
        s = len(group)
        same = {h[p] for p in combinations(group, 2)}
        if same == {Fraction(1)}:
            weights.append(Fraction(1))
        else:
            assert 3 <= s <= 6
            weights.append(Fraction(2 ** s - 4, 2 ** s - 2))
    normalized = {}
    for i, j in combinations(range(len(classes)), 2):
        value, = {h[pair(a, b)] / (weights[i] * weights[j]) for a, b in product(classes[i], classes[j])}
        normalized[i, j] = value
    arms = components(range(len(classes)), lambda i, j: normalized[pair(i, j)] == 1)
    assert len(arms) == 3
    arm_for = {name: index for index, arm in enumerate(arms) for i in arm for name in classes[i]}
    assert all(value == TWO_THIRDS for (i, j), value in normalized.items()
               if arm_for[classes[i][0]] != arm_for[classes[j][0]])
    mixed_threes = [set(g) for i, g in enumerate(classes) if len(g) == 3 and weights[i] < 1]

    def meets(old):
        triple = {*paid, old}
        return len({arm_for[name] for name in triple}) < 3 and all(len(triple & g) < 2 for g in mixed_threes)

    permitted = {old for old in set(acting) - set(paid) if meets(old)}
    return classes, arms, h, weights, permitted


def physical_modes(d, h, names, arms):
    conditions = [tuple(d.parity(group, p) for p in (0, 1)) for group in arms]
    counts = {}
    for bits in product((0, 1), repeat=len(arms)):
        selected = d.all([h, *(rows[bit] for rows, bit in zip(conditions, bits))])
        count = d.count(selected, names)
        assert (count > 0) == permits_ports(bits)
        counts[''.join(map(str, bits))] = count
    assert len({c for c in counts.values() if c > 0}) == 1
    return counts


def permits_ports(parities):
    return sum(bit ^ rev for bit, rev in zip(parities, PORT_REVERSALS)) == 2


def internal_counts(state, table, group):
    # Keep the rest of the physical relation so each conditional count retains its full word weighting.
    d = FIRST.DIAGRAM()
    h = d.negate(state.dd.copy_to(state.allowed, d))
    modes = [d.both(h, d.parity(group, p)) for p in (0, 1)]
    counts = [d.count(mode, state.live) for mode in modes]
    assert min(counts) > 0
    tally = 0
    for i, j in combinations(group, 2):
        conditional = [FIRST.count_pair(d, mode, state.live, count, i, j) for mode, count in zip(modes, counts)]
        assert conditional[0] == conditional[1] == table.value(i, j), (i, j, conditional, table.value(i, j))
        tally += 1
    return tally


def direct_h(d, missing, names, mass, p):
    surviving = d.both(missing, FIRST.POLICY.flip(d, missing, set(p)))
    return Fraction(d.count(surviving, names), mass)


def direct_offers(state, expected):
    after, birth, receipt = FIRST.write(state, PAID, len(TAPE))
    offers, refused = [], []
    for old in sorted(state.live - set(PAID)):
        good = old in expected
        for new in birth.output:
            proposal = FIRST.POLICY.trial(pair(old, new), len(TAPE) + 1)
            current, trial = after.attempt(proposal)
            assert (current is not None) == good and trial["whole_K1_K2_K3"] == [good, True, True]
        (offers if good else refused).append(old)
    assert birth.output[0] == 69 and 22 in offers and 19 in refused
    return {"paid_birth": receipt, "trials": (len(offers) + len(refused)) * len(birth.output),
            "permitted_with_each_fresh_name": offers, "refused_with_each_fresh_name": refused}


def run(pilot):
    state, receipts = trace(TAPE[:4] if pilot else TAPE)
    table, _ = FIRST.measurements(state)
    d = FIRST.DIAGRAM()
    missing = d.negate(state.dd.copy_to(state.allowed, d))
    total = d.count(missing, state.live)
    if pilot:
        sample = list(table.values)[:12]
        overlaps = ORIENTATION.predict(table.names, table.values)
        for p in sample:
            overlap = overlaps[p]
            assert direct_h(d, missing, state.live, total, p) == 2 * (overlap.equal_overlap + overlap.unequal_overlap)
        return {"births": len(receipts), "measured_pairs": len(table.values), "physical_h_compared": len(sample)}
    classes, arms, h, weights, expected = predict(table, PAID)
    assert set(map(len, classes)) == {2, 3, 5, 6}
    groups = [tuple(sorted(n for c in arm for n in classes[c])) for arm in arms]
    assert groups == [(6, 7, 8, 12, 13, 14, *range(22, 27), *range(28, 39)), (19, 20), (42, 43, 44, *range(46, 51),
                       *range(52, 57), *range(58, 63), *range(63, 69))]
    free = d.all(d.weight(g, range(1, len(g))) for g, w in zip(classes, weights) if w != 1)
    modes = physical_modes(d, missing, state.live, groups)
    permitted_modes = d.any(d.all(d.parity(g, p) for g, p in zip(groups, bits))
                            for bits in product((0, 1), repeat=3) if permits_ports(bits))
    assert missing == d.both(free, permitted_modes)
    for group in groups:
        fillings = d.all(d.weight(classes[c], range(1, len(classes[c]))) for c in range(len(classes))
                         if weights[c] != 1 and classes[c][0] in group)
        assert d.count(d.both(fillings, d.parity(group, 0)), group) == d.count(d.both(fillings, d.parity(group, 1)), group)
    assert total == sum(modes.values()) == 30_264_580_800_000
    for p, hp in h.items():
        assert direct_h(d, missing, state.live, total, p) == hp
    selected = {(19, 20): (0, TWO_THIRDS, 1), (6, 42): (Fraction(19, 54), HALF, Fraction(8, 27)),
                (6, 22): (Fraction(17, 90), HALF, Fraction(28, 45)),
                (6, 19): (Fraction(5, 18), HALF, Fraction(4, 9))}
    assert all((*table.value(*p), h[p]) == readings for p, readings in selected.items())
    invariant = {str(g[0]): internal_counts(state, table, g) for g in groups if len(g) > 2}
    rename = {n: 300 - 3 * n for n in table.names}
    renamed = FIRST.Matrix(tuple(sorted(rename.values())), {pair(rename[i], rename[j]): v for (i, j), v in table.values.items()})
    assert predict(renamed, tuple(sorted(map(rename.get, PAID))))[-1] == {rename[old] for old in expected}
    return {"actual_births": receipts, "classes": classes, "arms": groups, "port_reversals": PORT_REVERSALS,
            "arm_parity_masses": modes, "missing_words": total,
            "unconditioned_and_conditioned_pairs_equal": invariant, "all_literal_h_compared": len(h),
            "selected_d_u_h": [[p, v] for p, v in selected.items()], "renaming_preserved_permissions": True,
            "same_arm_normalized_h": 1, "different_arm_normalized_h": TWO_THIRDS,
            "full_missing_list_matches": True, "next_comparison": direct_offers(state, expected)}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--pilot", action="store_true")
    print(json.dumps(run(ap.parse_args().pilot), indent=2, default=str))
