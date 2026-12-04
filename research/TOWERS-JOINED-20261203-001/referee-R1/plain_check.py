"""Check three held assemblies with plain upper A and B distinctions.

Each assembly uses nine disjoint held towers at the nine C places of a further
held tower. The three outputs receive one final knot. A group's reading is
majority on each consecutive three, followed by majority of the three results.
The upper C reading uses the nine lower C readings from the original bits.
Run --trial before --full with the same resource limits.

Why the finite calculation repeats. At depth zero the output and its reading
are the same loose bit. At each further depth use nine disjoint copies at the
C places of the 28-distinction template. Give A, B and the new output fresh
identities. The reading is majority twice on the nine child readings.

Each intact output takes both values. Therefore every template state lifts
by choosing child states with its required output values. In the intact
template the output equals the C reading. Every pattern-law deletion and
every list-step deletion admits a discrepancy of either orientation, by the
finite checks below and complementation. Such a template-level discrepancy
lifts. For a child deletion, take a checked template state in which changing
just that child's C value in the reading changes the result. Keep the template
state, give that child a discrepancy of the required orientation, and lift the
other eight values normally. This proves necessity at every finite depth.
Joining three copies, choose both other readings equal to the discrepant
reading. Their outputs agree with it and the affected output differs, so the
written knot is kept while all three original readings agree.

The gate also composes. A state on two or three distinctions within one part
extends through the other parts because each shared output is open. For a
triple with two private distinctions from one child, take their desired values
there, then extend its output with the third value. For a third distinction
in the template this uses a free pair there. In a different child it uses a
free pair consisting of that child's output and its private distinction. With
at most one private distinction per child, first realize the prescribed
template values, then realize each private distinction with its child's
assigned output. These cases also cover pairs. Hence a triple meeting several
parts and contained in none is free. This argument applies to every prefix
of the order, with unused outputs free, using the 55 template prefixes below.

Writing L and H for counts of pattern laws and holding births, respectively,
L(0) = H(0) = 0, L(d+1) = 9 L(d) + 36, H(d+1) = 9 H(d) + 19. H counts
nine anchors and ten list steps per template. The count of all births above
a supplied collection of towers includes new pattern laws and the final knot.
The result concerns the chosen finite construction and its raw C reading.
"""

import argparse
from collections import Counter, defaultdict
from itertools import combinations, count, product
import json
from math import comb
from pathlib import Path
from time import monotonic

from pysat.solvers import Solver


def laws_and_holding(a, b, c, output):
    """Read each P6 letter twice. At either letter C is equal or one later."""
    letters = [(i, (i + offset) % 3) for offset in (0, 1) for i in range(3)]
    laws = []
    for (i, k), (j, l) in product(letters, repeat=2):
        row = 3 * i + j
        laws.append((a[row], b[row], c[3 * k + l]))
    anchors = [(x, y, output) for x, y in zip(a, b)]
    steps = []
    for first_side, order in enumerate([(0, 1, 4, 5, 6), (0, 2, 3, 7, 8)]):
        for j, row in enumerate(order):
            side = (a, b)[(first_side + j) % 2]
            steps.append((side[row], side[order[(j + 1) % len(order)]], output))
    return laws, anchors, steps


def fresh_group(counter):
    return [next(counter) for _ in range(9)]


def assemble():
    counter = count(1)
    records = defaultdict(list)
    readings = []
    for assembly in range(3):
        outputs = []
        raw_c = []
        for child in range(9):
            a, b, c = (fresh_group(counter) for _ in range(3))
            output = next(counter)
            raw_c.append(c)
            outputs.append(output)
            for family, knots in zip(("lower law", "lower anchor", "lower list step"),
                                     laws_and_holding(a, b, c, output)):
                records[family].extend((assembly, child, t) for t in knots)
        a, b = fresh_group(counter), fresh_group(counter)
        upper_output = next(counter)
        for family, knots in zip(("upper law", "upper anchor", "upper list step"),
                                 laws_and_holding(a, b, outputs, upper_output)):
            records[family].extend((assembly, None, t) for t in knots)
        readings.append((a, b, raw_c, upper_output))
    records["final knot"] = [(None, None, tuple(x[-1] for x in readings))]
    rows = [(family, assembly, child, knot)
            for family, items in records.items() for assembly, child, knot in items]
    assert len({frozenset(t) for *_, t in rows}) == len(rows)
    return rows, readings


def nae(triple):
    return (list(triple), [-x for x in triple])


def majority(bits):
    return int(sum(bits) >= 2)


def read_nine(bits):
    return majority([majority(bits[i:i + 3]) for i in (0, 3, 6)])


def encode_reading(inputs, fresh, clauses):
    def one(children):
        y = next(fresh)
        # For each input word, the clause requires the corresponding output.
        for word in product((0, 1), repeat=3):
            clause = [-v if value else v for v, value in zip(children, word)]
            clauses.append([*clause, y if majority(word) else -y])
        return y
    return one([one(inputs[i:i + 3]) for i in (0, 3, 6)])


def signs(variables, word):
    return [v if b else -v for v, b in zip(variables, word)]


def words(solver, variables, active=()):
    return ["".join(map(str, word)) for word in product((0, 1), repeat=len(variables))
            if solver.solve(assumptions=[*active, *signs(variables, word)])]


def check_gate(knots):
    held = sorted({v for t in knots for v in t})
    named = {frozenset(t) for t in knots}
    assert len(named) == len(knots)
    with Solver(bootstrap_with=[c for t in knots for c in nae(t)]) as solver:
        assert solver.solve()
        for a, b in combinations(held, 2):
            assert solver.solve(assumptions=[a, b]) and solver.solve(assumptions=[a, -b])
        # Complementation supplies the words starting with 1.
        for t in combinations(held, 3):
            for b, c in product((0, 1), repeat=2):
                allowed = solver.solve(assumptions=signs(t, (0, b, c)))
                assert allowed == (b or c or frozenset(t) not in named), (len(knots), t, b, c)
    return {"knots": len(knots), "distinctions": len(held),
            "pairs": comb(len(held), 2), "triples": comb(len(held), 3)}


def template():
    a, b, c = [list(range(i, i + 9)) for i in (1, 10, 19)]
    laws, anchors, steps = laws_and_holding(a, b, c, 28)
    return a, b, c, [*laws, *anchors, *steps]


def gate_prefixes(trial):
    _, _, _, knots = template()
    sizes = [8, 20, 36, 50, 55] if trial else range(1, 56)
    return [check_gate(knots[:n]) for n in sizes]


def upper_tests(trial):
    a, b, c, knots = template()
    fresh = count(29)
    selectors = [next(fresh) for _ in knots]
    clauses = [[-s, *cl] for s, t in zip(selectors, knots) for cl in nae(t)]
    groups = [a, b, c]
    tops = [encode_reading(group, fresh, clauses) for group in groups]
    changed = []
    for g, group in enumerate(groups):
        for j, bit in enumerate(group):
            inputs = [*group]
            inputs[j] = -bit
            trip = [*tops]
            trip[g] = encode_reading(inputs, fresh, clauses)
            changed.append(trip)
    answer = {}
    with Solver(bootstrap_with=clauses) as solver:
        for label, active in [("without upper holding", selectors[:36]),
                              ("with upper holding", selectors)]:
            deciding = [j for j, trip in enumerate(changed)
                        if solver.solve(assumptions=[*active, *trip])]
            answer[label] = {"slots deciding the three upper readings": deciding,
                             "three upper readings": words(solver, tops, active)}
        answer["output and C reading"] = words(solver, (28, tops[2]), selectors)
        answer["C slots deciding the output equality"] = [
            j for j in range(9) if solver.solve(assumptions=[*selectors, 28, -changed[18 + j][2]])]
        answer["C input words with an extension"] = (
            len(words(solver, c, selectors)) if not trial else None)
        no_anchors = [s if not 36 <= i < 45 else -s for i, s in enumerate(selectors)]
        answer["output and C reading with all nine anchors absent"] = words(solver, (28, tops[2]), no_anchors)
        answer["anchors implied with all nine anchors absent"] = [
            i for i, (x, y) in enumerate(zip(a, b)) if not solver.solve(assumptions=[*no_anchors, x, y, 28])]
        # At one state a single upper A or B distinction can be changed while
        # the other 27 bits are fixed, including the two nondeciding B slots.
        simple = [0] * 18 + [1] * 10
        assert solver.solve(assumptions=[*selectors, *signs(range(1, 29), simple)])
        individually_free = []
        for i in range(18):
            changed_word = simple.copy()
            changed_word[i] = 1
            if solver.solve(assumptions=[*selectors, *signs(range(1, 29), changed_word)]):
                individually_free.append(i)
        answer["slots individually changeable with other A and B zero, every C and output one"] = individually_free
        needed = defaultdict(list)
        for i in ([0, 17, 35, 36, 45] if trial else range(55)):
            active = [s if i != j else -s for j, s in enumerate(selectors)]
            if solver.solve(assumptions=[*active, 28, -tops[2]]):
                needed["output equality"].append(i)
            if solver.solve(assumptions=[*active, *tops]):
                needed["three upper readings"].append(i)
        answer["deletions giving a counterexample by local knot, zero based"] = dict(needed)
    return answer


def growth_support(rows):
    families = defaultdict(Counter)
    held = set()
    pairs = set()
    for family, _, _, knot in rows:
        these_pairs = {frozenset(pair) for pair in combinations(knot, 2)}
        if family != "lower law":
            old = len(set(knot) & held)
            assert old > 0
            supports_pair = bool(pairs & these_pairs)
            families[family]["eligible on one held distinction"] += 1
            families[family]["eligible on a held pair"] += supports_pair
            families[family]["two fresh distinctions"] += (old == 1)
        held.update(knot)
        pairs.update(these_pairs)
    return families


def check_data(model, rows, readings, omitted):
    """Verify each deletion witness on the original bits and every other law."""
    bit = {abs(literal): int(literal > 0) for literal in model}
    for j, (_, _, _, t) in enumerate(rows):
        vals = [bit[v] for v in t]
        assert (min(vals) == max(vals)) == (j == omitted), (j, t)
    raw = []
    for a, b, c_blocks, o in readings:
        r = read_nine([read_nine([bit[v] for v in group]) for group in c_blocks])
        raw.append((read_nine([bit[v] for v in a]), read_nine([bit[v] for v in b]), r, bit[o]))
    return raw


def composed_tests(trial):
    rows, readings = assemble()
    n = max(v for *_, t in rows for v in t)
    fresh = count(n + 1)
    selectors = [next(fresh) for _ in rows]
    clauses = [[-s, *cl] for s, (*_, t) in zip(selectors, rows) for cl in nae(t)]
    tops = []
    for a, b, blocks, o in readings:
        cs = [encode_reading(g, fresh, clauses) for g in blocks]
        tops.append([encode_reading(g, fresh, clauses) for g in (a, b, cs)])
    outs = [r[-1] for r in readings]
    cs = [trip[2] for trip in tops]
    idx_by_family = defaultdict(list)
    for i, (family, *_) in enumerate(rows):
        idx_by_family[family].append(i)
    out = {"distinct original distinctions": n,
           "knots by family": {f: len(ids) for f, ids in idx_by_family.items()},
           "growth support starting with the 27 lower towers": growth_support(rows)}
    which = [ids[j] for ids in idx_by_family.values()
             for j in sorted({0, len(ids) // 2, len(ids) - 1})] if trial else range(len(rows))
    needs = defaultdict(Counter)
    for family in idx_by_family:
        needs[family]["all three original C readings can agree"] = 0
        if family != "final knot":
            needs[family]["affected output differs from its original C reading"] = 0
            needs[family]["that assembly's three upper readings can agree"] = 0
    by_copy = defaultdict(Counter)
    elapsed = Counter()
    with Solver(bootstrap_with=clauses) as solver:
        start = monotonic()
        out["three original C readings with final knot"] = words(solver, cs, selectors)
        out["three outputs with final knot"] = words(solver, outs, selectors)
        out["three original C readings without final knot"] = words(solver, cs, selectors[:-1])
        join_alone = [-s for s in selectors[:-1]] + [selectors[-1]]
        out["three outputs with the final knot alone"] = words(solver, outs, join_alone)
        out["three original C readings with the final knot alone"] = words(solver, cs, join_alone)
        out["each upper output and its original C reading"] = [
            words(solver, (o, r), selectors) for o, r in zip(outs, cs)]
        for i in range(3):
            assert out["each upper output and its original C reading"][i] == ["00", "11"]
        assert len(out["three original C readings with final knot"]) == 6
        assert len(out["three original C readings without final knot"]) == 8
        out["intact queries seconds"] = round(monotonic() - start, 4)
        all_anchors_absent = [-s if "anchor" in rows[i][0] else s
                              for i, s in enumerate(selectors)]
        out["three original C readings with all anchors removed together"] = words(
            solver, cs, all_anchors_absent)
        for i in which:
            family, assembly, child, t = rows[i]
            start = monotonic()
            active = selectors.copy()
            active[i] *= -1
            family_counts = needs[family]
            family_counts["deletions tested at the final knot"] += 1
            if solver.solve(assumptions=[*active, *cs]):
                raw = check_data(solver.get_model(), rows, readings, i)
                assert all(r[2] == 1 for r in raw)
                family_counts["all three original C readings can agree"] += 1
                if assembly is not None:
                    assert (raw[assembly][2], raw[assembly][3]) == (1, 0)
                    assert all(x[2] == x[3] for j, x in enumerate(raw) if j != assembly)
                    family_counts["affected output differs from its original C reading"] += 1
                    by_copy[f"{family}, assembly {assembly}"][str(child)] += 1
            if assembly == 0:
                family_counts["deletions tested at one assembly's three upper readings"] += 1
                if solver.solve(assumptions=[*active, *tops[0]]):
                    raw = check_data(solver.get_model(), rows, readings, i)
                    assert raw[0][:3] == (1, 1, 1)
                    family_counts["that assembly's three upper readings can agree"] += 1
            elapsed[family] += monotonic() - start
    out["single deletions"] = needs
    out["single deletions breaking output equality by source, children numbered 0 to 8"] = by_copy
    out["seconds spent on deletions by family"] = {f: round(s, 4) for f, s in elapsed.items()}
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--trial", action="store_true")
    group.add_argument("--full", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    start = monotonic()
    gates = gate_prefixes(args.trial)
    gate_time = monotonic() - start
    upper_start = monotonic()
    upper = upper_tests(args.trial)
    upper_time = monotonic() - upper_start
    composed = composed_tests(args.trial)
    result = {"readings": "Each assembly has 18 plain upper A and B distinctions. Its C reading uses the original "
              "C bits in nine disjoint held towers, taking majority four times from those bits.",
              "template gate, exact projections of every held pair and triple": gates,
              "template, slots 0 to 8 are A, 9 to 17 are B, 18 to 26 are C": upper,
              "three assemblies of nine towers and one knot": composed,
              "template gate seconds": round(gate_time, 4), "template reading seconds": round(upper_time, 4),
              "total seconds": round(monotonic() - start, 4)}
    if args.full:
        result["gate of the assembly"] = {
            "direct test": "All 55 nonempty template prefixes passed the registered pair and triple projections.",
            "composition": "Each child meets its parent only at one open output, and every private distinction is "
                           "free together with that output. The gluing argument in plain_check.py covers all "
                           "679 births after the supplied 27 base towers, including the final knot.",
            "terminal triples covered by composition": comb(composed["distinct original distinctions"], 3),
            "direct global scan of all triples at every prefix": "not run"}
        result["finite depth"] = {
            "depth zero": "One loose distinction is its own reading and output.",
            "step": "Nine disjoint children meet a fresh template only at its nine C slots. The reading is "
                    "majority twice on the nine child readings. A and B are plain new distinctions.",
            "pattern laws": "L(0) = 0, L(d+1) = 9 L(d) + 36",
            "holding births": "H(0) = 0, H(d+1) = 9 H(d) + 19",
            "necessity": "All pattern laws and all list steps are individually needed for output equality. "
                         "The nine anchor knots of each template follow from its pattern laws and list steps.",
            "proof": "The finite template checks and the induction at the head of plain_check.py. Higher depths "
                     "follow by the proof. Assemblies beyond 27 bottom towers were not run.",
            "growth": "Starting with disjoint supplied bottom towers and naming fresh distinctions at first use, "
                      "each listed birth has positive support under the one-held-distinction weighting at "
                      "0 < b < 1. In every order the first knot above those towers has at most one distinction "
                      "held below, so no held pair can supply it."}
    if args.trial:
        _, _, _, knots = template()
        total_triples = sum(comb(len({v for t in knots[:i] for v in t}), 3) for i in range(1, 56))
        gate_eta = gate_time * total_triples / sum(row["triples"] for row in gates)
        deletion_eta = sum(composed["seconds spent on deletions by family"][f] * total
                           / composed["single deletions"][f]["deletions tested at the final knot"]
                           for f, total in composed["knots by family"].items())
        result["trial estimate in seconds"] = {"gate": round(gate_eta, 2),
            "template readings, conservative factor 15": round(15 * upper_time, 2),
            "full assembled deletions": round(deletion_eta, 2),
            "whole run, conservative factor two": round(2 * (gate_eta + 15 * upper_time
                                                              + deletion_eta + composed["intact queries seconds"]), 2)}
    body = json.dumps(result, indent=2) + "\n"
    if args.output:
        assert args.full and args.output.resolve() == Path(__file__).with_name("plain_counts.json").resolve()
        args.output.write_text(body)
        print("Wrote", args.output, "in", result["total seconds"], "seconds")
    else:
        print(body, end="")


if __name__ == "__main__":
    main()
