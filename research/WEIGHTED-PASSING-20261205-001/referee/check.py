"""Check the reading grades against sealed physical histories. Draws no proposals."""

import gzip
import itertools
import json
import subprocess
import sys
from collections import Counter
from contextlib import contextmanager
from pathlib import Path

from pysat.solvers import Minisat22


ROOT = Path(__file__).resolve().parents[3]
RESEARCH = ROOT / "research"
HISTORY = "GROWN-RECURSION-20261205-001"


def read_json(path):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt") as stream:
        return json.load(stream)


def words(arity):
    return {format(value, f"0{arity}b") for value in range(1 << arity)}


def complement(word):
    return word.translate(str.maketrans("01", "10"))


def global_class(pair):
    first, second = sorted(pair)
    assert second == complement(first)
    return min(first.count("1"), first.count("0"))


def check_knot(cnf, names):
    output = subprocess.check_output(
        [
            sys.executable, "-B", "-m", "knotlab", "check", "--cnf", cnf,
            "--loops", *names[:-1], "--contact", names[-1], "--json",
        ],
        cwd=ROOT / "tools", text=True,
    )
    return json.loads(output)


def exclude(word, names):
    return " ".join(name if bit == "0" else "~" + name for bit, name in zip(word, names))


def check_signs():
    four = words(4)
    pairs = sorted({tuple(sorted((word, complement(word)))) for word in four})
    names = ("a", "h", "b", "c")
    for pair in pairs:
        cnf = "; ".join(exclude(word, names) for word in pair)
        result = check_knot(cnf, names)
        assert result["is_knot"] and set(result["allowed"]) == four - set(pair)
        local_images = set()
        global_images = set()
        for mask in range(16):
            local_images.add(tuple(sorted(f"{int(word, 2) ^ mask:04b}" for word in pair)))
        for order in itertools.permutations(range(4)):
            for flipped in (False, True):
                images = ["".join(word[j] for j in order) for word in pair]
                if flipped:
                    images = [complement(word) for word in images]
                global_images.add(tuple(sorted(images)))
        assert local_images == set(pairs)
        assert global_images == {other for other in pairs if global_class(other) == global_class(pair)}
    print("Four-name 16-to-14 readings: 8 complementary pairs, 1 independent-sign class, "
          "3 global-sign classes of sizes 1, 4, 3. All 8 pass K1–K3.")


def add_nae(solver, knot):
    solver.add_clause([name + 1 for name in knot])
    solver.add_clause([-(name + 1) for name in knot])


@contextmanager
def stage_solver(roster):
    with Minisat22() as solver:
        for knot in roster:
            add_nae(solver, knot)
        yield solver


def project(solver, names, pinned=()):
    allowed = set()
    for word in words(len(names)):
        specified = list(zip(names, map(int, word))) + list(pinned)
        assumptions = [name + 1 if bit else -(name + 1) for name, bit in specified]
        if solver.solve(assumptions=assumptions):
            allowed.add(word)
    return allowed


def check_alternating(suffix):
    data = read_json(RESEARCH / (HISTORY + suffix) / "finite" / "twenty.json.gz")
    source = data["source"]
    steps = data["steps"] if suffix == "O" else data["cases"][0]["steps"]
    full = words(4)
    roster = source["stage"].copy()
    originals = set(range(27))
    with Minisat22() as solver:
        for knot in source["stage"]:
            add_nae(solver, knot)
        assert full - project(solver, source["axes"]) == {"0000", "1111"}
        for j, step in enumerate(steps, 1):
            reading = step["reading"]
            axes = reading["axes"]
            retired, incoming = step["retiring"], step["incoming"]
            assert retired in step["introduction"]["specified_payer"] and axes[1] == incoming
            add_nae(solver, step["introduction"]["knot"])
            roster.append(step["introduction"]["knot"])
            assert project(solver, axes) == full
            closing = step["closing"]["knot"]
            assert set(closing) - originals <= grown_component(roster, retired, originals)
            add_nae(solver, closing)
            roster.append(closing)
            expected = {"0100", "1011"} if j % 2 else {"0000", "1111"}
            assert full - project(solver, axes) == expected == set(reading["newly_lost"])
            assert project(solver, (retired, incoming)) == words(2)
            retained = [axes[k] for k in (0, 2, 3)]
            for sign in (0, 1):
                previous = sign ^ (j % 2)
                sector = [(name, sign) for name in retained]
                assert project(solver, (retired, incoming), sector) == {f"{previous}{1 - previous}"}
    assert len(steps) == 20
    print(f"Family {suffix}: source plus 20 archived stages. Before each close all 16 words occur. "
          "Alternating losses 0100/1011 and 0000/1111. Holder pairs 00/01/10/11 all occur unpinned. "
          "Each close touches only one pre-existing group of grown names.")


def check_step_law():
    for partners, expected in (
        ("00", {"01", "10", "11"}), ("01", {"01", "10"}),
        ("10", {"01", "10"}), ("11", {"00", "01", "10"}),
    ):
        pairs = {pair for pair in words(2) if all(len(set(partner + pair)) > 1 for partner in partners)}
        assert pairs == expected
    print("Fixed partners 00, 01, 10, 11 admit respectively 3, 2, 2, 3 holder pairs.")


def check_join():
    path = RESEARCH / "HOLD-STRICT-20261203-001" / "referee-R1" / "upper_counts.json"
    builds = read_json(path)["builds"]
    nae = words(3) - {"000", "111"}
    assert check_knot("a b c; ~a ~b ~c", ("a", "b", "c"))["is_knot"]
    for label, need in (("old rows", 36), ("fresh rows", 0)):
        build = builds[label]
        full = set(build["full projections"]["three C readings"])
        before = set(build["without upper knot projections"]["three C readings"])
        assert full == nae and before == words(3)
        for sign in "01":
            assert {word[:2] for word in before if word[2] == sign} == words(2)
            assert {word[:2] for word in full if word[2] == sign} == words(2) - {sign * 2}
        needed = build["three-C binding released by tower laws by tower and local law number"]
        assert list(map(len, needed)) == [need] * 3
    order = builds["old rows"]["alternative one-founder order"]
    assert order["prefixes checked"] == 166 and not order["refused prefixes"]
    assert order["upper knot position including founder"] == 56
    assert not order["upper knot shares a pair with any other knot in the final stage"]
    hub = check_knot("a b z; ~a ~b ~z; z d e; ~z ~d ~e", ("a", "b", "z", "d", "e"))
    assert len(hub["allowed"]) == 18 and not hub["loss_on_erasure"] and not hub["is_knot"]
    print("Three separate held tops: 8 to 6 words, aligned 4-to-3 products on both signs of the third "
          "reading, 108/108 lower laws needed under own-pair holding, "
          "0/108 with fresh pairs. One-founder join at 56. Shared fixed group: 18 five-name words, K2 fails.")


def check_observed():
    sources = []
    for group in (4, 5):
        path = RESEARCH / (HISTORY + "J") / "independent" / f"group-{group}-source.json.gz"
        marks = read_json(path)["evidence"]["marks"]
        sources.append(marks["R"]["words"])
        classes = (global_class(marks["M"]["Q_words"]), global_class(marks["R"]["words"]))
        assert classes == ((1, 2) if group == 4 else (0, 1))
    released = read_json(RESEARCH / (HISTORY + "L") / "independent" / "released-through-02.json.gz")
    winner = released["rows"][2]["winner"]
    assert winner["birth"] == 80 and sources[0] == winner["words"] == ["0011", "1100"]
    continued = read_json(RESEARCH / (HISTORY + "M") / "independent" / "rung-0.json.gz")["evidence"]
    assert continued["mark"] is None and continued["totals"]["qualified_accepts"] == 0
    print("Historical controls: first higher marks change global class 1→2 and 0→1. "
          "Actual receiving use at 80 keeps class 2 and the exact 0011/1100 pair. "
          "The unchanged continuation had zero qualified draws.")


def check_faithful(roster):
    written = {tuple(sorted(knot)) for knot in roster}
    names = sorted({name for knot in roster for name in knot})
    with stage_solver(roster) as solver:
        for triple in itertools.combinations(names, 3):
            expected = words(3) - {"000", "111"} if triple in written else words(3)
            assert project(solver, triple) == expected


def grown_component(knots, seed, originals):
    names = {seed}
    while True:
        added = set()
        for knot in knots:
            grown = set(knot) - originals
            if names & grown:
                added.update(grown)
        if added <= names:
            return names
        names.update(added)


def check_aligned_originals(before, upper, originals):
    axes = (39, 5, 9, 19)
    original_ids = {
        "0011": [0x26bff00, 0x27bff00, 0x2fbf301],
        "1100": [0x5040cfe, 0x58400ff, 0x59400ff],
    }
    for sign, word in ((0, "0011"), (1, "1100")):
        sign_pair = str(sign) * 2
        intact_pair = f"{1 - sign}{sign}"
        expected = (tuple(sorted((sign_pair, intact_pair))), (intact_pair,))
        outcomes = Counter()
        supporting = []
        assumptions = [name + 1 if bit == "1" else -(name + 1) for name, bit in zip(axes, word)]
        with stage_solver(before) as source, stage_solver(before) as pre, stage_solver(before + [upper]) as post:
            while source.solve(assumptions=assumptions):
                original = [lit for lit in source.get_model() if abs(lit) - 1 in originals]
                assert len(original) == len(originals)
                source.add_clause([-lit for lit in original])
                supporting.append(sum(1 << (lit - 1) for lit in original if lit > 0))
                fixed = [(abs(lit) - 1, lit > 0) for lit in original]
                old = tuple(sorted(project(pre, (39, 44), fixed)))
                new = tuple(sorted(project(post, (39, 44), fixed)))
                outcomes[old, new] += 1
            assert outcomes == {expected: 3}
            assert sorted(supporting) == original_ids[word]

        # Even under a weaker stated interface, the 39 part's additional measured
        # value 9 must be allowed to accompany 39 when we vary the other part.
        boundary = ((1, sign), (5, sign), (19, 1 - sign))
        with stage_solver(before) as pre, stage_solver(before + [upper]) as post:
            assert project(pre, (39, 44), boundary) == words(2)
            assert project(post, (39, 44), boundary) == words(2) - {sign_pair}
            other_value = f"{sign}{1 - sign}{1 - sign}"
            lost_value = f"{sign}{1 - sign}{sign}"
            parts = project(pre, (39, 9, 44), boundary)
            assert parts == words(3) - {other_value}
            assert lost_value not in project(post, (39, 9, 44), boundary)
        identifiers = ", ".join(hex(value) for value in sorted(supporting))
        print(f"Aligned source {word}: {identifiers} each permits {expected[0]} before "
              f"and {expected[1]} after; no prejoin square. Coarse prejoin parts (39,9) and 44 "
              f"already exclude {other_value}.")


def check_ancestry():
    path = RESEARCH / (HISTORY + "L") / "next_source" / "source.json.gz"
    origin = read_json(path)["origin"]
    base, events = origin["base"], origin["events"]
    originals = set(origin["original_basis"])
    assert len(base) == 33 and len(events) == 80

    # Each of these two isolated subhistories was actually drawn. Check the regime
    # of its third (fresh or old), its own exact payer, and each whole-stage gate.
    parts = ((32, 63, 64), (54, 66))
    part_names = []
    for part in parts:
        roster = base.copy()
        used = set()
        for number in part:
            event = events[number - 1]
            assert event["birth"] == number
            assert any(set(event["held_pair"]) <= set(knot) for knot in roster)
            was_new = all(event["third"] not in knot for knot in origin["stage"][:len(base) + number - 1])
            is_new = all(event["third"] not in knot for knot in roster)
            assert is_new == was_new
            roster.append(event["knot"])
            check_faithful(roster)
            used.update(event["knot"])
        part_names.append(used)
    assert part_names[0].isdisjoint(part_names[1])
    before = base + [event["knot"] for event in events[:67]]
    upper = events[67]["knot"]
    assert upper == [1, 39, 44]
    assert [event["birth"] for event in events[:67] if 39 in event["knot"]] == [32, 64]
    assert [event["birth"] for event in events[:67] if 44 in event["knot"]] == [54, 66]
    assert all(not {39, 44} <= set(knot) for knot in before)

    # Ask for one common setting of every other name where both outputs can vary.
    # At such a setting the other two names in every incident NAE must oppose.
    with stage_solver(before) as witness, stage_solver(before) as pre, stage_solver(before + [upper]) as post:
        for knot in before:
            if {39, 44}.intersection(knot):
                pair = [name + 1 for name in knot if name not in (39, 44)]
                assert len(pair) == 2
                witness.add_clause(pair)
                witness.add_clause([-literal for literal in pair])
        for sign in (0, 1):
            assert witness.solve(assumptions=[2 if sign else -2])
            fixed = [(abs(lit) - 1, lit > 0) for lit in witness.get_model() if abs(lit) - 1 not in (39, 44)]
            assert project(pre, (39, 44), fixed) == words(2)
            assert project(post, (39, 44), fixed) == words(2) - {str(sign) * 2}

    axes = (39, 5, 9, 19)
    for omitted in ((), (64,), (66,), *parts):
        roster = base + [event["knot"] for event in events[:68] if event["birth"] not in omitted]
        with stage_solver(roster) as solver:
            available = project(solver, axes)
        assert available == (words(4) if omitted else words(4) - {"0011", "1100"})
    assert events[67]["payer_roster_indices"] == [len(base) + 64 - 1]
    print("Source mark 68: both grown subhistories (32,63,64) and (54,66) replay in isolation. "
          "Both outputs vary independently on an unaligned fixed remainder. Either relational "
          "withdrawal restores the two words. The literal withdrawal of 64 loses the upper payer.")
    check_aligned_originals(before, upper, originals)

    # Complete carriers of the grown names at 80, with the original layer as
    # common background. Exact funding crossed between the carriers already at 74.
    last = events[79]
    assert last["knot"] == [33, 40, 48]
    before_eighty = [event["knot"] for event in events[:79]]
    assert grown_component(before_eighty, 33, originals) == {33, 48}
    assert grown_component(before_eighty, 40, originals) == {34, 40}
    crossing = events[73]
    assert crossing["knot"] == [15, 21, 48] and crossing["held_pair"] == [15, 21]
    assert crossing["payer_roster_indices"] == [len(base) + 38 - 1]
    assert events[37]["knot"] == [15, 21, 34]
    assert last["payer_roster_indices"] == [len(base) + 69 - 1]
    print("Receiving use 80: prejoin grown-name groups {33,48} and {34,40} are separate in the "
          "written laws. The sole payer donor for 74 in the former is birth 38 in the latter. "
          "Removing 69 also loses the sole donor of the payer of 80.")


if __name__ == "__main__":
    check_signs()
    check_step_law()
    check_alternating("O")
    check_alternating("V")
    check_join()
    check_observed()
    check_ancestry()
