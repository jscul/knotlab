"""Exact finite controls for marked summaries, common heights, and absence."""

import argparse
import importlib.util
import json
import sys
from itertools import combinations, product
from pathlib import Path
from subprocess import run
from time import monotonic

from pysat.solvers import Solver

from summary import Block, Family, Gate, flags_for, subsets


RESEARCH = Path(__file__).resolve().parents[2]
ADDRESSED = (
    ("f0fcdfa991331463", [3, [1, 1, 1], [0, 0, 0], [2, 2, 1], [[0, 6, 33], [9, 22, 32], [4, 22, 24], [4, 25, 29]]]),
    ("4b6598db322122d0", [2, [1, 0], [0, 0], [0, 0], [[4, 10, 14], [3, 10, 14], [3, 6, 18]]]),
)


class Literal:
    """Use assignments on physical names; erase a mark by leaving it unassigned."""

    def __init__(self, gates, names):
        self.names = {name: i + 1 for i, name in enumerate(sorted(names))}
        clauses = [clause for gate in gates for clause in self.clauses(gate)]
        self.solver = Solver(name="cadical153", bootstrap_with=clauses + [(i, -i) for i in self.names.values()])
        self.cache = {}

    def clauses(self, gate):
        ids = tuple(self.names[n] for n in gate.names)
        if gate.rule == "nae":
            return (ids, tuple(-i for i in ids))
        if gate.rule == "same":
            x, y = ids
            return ((-x, y), (x, -y))
        if gate.rule == "even":
            return [tuple(-i if k in odd_positions else i for k, i in enumerate(ids))
                    for count in range(1, len(ids) + 1, 2)
                    for odd_positions in combinations(range(len(ids)), count)]
        raise ValueError(gate.rule)

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.solver.delete()

    def mask(self, ports, pins, bits):
        key = (ports, pins, bits)
        if key in self.cache:
            return self.cache[key]
        marks = dict(zip(pins, bits))
        result = 0
        for pword in product((0, 1), repeat=len(ports)):
            assigned = marks.copy()
            if any(n in assigned and assigned[n] != bit for n, bit in zip(ports, pword)):
                continue
            assigned.update(zip(ports, pword))
            literals = [self.names[n] if bit else -self.names[n] for n, bit in assigned.items()]
            if self.solver.solve(assumptions=literals):
                number = sum(bit << i for i, bit in enumerate(pword))
                result |= 1 << number
        self.cache[key] = result
        return result

    def family(self, ports, marks):
        regular = frozenset(self.mask(ports, marks, row) for row in product((0, 1), repeat=len(marks)))
        erased = set()
        for i in range(len(marks)):
            kept = marks[:i] + marks[i + 1:]
            for row in product((0, 1), repeat=len(kept)):
                erased.add(self.mask(ports, kept, row))
        return Family(regular, frozenset(erased))

    def words(self, names):
        return {row for row in product((0, 1), repeat=len(names)) if self.mask((), names, row)}


def record(family):
    return {"ordinary": sorted(family.ordinary), "after_one_erasure": sorted(family.erased),
            "binding_free_proper_parts_coexistence": family.properties()}


def knotlab(words, names):
    labels = [f"v{i}" for i in range(len(names))]
    rows = set(product((0, 1), repeat=len(names))) - words
    cnf = "; ".join(" ".join(f"{'~' if bit else ''}{name}" for name, bit in zip(labels, row))
                    for row in sorted(rows))
    args = [sys.executable, "-B", "-m", "knotlab", "check", "--cnf", cnf,
            "--loops", *labels[:-1], "--contact", labels[-1], "--json"]
    check = json.loads(run(args, text=True, capture_output=True, check=True).stdout)
    assert set(check["allowed"]) == {"".join(map(str, row)) for row in words}
    return [check[k] for k in ("binding", "loss_on_erasure", "coexistence")]


def compare_fixed(root, literal, marks):
    marks = tuple(sorted(marks))
    predicted = root.read(marks)
    assert literal.family(root.ports, marks) == predicted, marks
    return predicted


def compare_minima(root, literal, flags, budget):
    model = root.minima(flags, budget)
    exact = {}
    cheapest = None
    sized = 0
    for marks in subsets(sorted(root.introductions), budget):
        tag = flags_for(flags, marks)
        state = compare_fixed(root, literal, marks)
        key = (tag, state)
        exact[key] = min(exact.get(key, len(marks)), len(marks))
        if cheapest is None and tag == 3 and all(state.properties()):
            cheapest = marks
        sized += 1
    assert exact == model
    kept = [cost for (flags, state), cost in exact.items() if flags == 3 and all(state.properties())]
    assert (len(cheapest) if cheapest is not None else None) == (min(kept) if kept else None)
    return {"budget": budget, "placements_exhausted": sized, "distinct_tagged_summaries": len(exact),
            "minimum_bond_within_budget": len(cheapest) if cheapest is not None else None,
            "cheapest_measurement": cheapest}


def address_levels(n):
    return tuple(tuple("".join(word) for word in product("01", repeat=d)) for d in range(n + 1))


def advance_address(path, maps, machine):
    swap, zero, one = machine
    for state in reversed(maps):
        output = []
        for letter in path:
            bit = int(letter)
            output.append(str(bit ^ swap[state]))
            state = (zero, one)[bit][state]
        path = "".join(output)
    return path


def addressed(depth, key, free_bottom=False):
    count, flip, zero, one, placements = key
    machine = (flip, zero, one)
    alphabet = [()] + list(product(range(count), repeat=1)) + list(product(range(count), repeat=2))
    levels = address_levels(depth)
    all_names = frozenset(n for row in levels for n in row)
    used = {z // 3 for row in placements for z in row}
    orbits = []
    by_name = {}
    for row in levels:
        pending = set(row)
        while pending:
            active = {min(pending)}
            todo = list(active)
            while todo:
                current = todo.pop()
                for i in used:
                    following = advance_address(current, alphabet[i], machine)
                    if following not in active:
                        active.add(following)
                        todo.append(following)
            group = tuple(sorted(active))
            assert active <= pending and len(group) <= 4
            pending -= active
            orbits.append(group)
            by_name.update((n, group) for n in group)

    def make(group):
        members = set(group)
        daughters = set()
        if len(group[0]) < depth:
            daughters = {by_name[w + k] for w in group for k in "01"}
            assert all(n[:-1] in members for orbit in daughters for n in orbit)
        elif free_bottom:
            return Block(group, group)
        local = set()
        for member in group:
            for placement in placements:
                hit = []
                for formal in placement:
                    word, last = divmod(formal, 3)
                    mapped = advance_address(member, alphabet[word], machine)
                    hit.append(mapped if last == 0 else mapped + str(last - 1))
                if set(hit) <= all_names and len(set(hit)) == 3:
                    local.add(Gate(tuple(sorted(hit))))
        return Block(group, group, tuple(sorted(local, key=lambda x: x.names)),
                     tuple(make(kid) for kid in sorted(daughters)))

    return make(("",)), orbits


def archived_flat(depth, key):
    path = RESEARCH.parent / "experiments/LEVEL-REACH-20261114-001A/LEVEL-REACH-20261114-001A-E001_level_reach/codex/pattern.py"
    spec = importlib.util.spec_from_file_location("archived_addressed_pattern", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    def decode(n):
        return format(int(n) + 1, "b")[1:]

    return frozenset(Gate(tuple(sorted(decode(n) for n in row))) for row in module.pattern(key, depth))


def addressed_controls(last, pattern, key):
    path = RESEARCH / "DECIDE-SMALL-20261117-001/patterns.jsonl"
    with path.open() as handle:
        archived = next(row for row in map(json.loads, handle) if row["pattern"] == pattern)
    assert archived["key"] == key
    out = []
    for height in range(1, last + 1):
        root, orbits = addressed(height, key)
        flat = archived_flat(height, key)
        assert root.all_gates() == flat
        leaf_relations = []
        todo = [root]
        while todo:
            node = todo.pop()
            if node.children:
                todo.extend(node.children)
            elif node.gates:
                with Literal(node.gates, node.ports) as leaf_oracle:
                    f = compare_fixed(node, leaf_oracle, ())
                    measured = compare_fixed(node, leaf_oracle, node.ports)
                free = Block(node.ports, node.ports).read(())
                assert f != free
                leaf_relations.append({"addresses": node.ports, "knots": len(node.gates), "no_marks": record(f),
                                       "every_port_marked": record(measured), "wrong_free_bottom": record(free)})
        end_flags = {n: 1 if len(n) == 1 else 2 if len(n) == height else 0 for n in root.introductions}
        if height == 1:
            end_flags[""] = 2
        with Literal(flat, root.introductions) as literal:
            vector = compare_minima(root, literal, end_flags, 3)
            deeper = None
            if height >= 3:
                markings = ("0", "00", "01", "1" * height)
                deeper = {"marks": markings, "summary": record(compare_fixed(root, literal, markings))}
            same_target = None
            if height >= 2:
                fixed = {n: 1 if len(n) == 1 else 2 if len(n) == 2 else 0 for n in root.introductions}
                same_target = vector if height == 2 else compare_minima(root, literal, fixed, 3)
            witness = same_target["cheapest_measurement"] if same_target else None
            if witness is not None:
                reading = literal.words(witness)
                verdict = knotlab(reading, witness)
                assert verdict == [True, True, True]
                same_target["witness_word_count"] = len(reading)
                same_target["knotlab_K1_K2_K3"] = verdict
            bottom_comparison = None
            if leaf_relations:
                visible = leaf_relations[0]["addresses"]
                free_root, _ = addressed(height, key, free_bottom=True)
                with Literal(free_root.all_gates(), root.introductions) as omitted:
                    baseline = literal.words(visible)
                    wrong = omitted.words(visible)
                    assert baseline <= wrong
                bottom_comparison = {"marks": visible, "actual_word_count": len(baseline),
                                     "without_bottom_blocks": len(wrong),
                                     "new_words": sorted("".join(map(str, w)) for w in wrong - baseline)}
            out.append({"common_depth": height, "orbits": [list(group) for group in orbits], "knots": len(flat),
                        "nontrivial_bottom_relations": leaf_relations, "all_mark_placements_up_to_three": vector,
                        "fixed_levels_one_and_two": same_target, "side_and_bottom_example": deeper,
                        "wrong_bottom_change_in_global_reading": bottom_comparison})
    return {"archive_draw": archived["index"], "archive_pattern": pattern, "addressed_key": key,
            "checks": out}


def place(path, slot):
    return f"{path or 'root'}/{slot}"


ROOT_PORTS = ("a", "b", "c")


def recursive_tree(height, cap=False, path="", ports=ROOT_PORTS):
    if height == 0:
        return Block(ports, (), (Gate(ports),) if cap else ())
    a, b, c = ports
    x, y = (place(path, slot) for slot in "xy")
    children = tuple(recursive_tree(height - 1, cap, path + str(k), next_ports)
                     for k, next_ports in enumerate(((x, a, c), (y, c, b), (b, y, x))))
    own = (x, y) if path else (*ports, x, y)
    return Block(ports, own, (Gate((a, c, y)),), children)


def recursive_flat(height, cap=False):
    calls = [("", ROOT_PORTS)]
    all_names = set(ROOT_PORTS)
    listed = set()
    for _ in range(height):
        next_calls = []
        for branch, (first, second, third) in calls:
            behavior, relay = place(branch, "y"), place(branch, "x")
            all_names.update((behavior, relay))
            listed.add(Gate((first, third, behavior)))
            next_calls += [(branch + "0", (relay, first, third)), (branch + "1", (behavior, third, second)),
                           (branch + "2", (second, behavior, relay))]
        calls = next_calls
    if cap:
        listed.update(Gate(actual) for _, actual in calls)
    return frozenset(listed), frozenset(all_names)


def recursive_controls(full):
    sizes = (1, 2, 3, 4) if full else (1, 2)
    regular = []
    selected = {}
    uncapped_example = ("c", "0/x", "00/y")
    for height in sizes:
        for cap in (False, True):
            root = recursive_tree(height, cap)
            gates, names = recursive_flat(height, cap)
            assert root.all_gates() == gates and root.introductions == names
            with Literal(gates, names) as literal:
                free = compare_fixed(root, literal, ())
                row = {"expanded_layers": height, "leaf_NAE_cap": cap, "knots": len(gates),
                       "variables": len(names), "empty_marking": record(free)}
                if height == 2:
                    flags = {**{n: 1 for n in ROOT_PORTS}, "0/x": 2, "0/y": 2}
                    row["exhaustive"] = compare_minima(root, literal, flags, 3)
                if height >= 3:
                    examples = (uncapped_example, ("a", "b", "00/y", "2/x"),
                                ("01/x", "2/y", "20/x", "a"), ("root/x", "12/y", "20/y"))
                    row["families"] = [{"marks": marks, "summary": record(compare_fixed(root, literal, marks))}
                                       for marks in examples]
                    words = literal.words(uncapped_example)
                    if not cap:
                        assert len(words) == 6
                        selected[height] = words
                        row["literal_ray_bond"] = knotlab(words, uncapped_example)
                        assert row["literal_ray_bond"] == [True, True, True]
                regular.append(row)
    if full:
        assert selected[3] == selected[4]
        assert regular[-1]["empty_marking"]["ordinary"] == [0]
    return {"fixture": "BRANCH-DEPTH, accepted sample 2 line 25697", "cases": regular}


def minimal(words, width):
    if len(words) in (0, 1 << width):
        return False
    return all(len({row[:i] + row[i + 1:] for row in words}) == 1 << (width - 1) for i in range(width))


def measured_minimum(literal, names, endpoints, cap):
    other = sorted(set(names) - set(endpoints))
    tested = 0
    for proposed in subsets(other, cap - len(endpoints)):
        marks = (*endpoints, *proposed)
        words = literal.words(marks)
        tested += 1
        if minimal(words, len(marks)):
            return marks, tested
    return None, tested


def growth_and_absence(upper):
    rows = []
    for s in range(upper + 1):
        # Each chain extends past the requested endpoint, so its last layer is not the target.
        copies = s + 2
        chain = frozenset(Gate((f"q{i}", f"q{i + 1}", f"z{i}")) for i in range(copies))
        relevant = {n for gate in chain for n in gate.names}
        proposed = ("q0", *(f"z{i}" for i in range(s + 1)), f"q{s + 1}")
        ends = ("q0", f"z{s}")
        with Literal(chain, relevant) as literal:
            words = literal.words(proposed)
            assert len(words) == (1 << len(proposed)) - 2
            assert minimal(words, len(proposed))
            minimum, count = measured_minimum(literal, relevant, ends, s + 3)
            assert len(minimum) == s + 3
            if s == 1:
                assert knotlab(words, proposed) == [True, True, True]
        separate = frozenset(Gate((f"u{i}", f"w{i}", f"z{i}")) for i in range(copies))
        assert all("q0" not in gate.names for gate in separate)
        with Literal(separate, {"q0", *(n for g in separate for n in g.names)}) as literal:
            relevant = {"q0", *(f"z{i}" for i in range(copies)), f"u{s}", f"w{s}"}
            false_min, checks = measured_minimum(literal, relevant, ends, len(relevant))
            assert false_min is None
            local = literal.words((f"u{s}", f"w{s}", f"z{s}"))
            assert local == set(product((0, 1), repeat=3)) - {(0, 0, 0), (1, 1, 1)}
        rows.append({"target_depth": s, "finite_copies_in_each_check": copies,
                     "connected_chain_exact_minimum": len(minimum), "support": minimum,
                     "lower_cost_supports_and_first_bond_tested": count,
                     "disconnected_example_minimum": false_min, "disconnected_supports_tested": checks,
                     "disconnected_root_independent": True})
    return {"source": "BRANCH-DEPTH, forgetting proof controls 5.1 and 5.4", "checks": rows}


def erasure_control():
    out = []
    for gate in (Gate(("t", "x"), "same"), Gate(("t", "x", "y", "z"), "even")):
        child = Block(("t",), ("x", "y", "z"), (gate,))
        root = Block((), ("t",), (), (child,))
        with Literal([gate], ("t", "x", "y", "z")) as literal:
            family = compare_fixed(child, literal, ("x", "y", "z"))
            with_read_t = compare_fixed(root, literal, ("t", "x", "y", "z"))
            word_reading = literal.words(("t", "x", "y", "z"))
            verdict = knotlab(word_reading, ("t", "x", "y", "z"))
            assert list(with_read_t.properties()) == verdict
        out.append({"rule": gate.rule, "child": record(family), "read_with_parent_mark_t": record(with_read_t),
                    "allowed_words_with_t": len(word_reading), "knotlab_K1_K2_K3": verdict})
    assert out[0]["child"]["ordinary"] == out[1]["child"]["ordinary"] == [1, 2]
    assert out[0]["child"]["after_one_erasure"] == [1, 2, 3] and out[1]["child"]["after_one_erasure"] == [3]
    assert [r["knotlab_K1_K2_K3"] for r in out] == [[True, False, True], [True, True, True]]
    return out


def minsum(rules, old):
    next_state = []
    for options in rules:
        finite = [payment + sum(old[k] for k in factors) for payment, factors in options
                  if all(old[k] is not None for k in factors)]
        next_state.append(min(finite) if finite else None)
    return tuple(next_state)


def synchronous_counterexamples():
    rules = (((0, (1,)),), ((0, (0,)),), ((0, (3,)),), ((0, (2,)),), ((1, (4,)),), ((0, (5,)),))
    state = (1, 2, 0, None, 0, None)
    observed = []
    for height in range(8):
        p, q, x, y, g, n = state
        observed.append({"height": height, "choice_costs": (p, q), "choice_minimum": min(p, q),
                         "two_required_support_costs": (x, y), "synchronous_sum": None if None in (x, y) else x + y,
                         "growing": g, "absent": n})
        state = minsum(rules, state)
    assert all(row["choice_minimum"] == 1 and row["synchronous_sum"] is None for row in observed)
    assert [r["growing"] for r in observed] == list(range(8)) and all(r["absent"] is None for r in observed)
    return {"infinity_encoded_as_null": True, "height_values": observed,
            "wrong_sup_before_min": min(max(r["choice_costs"][i] for r in observed) for i in (0, 1)),
            "correct_sup_after_min": max(r["choice_minimum"] for r in observed),
            "wrong_sum_after_separate_height_choice": sum(min(r["two_required_support_costs"][i]
                                                              for r in observed if r["two_required_support_costs"][i] is not None)
                                                           for i in (0, 1))}


def execute(pilot):
    start = monotonic()
    result = {"addressed_controls": [addressed_controls(2 if pilot else 4, p, k) for p, k in ADDRESSED],
              "live_recursive_controls": recursive_controls(full=not pilot),
              "growing_and_absent_actual_controls": growth_and_absence(1 if pilot else 4),
              "erased_mask_partition_controls": erasure_control(),
              "synchronized_cost_counterexamples": synchronous_counterexamples()}
    lines = Path("/proc/self/status").read_text().splitlines()
    result["seconds"] = round(monotonic() - start, 5)
    result["peak_kib"] = int(next(line.split()[1] for line in lines if line.startswith("VmHWM:")))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    print(json.dumps(execute(args.pilot), indent=2))


if __name__ == "__main__":
    main()
