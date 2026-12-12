"""Replay physical chosen arrivals and compare both binding tests."""

import argparse
import importlib.util
import json
import random
import sys
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
from subprocess import run
from time import monotonic

from pysat.solvers import Solver

from reader import (Producer, SEED_ROLES, advance, earlier_products, offers, qualifies,
                    read_knots, selected, selected_v, supports)


ROOT = Path(__file__).resolve().parents[2]
SCENARIOS = {"original": "guide", "guide_early": "guide", "positive_early": "positive",
             "positive_late": "positive"}


def load_original_writer():
    path = ROOT / "PRODUCT-HELPER-20261211-001" / "referee" / "replay.py"
    spec = importlib.util.spec_from_file_location("product_helper_original_writer", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


ORIGINAL = load_original_writer()


def pair(*names):
    return frozenset(names)


class Writer:
    """A chronological test writer. Only its physical triples enter the reader."""

    def __init__(self, seed_count, scenario):
        self.seed_count, self.scenario = seed_count, scenario
        self.law = SCENARIOS[scenario]
        self.a, self.b = 1, 2
        self.e = 8 if seed_count == 6 else None
        self.names = dict(zip(SEED_ROLES, range(3, 8)))
        self.assignment = (self.a, self.b, *((self.e,) if self.e is not None else ()), *self.names.values())
        self.roster = [(1, 2, 3)]
        self.last = 3
        self.writers = {}
        self.pending = {}
        self.prefixes = 0
        self.menus_checked = 0
        self.dual_menus_checked = 0
        self.ambiguity = Counter()
        self.cases = {}
        self.reread()
        for _ in range(seed_count - 1):
            self.add(self.a, self.b)

    def name(self, tag):
        return self.e if tag is None else self.names[tag]

    def reread(self):
        physical = set(map(frozenset, self.roster))
        self.reading = read_knots(physical, self.seed_count, self.law)
        self.prefixes += 1
        assert self.reading.error is None, (len(self.roster), self.roster[-1], self.reading.error)
        self.ambiguity[len(self.reading.assignments)] += 1
        self.view = None
        if len(self.roster) >= self.seed_count:
            self.view, = (view for view in self.reading.assignments if view.assignment == self.assignment)
            assert self.view.signals == {name: tag for tag, name in self.names.items()}
            assert self.view.producers == {self.name(tag): maker for tag, maker in self.writers.items()}
            assert self.view.unfinished == self.pending
            if len(self.reading.assignments) == 1:
                assert self.reading.pairs == self.expected_menu(self.law)
                self.menus_checked += 1
        if self.scenario == "original":
            other = read_knots(physical, self.seed_count, "positive")
            assert other.error is None and self.reading.pairs <= other.pairs
            assert {v.assignment for v in other.assignments} == {v.assignment for v in self.reading.assignments}
            for view in other.assignments:
                guide = next(v for v in self.reading.assignments if v.assignment == view.assignment)
                assert (view.signals, view.producers, view.unfinished) == (guide.signals, guide.producers, guide.unfinished)
            if len(other.assignments) == 1:
                assert other.pairs == self.expected_menu("positive")
                self.dual_menus_checked += 1

    def expected_menu(self, law):
        """Score from the writer's separate grammar and advance history."""
        assigned = self.names.keys() | {maker.target for maker in self.pending.values()}
        used = {pair(*maker.inputs) for maker in (*self.writers.values(), *self.pending.values())}
        expected = {pair(d, self.a) for d in self.pending}
        by_count = defaultdict(list)
        earlier_root = defaultdict(list)
        roots = {}

        def add(first, second, target):
            p = pair(self.name(first), self.name(second))
            if target not in assigned and min(target[1:]) >= 0 and p not in used:
                expected.add(p)

        for tag, name in self.names.items():
            by_count[tag[1]].append(tag)
            maker = self.writers.get(tag)
            root = roots[maker.inputs[0]] if maker is not None and maker.action == "advance" else name
            roots[name] = root
            if name != root:
                earlier_root[root].append(tag)

        by_name = {name: tag for tag, name in self.names.items()}
        for tag in self.names:
            kind, i, j = tag
            successor = ORIGINAL.shifted(tag)
            if successor not in assigned and min(successor[1:]) >= 0:
                if kind == "H" and i > 0:
                    for assist in by_count[i]:
                        birth = self.writers.get(assist)
                        mode = "meet" if birth is not None and birth.action != "advance" else "otherwise"
                        if ORIGINAL.guide(i, assist, mode):
                            add(tag, assist, successor)
                else:
                    add(tag, self.fixed_companion(tag, by_name), successor)
            for kinds, output_kind in ORIGINAL.MEETS.items():
                if kind not in kinds:
                    continue
                other_kind, = kinds - {kind}
                companion = (other_kind, i, j)
                if companion not in self.names:
                    continue
                if i >= 4 and "V" in kinds and kinds & {"A", "B"}:
                    if i % 3 != 0 and j == (5 if i % 3 == 1 else 7) * i:
                        continue
                add(tag, companion, (output_kind, i, j))
            if kind == "V" and i >= 4 and j > 0:
                assert i & (i - 1) == 0
                guide = ORIGINAL.selected(i)[2]
                if guide not in assigned and (law == "positive" or j == guide[2]):
                    previous = self.name(ORIGINAL.selected(i // 2)[2])
                    for qualified in earlier_root[previous]:
                        add(tag, qualified, guide)
        return expected

    def add(self, x, y):
        assert pair(x, y) in self.reading.pairs, (len(self.roster), (x, y), self.reading.error)
        self.last += 1
        self.roster.append((x, y, self.last))
        self.reread()
        return self.last

    def claim(self, maker):
        assert len(set(maker.inputs)) == 2 and maker.target not in self.names
        assert maker.target not in {pending.target for pending in self.pending.values()}
        d = self.last + 1
        self.pending[d] = maker
        assert self.add(*maker.inputs) == d
        return d

    def finish(self, d):
        maker = self.pending.pop(d)
        self.writers[maker.target] = maker
        self.names[maker.target] = self.last + 1
        self.add(d, self.a)
        return maker.target

    def append(self, action, first, second, target):
        return self.finish(self.claim(Producer(action, (self.name(first), self.name(second)), target)))

    def fixed_companion(self, tag, by_name):
        if tag in SEED_ROLES:
            return SEED_ROLES[(SEED_ROLES.index(tag) + 1) % 5] if self.e is None else None
        maker = self.writers[tag]
        inputs = tuple(by_name.get(name) for name in maker.inputs)
        if maker.action == "advance":
            return inputs[0]
        if maker.action == "selected":
            return inputs[1]
        return ORIGINAL.designated(tag[0], inputs)

    def go(self, tag, helper=None):
        target = ORIGINAL.shifted(tag)
        if target in self.names:
            return target
        if tag in SEED_ROLES or tag[0] != "H":
            helper = self.fixed_companion(tag, {name: tag for tag, name in self.names.items()})
        return self.append("advance", tag, helper, target)

    def walk(self, start, steps):
        for _ in range(steps):
            start = self.go(start)
        return start

    def meet(self, first, second):
        target = ORIGINAL.meeting(first, second)
        assert target is not None
        return self.append("meeting", first, second, target)


def closure(view, premises):
    """Forward test independent of support-set computation, iterated to a fixed point."""
    found = set(premises)
    while True:
        added = {head for head, maker in view.producers.items() if set(maker.inputs) <= found}
        if added <= found:
            return found
        found.update(added)


def premeeting(view, supplied, v):
    measured = set(supplied) | {v}
    full = closure(view, measured)
    omissions = {part: closure(view, measured - {part}) for part in measured}
    anti = {part for part, reached in omissions.items() if part in reached}

    def trial(u):
        return (u not in measured and not anti and u in full
                and all(v not in reached or u not in reached for reached in omissions.values()))

    return trial, anti


def base_of_advances(view, head):
    while head in view.producers and view.producers[head].action == "advance":
        head = view.producers[head].inputs[0]
    return head


def characterize(writer, t, v, x_previous, extra_v=()):
    """Compare every completed candidate and every instantiated offer at this guide."""
    view = writer.view
    target = selected(t)
    required = earlier_products(v, view)
    expected_required = (writer.name(SEED_ROLES[2]), *(writer.name(ORIGINAL.selected(1 << n)[2])
                         for n in range(t.bit_length() - 1)))
    assert required == expected_required
    measured = frozenset(required)
    need = supports(view, measured)
    eligible = {name for name in view.signals if qualifies(name, v, measured, need)}
    original = writer.name(x_previous)
    expected = {name for name in view.signals if name != original and base_of_advances(view, name) == original}
    assert eligible == expected, (t, eligible, expected)

    actual = offers(view, writer.law)
    target_pairs = {p for p, maker in actual.items() if maker.action == "selected" and maker.target == target}
    vgates = {vx for vx in view.signals if selected_v(vx, view, writer.law) == target}
    used = {pair(*maker.inputs) for maker in view.producers.values()}
    wanted = {pair(vx, u) for vx in vgates for u in expected if vx != u and pair(vx, u) not in used}
    assert target_pairs == wanted
    assert len(writer.reading.assignments) == 1 and wanted <= writer.reading.pairs
    assessed = 0
    for vx in vgates | set(extra_v):
        trial, anti = premeeting(view, required, vx)
        found = {u for u in view.signals if trial(u)}
        assert found == eligible, (t, view.signals[vx], sorted(found - eligible), sorted(eligible - found), anti)
        assessed += len(view.signals)
    alternatives = sorted((sorted(p) for p in wanted - {pair(v, u) for u in eligible}))
    example_pairs = [sorted((v, u)) for u in sorted(eligible)] + alternatives[:1]
    return {"S": list(required), "candidate_names": sorted(eligible), "v_gate_count": len(vgates),
            "v_gate_endpoints": sorted(vgates)[::max(1, len(vgates) - 1)],
            "candidate_roles": [view.signals[n] for n in sorted(eligible)], "offer_count": len(wanted),
            "v_specific_comparisons": assessed, "explicit_extra_v": list(extra_v),
            "example_pairs": example_pairs if t == 4 else None}


def exact_words(roster, names):
    clauses = [tuple(sign * name for name in knot) for knot in roster for sign in (1, -1)]
    with Solver(name="cadical153", bootstrap_with=clauses) as solver:
        return {word for word in product((0, 1), repeat=len(names)) if solver.solve(
            assumptions=[name if bit else -name for name, bit in zip(names, word)])}


def forbidden(width):
    word = (0, *(1,) * (width - 2), 0)
    return {word, tuple(1 - bit for bit in word)}


def word_labels(words):
    return sorted("".join(map(str, word)) for word in words)


def knotlab(names, words):
    labels = [f"v{name}" for name in names]
    all_words = set(product((0, 1), repeat=len(names)))
    missing = all_words - words
    cnf = "; ".join(" ".join(f"{'~' if bit else ''}{label}" for label, bit in zip(labels, word))
                    for word in sorted(missing))
    command = [sys.executable, "-B", "-m", "knotlab", "check", "--cnf", cnf,
               "--loops", *labels[:-1], "--contact", labels[-1], "--json"]
    report = json.loads(run(command, text=True, capture_output=True, check=True).stdout)
    assert report["allowed"] == word_labels(words)
    return {"names": list(names), "missing": word_labels(missing),
            "K1_K2_K3": [report[key] for key in ("binding", "loss_on_erasure", "coexistence")]}


def samples(writer, required, v, u, rejected=()):
    rows = []
    for n, wanted in [(u, True), *((other, False) for other in rejected)]:
        direct = (writer.a, *required, n)
        d, z = writer.last + 1, writer.last + 2
        trial = (writer.a, *required, v, z)
        added = [(v, n, d), (d, writer.a, z)]
        direct_words = exact_words(writer.roster, direct)
        trial_words = exact_words([*writer.roster, *added], trial)
        direct_lack = set(product((0, 1), repeat=len(direct))) - direct_words
        trial_lack = set(product((0, 1), repeat=len(trial))) - trial_words
        assert (direct_lack == forbidden(len(direct))) == wanted, (n, word_labels(direct_lack), wanted)
        assert (trial_lack == forbidden(len(trial))) == wanted, (n, word_labels(trial_lack), wanted)
        data = {"u": n, "u_role_for_scoring": writer.view.signals[n], "literal_u": knotlab(direct, direct_words),
                "literal_v_trial": knotlab(trial, trial_words)}
        if wanted:
            assert data["literal_u"]["K1_K2_K3"] == data["literal_v_trial"]["K1_K2_K3"] == [True, True, True]
        rows.append(data)
    return rows


def rename_check(writer, stage):
    rng = random.Random(f"physical names {writer.seed_count} {writer.scenario} {stage}")
    names = list(range(1, writer.last + 1))
    rng.shuffle(names)
    renamed = {n: f"s{new}" for n, new in enumerate(names, 1)}
    roster = [rng.sample([renamed[n] for n in row], 3) for row in writer.roster]
    rng.shuffle(roster)
    read = read_knots(roster, writer.seed_count, writer.law)
    assert read.error is None, read.error
    assert read.pairs == {frozenset(renamed[n] for n in p) for p in writer.reading.pairs}
    assert {view.assignment for view in read.assignments} == {
        tuple(renamed[n] for n in view.assignment) for view in writer.reading.assignments}
    for old in writer.reading.assignments:
        new, = (view for view in read.assignments if view.assignment == tuple(renamed[n] for n in old.assignment))

        def mapped(maker):
            return Producer(maker.action, tuple(renamed[n] for n in maker.inputs), maker.target)

        assert new.signals == {renamed[n]: role for n, role in old.signals.items()}
        assert new.producers == {renamed[n]: mapped(maker) for n, maker in old.producers.items()}
        assert new.unfinished == {renamed[n]: mapped(maker) for n, maker in old.unfinished.items()}
    return {"knots": len(roster), "menu_count": len(read.pairs), "typed_readings": len(read.assignments)}


def challenger(writer, target, chosen_pair, candidates):
    alternatives = [p for p in candidates if frozenset(p) != chosen_pair]
    other = alternatives[0] if alternatives else sorted(chosen_pair)
    assert frozenset(other) not in writer.reading.pairs
    failed = read_knots([*writer.roster, (*other, writer.last + 1)], writer.seed_count, writer.law)
    assert failed.error is not None
    menu = offers(writer.view, writer.law)
    assert not any(m.action == "selected" and m.target == target
                   for p, m in menu.items() if p.isdisjoint(writer.pending))
    return {"other": list(other), "other_pair_distinct": bool(alternatives), "error": failed.error}


def reverse_control(writer, x, old):
    v_guide = writer.name(("V", x[1], x[2]))
    physical = pair(v_guide, writer.name(x))
    assert old not in writer.names and physical not in writer.reading.pairs
    kind, i, j = old
    di, dj = ORIGINAL.STEPS[kind]
    predecessor = (kind, i - di, j - dj)
    companion = writer.fixed_companion(predecessor, {name: tag for tag, name in writer.names.items()})
    designated = pair(writer.name(predecessor), writer.name(companion))
    assert designated in writer.reading.pairs
    enabled = read_knots(writer.roster, writer.seed_count, writer.law, reverse=True)
    assert physical in enabled.pairs
    d, r = writer.last + 1, writer.last + 2
    claim = (*sorted(physical), d)
    finish = (d, writer.a, r)
    pending = read_knots([*writer.roster, claim], writer.seed_count, writer.law, reverse=True)
    view, = (v for v in pending.assignments if v.assignment == writer.assignment)
    assert view.unfinished[d].target == old and pair(d, writer.a) in pending.pairs
    assert designated not in pending.pairs
    done = read_knots([*writer.roster, claim, finish], writer.seed_count, writer.law, reverse=True)
    view, = (v for v in done.assignments if v.assignment == writer.assignment)
    assert view.signals[r] == old and advance(old) not in writer.names
    assert designated not in done.pairs
    assert not any(m.target == old and q.isdisjoint((d,)) for q, m in offers(view, writer.law, True).items())
    assert read_knots([*writer.roster, claim], writer.seed_count, writer.law).error is not None
    assert read_knots([*writer.roster, claim, finish], writer.seed_count, writer.law).error is not None
    return {"pair": sorted(physical), "restored_claim": d, "restored_finish": r, "restored_target": old,
            "displaced_advance_pair": sorted(designated),
            "old_law_has_no_offer": True, "real_law_rejects_raw_claim_and_finish": True}


def selection(scenario, t, j):
    if t < 4 or scenario == "original":
        return j, t // 2
    if scenario == "guide_early":
        return j, t // 2 + 1 if t == 8 else 1
    if scenario == "positive_early":
        return (1 if t == 4 else j - 1), (t // 2 + 1 if t == 16 else 1)
    return (32 if t == 4 else (1 if t == 16 else j + 2)), (t // 2 + 1 if t != 8 else 1)


def walk_v(writer, t, j):
    return writer.walk(("V", t, 0), j)


def positive_gate_control(writer, t, previous):
    root = ("V", t, 0)
    prior_pulse = previous[1]
    u = writer.go(previous)
    v0 = writer.name(root)
    candidate = writer.name(u)
    assert ("V", t, 1) not in writer.names
    # The requirement comes from the same V root before it has a positive advance.
    required = earlier_products(v0, writer.view)
    result, _ = premeeting(writer.view, required, v0)
    zero = result(candidate)
    assert zero and pair(v0, candidate) not in writer.reading.pairs
    first = writer.go(root)
    assert first == ("V", t, 1)
    v1 = writer.name(first)
    positive = read_knots(writer.roster, writer.seed_count, "positive")
    fixed = read_knots(writer.roster, writer.seed_count, "guide")
    assert pair(v1, candidate) in positive.pairs and pair(v1, candidate) not in fixed.pairs
    assert writer.writers[first].inputs == (v0, writer.name(("H", t, 0)))
    return {"return_v": v0, "first_advance_v": v1, "candidate": candidate, "previous_pulse": prior_pulse,
            "zero_count_v_trial_passes": zero, "zero_count_pair_offered": False,
            "first_positive_pair_offered": {"positive": True, "guide": False}}


def replay(seed_count, scenario, limit):
    begin = monotonic()
    writer = Writer(seed_count, scenario)
    writer.go(("H", 0, 0))
    g = [("G0", 1, 5), ("G1", 2, 14)]
    previous = SEED_ROLES[2]
    for n in range(limit.bit_length()):
        t = 1 << n
        e, j, x = ORIGINAL.selected(t)
        v_count, u_steps = selection(scenario, t, j)
        gain = 5 + 2 * e
        u = writer.walk(previous, u_steps)
        old = previous if t == 1 else writer_walk_tag(previous, t // 2)
        example = None
        if t >= 4 and scenario != "original" and t == 4 and v_count == 1:
            example = positive_gate_control(writer, t, previous)
        v = walk_v(writer, t, v_count)
        if scenario == "original" or t < 4:
            g[e] = writer.walk(g[e], (t - g[e][1]) // 3)
        if t < 4:
            assert writer.meet(v, u) == x
        else:
            competition = None
            rejected = [writer.name(SEED_ROLES[0])]
            if t == 4 and scenario == "positive_late":
                branch = writer.walk(("B", 1, 5), 3)
                assert branch == ("B", 4, 32)
                rejected.append(writer.name(branch))
                assert pair(writer.name(v), writer.name(branch)) in writer.reading.pairs
                assert pair(writer.name(v), writer.name(u)) in writer.reading.pairs
                competition = {"pair": sorted((writer.name(v), writer.name(branch))),
                               "special_pair": sorted((writer.name(v), writer.name(u))),
                               "both_offered_together": True}
            v_name, u_name = writer.name(v), writer.name(u)
            v_endpoints = () if v_count == j else (writer.name(("V", t, 1)),)
            data = characterize(writer, t, v_name, previous, v_endpoints)
            data.update({"v": v_name, "u": u_name, "v_role": v, "u_role": u, "x_role": x,
                         "old_arrival_role": old, "old_arrival_present": old in writer.names,
                         "guide_g_present": (f"G{e}", t, j) in writer.names,
                         "p_present": (f"P{e}", t, j) in writer.names, "first_positive_control": example})
            if t == 4:
                data["physical_words"] = samples(writer, data["S"], v_name, u_name, rejected)
                data["renamed_vacant"] = rename_check(writer, "vacant")
            if competition is not None:
                realized = writer.meet(v, branch)
                competition["finished_off_guide"] = realized
                competition["finished_name"] = writer.name(realized)
                assert pair(v_name, u_name) in writer.reading.pairs
                still = characterize(writer, t, v_name, previous)
                assert still["candidate_names"] == data["candidate_names"]
                assert still["offer_count"] == data["offer_count"]
                data["physical_words_after_competitor"] = samples(writer, data["S"], v_name, u_name,
                                                                   [writer.name(realized)])
            data["off_guide_competitor"] = competition
            assert pair(v_name, u_name) in writer.reading.pairs
            maker = Producer("selected", (v_name, u_name), x)
            d = writer.claim(maker)
            assert pair(d, writer.a) in writer.reading.pairs
            assert ("H", t + 1, 0) not in {m.target for m in offers(writer.view, writer.law).values()}
            data["pending_private"] = d
            if t == 4:
                if scenario == "positive_early":
                    extra_v = writer.go(v)
                    assert pair(d, writer.a) in writer.reading.pairs
                    data["unrelated_advance_while_pending"] = writer.name(extra_v)
                    data["example_pairs"].append(sorted((writer.name(extra_v), u_name)))
                data["pending_challenger"] = challenger(writer, x, pair(v_name, u_name), data["example_pairs"])
                data["renamed_pending"] = rename_check(writer, "pending")
            assert writer.finish(d) == x
            data["x"] = writer.name(x)
            if t == 4:
                data["finished_challenger"] = challenger(writer, x, pair(v_name, u_name), data["example_pairs"])
            if (t == 4 and scenario == "positive_early"):
                assert (f"G{e}", t, j) not in writer.names
                data["early_h"] = writer.name(writer.go(("H", t, 0), x))
            if t == 4 and scenario in ("guide_early", "positive_early"):
                walk_v(writer, t, j)
                data["reverse_toggle"] = reverse_control(writer, x, old)
            writer.cases[str(t)] = data

        v_guide = walk_v(writer, t, j)
        g[e] = writer.walk(g[e], (t - g[e][1]) // 3)
        p = writer.meet(g[e], v_guide)
        q = writer.meet(x, p)
        r = writer.meet(q, g[e])
        for h in range(t, 2 * t):
            helper = x if h == t else r
            terminal_h = writer.go(("H", h, 0), helper)
            r = writer.go(r)
        assert writer.meet(r, terminal_h) == ("V", 2 * t, 0)
        # For the first-choice test, leave V(4,1) unwritten until its own pulse.
        if not (t == 2 and scenario == "positive_early"):
            writer.go(("V", 2 * t, 0))
        if t >= 4:
            info = writer.cases[str(t)]
            assert writer.writers[("H", t + 1, 0)].inputs[1] == writer.name(x)
            assert writer.writers[q].inputs[0] == writer.name(x)
            info["same_output_usage"] = {"new_h": writer.name(("H", t + 1, 0)), "new_q": writer.name(q),
                                         "next_v": writer.name(("V", 2 * t, 0)), "p_v": writer.name(v_guide)}
        if t >= 8:
            earlier = writer.cases[str(t // 2)]
            tag = tuple(earlier["x_role"])
            first = advance(tag)
            assert writer.writers[first].inputs == (earlier["x"], earlier["u"])
            assert writer.view.producers[earlier["x"]].inputs == (earlier["v"], earlier["u"])
            earlier["first_advance"] = writer.name(first)
            earlier["reread_with_knots"] = len(writer.roster)
        previous = x

    ending = writer.cases[str(limit)]
    if scenario != "original":
        successor = writer.go(previous)
        assert writer.writers[successor].inputs == (ending["x"], ending["u"])
        ending["first_advance"] = writer.name(successor)
    if scenario == "original":
        closed = ORIGINAL.Trace(cyclic=seed_count == 5).line(limit.bit_length())
        assert {frozenset(row) for row in closed.raw} == {frozenset(row) for row in writer.roster}
    assert writer.prefixes == len(writer.roster)
    return {"start_knots": seed_count, "scenario": scenario, "law": writer.law, "farthest_selected": limit,
            "farthest_return": 2 * limit, "physical_prefixes": writer.prefixes,
            "independent_unique_menu_checks": writer.menus_checked,
            "also_read_by_positive_law": writer.prefixes if scenario == "original" else 0,
            "dual_independent_unique_menu_checks": writer.dual_menus_checked,
            "multiplicity_of_interpretations": dict(sorted(writer.ambiguity.items())),
            "final_renamed": rename_check(writer, "final"), "cases": writer.cases,
            "seconds": round(monotonic() - begin, 3)}


def writer_walk_tag(tag, steps):
    for _ in range(steps):
        tag = ORIGINAL.shifted(tag)
    return tag


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--stress", action="store_true")
    args = parser.parse_args()
    if args.pilot:
        jobs = [(5, "positive_late", 4)]
    elif args.stress:
        jobs = [(seed_count, "positive_late", 32) for seed_count in (5, 6)]
    else:
        jobs = [(seed_count, scenario, 16) for seed_count in (5, 6) for scenario in SCENARIOS]
    start = monotonic()
    histories = [replay(*job) for job in jobs]
    status = Path("/proc/self/status").read_text().splitlines()
    peak = next(row.split()[1] for row in status if row.startswith("VmHWM:"))
    print(json.dumps({"histories": histories, "elapsed_seconds": round(monotonic() - start, 3),
                      "peak_kib": int(peak)}, indent=2))


if __name__ == "__main__":
    main()
