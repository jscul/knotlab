"""Project physical not-all-equal writes onto the frozen signal readings."""

import argparse
import importlib.util
import json
import sys
from dataclasses import dataclass
from itertools import product
from pathlib import Path
from subprocess import run
from time import monotonic

from knotlab.relations import Relation
from pysat.solvers import Solver


def previous_tools():
    path = Path(__file__).resolve().parents[2] / "FRESH-RETURNS-20261211-001" / "logic" / "check.py"
    spec = importlib.util.spec_from_file_location("fresh_return_word_tools", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


PRIOR = previous_tools()
ANCHOR_A, ANCHOR_B = PRIOR.A, PRIOR.B
MIXED, WORDS3 = PRIOR.MIXED, PRIOR.WORDS3
PARENT = {"A": 1, "B": 1, "V": 1, "P": 0, "Q": 1, "R": 0}


@dataclass(frozen=True)
class Write:
    advance: bool
    inputs: tuple
    first: tuple
    finish: tuple


class Piece:
    """A chosen legal order through the selected guides, never inferred from SAT."""

    def __init__(self, initial_helper):
        self.last = ANCHOR_B
        self.knots = {}
        self.signals = {}
        self.writers = {}
        self.products = {}
        self.returns = {}
        for seed in PRIOR.SEED:
            self.signals[seed] = self.write(ANCHOR_A, ANCHOR_B)
        self.helper = self.write(ANCHOR_A, ANCHOR_B) if initial_helper else None
        self.seed_partners = dict(zip(PRIOR.SEED, PRIOR.SEED[1:] + PRIOR.SEED[:1]))

    def write(self, first, second):
        assert first != second and max(first, second) <= self.last
        self.last += 1
        self.knots[(first, second, self.last)] = (0, 1)
        return self.last

    def extend(self, target, source, helper, advance):
        assert target not in self.signals and min(target[1:]) >= 0
        first = self.signals[source]
        second = self.helper if helper is None else self.signals[helper]
        d = self.write(first, second)
        r = self.write(d, ANCHOR_A)
        self.signals[target] = r
        self.writers[target] = Write(advance, (source, helper), (first, second, d), (d, ANCHOR_A, r))
        return target

    def advance(self, source, h_helper=None):
        kind, i, j = source
        di, dj = PRIOR.MOVES[kind]
        if source in self.seed_partners:
            assert h_helper is None
            helper = None if self.helper is not None else self.seed_partners[source]
        elif kind == "H":
            assert h_helper is not None
            partner_kind, x, height = h_helper
            assert i == x
            if partner_kind in {"A", "B"}:
                assert height == (5 if partner_kind == "B" else 7) * i
                assert not self.writers[h_helper].advance
            else:
                assert partner_kind in {"R0", "R1"} and 0 < height < (5 + 2 * int(partner_kind[-1])) * i
            helper = h_helper
        else:
            assert h_helper is None
            writer = self.writers[source]
            helper = writer.inputs[0 if writer.advance else PARENT[kind[0]]]
        return self.extend((kind, i + di, j + dj), source, helper, True)

    def meet(self, first, second, kind):
        assert first[1:] == second[1:] and (first[0], second[0], kind) in PRIOR.MEETINGS
        return self.extend((kind, *first[1:]), first, second, False)

    def physical(self, target=None, side=0):
        kept = self.knots.copy()
        if target is not None:
            writer = self.writers[target]
            del kept[writer.first if side == 0 else writer.finish]
        return kept

    def source(self):
        by_d = {writer.first[2]: (key, writer) for key, writer in self.writers.items()}
        unchanged = {n: int(n == ANCHOR_B or n in by_d) for n in range(1, self.last + 1)}
        assert PRIOR.fits(unchanged, self.knots)
        maximum = 0
        for name in unchanged:
            changes = {name}
            if name == ANCHOR_B:
                changes.add(ANCHOR_A)
            if name in by_d:
                key, writer = by_d[name]
                if writer.advance:
                    index = int(key[0] != "H")
                else:
                    index = 1 - PARENT[key[0][0]]
                changes.update((writer.first[index], self.signals[key]))
            assert PRIOR.fits({n: bit ^ (n in changes) for n, bit in unchanged.items()}, self.knots), changes
            maximum = max(maximum, len(changes))
        # In this roster both old local witness choices really do break.
        for target, input_slot, blocking_next in (
            (("V", 1, 1), 0, ("V", 1, 2)),
            (("B", 1, 5), 1, ("B", 2, 14)),
        ):
            w = self.writers[target]
            changes = {w.first[input_slot], w.first[2], self.signals[target]}
            next_first = self.writers[blocking_next].first
            assert tuple(unchanged[n] ^ (n in changes) for n in next_first) == (1, 1, 1)
        return {"all_distinctions": len(unchanged), "maximum_changes": maximum,
                "failed_previous_witness_words": ["111", "111"]}


def build(last_pulse, initial_helper=False):
    piece = Piece(initial_helper)
    piece.advance(("H", 0, 0))
    guide = [("G0", 1, 5), ("G1", 2, 14)]
    arrived = ("A", 1, 5)
    pulse = 1
    while pulse <= last_pulse:
        e = int(arrived[0] == "B")
        gain = 5 + 2 * e
        j = gain * pulse
        assert arrived[1:] == (pulse, j)
        while guide[e][1] < pulse:
            guide[e] = piece.advance(guide[e])
        g = guide[e]
        assert g[1:] == (pulse, j)
        v = ("V", pulse, 0)
        while v[2] < j:
            v = piece.advance(v)
        x = piece.meet(v, arrived, "A" if e else "B")
        p = piece.meet(g, v, f"P{e}")
        q = piece.meet(x, p, f"Q{e}")
        r = piece.meet(q, g, f"R{e}")
        piece.products[pulse] = x
        piece.returns[pulse] = [r]
        piece.advance(("H", pulse, 0), x)
        if pulse == last_pulse:
            break
        for h in range(pulse + 1, 2 * pulse + 1):
            r = piece.advance(r)
            piece.returns[pulse].append(r)
            if h < 2 * pulse:
                piece.advance(("H", h, 0), r)
        piece.meet(r, ("H", 2 * pulse, 0), "V")
        arrived = x
        while arrived[1] < 2 * pulse:
            arrived = piece.advance(arrived)
        pulse *= 2
    return piece


def observed_at(piece, limit):
    earlier = []
    for pulse, x in piece.products.items():
        if pulse < limit:
            earlier.append(x)
            earlier.extend(piece.returns[pulse][1:min(3, pulse)])
    return (("H", 1, 0), *earlier, ("H", limit, 0), piece.products[limit], ("H", limit + 1, 0))


def projection(solver, names):
    """Query all words up to complementation, which is exact for these physical knots."""
    rows = set()
    for tail in product((0, 1), repeat=len(names) - 1):
        word = (0, *tail)
        if solver.solve(assumptions=[name if letter else -name for name, letter in zip(names, word)]):
            rows.add(word)
            rows.add(tuple(1 - letter for letter in word))
    return frozenset(rows)


def knotlab_words(rows, names):
    """Run canonical knotlab on the complete projection obtained from the physical solver."""
    width = len(names)
    words = set(product((0, 1), repeat=width))
    excludes = words - rows
    labels = tuple(f"v{name}" for name in names)
    cnf = "; ".join(" ".join(f"{'~' if value else ''}{label}" for label, value in zip(labels, word))
                    for word in sorted(excludes))
    completed = run([sys.executable, "-B", "-m", "knotlab", "check", "--cnf", cnf,
                     "--loops", *labels[:-1], "--contact", labels[-1], "--json"],
                    text=True, capture_output=True, check=True)
    verdict = json.loads(completed.stdout)
    assert verdict["allowed"] == PRIOR.word_text(rows)
    result = [verdict[key] for key in ("binding", "loss_on_erasure", "coexistence")]
    return {"words": len(rows), "excluded": PRIOR.word_text(excludes), "K1_K2_K3": result}


def width_case(limit):
    piece = build(limit)
    keys = observed_at(piece, limit)
    names = tuple(piece.signals[key] for key in keys)
    width = len(keys)
    universe = frozenset(product((0, 1), repeat=width))
    word = (1,) * (width - 3) + (0, 0, 1)
    excludes = {word, tuple(1 - letter for letter in word)}
    assert width == (5 if limit == 2 else 3 * (limit.bit_length() - 1) + 1)

    with Solver(name="glucose4", bootstrap_with=PRIOR.formula(piece.knots)) as solver:
        intact = projection(solver, names)
    assert intact == universe - excludes
    before = knotlab_words(intact, names)
    assert before["K1_K2_K3"] == [True, True, True]

    cuts = {}
    for use in piece.products:
        cut = ("H", use + 1, 0)
        for side in (0, 1):
            with Solver(name="glucose4", bootstrap_with=PRIOR.formula(piece.physical(cut, side))) as solver:
                opened = projection(solver, names)
            assert opened == universe, (limit, use, side)
            cuts[f"{use}:{side}"] = len(opened)
    after = knotlab_words(opened, names)
    assert after["K1_K2_K3"] == [False, True, True]
    record = {"width": width, "physical_knots": len(piece.knots), "intact": before,
              "per_guide_side_cut_word_counts": cuts, "one_opened_knotlab": after}
    if limit == 8:
        record["redundancy_control"] = redundancy(piece, keys, excludes)
    if limit == 16:
        record["finite_source"] = piece.source()
    return record


def redundancy(piece, keys, original_excludes):
    first, second, third = piece.returns[4][1:4]
    extended = (*keys, third)
    names = tuple(piece.signals[key] for key in extended)
    rule_a = (tuple(range(len(keys) - 3)), len(keys) - 3)
    rule_b = ((len(keys) - 3, len(keys) - 2), len(keys) - 1)
    rule_c = ((extended.index(first), extended.index(second)), extended.index(third))
    universe = frozenset(product((0, 1), repeat=len(names)))
    predicted = {word for word in universe if any(
        all(word[head] != a or any(word[n] == a for n in inputs) for inputs, head in (rule_a, rule_b, rule_c))
        for a in (0, 1)
    )}
    with Solver(name="glucose4", bootstrap_with=PRIOR.formula(piece.knots)) as solver:
        actual = projection(solver, names)
    assert actual == predicted and len(universe - actual) == 66
    labels = tuple(f"v{n}" for n in names)
    relation = Relation(labels, actual)
    reduced = relation.project(labels[:-1])
    assert set(reduced.excluded()) == original_excludes
    assert not relation.is_full() and not relation.is_empty() and not reduced.is_full()

    # Removing either physical knot of the first Q use, or the creation
    # of its old X input, leaves the observed width relation intact.
    for cut in (("Q0", 1, 5), ("B", 1, 5)):
        for side in (0, 1):
            with Solver(name="glucose4", bootstrap_with=PRIOR.formula(piece.physical(cut, side))) as solver:
                rows = projection(solver, names[:-1])
            assert rows == reduced.rows
    return {"all_words": len(actual), "excluded": len(universe - actual),
            "K1_K2_K3": [True, False, True], "old_forbidden_words_on_forgetting_R3": PRIOR.word_text(reduced.excluded()),
            "old_reading_preserved_under_X_production_or_Q_use_omissions": True}


def start_and_source_comparison():
    report = {}
    for helper in (False, True):
        piece = build(2, initial_helper=helper)
        primary = tuple(piece.signals[seed] for seed in PRIOR.SEED)
        names = (ANCHOR_A, ANCHOR_B, *primary)
        if helper:
            names = (*names, piece.helper)
        expected = {word for word in product((0, 1), repeat=len(names))
                    if word[0] != word[1] or all(letter != word[0] for letter in word[2:])}
        shown = tuple(piece.signals[key] for key in observed_at(piece, 2))
        wanted = frozenset(product((0, 1), repeat=len(shown))) - {(1, 1, 0, 0, 1), (0, 0, 1, 1, 0)}
        with Solver(name="glucose4", bootstrap_with=PRIOR.formula(piece.knots)) as solver:
            assert projection(solver, names) == expected
            assert projection(solver, shown) == wanted
            for scope in piece.knots:
                assert projection(solver, scope) == MIXED
            for signal in piece.signals.values():
                assert projection(solver, (ANCHOR_A, ANCHOR_B, signal)) == MIXED
        report["initial_E" if helper else "cycle"] = {
            "start_words": len(expected), "width5_words": len(wanted), "finite_source": piece.source(),
        }
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    started = monotonic()
    results = {"starts": start_and_source_comparison()}
    results["widths_by_terminal_count"] = {p: width_case(p) for p in ((2,) if args.smoke else (2, 4, 8, 16))}
    results["seconds"] = round(monotonic() - started, 3)
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
