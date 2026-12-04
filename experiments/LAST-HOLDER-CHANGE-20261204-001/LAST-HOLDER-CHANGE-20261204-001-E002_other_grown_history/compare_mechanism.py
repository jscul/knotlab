"""Compare the actual local wiring of the two archived determining births."""

from hashlib import sha256
from itertools import product
import json
from pathlib import Path

from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT / "artifacts" / HERE.parent.name / HERE.name / "mechanism/comparison.json"
SOURCE = ROOT / "artifacts/REUSE-GROWN-20261203-001/REUSE-GROWN-20261203-001-E001_free_births/witness_grown.json"
FIRST = ROOT / "artifacts/FOUR-FROM-A-GROWN-LAYER-20261204-001/FOUR-FROM-A-GROWN-LAYER-20261204-001-E001_independent_start/growth/selection.json"
HOLDER, SIGN = 37, 13
PORTS = (43, 51, 64)
REORDERED = (51, 64, 43)


def bits(mask, names):
    return "".join(str((mask >> v) & 1) for v in names)


def load(path, digest):
    raw = path.read_bytes()
    assert sha256(raw).hexdigest() == digest
    return json.loads(raw)


class Stage:
    def __init__(self, knots):
        self.knots = knots
        n = max(map(max, knots)) + 1
        self.left = tuple(range(1, n + 1))
        self.right = tuple(v + 1 if v < 27 else n + v + 1 for v in range(n))
        clauses = [[s * copy[v] for v in knot] for copy in (self.left, self.right)
                   for knot in knots for s in (1, -1)]
        self.solver = Solver(name="m22", bootstrap_with=clauses)
        self.opposite = [-self.left[HOLDER], self.right[HOLDER]]

    def solve(self, pins):
        return self.solver.solve(assumptions=pins)

    def witness(self):
        high = set(self.solver.get_model())
        masks = [sum(1 << v for v, lit in enumerate(copy) if lit in high) for copy in (self.left, self.right)]
        assert all(len(set(bits(mask, knot))) == 2 for mask in masks for knot in self.knots)
        originals = [m & ((1 << 27) - 1) for m in masks]
        assert originals[0] == originals[1]
        return {"original_word_hex": hex(originals[0]), "full_states_hex": list(map(hex, masks)),
                "holder_bits": [bits(m, [HOLDER]) for m in masks],
                "actual_port_words": [bits(m, PORTS) for m in masks],
                "reordered_port_words": [bits(m, REORDERED) for m in masks]}


def local_laws(births, alternative):
    numbers = [74, alternative, 121, 193]
    knots = [births[i - 1] for i in numbers]
    parents = (31, 37, 3, 7, 23, 28) if alternative == 108 else (31, 37, 7, 69, 23, 28)
    assert len(set([*parents, *PORTS])) == 9
    for port, (a, b), knot in zip(PORTS, zip(parents[::2], parents[1::2]), knots):
        assert set(knot) == {port, a, b}
    missing_by_drop = {}
    all_words = {"".join(w) for w in product("01", repeat=6)}
    for omitted in [None, *numbers]:
        allowed = set()
        for word in product("01", repeat=9):
            values = dict(zip((*parents, *PORTS), word))
            if all(len({values[v] for v in knot}) == 2 for no, knot in zip(numbers, knots) if no != omitted):
                allowed.add("".join(word[:6]))
        missing = sorted(all_words - allowed)
        assert missing == (["000000", "111111"] if omitted is None else [])
        missing_by_drop["none" if omitted is None else str(omitted)] = missing
    return {"births": numbers, "knots": knots, "parent_order": parents,
            "missing_parent_words_when_named_birth_omitted": missing_by_drop}


def prior_direct_knots(data, number, holder, ports):
    assert all(holder not in t for t in data["base"])
    return [{"birth": i, "knot": t} for i, t in enumerate(data["births"][:number - 1], 1)
            if holder in t and set(ports).intersection(t)]


def run():
    digest = "21a8c7d8882aa33205f4cfe5c750def5518efbac52a4e6cc010717aef84e7751"
    data = load(SOURCE, digest)
    births = data["births"][:193]
    assert len(data["base"]) == 33 and tuple(births[-1]) == PORTS and HOLDER not in PORTS
    assert next(i for i, t in enumerate(births, 1) if HOLDER in t) == 41
    previous = [*data["base"], *births[:-1]]
    old, new = Stage(previous), Stage([*previous, births[-1]])
    try:
        assert old.solve(old.opposite) and not new.solve(new.opposite)
        # Fix original 13 to zero. Complementing both states and exchanging them
        # proves the corresponding claims for 13 equal to one at opposite holders.
        normalized = [*old.opposite, -old.left[SIGN]]
        names = (3, 7, 13, 23, 28, 31, 37, 43, 51, 64, 69)
        values = {}
        for label, side in (("matching_holder", old.left), ("opposite_holder", old.right)):
            row = {v: [b for b in (0, 1) if old.solve([*normalized, side[v] if b else -side[v]])]
                   for v in names}
            assert all(row[v] == [1] for v in (3, 7, 23, 28, 31, 69))
            assert row[51] == row[64] == row[13] == [0]
            values[label] = row
        assert values["matching_holder"][43] == [0, 1] and values["opposite_holder"][43] == [0]
        patterns = {}
        for s in (0, 1):
            for moving_bit in (0, 1):
                matching = old.right if s else old.left
                assert old.solve([*old.opposite, old.left[SIGN] if s else -old.left[SIGN],
                                  matching[43] if moving_bit else -matching[43]])
                witness = old.witness()
                patterns["/".join(witness["reordered_port_words"])] = witness
        assert set(patterns) == {"000/000", "001/000", "111/110", "111/111"}
        ordinary = {}
        for label, pins in (("51_and_64_can_differ", [-new.left[51], new.left[64]]),
                            ("37_and_original_13_can_differ", [-new.left[37], new.left[SIGN]])):
            assert new.solve(pins)
            ordinary[label] = new.witness()
    finally:
        old.solver.delete()
        new.solver.delete()
    first_digest = "fcefe92e597029de1f42e53bd889b72b1aeeb1e8b89f36cd59bde084cb1d35a9"
    first = load(FIRST, first_digest)
    contacts1 = prior_direct_knots(first, 364, 27, (55, 60, 74))
    contacts2 = prior_direct_knots(data, 193, HOLDER, PORTS)
    assert contacts1 == [] and contacts2 == [{"birth": 74, "knot": [31, 37, 43]}]
    return {"source": str(SOURCE.relative_to(ROOT)), "source_sha256": digest,
            "originals": list(range(27)), "holder": HOLDER, "holder_first_occurs_at": 41,
            "first_determination": 193, "opposition_possible_at_192": True, "opposition_possible_at_193": False,
            "threshold_justification": "Two witnesses extend every prefix from holder birth through 192; 193 admits none.",
            "actual_knot": PORTS, "holder_in_determining_knot": HOLDER in PORTS,
            "normalized_original_bit": SIGN, "normalized_bit_value": 0, "opposite_holders_in_order": [0, 1],
            "old_values_over_all_normalized_counterpart_pairs": values,
            "complement_and_exchange_covers_other_sign": True, "reordered_ports": REORDERED,
            "all_old_opposite_holder_port_patterns_with_witnesses": dict(sorted(patterns.items())),
            "ordinary_after_counterexamples": ordinary,
            "local_four_knot_eliminations": [local_laws(births, i) for i in (108, 159)],
            "first_history_source": str(FIRST.relative_to(ROOT)), "first_history_source_sha256": first_digest,
            "earlier_written_knots_joining_holder_to_any_determining_port":
                {"first_history_through_363": contacts1, "second_history_through_192": contacts2},
            "scope": "Port and parent sign implications refer to old opposite-holder pairs at a common full original input."}


if __name__ == "__main__":
    result = run()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, indent=2) + "\n")
    print("Determining birth 193, three other names, same four port-pattern pairs; direct earlier birth 74.")
