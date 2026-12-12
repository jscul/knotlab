"""Exact interruption census and independent role replay for the unordered reader."""

import argparse
import importlib.util
import json
import random
from collections import Counter
from itertools import combinations, product
from pathlib import Path

import networkx as nx


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


PRIOR = load("ordinary_choice_control", RESEARCH / "CHOOSING-PARTNERS-20261212-001/replay/check.py")
RECOVERY = load("previous_recovery_control", RESEARCH / "RHYTHM-RECOVERY-20261212-001/replay/check.py")
S, Y, Z, A, B, F, G, U, V, I, J, K = range(12)
LABELS = ("S", "Y", "Z", "A", "B", "F", "G", "U", "V", "I", "J", "K")


def projection_verdict(d, root, live, knots):
    # A fixed parity on all missing words is an exact certificate of K2.
    # Check the parity on the physically projected relation, even if it's full.
    hole = d.negate(root)
    open_erasures = not d.both(hole, d.parity(live, knots % 2))
    return [bool(hole), open_erasures, d.evaluate(root, dict.fromkeys(live, 0))]


class Tape(PRIOR.WRITER.Tape):
    @classmethod
    def copy_of(cls, old):
        result = cls.__new__(cls)
        result.roster = old.roster.copy()
        result.live = old.live.copy()
        result.last = old.last
        result.stages = old.stages.copy()
        result.dd = PRIOR.Diagram()
        result.allowed = old.dd.copy_to(old.allowed, result.dd)
        return result

    def copy(self):
        return Tape.copy_of(self)

    def record(self, label):
        result = projection_verdict(self.dd, self.allowed, self.live, len(self.roster))
        assert result == [True, True, True], (label, result)
        assert len(self.live) == 4 * len(self.roster) + 4
        self.stages.append({"label": label, "knots": len(self.roster), "K1_K2_K3": result})

    def trial(self, pair):
        d, root, row = self.projection(pair)
        shown = (self.live - set(pair)) | set(row[2:])
        return projection_verdict(d, root, shown, len(self.roster) + 1)

    def write(self, pair, label):
        owner = len(self.roster)
        fresh = self.add(pair, label)
        PRIOR.compact(self)
        return owner, fresh


def live(tape, owner):
    return tuple(sorted(tape.live & set(tape.roster[owner])))


def pair_options(tape, a, b):
    x, y = live(tape, a), live(tape, b)
    return set(combinations(x, 2)) if a == b else {tuple(sorted(pair)) for pair in product(x, y)}


def current_ancestry(tape):
    return RECOVERY.actual_lineage(tape.roster)


class Audit:
    def __init__(self, reader):
        self.reader = reader
        self.counts = Counter()

    def inspect(self, tape, expected, reported):
        ordered = [tuple(reversed(row)) for row in reversed(tape.roster)]
        intended = {RECOVERY.pair_key(groups) for groups in reported}
        outcome = self.reader.read(ordered)
        assert outcome["offers"] == expected and outcome["comparisons"] == intended, (
            len(tape.roster), sorted(expected), sorted(outcome["offers"]), intended, outcome["comparisons"])
        self.counts["selector_snapshots"] += 1
        rng = random.Random(41807 + self.counts["selector_snapshots"])
        identifiers = sorted({n for row in ordered for n in row})
        codec = dict(zip(identifiers, rng.sample(range(1000, 20000), len(identifiers))))
        reshuffled = [list(codec[n] for n in row) for row in ordered]
        rng.shuffle(reshuffled)
        for row in reshuffled:
            rng.shuffle(row)
        renamed = self.reader.read(reshuffled)
        assert renamed["offers"] == {tuple(sorted(codec[n] for n in pair)) for pair in expected}
        assert renamed["comparisons"] == {RECOVERY.pair_key(tuple(tuple(codec[n] for n in g) for g in c)) for c in intended}
        self.counts["independent_reader_recodings"] += 1

    def options(self, tape, sites, reported=()):
        sites = tuple(sites)
        allowed = set().union(*(pair_options(tape, a, b) for a, b in sites))
        self.inspect(tape, allowed, reported)
        for a, b in sites:
            variants = pair_options(tape, a, b)
            pair = min(variants)
            assert legal_pair(tape, pair)
            # Every other pair here uses the same live owners. Independent
            # permutations of their once-used names preserve every old knot.
            assert set(pair) <= tape.live and set(live(tape, a)) | set(live(tape, b)) <= tape.live
            self.counts["concrete_pairs_in_transported_choices"] += len(variants)
            self.counts["physically_allowed_owner_choices"] += 1
        return allowed

    def compare(self, tape, a, b, wanted):
        g, h = live(tape, a), live(tape, b)
        assert len(g) == len(h) == 6 and b == a + 1
        assert [legal_pair(tape, pair) for pair in product(g, h)] == [wanted] * 36
        assert tape.trial((g[0], h[0])) == [wanted, True, True]
        self.counts["literal_cross_pairs_compared"] += 36
        return g, h


def legal_pair(tape, pair):
    return PRIOR.has_offer(tape.dd, tape.dd.negate(tape.allowed), *pair)


def ordinary(audit):
    (no, yes), (f, g) = PRIOR.union_initial()
    del no
    assert (yes.roster[F][2:], yes.roster[G][2:]) == (f, g)
    PRIOR.raw_agreement(yes)
    tape = Tape.copy_of(yes)
    pairs = PRIOR.plan(tape, f, g, True)
    sites = (((F, A), (F, G)), ((F, G),), ((F, U), (F, V)), ((F, U),), ((F, F),))
    prefixes = []
    orbits = []
    for j, pair in enumerate(pairs):
        prefixes.append(tape.copy())
        allowed = audit.options(tape, sites[j])
        inc = PRIOR.Incidence(tape.roster)
        m = inc.automorphisms()
        target_pattern = inc.owner_pair(pair)
        orbit = next(v for owners, v in inc.patterns(m) if target_pattern in owners)
        assert allowed == orbit
        orbits.append(allowed)
        tape.write(pair, f"ordinary choice {j + 1}")
    prefixes.append(tape)
    return prefixes, orbits


def isomorphic(a, b):
    return nx.is_isomorphic(a.graph, b.graph, node_match=lambda s, t: s == t, edge_match=lambda s, t: s == t)


def interruption_census(prefix, later, ordinary_orbit, slot):
    inc = PRIOR.Incidence(prefix.roster)
    group = inc.automorphisms()
    wanted = PRIOR.Incidence(later.roster)
    chronological = {frozenset(row): i for i, row in enumerate(prefix.roster)}
    label = [chronological[frozenset(row)] for row in inc.rows]
    reference_f = label.index(F)
    assert all(a[reference_f] == reference_f for a in group)
    cases = []
    for owners, concrete in inc.patterns(group):
        representative = min(concrete)
        result = prefix.trial(representative)
        assert result[1:] == [True, True]
        assert all(legal_pair(prefix, p) == result[0] for p in concrete)
        first, second = inc.owner_pair(representative)
        inputs = tuple(sorted((label[first], label[second])))
        matches = representative in ordinary_orbit
        if result[0]:
            fresh = tuple(range(prefix.last + 1, prefix.last + 7))
            augmented = PRIOR.Incidence([*prefix.roster, (*representative, *fresh)])
            assert isomorphic(augmented, wanted) == matches
            for pair in concrete:
                transport = inc.map_pair(representative, pair, group) | dict(zip(fresh, fresh))
                assert frozenset(transport[n] for n in (*representative, *fresh)) == frozenset((*pair, *fresh))
        cases.append({"slot": slot + 1, "prefix_knots": len(prefix.roster), "reference_inputs": inputs,
                      "owner_orbit_members": len(owners), "concrete_pairs": len(concrete), "chosen_pair": representative,
                      "result_K1_K2_K3": result, "is_an_ordinary_next_prefix": matches})
    assert sum(x["concrete_pairs"] for x in cases) == len(prefix.live) * (len(prefix.live) - 1) // 2
    assert sum(x["is_an_ordinary_next_prefix"] for x in cases) == 1
    return cases


def rejected_second_opening(tape):
    pairs = sorted(pair_options(tape, F, A))
    assert len(pairs) == 30 and not any(legal_pair(tape, p) for p in pairs)
    assert tape.trial(pairs[0]) == [False, True, True]
    missing = tape.dd.negate(tape.allowed)
    assert not tape.dd.both(missing, tape.dd.parity(live(tape, A), 1))
    return {"possible_choices_tested": len(pairs), "legal": 0, "literal_trial": pairs[0],
            "literal_K1_K2_K3": [False, True, True], "unused_spare_even_in_all_missing_words": True}


def disqualified_early_comparison(tape):
    old = (live(tape, J), live(tape, K))
    assert tape.trial((old[0][0], old[1][0])) == [False, True, True]
    assert all(not legal_pair(tape, p) for p in product(*old))
    return {"physical_knots": len(tape.roster), "groups": old, "refused_pairs": 36,
            "when_slot_five_extra_is_the_ordinary_last_write": {"extra_knot": K + 1, "both_groups_newer": False}}


def take(tape, a, b, label, trace):
    pair = min(pair_options(tape, a, b))
    holder, fresh = tape.write(pair, label)
    trace.append(pair)
    return holder, fresh


def swapped_siblings(before, after, one, two):
    active = set(before.live)
    d = PRIOR.Diagram()
    root = before.dd.copy_to(before.allowed, d)
    for i, row in enumerate((after.roster[two], after.roster[one]), len(before.roster) + 1):
        a, b = row[:2]
        assert {a, b} <= active and set(row[2:]).isdisjoint(active)
        joined = d.both(root, d.weight(row, PRIOR.WRITER.PHYSICAL))
        root = d.hide(d.hide(joined, a), b)
        active = (active - {a, b}) | set(row[2:])
        assert projection_verdict(d, root, active, i) == [True, True, True]
    assert active == after.live and root == after.dd.copy_to(after.allowed, d)


def demonstrate_comparisons(tape, P, D, trace, audit, histories):
    R = P
    for _ in range(4):
        audit.options(tape, ((D, R),))
        R, _ = take(tape, D, R, "chain cross", trace)
    assert len(live(tape, D)) == 2
    audit.options(tape, ((D, D),))
    T, _ = take(tape, D, D, "last D pair", trace)
    first = audit.compare(tape, R, T, False)
    no_size = len(tape.roster)
    audit.options(tape, ((T, T),), [first])
    used_T, _ = take(tape, T, T, "use T", trace)
    before_twins = tape.copy()
    # Terminating twins both descend from R. T is physically used beforehand.
    audit.options(tape, ((R, R),))
    one, _ = take(tape, R, R, "first sibling", trace)
    audit.options(tape, ((R, R),))
    two, _ = take(tape, R, R, "second sibling", trace)
    second = audit.compare(tape, one, two, True)
    audit.inspect(tape, set(), [second])
    direct, lineage = current_ancestry(tape)
    assert direct[used_T] == (T, T) and direct[one] == direct[two] == (R, R)
    physical = PRIOR.Incidence(tape.roster)
    a, b, r, t = [physical.rows.index(tuple(sorted(tape.roster[i]))) for i in (one, two, R, T)]
    assert any((p[a], p[b], p[r], p[t]) == (b, a, r, t) for p in physical.automorphisms())
    swapped_siblings(before_twins, tape, one, two)
    assert all(F in lineage[i] for i in (R, T, one, two))
    assert all(R in lineage[i] for i in (one, two))
    certificates = []
    for H, openers in histories:
        latest = 6 if H is None else H
        assert min(R, T, one, two) > latest and two - latest <= 15
        assert not openers or (lineage[R] | lineage[T]) & set(openers)
        certificates.append({"interruption_knot": None if H is None else H + 1,
                             "actual_opening_knots": [k + 1 for k in sorted(openers)],
                             "remaining_births": two - latest,
                             "all_reported_groups_born_afterward": True,
                             "first_comparison_joint_descent_from_original_A_G": [
                                 [(i in lineage[x]) for i in (A, G)] for x in (R, T)]})
    return {"schedule_after_recovery_starts": trace, "carrier_start": P + 1, "carrier_double": D + 1,
            "first_comparison": {"size": no_size, "groups": first, "across_offers": 0},
            "second_comparison": {"size": len(tape.roster), "groups": second, "across_offers": 36},
            "all_compatible_role_checks": certificates,
            "terminal_sibling_exchange_preserves_physical_roster_and_projected_reading": True,
            "uses_both_refusal_groups_with_direct_parents": [used_T + 1, one + 1, two + 1]}


def start_chain(tape, P, history, audit, merges=None, already=None):
    trace = list(merges or ())
    D = already
    if D is None:
        # The whole set of initial choices is checked by the caller before
        # branching by carrier holder rather than by interchangeable names.
        D, _ = take(tape, P, P, "initial carrier double", trace)
    return demonstrate_comparisons(tape, P, D, trace, audit, history)


def completed_ordinary(tape, audit):
    # U contributed to both tail crosses. V and either I or J jointly seed P.
    audit.options(tape, ((V, I), (V, J)))
    cases = []
    # The same named history serves the untouched trial and each mimic. The
    # interruption may be any of the five born outputs, including an opener.
    history = [(None, (U, V))] + [(h, tuple(set((U, V)) - {h})) for h in (U, V, I, J, K)]
    for earlier in (I, J):
        branch = tape.copy()
        trace = []
        P, _ = take(branch, V, earlier, "collect both opening lineages", trace)
        audit.options(branch, ((P, P),))
        result = start_chain(branch, P, history, audit, trace)
        _, ancestry = current_ancestry(branch)
        assert {U, V} <= ancestry[P]
        cases.append(result)
    return cases


def beyond_prefix(tape, slot, audit):
    parents, ancestry = current_ancestry(tape)
    opened = {i for i, p in enumerate(parents) if set(p) in ({F, A}, {F, G})}
    original_openers = [i for i in (U, V) if i < slot + 7]
    H = len(tape.roster) - 1
    assert set(original_openers) <= opened
    if len(opened) == 3:
        histories = [(h, tuple(sorted(opened - {h}))) for h in sorted(opened)]
    else:
        histories = [(H, tuple(original_openers))]
    roots = opened or {F}
    candidates = {i for i, above in enumerate(ancestry) if i in roots or above & roots}
    initial_markers = [(p, H) for p in candidates if parents[H] == (p, p) and len(live(tape, p)) == 4]
    if initial_markers:
        assert len(initial_markers) == 1
        P, D = initial_markers[0]
        return [start_chain(tape, P, histories, audit, already=D)]
    if len(opened) == 3:
        pairs = list(combinations(sorted(i for i in opened if len(live(tape, i)) == 6), 2))
        assert pairs
        audit.options(tape, pairs)
        results = []
        for a, b in pairs:
            branch = tape.copy()
            trace = []
            P, _ = take(branch, a, b, "collect at least one opening", trace)
            audit.options(branch, ((P, P),))
            results.append(start_chain(branch, P, histories, audit, trace))
        return results
    possible = [p for p in sorted(candidates) if len(live(tape, p)) == 6]
    assert possible
    audit.options(tape, tuple((p, p) for p in possible))
    return [start_chain(tape.copy(), P, histories, audit) for P in possible]


def study(pilot):
    selector = load("unannounced_b428_reader", HERE.parent / "selection/read.py")
    audit = Audit(selector)
    prefixes, next_orbits = ordinary(audit)
    clean = completed_ordinary(prefixes[-1], audit)
    tested_cases = []
    censuses = []
    for slot, prefix in enumerate(prefixes[:-1]):
        cases = interruption_census(prefix, prefixes[slot + 1], next_orbits[slot], slot)
        censuses += cases
        selected = [c for c in cases if c["result_K1_K2_K3"][0] and not c["is_an_ordinary_next_prefix"]]
        if pilot:
            # At least one case at each slot, prioritizing extra opening and
            # already doubled eligible carriers where they exist.
            primary = (F, G) if slot in (2, 3) else (F, F) if slot == 0 else (U, U)
            alternatives = [c for c in selected if c["reference_inputs"] == primary]
            selected = alternatives[:1] if alternatives else selected[:1]
        for c in selected:
            tape = prefix.copy()
            tape.write(c["chosen_pair"], "unannounced interruption")
            branches = beyond_prefix(tape, slot, audit)
            tested_cases.append({"case": c, "recovery_branches": branches})
    return {"pilot": pilot, "untouched_and_five_mimics": clean, "all_interruptions": censuses,
            "other_opening_twin_control_after_one_cross": rejected_second_opening(prefixes[1]),
            "earlier_refusal_inadmissible_when_fifth_choice_is_extra": disqualified_early_comparison(prefixes[-1]),
            "off_prefix_recoveries": tested_cases, "audit_counts": dict(audit.counts)}


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--pilot", action="store_true")
    options = cli.parse_args()
    print(json.dumps(study(options.pilot), indent=2))
