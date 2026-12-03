"""Exact census of single outside knots in the height-three P6 tower.

A partial assignment extends to the unmodified tower exactly when its fully
assigned equal A/B pairs have one value and no assigned C in their lists has
that value. Complete every other A/B pair with opposite values. This proves
the criterion because any two lists of C distinctions share a distinction.

In those completions all unforced C distinctions and all completely
unassigned A/B pairs vary independently. If one of the three distinctions
of a candidate knot can vary there, it can disagree with another distinction
of the knot. In the only correlated case, the two members of one unassigned
A/B pair are already opposite. Otherwise, all three knot distinctions
are individually fixed in the displayed family. An assigned distinction
or a C fixed there is fixed in every completion. The only potentially
varying distinction is an unassigned A or B whose mate is assigned. If
one such distinction can change in any completion, use that completion's
C values and keep this pair equal while reverting all other incompletely
assigned pairs to opposite members. This changes one knot distinction
from its value in the displayed family. Thus a possible partial assignment
fails after adding the knot exactly when its three distinctions are
individually forced to the same value. Complementation reduces that value
to 0. The gate reads assignments of up to three distinctions, so unions
of forcing supports of size at most three suffice.

A coordinate translation or simultaneous reflection preserves list
membership. For a reflection p maps to -p+d and q to 1-q+d, so the two
allowed differences 0 and 1 exchange. Coordinate permutations preserve the
gate and extend to the next height by fixing its first coordinate. Coordinate
translations and reflections alone preserve every majority layer and act
transitively on laws. Use these last transformations to carry the equality
classes of top-000 deletion states for one law to every law.
"""

import argparse
from collections import Counter, defaultdict
from itertools import combinations, product
import json
from pathlib import Path
import random
import resource
from time import monotonic

from pysat.solvers import Solver


KEPT = "kept"
TIE = "tied pair"
UNHELD = "implied not-all-equal relation unheld"
TWISTED = "bond of another shape"


def word_index(word):
    result = 0
    for digit in word:
        result = 3 * result + digit
    return result


class Tower:
    def __init__(self, height):
        self.height = height
        self.words = tuple(product(range(3), repeat=height))
        self.size = len(self.words)
        self.n = 3 * self.size
        self.c_lists = tuple(
            frozenset(word_index(tuple((p + d) % 3 for p, d in zip(word, choice)))
                      for choice in product(range(2), repeat=height))
            for word in self.words
        )
        self.ab_lists = tuple(
            frozenset(p for p, values in enumerate(self.c_lists) if q in values)
            for q in range(self.size)
        )
        self.laws = tuple((p, self.size + p, 2 * self.size + q)
                          for p, values in enumerate(self.c_lists) for q in sorted(values))
        self.law_set = frozenset(self.laws)

    def describe(self, distinction):
        group, index = divmod(distinction, self.size)
        return [group, list(self.words[index])]

    def partial_extends(self, literals):
        if any(-literal in literals for literal in literals):
            return False
        equal_value = None
        for literal in literals:
            p = abs(literal) - 1
            if p >= self.size:
                continue
            sign = 1 if literal > 0 else -1
            if sign * (self.size + p + 1) not in literals:
                continue
            if equal_value is not None and equal_value != sign:
                return False
            equal_value = sign
            if any(sign * (2 * self.size + q + 1) in literals for q in self.c_lists[p]):
                return False
        return True

    def gate_generators(self):
        size = self.size
        yield tuple(((group + 1) % 2 if group < 2 else 2) * size + p
                    for group in range(3) for p in range(size))
        for coordinate in range(self.height):
            for reflection in (False, True):
                yield self.word_relabelling(
                    tuple(1 if j == coordinate and not reflection else 0
                          for j in range(self.height)),
                    tuple(reflection and j == coordinate for j in range(self.height)),
                )
        for j in range(self.height - 1):
            indices = list(range(self.height))
            indices[j], indices[j + 1] = indices[j + 1], indices[j]
            yield tuple(group * size + word_index([word[i] for i in indices])
                        for group in range(3) for word in self.words)

    def word_relabelling(self, shifts, reflections):
        return tuple(
            group * self.size + word_index(
                tuple(((-value + (group == 2) if reflect else value) + shift) % 3
                      for value, shift, reflect in zip(word, shifts, reflections)))
            for group in range(3) for word in self.words
        )

    def embed(self, knot):
        return tuple(distinction + 2 * self.size * (distinction // self.size)
                     for distinction in knot)


def relabel(knots, relabelling):
    return tuple(sorted(relabelling[distinction] for distinction in knots))


def knot_orbits(tower, grown, outside):
    generators = tuple(tower.gate_generators())
    for relabelling in generators:
        assert {relabel(law, relabelling) for law in tower.laws} == tower.law_set
        extension = []
        for distinction in range(grown.n):
            group, index = divmod(distinction, grown.size)
            first, inner = divmod(index, tower.size)
            image_group, image_word = divmod(relabelling[group * tower.size + inner], tower.size)
            extension.append(image_group * grown.size + first * tower.size + image_word)
        assert {relabel(law, extension) for law in grown.laws} == grown.law_set
        assert all(relabel(tower.embed((x,)), extension) == tower.embed((relabelling[x],))
                   for x in range(tower.n))
    unseen = set(outside)
    for representative in outside:
        if representative not in unseen:
            continue
        unseen.remove(representative)
        orbit = [representative]
        for knot in orbit:
            for relabelling in generators:
                image = relabel(knot, relabelling)
                if image in unseen:
                    unseen.remove(image)
                    orbit.append(image)
        yield representative, orbit
    assert not unseen


class ExactGate:
    def __init__(self, tower):
        self.tower = tower
        self.zero_supports = [self.forces_zero(x) for x in range(tower.n)]

    def forces_zero(self, x):
        """All ways to force x=0, retaining supports of at most three literals."""
        tower = self.tower
        size = tower.size
        group, p = divmod(x, size)
        supports = [frozenset((-x - 1,))]
        if group == 2:
            supports.extend(frozenset((s + 1, size + s + 1)) for s in tower.ab_lists[p])
        else:
            mate = (1 - group) * size + p + 1
            supports.extend(frozenset((mate, 2 * size + q + 1)) for q in tower.c_lists[p])
            supports.extend(frozenset((mate, -s - 1, -size - s - 1))
                            for s in range(size) if s != p)
        return supports

    def add(self, knot):
        unions = {frozenset()}
        for x in sorted(knot, key=lambda x: len(self.zero_supports[x])):
            candidates = set()
            for previous in unions:
                for required in self.zero_supports[x]:
                    combined = previous | required
                    if len(combined) <= 3 and self.tower.partial_extends(combined):
                        candidates.add(combined)
            unions = candidates
        required = frozenset(-x - 1 for x in knot)
        assert required in unions
        unions.remove(required)
        assert all(len(u) >= 2 for u in unions)
        tied = [u for u in unions if len(u) == 2]
        if tied:
            return TIE, min(tuple(sorted(u)) for u in tied)
        implied = [u for u in unions if all(lit > 0 for lit in u) or all(lit < 0 for lit in u)]
        if implied:
            return UNHELD, min(tuple(sorted(u)) for u in implied)
        if unions:
            return TWISTED, min(tuple(sorted(u)) for u in unions)
        return KEPT, ()


def classify_prediction(tower, knot):
    size = tower.size
    groups = tuple(distinction // size for distinction in knot)
    indices = tuple(distinction % size for distinction in knot)
    if groups == (2, 2, 2):
        return "refused"
    if groups[-2:] == (2, 2):
        common = tower.ab_lists[indices[1]] & tower.ab_lists[indices[2]]
        return "break" if common == {indices[0]} else "refused"
    ab_a = {x for g, x in zip(groups, indices) if g == 0}
    ab_b = {x for g, x in zip(groups, indices) if g == 1}
    common = ab_a & ab_b
    if common and groups[-1] != 2:
        return "refused"
    if common:
        p, = common
        q = indices[-1]
        bad = [j for j, (a, c) in enumerate(zip(tower.words[p], tower.words[q]))
               if (c - a) % 3 == 2]
        if bad == [tower.height - 1]:
            return "swap"
    return "harmless"


def add_naes(solver, knots):
    for knot in knots:
        solver.add_clause([x + 1 for x in knot])
        solver.add_clause([-x - 1 for x in knot])


def add_majorities(solver, n):
    layers = [list(range(1, n + 1))]
    next_var = n + 1
    while len(layers[-1]) > 3:
        current = layers[-1]
        following = []
        for i in range(0, len(current), 3):
            y = next_var
            next_var += 1
            following.append(y)
            for a, b in combinations(current[i:i + 3], 2):
                solver.add_clause([-a, -b, y])
                solver.add_clause([a, b, -y])
        layers.append(following)
    return layers


def top_zero(top):
    return [-x for x in top]


def deletion_partition(tower):
    """The equality classes in every top-000 state with the first law removed."""
    with Solver() as solver:
        layers = add_majorities(solver, tower.n)
        add_naes(solver, tower.laws[1:])
        top = top_zero(layers[-1])
        assert solver.solve(assumptions=top)
        # Each satisfying check refines every class. An unsatisfiable unequal
        # pair certifies equality even after later refinements.
        proven = set()
        classes = [list(range(1, tower.n + 1))]
        queries, witnesses = 1, 0
        while True:
            pair = next(((c[0], x) for c in classes for x in c[1:] if (c[0], x) not in proven), None)
            if pair is None:
                break
            a, b = pair
            for word in ([a, -b], [-a, b]):
                queries += 1
                if solver.solve(assumptions=top + word):
                    model = solver.get_model()
                    classes = [part for c in classes
                               for part in ([x for x in c if model[x - 1] < 0],
                                            [x for x in c if model[x - 1] > 0]) if part]
                    witnesses += 1
                    break
            else:
                proven.add(pair)
    with Solver() as solver:
        top = top_zero(add_majorities(solver, tower.n)[-1])
        add_naes(solver, tower.laws)
        assert not solver.solve(assumptions=top)
    return [tuple(x - 1 for x in c) for c in classes if len(c) >= 3], queries + 1, witnesses


def spare_laws(tower, eligible=None):
    classes, queries, witnesses = deletion_partition(tower)
    spares = defaultdict(list)
    for law in tower.laws:
        p, q = tower.words[law[0]], tower.words[law[-1] % tower.size]
        transport = tower.word_relabelling(p, tuple(a != c for a, c in zip(p, q)))
        assert relabel(tower.laws[0], transport) == law
        for group in classes:
            for knot in combinations(relabel(group, transport), 3):
                if eligible is None or knot in eligible:
                    spares[knot].append(law)
    return dict(spares), {"canonical_classes_with_at_least_three_distinctions": classes,
                           "SAT_queries": queries, "partition_refinements": witnesses}


def brute_control():
    """Unguided full truth tables for the nine-distinction tower and all additions."""
    tower = Tower(1)
    gate = ExactGate(tower)
    triples = tuple(combinations(range(tower.n), 3))
    pairs = tuple(combinations(range(tower.n), 2))

    def project(states, subset):
        return {tuple(state[x] for x in subset) for state in states}

    tower_states = [state for state in product(range(2), repeat=tower.n)
                    if all(len({state[x] for x in knot}) == 2 for knot in tower.laws)]
    assert len(tower_states) == 126
    observed = Counter()
    for candidate in triples:
        if candidate in tower.law_set:
            continue
        states = [state for state in tower_states if len({state[x] for x in candidate}) == 2]
        allowed_knots = tower.law_set | {candidate}
        missing = {triple: 8 - len(project(states, triple)) for triple in triples
                   if triple not in allowed_knots}
        kept = all(len(project(states, pair)) == 4 for pair in pairs) and not any(missing.values())
        reason, witness = gate.add(candidate)
        assert kept == (reason == KEPT), (candidate, reason, witness)
        if witness:
            assert any(all(state[abs(lit) - 1] == (lit > 0) for lit in witness) for state in tower_states)
            assert not any(all(state[abs(lit) - 1] == (lit > 0) for lit in witness) for state in states)
        observed[reason] += 1
    return {"tower_states": len(tower_states), "added_knots": sum(observed.values()),
            "gate_reasons": dict(observed)}


def direct_sat_gate(tower, candidate):
    """A literal projection oracle for small controls, independent of supports."""
    stage = tower.law_set | {candidate}
    with Solver() as solver:
        add_naes(solver, stage)
        assert solver.solve()
        for x, y in combinations(range(1, tower.n + 1), 2):
            if any(not solver.solve(assumptions=[x, v]) for v in (y, -y)):
                return False
        for a, b, c in combinations(range(1, tower.n + 1), 3):
            if (a - 1, b - 1, c - 1) not in stage:
                if any(not solver.solve(assumptions=[a, y, z]) for y, z in product((b, -b), (c, -c))):
                    return False
        return True


def sat_gate_controls():
    tower = Tower(2)
    gate = ExactGate(tower)
    controls = ((0, 9, 20), (0, 9, 24), (0, 18, 22), (0, 18, 19),
                (0, 1, 9), (0, 10, 21), (18, 19, 20), (0, 1, 2))
    result = []
    for candidate in controls:
        assert candidate not in tower.law_set
        reason, witness = gate.add(candidate)
        assert direct_sat_gate(tower, candidate) == (reason == KEPT)
        result.append({"knot": candidate, "gate": reason, "refusal_assignment": witness})
    return result


def check_refusal_assignment(tower, knot, witness):
    if witness:
        with Solver() as solver:
            add_naes(solver, tower.laws)
            assert solver.solve(assumptions=list(witness))
            add_naes(solver, [knot])
            assert not solver.solve(assumptions=list(witness))


def check_cores(tower, swapped, spares):
    outcome = Counter()
    for candidate in swapped:
        drops = spares[candidate]
        if len(drops) != 2:
            outcome["cases without two spare laws"] += 1
            continue
        for drop in drops:
            core = (tower.law_set - {drop}) | {candidate}
            by_ab = defaultdict(set)
            for a, b, c in core:
                assert b == tower.size + a
                by_ab[a].add(c)
            # This suffices for the same exact partial-extension criterion
            # used for the original tower, now for the changed lists.
            assert len(by_ab) == tower.size and all(a & b for a, b in combinations(by_ab.values(), 2))
            outcome["cores through the gate"] += 1
        with Solver() as solver:
            layers = add_majorities(solver, tower.n)
            add_naes(solver, (tower.law_set - set(drops)) | {candidate})
            assert solver.solve(assumptions=top_zero(layers[-1]))
        outcome["two-law deletions allowing a top-000 state"] += 1
        for drop in drops:
            core = (tower.law_set - {drop}) | {candidate}
            with Solver() as solver:
                layers = add_majorities(solver, tower.n)
                add_naes(solver, core)
                assert not solver.solve(assumptions=top_zero(layers[-1]))
                for layer, members in enumerate(layers[1:-1], 1):
                    crossings = Tower(tower.height - layer).laws
                    assert all(not solver.solve(assumptions=[-members[x] for x in cross])
                               for cross in crossings)
                    outcome[f"bound crossings at layer {layer}"] += len(crossings)
            # Previously needed laws remain needed as rules are removed.
            # Removing the other spare has the two-law deletion witness above.
            # Removing the outside knot has the original one-law witness.
            outcome["strict cores with the outside knot"] += 1
    return dict(outcome)


def grown_spares(tower, results, spares, limit=None):
    kept = [knot for knot, (_, next_gate, _) in results.items() if next_gate == KEPT]
    if limit is not None:
        kept = kept[:limit]
    embeddings = {tower.embed(knot): knot for knot in kept}
    grown = Tower(tower.height + 1)
    deletion_laws, partition = spare_laws(grown, eligible=embeddings)
    discrepancies, actually_implied = [], []
    queries = 0
    for embedding, knot in embeddings.items():
        observed = set(deletion_laws.get(embedding, ()))
        expected = {tower.embed(law) for law in spares.get(knot, ())}
        if observed != expected:
            discrepancies.append({"height_three_knot": knot, "height_four_spares": sorted(observed),
                                  "height_three_spares_embedded": sorted(expected)})
        # Every top-needed law is also logically needed. Check only the
        # remaining laws for material implication by their stage.
        for law in sorted(observed):
            with Solver() as solver:
                add_naes(solver, (grown.law_set - {law}) | {embedding})
                queries += 1
                if not solver.solve(assumptions=[-x - 1 for x in law]):
                    actually_implied.append({"height_three_knot": knot, "height_four_law": law})
    return {
        "embeddings_passing_height_four_gate": len(kept),
        "spare_law_counts": dict(Counter(len(deletion_laws.get(embedding, ())) for embedding in embeddings)),
        "discrepancies_from_embedded_height_three_spares": discrepancies,
        "tower_laws_logically_implied_by_the_rest": actually_implied,
        "logical_implication_SAT_queries": queries, "deletion_partition": partition,
    }


def audit_raw(tower, sets, results, spares):
    out = Path(__file__).resolve().parents[1] / "out"
    expected = {
        "break": sorted(sets["break"]),
        "swap": sorted(sets["swap"]),
        "other": random.Random(20261203).sample(sorted(sets["harmless"] | sets["refused"]), 300),
    }
    sources = {"h3_break_a.jsonl": ("break", 0, 108),
               "h3_break_b.jsonl": ("break", 108, 216),
               "h3_swap.jsonl": ("swap", 0, 108),
               "h3_other_a.jsonl": ("other", 0, 150),
               "h3_other_b.jsonl": ("other", 150, 300)}
    summary = {}
    for name, (kind, first, stop) in sources.items():
        rows = [json.loads(line) for line in (out / name).read_text().splitlines()]
        assert [tuple(row["chord"]) for row in rows] == expected[kind][first:stop], name
        counts = Counter()
        for row in rows:
            knot = tuple(row["chord"])
            assert row["kind"] == kind
            assert row["words"] == [tower.describe(x) for x in knot]
            gate, grown, category = results[knot]
            assert row["kept beside P6^3"] == (gate == KEPT)
            counts[category] += 1
            if gate == KEPT and kind != "swap":
                assert row["P6^4 + chord faithful"] == (grown == KEPT)
                assert row.get("refused because") == (None if grown == KEPT else grown)
            else:
                assert "P6^4 + chord faithful" not in row and "refused because" not in row
            if gate == KEPT and kind != "break":
                assert row["tower laws needed at the top"] == len(tower.laws) - len(spares.get(knot, ()))
            else:
                assert "tower laws needed at the top" not in row
            if kind == "swap":
                assert row["core"] == {"knots": 216, "with the chord": True,
                                       "every knot needed": True, "crossings bound": [[1, 36, 36], [2, 6, 6]],
                                       "through the gate": True}
            else:
                assert "core" not in row
        summary[name] = dict(counts)
    return {"seed": 20261203, "sample_draws": len(expected["other"]),
            "sample_population": len(sets["harmless"] | sets["refused"]),
            "matched_rows": sum(sum(counts.values()) for counts in summary.values()), "files": summary}


def targeted_strata(tower, predictions, results):
    special = predictions["break"] | predictions["swap"]
    nearby = {tuple(sorted(pair + (x,))) for knot in special for pair in combinations(knot, 2)
              for x in range(tower.n) if x not in knot} - special - tower.law_set
    rows = {"one substituted distinction from a predicted special": Counter(results[k][2] for k in nearby)}
    for knot, (_, _, category) in results.items():
        groups = tuple(x // tower.size for x in knot)
        indices = tuple(x % tower.size for x in knot)
        name = "".join("ABC"[group] for group in groups)
        if groups[-2:] == (2, 2) and groups[0] != 2:
            common = tower.ab_lists[indices[1]] & tower.ab_lists[indices[2]]
            name += f", {len(common)} common A/B pairs, uses one: {indices[0] in common}"
        if groups == (0, 1, 2) and indices[0] == indices[1]:
            p, q = tower.words[indices[0]], tower.words[indices[-1]]
            bad = "".join(str(i) for i, (a, c) in enumerate(zip(p, q), 1) if (c - a) % 3 == 2)
            name += f", matched A/B pair, outside choices at letters {bad}"
        rows.setdefault(name, Counter())[category] += 1
    return {name: dict(counts) for name, counts in sorted(rows.items())}


def census(orbit_limit):
    tower, grown = Tower(3), Tower(4)
    gate, grown_gate = ExactGate(tower), ExactGate(grown)
    outside = [k for k in combinations(range(tower.n), 3) if k not in tower.law_set]
    predictions = defaultdict(set)
    for knot in outside:
        predictions[classify_prediction(tower, knot)].add(knot)
    spares, deletion = spare_laws(tower)
    results = {}
    orbits = 0
    for representative, orbit in knot_orbits(tower, grown, outside):
        reason, witness = gate.add(representative)
        check_refusal_assignment(tower, representative, witness)
        next_reason = None
        if reason == KEPT:
            embedded = tower.embed(representative)
            next_reason, next_witness = grown_gate.add(embedded)
            check_refusal_assignment(grown, embedded, next_witness)
        for knot in orbit:
            if reason != KEPT:
                category = "refused"
            elif next_reason != KEPT:
                category = "break"
            elif knot in spares:
                category = "swap"
            else:
                category = "harmless"
            results[knot] = (reason, next_reason, category)
        orbits += 1
        if orbit_limit is not None and orbits >= orbit_limit:
            break
    return tower, outside, predictions, spares, deletion, results, orbits


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--probe", type=int, help="check this many symmetry classes, with no output file")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    started = monotonic()
    brute = brute_control()
    sat = sat_gate_controls()
    tower, outside, predictions, spares, deletion, results, orbits = census(args.probe)
    if args.probe is not None:
        core = check_cores(tower, sorted(predictions["swap"])[:2], spares)
        grown = grown_spares(tower, results, spares, limit=8)
        print(json.dumps({"orbits": orbits, "knots": len(results), "seconds": monotonic() - started,
                          "core_checks": core, "height_four_checks": grown,
                          "peak_RSS_KiB": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}))
        return
    assert len(results) == len(outside)
    missing = {name: sorted(k for k in knots if name != results[k][2])
               for name, knots in predictions.items()}
    outcome = Counter(result[2] for result in results.values())
    raw = audit_raw(tower, predictions, results, spares)
    core = check_cores(tower, sorted(predictions["swap"]), spares)
    grown = grown_spares(tower, results, spares)
    summary = {
        "population": len(outside), "symmetry_classes": orbits,
        "predictions": {name: len(knots) for name, knots in predictions.items()},
        "counts": dict(outcome), "prediction_disagreements": missing,
        "height_three_gate": dict(Counter(result[0] for result in results.values())),
        "height_four_gate_for_kept_height_three": dict(Counter(result[1] for result in results.values()
                                                               if result[1] is not None)),
        "spare_law_counts_for_kept_height_three": dict(Counter(len(spares.get(k, ())) for k in outside
                                                               if results[k][0] == KEPT)),
        "spare_law_deletion_partition": deletion, "thinned_cores": core, "raw_replay": raw,
        "targeted_strata": targeted_strata(tower, predictions, results),
        "truth_table_control": brute, "direct_SAT_gate_controls": sat,
        "height_four_spare_laws": grown,
        "seconds": round(monotonic() - started, 3),
        "peak_RSS_KiB": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
    }
    encoded = json.dumps(summary, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.write_text(encoded)
    else:
        print(encoded, end="")


if __name__ == "__main__":
    main()
