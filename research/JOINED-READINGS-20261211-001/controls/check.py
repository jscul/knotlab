"""Raw projections of actual E8 joins, omitted knots, and competing inputs."""

import argparse
from collections import Counter
from itertools import combinations, product
import json
from pathlib import Path
from random import Random
from subprocess import run
import sys
from time import monotonic

from pysat.solvers import Solver

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "LIVE-READING-20261211-001/replay"))
from diagram import Diagram, physical_read


SEED = tuple(range(1, 9))
WEIGHTS = (0, 1, 3, 5, 7, 8)


class E8(Diagram):
    def physical_knot(self, names):
        assert len(set(names)) == 8
        return self.weight(names, WEIGHTS)


def occurrences(roster):
    return Counter(n for knot in roster for n in knot)


def loose(roster):
    return tuple(sorted(n for n, count in occurrences(roster).items() if count == 1))


def next_row(roster, use):
    first = max(roster[-1]) + 1
    return (*use, *range(first, first + 6))


def paste(roster, use):
    row = next_row(roster, use)
    roster.append(row)
    return row


def select(roster, indices):
    return tuple(roster[k] for k in sorted(indices))


def project(logic, roster, names):
    return physical_read(logic, roster, frozenset(names))


def verdict(logic, reading, names):
    return [reading != 1, all(logic.hide(reading, n) == 1 for n in names), reading != 0]


def clauses(roster):
    return [tuple(-n if bit else n for n, bit in zip(row, word))
            for row in roster for word in product((0, 1), repeat=8) if sum(word) not in WEIGHTS]


def assumptions(mapping):
    return [n if bit else -n for n, bit in mapping.items()]


def word(bits):
    return "".join(map(str, bits))


def lit_probe(logic, roster, shown, region, rng, budget):
    names = tuple(sorted(shown))
    samples = set(product((0, 1), repeat=len(names))) if len(names) <= 8 else {
        tuple(rng.getrandbits(1) for _ in names) for _ in range(budget)}
    for kind in (region, logic.negate(region)):
        example = logic.example(kind, names)
        if example is not None:
            bits = tuple(map(int, example))
            samples.add(bits)
            samples.update((*bits[:i], 1 - bit, *bits[i + 1:]) for i, bit in enumerate(bits))
    with Solver(name="cadical153", bootstrap_with=clauses(roster)) as solver:
        for row in samples:
            pins = dict(zip(names, row))
            assert solver.solve(assumptions=assumptions(pins)) == logic.evaluate(region, pins)
    return len(samples)


def canonical(roster, names, held=None):
    held = {} if held is None else held
    labels = [f"v{n}" for n in names]
    bad, good = [], set()
    with Solver(name="cadical153", bootstrap_with=clauses(roster)) as solver:
        for bits in product((0, 1), repeat=len(names)):
            combined = {**held, **dict(zip(names, bits))}
            if solver.solve(assumptions=assumptions(combined)):
                good.add(word(bits))
            else:
                bad.append(" ".join(("~" if b else "") + n for b, n in zip(bits, labels)))
    command = [sys.executable, "-B", "-m", "knotlab", "check", "--cnf", "; ".join(bad),
               "--loops", *labels[:-1], "--contact", labels[-1], "--json"]
    out = json.loads(run(command, capture_output=True, text=True, check=True).stdout)
    assert set(out["allowed"]) == good
    observed = [out[x] for x in ("binding", "loss_on_erasure", "coexistence")]
    assert observed == [True, True, True]
    return {"measured_names": names, "allowed_words": sorted(good), "K1_K2_K3": observed,
            "fixed_other_names": held}


class Writing:
    def __init__(self):
        self.roster = [SEED]
        self.logic = E8()
        self.current = self.logic.physical_knot(SEED)
        self.shown = frozenset(SEED)

    def trial(self, pair):
        a, b = pair
        assert a != b and set(pair) <= self.shown
        new = next_row(self.roster, pair)
        root = self.logic.both(self.current, self.logic.physical_knot(new))
        result = self.logic.hide(self.logic.hide(root, a), b)
        next_shown = self.shown - set(pair) | set(new[2:])
        return new, result, next_shown

    def commit(self, trial):
        new, root, names = trial
        assert verdict(self.logic, root, names) == [True, True, True]
        self.roster.append(new)
        fresh = E8()
        self.current = self.logic.copy_to(root, fresh)
        self.logic = fresh
        self.shown = names
        assert set(loose(self.roster)) == names
        return new

    def birth(self, pair):
        return self.commit(self.trial(pair))


def early_census():
    results = []
    examples = ((), ((1, 2),), ((1, 2), (3, 4)), ((1, 2), (3, 9)), ((1, 2), (9, 10)))
    for order in examples:
        writing = Writing()
        for use in order:
            writing.birth(use)
        offered = 0
        for a, b in combinations(sorted(writing.shown), 2):
            new, relation, shown = writing.trial((a, b))
            assert relation == project(writing.logic, (*writing.roster, new), shown)
            k = verdict(writing.logic, relation, shown)
            assert k[1:] == [True, True]
            offered += k[0]
        results.append({"birth_inputs": order, "offered": offered,
                        "tested": len(writing.shown) * (len(writing.shown) - 1) // 2})
    return results


def parents(roster):
    maker = {}
    old = []
    for i, row in enumerate(roster):
        old.append(tuple(maker[n] for n in row[:2]) if i else ())
        for n in row:
            maker.setdefault(n, i)
    return maker, old


def ancestor_levels(old, node, depth):
    levels = [(node,)]
    for _ in range(depth):
        if any(len(old[i]) != 2 for i in levels[-1]):
            return None
        levels.append(tuple(p for i in levels[-1] for p in old[i]))
    flat = [j for level in levels for j in level]
    return levels if len(flat) == len(set(flat)) else None


def uses_supply(roster, indices):
    origin, _ = parents(roster)
    return Counter(origin[n] for k in indices for n in roster[k] if origin[n] not in indices)


def force_context(logic, reading, names, target, bit):
    forced = logic.both(logic.fix(reading, target, bit), logic.negate(logic.fix(reading, target, 1 - bit)))
    observed = tuple(n for n in names if n != target)
    result = logic.example(forced, observed)
    assert result is not None
    return dict(zip(observed, map(int, result)))


def finite_zero_source(roster):
    names = sorted(occurrences(roster))
    assert all(sum(int(n == toggled) for n in row) in WEIGHTS for row in roster for toggled in names)
    return len(names)


def joint_replay(before, new, later, left, right, rng, sample_budget, use_canonical=False, exhaustive_omissions=True):
    logic = E8()
    normal = (*before, new)
    grown = (*normal, *later)
    assert not (set(left) & set(right))
    a_knots, b_knots = select(before, left), select(before, right)
    assert set(occurrences(a_knots)).isdisjoint(occurrences(b_knots))
    a_names, b_names = loose(a_knots), loose(b_knots)
    a, b, *fresh = new
    maker, old = parents(normal)
    assert old[-1] == (maker[a], maker[b]) and maker[a] in left and maker[b] in right
    assert a in a_names and b in b_names and a in loose(before) and b in loose(before)
    old_names = (*a_names, *b_names)
    side_a, side_b = project(logic, a_knots, a_names), project(logic, b_knots, b_names)
    assert verdict(logic, side_a, a_names) == verdict(logic, side_b, b_names) == [True, True, True]
    independent = logic.both(side_a, side_b)
    assert project(logic, before, old_names) == project(logic, normal, old_names) == independent
    assert project(logic, grown, old_names) == independent
    named = tuple(sorted((set(old_names) - {a, b}) | set(fresh)))
    joined_indices = {*left, *right, len(before)}
    measured = select(normal, joined_indices)
    assert named == loose(measured)
    physical = project(logic, normal, named)
    predicted = logic.hide(logic.hide(logic.both(independent, logic.physical_knot(new)), a), b)
    assert physical == predicted == project(logic, measured, named) == project(logic, grown, named)
    assert verdict(logic, physical, named) == [True, True, True]
    assert len(named) == len(a_names) + len(b_names) + 4
    assert max(uses_supply(normal, joined_indices).values(), default=0) <= 2
    assert max(uses_supply(before, set(left) | set(right)).values(), default=0) <= 2
    assert logic.count(independent, old_names) == logic.count(side_a, a_names) * logic.count(side_b, b_names)
    checked = {"before": lit_probe(logic, before, old_names, independent, rng, sample_budget),
               "joined": lit_probe(logic, normal, named, physical, rng, sample_budget),
               "continued": lit_probe(logic, grown, named, physical, rng, sample_budget)}
    hole = dict(zip(named, map(int, logic.example(logic.negate(physical), named))))

    found = []
    for i in range(len(grown)) if exhaustive_omissions else sorted(joined_indices):
        without = grown[:i] + grown[i + 1:]
        updated = project(logic, without, named)
        assert updated == (1 if i in joined_indices else physical), i
        with Solver(name="cadical153", bootstrap_with=clauses(without)) as solver:
            assert solver.solve(assumptions=assumptions(hole)) == (i in joined_indices)
        if updated == 1:
            found.append(i)
    assert set(found) == joined_indices

    fresh_name = max(max(k) for k in grown) + 1
    for i in (a, b):
        changed = tuple(fresh_name if n == i else n for n in new)
        split = (*before, changed, *later)
        assert project(logic, split, named) == 1
        with Solver(name="cadical153", bootstrap_with=clauses(split)) as solver:
            assert solver.solve(assumptions=assumptions(hole))

    evidence = []
    with Solver(name="cadical153", bootstrap_with=clauses(grown)) as solver:
        for x, y in product((0, 1), repeat=2):
            forced_a = force_context(logic, side_a, a_names, a, x)
            forced_b = force_context(logic, side_b, b_names, b, y)
            pins = {**forced_a, **forced_b, **{n: int(n == fresh[0]) for n in fresh}}
            assert solver.solve(assumptions=assumptions(pins)) == (x == y)
            evidence.append({"forced_joining_letters": [x, y], "allowed_with_fresh_weight_one": x == y})

    raw = {"prebirth_roster": before, "join": new, "later_births": later, "parent_indices": [sorted(left), sorted(right)],
           "parent_lists": [a_names, b_names], "joined_list": named,
           "old_lists_stay_independent_when_fresh_names_hidden": True,
           "parent_allowed_words": [logic.count(side_a, a_names), logic.count(side_b, b_names)],
           "prebirth_product_allowed_words": logic.count(independent, old_names),
           "joined_allowed_words": logic.count(physical, named),
           "literal_SAT_words_compared": checked, "inferred_pivotal_indices": found,
           "other_knots_tested_as_omissions": len(grown) - len(found) if exhaustive_omissions else 0,
           "both_split_identities_free_the_fixed_list": True, "conditioning_on_fresh_weight_one": evidence,
           "individual_zero_flips_on_whole_finite_roster": finite_zero_source(grown)}
    if use_canonical:
        assert len(a_names) == 8
        three = (next(n for n in a_names if n != a), next(n for n in b_names if n != b), fresh[0])
        raw["knotlab_parent"] = canonical(before, a_names)
        raw["knotlab_conditional_joined_slice"] = canonical(normal, three, {n: hole[n] for n in named if n not in three})
    return raw


def veto_example(pilot):
    writing = Writing()
    u = writing.birth((1, 2))
    children = [writing.birth((a, u[2 + i])) for i, a in enumerate(range(3, 7))]
    f = writing.birth((children[2][2], children[3][2]))
    prior = tuple(writing.roster)
    maker, _ = parents(prior)
    a, b = f[2], children[0][2]
    f_side, b_side = {maker[a]}, {maker[b]}
    good = writing.trial((a, b))
    assert verdict(writing.logic, good[1], good[2]) == [True, True, True]
    audit = []
    for forbidden in u[-2:]:
        alt = writing.trial((a, forbidden))
        assert alt[1] == 1
        logic = E8()
        assert project(logic, (*prior, alt[0]), alt[2]) == 1
        rival = joint_replay(prior, alt[0], (), f_side, {maker[forbidden]}, Random(419),
                             24 if pilot else 128, exhaustive_omissions=False)

        # Match each chosen place explicitly and relabel the other right-parent names arbitrarily.
        replacement = {forbidden: b}
        replacement.update(zip(sorted(set(u) - {forbidden}), sorted(set(children[0]) - {b})))
        alternate_names = tuple(replacement.get(n, n) for n in rival["joined_list"])
        renamed = tuple(tuple(replacement.get(n, n) for n in row) for row in (f, u, alt[0]))
        assert project(logic, renamed, alternate_names) == project(logic, (f, children[0], good[0]), alternate_names)
        audit.append({"refused_physical_pair": (a, forbidden), "next_global_all_words": 1 << len(alt[2]),
                      "matched_parent_relabeling": replacement, "local_join": rival})

    total_legal, total_refused = 0, 0
    for x, y in product(f[2:], children[0][2:]):
        _, relation, names = writing.trial((x, y))
        assert verdict(writing.logic, relation, names) == [True, True, True]
        total_legal += 1
    for x, y in product(f[2:], u[-2:]):
        _, relation, _ = writing.trial((x, y))
        assert relation == 1
        total_refused += 1

    actual = writing.commit(good)
    later = tuple(writing.birth(writing.roster[-1][-2:]) for _ in range(1 if pilot else 2))
    pass_case = joint_replay(prior, actual, later, f_side, b_side, Random(418),
                             32 if pilot else 256, use_canonical=not pilot)
    return {"actual_join": pass_case, "matched_refused_trials": audit,
            "offered_across_fresh_f_and_c1": total_legal, "refused_across_fresh_f_and_u_residual_pair": total_refused}


def odd_pin_prefixes(roster):
    counts = Counter()
    tested = []
    for i, row in enumerate(roster):
        assert sum(counts[n] == 1 for n in row) == 2 * bool(i) and all(counts[n] <= 1 for n in row)
        counts.update(row)
        current = roster[:i + 1]
        available = [tuple(n for n in k if counts[n] == 1) for k in current]
        assert all(len(names) >= 3 for names in available)
        mark = {n: int(n == names[0]) for names in available for n in names}
        mark[available[-1][2]] = 1
        assert sum(mark.values()) % 2 != len(current) % 2
        with Solver(name="cadical153", bootstrap_with=clauses(current)) as solver:
            assert not solver.solve(assumptions=assumptions(mark)) and solver.solve(assumptions=[-n for n in mark])
        # The accepted copy law lets each knot fill one unknown to make its total odd.
        # The physical incidences are connected by the two old inputs at every birth.
        # A tree towards the forgotten available name therefore certifies K2 for each prefix.
        tested.append({"prefix_knots": len(current), "visible_names": len(mark), "forbidden_word": word(mark[n] for n in sorted(mark))})
    return tested


def two_three_knot_parents():
    roster = [SEED]
    for _ in range(8):
        paste(roster, roster[-1][-2:])
    base = tuple(roster[1:9])
    middle = [paste(roster, (a[2], b[2])) for a, b in zip(base[::2], base[1::2])]
    roots = [paste(roster, (a[2], b[2])) for a, b in zip(middle[::2], middle[1::2])]
    a, b = roots[0][2], roots[1][2]
    before = tuple(roster)
    maker, old = parents(before)
    a_level, b_level = ancestor_levels(old, maker[a], 2), ancestor_levels(old, maker[b], 2)
    assert a_level and b_level
    assert {i for lev in a_level for i in lev}.isdisjoint(i for lev in b_level for i in lev)
    recent_a = {i for lev in a_level[:2] for i in lev}
    recent_b = {i for lev in b_level[:2] for i in lev}
    assert len(recent_a) == len(recent_b) == 3
    joined = paste(roster, (a, b))
    later = tuple(paste(roster, roster[-1][-2:]) for _ in range(2))
    return {"extra_generations": [a_level, b_level], "prefix_checks": odd_pin_prefixes(roster),
            "joint": joint_replay(before, joined, later, recent_a, recent_b, Random(420), 256)}


def seeded_uniform(maximum):
    state = Writing()
    random = Random(418)
    rejected = 0
    clean = []
    while len(state.roster) < maximum:
        names = sorted(state.shown)
        while True:
            chosen = tuple(sorted(random.sample(names, 2)))
            candidate = state.trial(chosen)
            if candidate[1] != 1:
                break
            rejected += 1
        state.commit(candidate)
        origin, pedigree = parents(state.roster)
        a, b = (origin[n] for n in chosen)
        a_level, b_level = ancestor_levels(pedigree, a, 1), ancestor_levels(pedigree, b, 1)
        if a_level and b_level and {k for layer in a_level for k in layer}.isdisjoint(k for layer in b_level for k in layer):
            clean.append((len(state.roster) - 1, a, b))
    observation = None
    if clean:
        born, a, b = clean[0]
        later = tuple(state.roster[born + 1:born + 3])
        observation = joint_replay(tuple(state.roster[:born]), state.roster[born], later,
                                   {a}, {b}, Random(421), 128)
    return {"seed": 418, "roster": state.roster, "rejected_proposals": rejected,
            "clean_singleton_joins_with_extra_generation": clean, "first_clean_joint_projection": observation}


def execute(pilot):
    start = monotonic()
    evidence = {"veto": veto_example(pilot), "sampled_uniform_tape": seeded_uniform(8 if pilot else 22)}
    if not pilot:
        evidence["small_complete_offer_census"] = early_census()
        evidence["two_three_knot_ancestors"] = two_three_knot_parents()
        assert evidence["sampled_uniform_tape"]["first_clean_joint_projection"] is not None
    lines = Path("/proc/self/status").read_text().splitlines()
    evidence["seconds"] = round(monotonic() - start, 6)
    evidence["peak_kib"] = int(next(line.split()[1] for line in lines if line.startswith("VmHWM:")))
    return evidence


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    print(json.dumps(execute(parser.parse_args().pilot), separators=(",", ":")))


if __name__ == "__main__":
    main()
