"""Replay legal eight-name releases and check pinned physical rows."""

import argparse
import json
import sys
from collections import Counter
from copy import deepcopy
from itertools import combinations, product
from pathlib import Path
from subprocess import run

from pysat.solvers import Solver


sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "LIVE-READING-20261211-001" / "replay"))
from diagram import Diagram


WORDS8 = tuple(product((0, 1), repeat=8))
PRODUCT_ROWS = ((0, 0, 0), (0, 0, 1), (0, 1, 0), (1, 1, 1))


def allowed(weight):
    return weight in (0, 8) or weight % 2 == 1


def literal(row, odd=False):
    return Solver(name="cadical153", bootstrap_with=[
        [(-n if x else n) for n, x in zip(knot, word)]
        for knot in row for word in WORDS8
        if (sum(word) % 2 == 0 if odd else not allowed(sum(word)))
    ])


def assumptions(bits):
    return [name if value else -name for name, value in bits.items()]


def model(solver, pins, names):
    assert solver.solve(assumptions=assumptions(pins)), pins
    ones = {n for n in solver.get_model() if n > 0}
    return {n: int(n in ones) for n in names}


def occurrences(rows):
    return Counter(n for knot in rows for n in knot)


def set_weight(pins, names, weight):
    assert set(names).isdisjoint(pins) and weight <= len(names)
    pins.update({n: int(i < weight) for i, n in enumerate(names)})


def knotlab_words(names, words):
    labels = [f"x{n}" for n in names]
    excluded = set(product((0, 1), repeat=len(labels))) - set(words)
    clauses = "; ".join(" ".join(f"{'~' if bit else ''}{name}"
                                for bit, name in zip(word, labels)) for word in sorted(excluded))
    checked = json.loads(run([sys.executable, "-B", "-m", "knotlab", "check", "--cnf", clauses,
                              "--loops", *labels[:-1], "--contact", labels[-1], "--json"],
                             capture_output=True, text=True, check=True).stdout)
    assert set(checked["allowed"]) == {"".join(map(str, w)) for w in words}
    verdict = [checked[k] for k in ("binding", "loss_on_erasure", "coexistence")]
    assert verdict == [True, True, True]
    return verdict


class Tape:
    """Exact boundary after each chronological write, with no inferred group law."""

    def __init__(self):
        self.knots = {"seed": tuple(range(1, 9))}
        self.inputs = {}
        self.diagram = Diagram()
        self.live = self.knots["seed"]
        self.last = 8
        self.state = self.diagram.weight(self.live, (0, 1, 3, 5, 7, 8))
        self.stages = []
        self.record("seed")

    def record(self, label):
        counts = occurrences(self.knots.values())
        assert set(self.live) == {n for n, count in counts.items() if count == 1}
        assert set(counts.values()) <= {1, 2}
        assert len(self.live) == 4 * len(self.knots) + 4
        assert self.state not in (0, 1)
        assert all(self.diagram.hide(self.state, n) == 1 for n in self.live)
        self.stages.append({"knot": label, "exterior": len(self.live),
                            "missing": (1 << len(self.live)) - self.diagram.count(self.state, self.live)})

    def trial(self, pair, label=None, compare_prior=False):
        assert len(set(pair)) == 2 and set(pair) <= set(self.live)
        fresh = tuple(range(self.last + 1, self.last + 7))
        knot = (*pair, *fresh)
        diagram = Diagram()
        before = self.diagram.copy_to(self.state, diagram)
        joint = diagram.both(before, diagram.weight(knot, (0, 1, 3, 5, 7, 8)))
        after = diagram.hide(diagram.hide(joint, pair[0]), pair[1])
        if label is None:
            assert after == 1
            return list(pair)
        if compare_prior:
            older_list = joint
            for name in fresh:
                older_list = diagram.hide(older_list, name)
            assert older_list == before
        assert label not in self.knots
        self.knots[label] = knot
        self.inputs[label] = tuple(pair)
        self.live = tuple(n for n in self.live if n not in pair) + fresh
        self.last += 6
        self.diagram = Diagram()
        self.state = diagram.copy_to(after, self.diagram)
        self.record(label)
        return fresh

    def missing(self, pins):
        assert set(pins) == set(self.live)
        assert not self.diagram.evaluate(self.state, pins)


def seed_to_launch(tape):
    seed = tape.live
    pins = dict()
    second = tape.trial(seed[:2], "prelude.second")
    for j in range(4):
        fresh = tape.trial((seed[j + 2], second[j]), f"prelude.cross{j}")
        set_weight(pins, fresh, (1, 2, 2, 2)[j])
    set_weight(pins, second[4:], 1)
    return tape.trial(seed[6:], "root.A"), pins


def add_module(tape, root, A, pins):
    def add(pair, label):
        return tape.trial(pair, f"{root}.{label}")

    B = add(A[:2], "B")
    C = add((A[2], B[0]), "C")
    D = add((A[3], B[1]), "D")
    E = add((B[2], C[0]), "E")
    F = add((B[3], C[1]), "F")
    G = add((C[2], D[0]), "G")
    H = add((C[3], D[1]), "H")
    for group in (B, C):
        single_names = [n for pair in tape.inputs.values() if len(set(pair) & set(group)) == 1
                        for n in pair if n in group]
        assert len(single_names) == 4 and set(single_names) == set(group[:4])
        assert set(group[4:]) <= set(tape.live)
    refused = tape.trial((A[4], G[0]))  # A's other pair remains available but separate.
    left = tape.trial(B[4:], f"{root}L.A")
    right = tape.trial(C[4:], f"{root}R.A")
    module_pins = {}
    for names, weight in [(A[4:], 1), (D[2:], 2), (E, 2), (F, 2), (G, 2), (H, 2)]:
        set_weight(module_pins, names, weight)
    assert set(module_pins).isdisjoint(pins)
    pins.update(module_pins)
    incoming = tape.inputs[f"{root}.A"]
    return (left, right), (incoming, B[4:], C[4:]), module_pins, refused


def components(knots, ignored=()):
    neighbours = {label: set() for label in knots}
    for a, b in combinations(knots, 2):
        if (set(knots[a]) & set(knots[b])) - set(ignored):
            neighbours[a].add(b)
            neighbours[b].add(a)
    remaining = set(knots)
    parts = []
    while remaining:
        seen = {min(remaining)}
        frontier = seen.copy()
        while frontier:
            other = set.union(*(neighbours[k] for k in frontier)) - seen
            seen |= other
            frontier = other
        parts.append(seen)
        remaining -= seen
    return parts


def word_ends(knots, pins, pair):
    local_names = set(occurrences(knots))
    fixed = {n: x for n, x in pins.items() if n in local_names}
    with literal(knots) as solver:
        return ["".join(map(str, row)) for row in product((0, 1), repeat=2)
                if solver.solve(assumptions=assumptions(fixed | dict(zip(pair, row))))]


def check_pair_sides(tape, pins):
    data = {}
    for child, pair in tape.inputs.items():
        if child != "root.A" and not child.endswith("L.A") and not child.endswith("R.A") and child != "late":
            continue
        named_parts = components(tape.knots, pair)
        assert len(named_parts) == 2
        child_side, = (s for s in named_parts if child in s)
        parent_side, = (s for s in named_parts if child not in s)
        left = word_ends([tape.knots[k] for k in sorted(parent_side)], pins, pair)
        right = word_ends([tape.knots[k] for k in sorted(child_side)], pins, pair)
        assert left == ["00", "11"] and right == ["01", "10"]
        data[child] = {"pair": pair, "earlier_side": left, "new_side": right,
                       "knots_on_sides": [len(parent_side), len(child_side)]}
    return data


def check_module(tape, key, pairs, fixed, canonical):
    named = {letter: tape.knots[f"{key}.{letter}"] for letter in "ABCDEFGH"}
    rows = tuple(named.values())
    counts = occurrences(rows)
    show = sum(pairs, ())
    assert set(show).isdisjoint(fixed) and len(set(show)) == 6
    assert set(show) | set(fixed) == {n for n, count in counts.items() if count == 1}
    assert sum(fixed.values()) % 2 == 1
    for label in "BC":
        assert set(named[label]).isdisjoint(fixed)
        assert len(components({k: v for k, v in named.items() if k != label})) == 1
    with literal(rows) as physical, literal(rows, odd=True) as odd:
        physical_words = set()
        odd_words = 0
        for word in product((0, 1), repeat=6):
            p, left, right = (word[i] ^ word[i + 1] for i in (0, 2, 4))
            fixed_word = assumptions(fixed | dict(zip(show, word)))
            permit = physical.solve(assumptions=fixed_word)
            ordinary = odd.solve(assumptions=fixed_word)
            assert permit == ((p, left, right) != (0, 1, 1))
            assert ordinary == (p ^ left ^ right == 1)
            if permit:
                physical_words.add(word)
            odd_words += ordinary
        witnesses = {}
        weights = {}
        for row in PRODUCT_ROWS:
            pair_values = dict(zip(show, tuple(x for b in row for x in (0, b))))
            if row == (0, 0, 0):
                zero_b = dict.fromkeys(named["B"], 0)
                with literal([row for name, row in named.items() if name != "B"], odd=True) as one_constant:
                    witness = model(one_constant, fixed | pair_values | zero_b, counts)
                assert all(witness[n] == 0 for n in named["B"])
            else:
                witness = model(odd, fixed | pair_values, counts)
            weights["".join(map(str, row))] = {k: sum(witness[n] for n in v) for k, v in named.items()}
            assert all(allowed(w) for w in weights["".join(map(str, row))].values())
            witnesses[row] = witness
        for omitted in "BC":
            all_zero = dict.fromkeys((*show, *named[omitted]), 0)
            with literal([row for label, row in named.items() if label != omitted], odd=True) as one_constant:
                alternative = model(one_constant, fixed | all_zero, counts)
            assert all(alternative[n] == 0 for n in named[omitted])
    data = {"ordered_pairs": pairs, "knots": list(named), "exterior_one_names": sorted(n for n, x in fixed.items() if x),
            "physical_words": len(physical_words), "odd_only_words": odd_words,
            "connected_after_omitting_either": ["B", "C"], "either_can_be_constant_zero_at_000": True,
            "product_rows_physical_weights": weights}
    if canonical:
        data["knotlab_K1_K2_K3_on_six_pinned_interface_names"] = knotlab_words(show, physical_words)
    return witnesses, data


def check_whole(tape, pins):
    tape.missing(pins)
    complement = {n: 1 - bit for n, bit in pins.items()}
    tape.missing(complement)
    named = tuple(tape.knots.items())
    rows = [knot for _, knot in named]
    with literal(rows) as solver:
        assert not solver.solve(assumptions=assumptions(pins))
        assert not solver.solve(assumptions=assumptions(complement))
        for n in pins:
            assert solver.solve(assumptions=assumptions(pins | {n: 1 - pins[n]})), n
    for label, _ in named:
        with literal([k for other, k in named if other != label]) as solver:
            assert solver.solve(assumptions=assumptions(pins)), label
    return {"physical_knots": len(rows), "exterior_one_names": sorted(n for n, x in pins.items() if x),
            "exterior_bits": len(pins), "complement_missing": True, "one_bit_changes_allowed": len(pins),
            "one_knot_omissions_allow_word": len(rows), "pair_sides": check_pair_sides(tape, pins)}


def merge_assignment(word, local):
    assert all(n not in word or word[n] == bit for n, bit in local.items())
    word.update(local)


def anf(values):
    coeff = values[:]
    for j in range(4):
        for m in range(16):
            if m & (1 << j):
                coeff[m] ^= coeff[m ^ (1 << j)]
    return {m for m, value in enumerate(coeff) if value}


def operator(tape, tables, pins, continuation=None, degree=3):
    """Pull the literal forbidden indicators back to four leaf bits."""
    leaves = [f"root{a}{b}.A" for a, b in product("LR", repeat=2)]
    root_input = tape.inputs["root.A"]
    prelude = [row for k, row in tape.knots.items() if not k.startswith("root") and k != "late"]
    names = occurrences(prelude)
    with literal(prelude, odd=True) as solver:
        before = model(solver, {n: pins[n] for n in names if n in pins} | dict.fromkeys(root_input, 0), names)
    samples = []
    for mask in range(16):
        t = [(mask >> i) & 1 for i in range(4)]
        left, right = t[0] * t[1], t[2] * t[3]
        whole = pins.copy()
        merge_assignment(whole, before)
        root_row = tables["root"][(left * right, left, right)] | dict.fromkeys(root_input, 0)
        merge_assignment(whole, root_row)
        merge_assignment(whole, tables["rootL"][(left, t[0], t[1])])
        merge_assignment(whole, tables["rootR"][(right, t[2], t[3])])
        merge_assignment(whole, continuation or {})
        assert set(whole) == set(occurrences(tape.knots.values()))
        bad = {k for k, row in tape.knots.items() if not allowed(sum(whole[n] for n in row))}
        expected = {leaf for bit, leaf in zip(t, leaves) if bit == 0} if mask != 15 else {"root.A"}
        assert bad == expected
        samples.append(whole)
    hidden = set(samples[0]) - set(pins)
    terms = {n: anf([word[n] for word in samples]) for n in hidden}
    allowed_masks = {0, 1, 2, 4, 8, 3, 12, 15}
    assert all(masks <= allowed_masks for masks in terms.values())

    def coefficient(local, bits, multiplier):
        return sum(all(assignment[n] == bit for n, bit in zip(local, bits)) and
                   all(assignment[n] for n in multiplier) for assignment in samples[:-1]) % 2

    assert len(samples[:-1]) % 2 == 1
    checked = 0
    for leaf in leaves:
        full = tape.knots[leaf]
        local = tuple(sorted(set(full) & hidden))
        visible_weight = sum(pins[n] for n in full if n in pins)
        for bits in product((0, 1), repeat=len(local)):
            if allowed(visible_weight + sum(bits)):
                continue
            for count in range(degree - len(local) + 1):
                for outside in combinations(sorted(hidden - set(local)), count):
                    assert coefficient(local, bits, outside) == 0
                    checked += 1
    one_leaf = tuple(sorted(set(tape.knots[leaves[0]]) & hidden))
    corner = tuple(samples[0][n] for n in one_leaf)
    multiplier = (tape.inputs[leaves[1]][1], tape.inputs["rootR.A"][1])
    assert len(one_leaf) + len(multiplier) == degree + 1
    assert coefficient(one_leaf, corner, multiplier) == 1
    return {"test_assignments": len(samples), "hidden_physical_names": len(hidden),
            "allowed_anf_support_masks": sorted(allowed_masks), "actual_masks": sorted(set.union(*terms.values())),
            "degree_annihilated": degree, "terminal_indicator_times_monomials_annihilated": checked,
            "first_nonzero_term": {"degree": degree + 1, "indicator_named_bits": list(zip(one_leaf, corner)),
                                   "multiplier": multiplier},
            "all_one_input_failed_knot": "root.A"}


def study(pilot):
    tape = Tape()
    seed = tape.knots["seed"]
    with literal([seed]) as solver:
        seed_words = [w for w in WORDS8 if solver.solve(assumptions=assumptions(dict(zip(seed, w))))]
    seed_knotlab = knotlab_words(seed, seed_words)
    A, pins = seed_to_launch(tape)
    branches, pairs, fixed, refused = add_module(tape, "root", A, pins)
    tables = {}
    records = {}
    tables["root"], records["root"] = check_module(tape, "root", pairs, fixed, canonical=True)
    refused_pairs = [refused]
    if pilot:
        terminal = branches
    else:
        terminal = []
        for branch, names in zip(("rootL", "rootR"), branches):
            ends, pairs, fixed, refused = add_module(tape, branch, names, pins)
            tables[branch], records[branch] = check_module(tape, branch, pairs, fixed, canonical=False)
            terminal.extend(ends)
            refused_pairs.append(refused)
    for names in terminal:
        set_weight(pins, names, 2)
    data = {"seed": {"allowed_words": len(seed_words), "knotlab_K1_K2_K3": seed_knotlab},
            "modules": records, "negative_before_late_use": check_whole(tape, pins),
            "refused_pairs": refused_pairs}
    if not pilot:
        data["coefficient_before_late_use"] = operator(tape, tables, pins)
        cap_tape = deepcopy(tape)
        late_pair = (terminal[-1][0], terminal[-1][2])
        assert tuple(pins[n] for n in late_pair) == (1, 0)
        late = tape.trial(late_pair, "late", compare_prior=True)
        after_pins = {n: b for n, b in pins.items() if n not in late_pair}
        set_weight(after_pins, late, 2)
        data["negative_after_late_use"] = check_whole(tape, after_pins)
        data["late_write_preserves_entire_previous_reading"] = True
        data["coefficient_after_late_use"] = operator(tape, tables, after_pins, {n: pins[n] for n in late_pair})

        # An independent continuation of the 34-knot record. All eight names
        # at the original terminals become hidden actual names.
        cap_pins = {n: b for n, b in pins.items() if all(n not in names for names in terminal)}
        cap_pairs = {}
        for leaf, names in zip((f"root{a}{b}" for a, b in product("LR", repeat=2)), terminal):
            for j, weight in enumerate((2, 2, 1)):
                pair = names[2 * j:2 * j + 2]
                child = cap_tape.trial(pair, f"{leaf}.cap{j}", compare_prior=True)
                set_weight(cap_pins, child, weight)
                cap_pairs.update(dict(zip(pair, (0, int(weight == 2)))))
        data["eight_hidden_at_terminals"] = {
            "negative": check_whole(cap_tape, cap_pins),
            "coefficient": operator(cap_tape, tables, cap_pins, cap_pairs, degree=9),
            "added_physical_knots": {k: v for k, v in cap_tape.knots.items() if ".cap" in k},
            "later_stages_all_verified_K1_K2_K3": cap_tape.stages[34:],
        }
    return data | {"stages_all_verified_K1_K2_K3": tape.stages, "all_ordered_physical_knots": tape.knots}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    print(json.dumps(study(args.pilot), indent=2))
