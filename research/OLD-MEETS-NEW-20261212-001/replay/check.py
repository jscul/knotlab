"""Read the one-zero groups from two measurements and replay their physical checks."""

import argparse
import importlib.util
import json
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction as F
from functools import cache
from itertools import combinations, product
from pathlib import Path


HERE = Path(__file__).resolve().parent
COUNTS = HERE.parents[1] / "TWO-COUNTS-20261212-001"


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


FIRST = load("two_count_physical_reference", COUNTS / "first/check.py")
ORIENTATION = load("two_count_orientation_rule", COUNTS / "orientation/check.py")
MARKED = load("one_zero_fixture", COUNTS / "reduced/marked.py")
TREE = load("physical_tree_oracle", COUNTS / "tree/trees.py")
HALF = F(1, 2)
WEIGHTS = {2: F(1), 5: F(14, 15), 6: F(30, 31)}


@dataclass
class Reading:
    active: tuple[int, ...]
    classes: tuple
    arms: tuple
    q_groups: tuple
    arm_for: dict
    q_for: dict
    h: dict

    def permits(self, *names):
        if not all(n in self.arm_for for n in names):
            return False
        return len({self.arm_for[n] for n in names}) <= 2 or len({self.q_for[n] for n in names}) == 3


def read(table, paid):
    """Only the named complete (d,u) tables and the paid pair enter here."""
    active, = (c for c in ORIENTATION.components(table.names, lambda a, b: table.value(a, b)[0] < HALF)
               if set(paid) <= set(c))
    classes = tuple(ORIENTATION.components(active, lambda a, b: table.value(a, b)[0] == 0))
    by_name = {n: WEIGHTS[len(g)] for g in classes for n in g}
    overlaps = ORIENTATION.predict(active, {p: table.values[p] for p in combinations(active, 2)})
    h = {p: 2 * (o.equal_overlap + o.unequal_overlap) for p, o in overlaps.items()}

    def normalized(a, b):
        return h[FIRST.pair(a, b)] / (by_name[a] * by_name[b])

    between_classes = {}
    for i, j in combinations(range(len(classes)), 2):
        v = normalized(classes[i][0], classes[j][0])
        assert all(normalized(a, b) == v for a, b in product(classes[i], classes[j]))
        between_classes[i, j] = v
    groups_of_classes = ORIENTATION.components(range(len(classes)), lambda i, j: between_classes[FIRST.pair(i, j)] == 1)
    arms = tuple(tuple(sorted(n for c in g for n in classes[c])) for g in groups_of_classes)
    between_arms = {}
    for i, j in combinations(range(len(arms)), 2):
        values = {between_classes[FIRST.pair(a, b)] for a, b in product(groups_of_classes[i], groups_of_classes[j])}
        assert len(values) == 1
        value, = values
        assert value < 1
        between_arms[i, j] = value
    largest = {i: max(between_arms[FIRST.pair(i, j)] for j in range(len(arms)) if i != j) for i in range(len(arms))}
    q_groups = tuple(ORIENTATION.components(range(len(arms)), lambda i, j: between_arms[FIRST.pair(i, j)] == largest[i]))
    assert len(q_groups) >= 3 and all(len(group) >= 2 for group in q_groups)
    arm_for = {n: i for i, group in enumerate(arms) for n in group}
    q_for = {n: i for i, g in enumerate(q_groups) for j in g for n in arms[j]}
    assert all((value == largest[i]) == (value == largest[j]) == (q_for[arms[i][0]] == q_for[arms[j][0]])
               for (i, j), value in between_arms.items())
    return Reading(active, classes, arms, q_groups, arm_for, q_for, h)


def fixture(parameters, wide=False):
    tape = MARKED.Tape()
    for tag, a, b in [('A', 'S', 'S'), ('v', 'S', 'A'), ('B', 'v', 'v'), ('U', 'v', 'v'), ('W', 'v', 'U'),
                      ('X', 'v', 'U'), ('D', 'W', 'W'), ('E', 'W', 'W'), ('F', 'D', 'D'), ('G', 'W', 'D'),
                      ('H', 'E', 'F'), ('I', 'U', 'U'), ('J', 'U', 'U')]:
        tape.make(tag, a, b)

    def equip(z, m, expand):
        if expand:
            tape.make(z + '.H', z, z)
            tape.make(z + '.K1', z, z + '.H')
            tape.make(z + '.K2', z, z + '.H')
            tape.make(z + '.K3', z + '.H', z + '.K1')
            tape.make(z + '.K4', z + '.H', z + '.K2')
            tape.make(z + '.F', z + '.K3', z + '.K4')
        else:
            tape.make(z + '.K', z, z)
            tape.make(z + '.L', z, z + '.K')
            tape.make(z + '.M', z, z + '.L')
        if m > 2:
            tape.make(z + '.N', z, z)
            equip(z + '.N', m - 1, False)

    for z, m in zip(('B', 'I', 'J', 'X'), parameters):
        equip(z, m, wide and z == 'B')
    state = FIRST.POLICY.seed()
    checks = []
    for i, (role, a, b) in enumerate(tape.steps):
        state, _, verdict = FIRST.write(state, (a, b), i)
        checks.append(verdict)
    return tape, state, checks


class TripleOracle:
    """Check the four common rows in the actual incidence tree, before reducing it."""

    def __init__(self, tape):
        self.sizes, _ = tape.state
        self.adj = TREE.adj(tape.state)
        self.owner = {n: k for k, group in enumerate(tape.remaining) for n in group}

    def is_knot(self, v):
        return v < len(self.sizes)

    def loose(self, v):
        return self.sizes[v] if self.is_knot(v) else 0

    def ports(self, v, exclude=(), used=0):
        assert used <= self.loose(v)
        sides = [TREE.ONE] * (self.loose(v) - used)
        sides.extend(self.message(w, v) for w in self.adj[v] if w not in exclude)
        return tuple(sorted(sides))

    @cache
    def message(self, v, parent):
        ports = self.ports(v, (parent,))
        change = sum(t[2] for t in ports) % 2
        return TREE.local(self.is_knot(v), self.loose(v) + len(self.adj[v]), ports, (change,))

    @cache
    def route(self, src, dst):
        queue = [src]
        previous = {src: None}
        for v in queue:
            if v == dst:
                break
            for w in self.adj[v]:
                if w not in previous:
                    previous[w] = v
                    queue.append(w)
        path = [dst]
        while path[-1] != src:
            path.append(previous[path[-1]])
        return tuple(reversed(path))

    @cache
    def arm_can_flip(self, center, holder):
        path = self.route(center, holder)
        t = TREE.I
        for j, v in enumerate(path[1:], 1):
            prev = path[j - 1]
            end = v == holder
            nxt = None if end else path[j + 1]
            signs = (self.message(prev, v)[2], 1 if end else self.message(nxt, v)[2])
            sides = self.ports(v, (prev, nxt), int(end))
            _, both = TREE.local(self.is_knot(v), self.loose(v) + len(self.adj[v]), sides, signs)
            t = TREE.multiply(t, both)
        return any(t)

    @cache
    def at_holders(self, holders):
        a, b, c = holders
        center, = set(self.route(a, b)) & set(self.route(b, c)) & set(self.route(a, c))
        rays = [self.route(center, k)[1] for k in holders if k != center]
        loose = 3 - len(rays)
        assert len(rays) == len(set(rays))
        if any(not self.arm_can_flip(center, k) for k in holders if k != center):
            return False
        side = self.ports(center, rays, loose)
        if not self.is_knot(center):
            return all(a or b for a, b, _ in side)
        marked_changes = [1 if k == center else self.message(self.route(center, k)[1], center)[2] for k in holders]
        forbidden = {tuple(marked_changes) + tuple(t[2] for t in side), (0,) * (3 + len(side))}
        choices = [[bit for bit in (0, 1) if s[bit]] for s in side]
        return any(all(bits + rest not in forbidden for bits in product((0, 1), repeat=3)
                       if sum(bits + rest) % 2 == 0) for rest in product(*choices))

    def permits(self, *names):
        return self.at_holders(tuple(sorted(self.owner[n] for n in names)))


def literal_triple(state, a, b, c):
    d = FIRST.DIAGRAM()
    h = d.negate(state.dd.copy_to(state.allowed, d))
    return bool(d.all([h, *(FIRST.POLICY.flip(d, h, {i, j}) for i, j in combinations((a, b, c), 2))]))


def full_triples(tape, state, reading):
    oracle = TripleOracle(tape)
    totals = Counter()
    first_by_case = {}
    for triple in combinations(reading.active, 3):
        arms = len({reading.arm_for[x] for x in triple})
        qs = len({reading.q_for[x] for x in triple})
        case = (arms, qs)
        p = reading.permits(*triple)
        q = oracle.permits(*triple)
        if p != q:
            return {"mismatch": triple, "predicted": p, "tree_oracle": q, "literal": literal_triple(state, *triple)}
        if case not in first_by_case:
            assert q == literal_triple(state, *triple)
            first_by_case[case] = triple
        totals[case, q] += 1
    return {"all_labelled_triples": sum(totals.values()),
            "totals_by_number_of_arms_Qs_permission": [[*case, verdict, n] for (case, verdict), n in sorted(totals.items())],
            "literal_control_triples": sorted(first_by_case.values()), "mismatch": None}


def successors(tape, state, reading, paid):
    child, birth, trial = FIRST.write(state, paid, len(tape.steps))
    output, _ = FIRST.measurements(child)
    exact = {n: output.value(n, birth.output[0])[0] < HALF for n in state.live - set(paid)}
    predicted = {n: reading.permits(*paid, n) for n in exact}
    return child, output, birth, {"registered_birth": trial, "permitted_survivors": sorted(n for n, yes in exact.items() if yes),
                                  "tested_survivors": len(exact),
                                  "different_survivors": sorted(n for n in exact if exact[n] != predicted[n])}


def survivor_trials(child, post, birth, reading, written):
    fresh = birth.output[0]
    assert all(post.value(fresh, n)[0] == 0 for n in birth.output[1:])
    old = child.live - set(birth.output)
    classes = ORIENTATION.components(old, lambda i, j: post.value(i, j)[0] == 0)
    receipts = []
    for group in classes:
        n = group[0]
        trial = FIRST.POLICY.trial(FIRST.pair(n, fresh), written + 1)
        written_state, receipt = child.attempt(trial)
        good = written_state is not None
        del written_state
        assert receipt["whole_K1_K2_K3"] == [good, True, True]
        assert all(reading.permits(*birth.pair, a) == good for a in group)
        receipts.append({"survivors_interchangeable_in_full_relation": group, "representative_trial": receipt})
    return receipts


def quartet_products(tape, reading, parameters, branch):
    b, i, j, x = parameters
    a_name = tape.name("S", 4)
    b_name = tape.name("B" + ".N" * (b - 2), 5)
    c_name = tape.name(branch, 5)
    d_name = tape.name("X.K", 2)
    h = lambda u, v: reading.h[FIRST.pair(u, v)]
    values = [h(a_name, b_name) * h(c_name, d_name), h(a_name, c_name) * h(b_name, d_name),
              h(a_name, d_name) * h(b_name, c_name)]
    c = F(1 + (i + j) * x, i + j + x)
    assert values[1] == values[2] and values[0] / values[1] == (1 + (b + 1)) / (1 + c)
    return {"quartet": (a_name, b_name, c_name, d_name), "products": values,
            "zero_odds_from_center_and_sum_on_side": (c, b + 1), "all_products_equal": len(set(values)) == 1}


def quartet_control(tape, state, matrix, reading, child, post, birth):
    i, s, k, l = [tape.name(role, i) for role, i in [('S', 4), ('B', 5), ('I', 5), ('X.K', 2)]]
    h = lambda a, b: reading.h[FIRST.pair(a, b)]
    products = (h(i, s) * h(k, l), h(i, k) * h(s, l), h(i, l) * h(s, k))
    assert len(set(products)) == 1 and products[0] == F(196, 6075)
    shares = [matrix.value(*p)[1] for p in ((25, 26), (79, 80))]
    ratios = [h(v, i) * h(v, l) / h(i, l) for v in (s, k)]
    assert shares == [F(5, 6), F(31, 36)] and ratios == [F(1, 3), F(4, 27)]
    controls = []
    for k, expected in ((s, False), (l, True)):
        choice = FIRST.POLICY.trial(FIRST.pair(k, birth.output[0]), len(tape.steps) + 1)
        after, receipt = child.attempt(choice)
        assert bool(after) == expected and receipt["whole_K1_K2_K3"] == [expected, True, True]
        assert literal_triple(state, *birth.pair, k) == expected == reading.permits(*birth.pair, k)
        controls.append({"old_name": k, "new_name": birth.output[0], "d_u_after_registered_birth": post.value(k, birth.output[0]),
                         "physical_trial": receipt})
    return {"quartet": (i, s, 79, l), "three_products": products, "free_pair_unequal_shares": shares,
            "derived_ratios": ratios, "distinguished_old_names": controls}


def profile(reading):
    return {"active_names": reading.active, "classes_from_zero_d": reading.classes, "arms_from_normalized_h": reading.arms,
            "Q_groups_as_arm_indices": reading.q_groups, "Q_sizes": sorted(map(len, reading.q_groups))}


def run(parameters, *, wide=False, triple_check=False, main=False):
    tape, state, receipts = fixture(parameters, wide)
    mark = "I" if parameters[1] == 2 else "J"
    paid = FIRST.pair(tape.name('S', 4), tape.name(mark, 5))
    matrix, factors = FIRST.measurements(state)
    reading = read(matrix, paid)
    weights = (parameters[0] + 1, parameters[1] + parameters[2], parameters[3])
    assert sorted(map(len, reading.q_groups)) == sorted(weights)
    child, post, birth, after = successors(tape, state, reading, paid)
    assert not after["different_survivors"], after
    data = {"G_parameters_B_I_J_X": parameters, "expanded_first_B_arm": wide, "written_births": len(tape.steps),
            "physical_birth_checks": receipts, "available_components": sorted(len(g) for _, _, g in factors),
            "recognition": profile(reading), "paid_pair": paid, "after": after,
            "measured_quartet": quartet_products(tape, reading, parameters, mark)}
    if triple_check:
        data["triple_oracle"] = full_triples(tape, state, reading)
    if main:
        sample = json.loads((COUNTS / "reduced/marked.json").read_text())["tie"]
        assert sample["writes"] == tape.steps and paid == (4, 79)
        data["quartet"] = quartet_control(tape, state, matrix, reading, child, post, birth)
        data["physical_trial_classes_covering_all_survivors"] = survivor_trials(child, post, birth, reading, len(tape.steps))
    return tape, matrix, reading, paid, post, birth, data


def matching(a, b):
    _, m1, p1, paid1, measured_after1, birth1, data1 = a
    _, m2, p2, paid2, measured_after2, birth2, data2 = b
    l1, l2 = FIRST.Layout.make(m1), FIRST.Layout.make(m2)
    layout_map = next(l1.maps(l2, paid1, paid2))
    correspondence = FIRST.lift(l1, l2, layout_map, paid1, paid2)
    assert FIRST.discrepancy(m1, m2, correspondence) is None
    assert {correspondence[n] for n in paid1} == set(paid2)
    assert {correspondence[n] for n in data1["after"]["permitted_survivors"]} == set(data2["after"]["permitted_survivors"])
    mapped = {n: x for n, x in correspondence.items() if n not in paid1}
    different_counts = FIRST.discrepancy(measured_after1, measured_after2, mapped | dict(zip(birth1.output, birth2.output)))
    assert all(p1.permits(*paid1, n) == p2.permits(*paid2, v) for n, v in mapped.items())
    return {"first_paid_pair": paid1, "second_paid_pair": paid2, "all_available_names_map": correspondence,
            "survivors_compared_under_one_measurement_only_map": len(mapped), "matching_preserves_permission": True,
            "first_corresponding_post_birth_count_difference": different_counts}


def boundary_blind(a, b):
    parts = []
    for tape, matrix, reading, _, _, _, record in (a, b):
        arm_roles = ("B.K1", "B.K2", "B.K3", "B.K4", "B.F")
        extended = tuple(tuple(tape.remaining[tape.sites[r]]) for r in arm_roles)
        assert sorted(map(len, extended)) == [5, 5, 5, 5, 6]
        inside = tuple(n for g in extended for n in g)
        assert set(inside) == set(reading.arms[reading.arm_for[inside[0]]])
        m_b, m_i, m_j, m_x = record["G_parameters_B_I_J_X"]
        free_role = "B" + ".N" * (m_b - 2)
        free = tuple(tape.remaining[tape.sites[free_role]])
        assert len(free) == 2 and reading.q_for[free[0]] == reading.q_for[inside[0]]
        pzero = 1 - matrix.value(*free)[1]
        q, u, v = m_b + 1, m_i + m_j, m_x
        assert pzero == F(u + v, q * u + q * v + u * v + 1)
        parts.append({"parameters": record["G_parameters_B_I_J_X"], "extended_arm_groups": extended,
                      "free_pair_calibration": free, "free_pair_d_u": matrix.value(*free), "common_zero_probability": pzero,
                      "internal_d_u": [matrix.value(i, j) for i, j in combinations(inside, 2)]})
    first, second = parts
    assert first["common_zero_probability"] != second["common_zero_probability"]
    assert first["internal_d_u"] == second["internal_d_u"]
    colors = [[d, u, count] for (d, u), count in sorted(Counter(first["internal_d_u"]).items())]
    for p in parts:
        del p["internal_d_u"]
    return {"both_physical_histories": parts, "matched_internal_pairs": 325,
            "internal_d_u_and_pair_counts": colors, "same_d_u_on_every_internal_pair": True,
            "different_boundary_probabilities": True}


def rename_one(result):
    _, matrix, reading, paid, _, _, _ = result
    rename = dict(zip(matrix.names, reversed(range(7000, 7000 + 3 * len(matrix.names), 3))))
    anon = FIRST.Matrix(tuple(sorted(rename.values())),
                        {FIRST.pair(rename[a], rename[b]): color for (a, b), color in matrix.values.items()})
    paid_new = tuple(rename[n] for n in paid)
    copied = read(anon, paid_new)
    assert {frozenset(rename[n] for n in g) for g in reading.arms} == set(map(frozenset, copied.arms))
    assert all(reading.permits(*paid, n) == copied.permits(*paid_new, rename[n]) for n in matrix.names if n not in paid)
    return {"renaming": rename, "same_arm_partition_and_all_permitted_survivors": True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true", help="time the smallest normal fixture, including its triple oracle")
    args = parser.parse_args()
    if args.pilot:
        pilot = run((2, 2, 2, 2), triple_check=True)
        print(json.dumps(pilot[-1], default=str, indent=2))
        return
    original = run((2, 2, 3, 7), main=True, triple_check=True)
    a, b = (run(v) for v in ((2, 2, 3, 3), (2, 3, 2, 3)))
    blind_a, blind_b = (run(v, wide=True) for v in ((2, 2, 2, 2), (3, 2, 2, 2)))
    data = {"registered_history": original[-1], "matched_variations": [a[-1], b[-1]],
            "measurement_only_marked_matching": matching(a, b), "changed_numbering": rename_one(a),
            "expanded_arm_variations": [blind_a[-1], blind_b[-1]],
            "blind_internal_measurements": boundary_blind(blind_a, blind_b)}
    print(json.dumps(data, default=str, indent=2))


if __name__ == "__main__":
    main()
