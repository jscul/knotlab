"""Read the next actual transfer from an enrolled, arbitrary marked reading."""

from collections import Counter
from contextlib import ExitStack
from copy import deepcopy
from fractions import Fraction
from functools import cache
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
from pathlib import Path

import physical


ROOT = Path(__file__).resolve().parents[3]
B = "GROWN-RECURSION-20261205-001B"
B_SEAL = "294cccad2746a4905ff20fb89e0d6e33f4f5cd1d"
RESTORING = {"bare_R": "R", "fresh_null": "R", "omit_D": "Q", "omit_J": "Q"}
REQUIRED_ROLES = {"physical", "intact", "omit_M", "omit_D", "omit_J", "bare_R", "fresh_true", "fresh_null"}
require = physical.require


@cache
def inherited(name):
    relative = Path("experiments") / B / f"{B}-E001_free" / f"{name}.py"
    path = ROOT / relative
    require(path.read_bytes() == physical.sealed(B_SEAL, relative), f"The inherited signed-menu kernel changed: {name}")
    spec = spec_from_file_location(f"j_receiving_inherited_{name}", path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


sat = inherited("menu")
past = inherited("receiving")
read, engine = past.read, past.engine


def stamp(value):
    return sat.stamp(value)


def axes_for(source, holder, slot):
    return source[:slot] + (holder,) + source[slot + 1:]


def output_word(axes, word, fixed_axis, which):
    return sat.at(word, axes.index(fixed_axis), which)


def specification(origin):
    """Align each received sign to the old Q sign it inherited under D and J."""
    config, roles = origin["configuration"], tuple(origin["primary_paid"])
    r, q = tuple(config["R"]), tuple(config["Q"])
    words, ancestors = tuple(sorted(config["R_words"])), tuple(sorted(config["Q_words"]))
    originals = {v for law in origin["base"] for v in law}
    g = config["g"]
    slots = tuple(i for i, name in enumerate(r) if name in originals)
    require(len(originals) == 27 and originals == set(read.ORIGINALS) and len(slots) == 3 and g in r and g not in originals
            and len(set(r)) == len(set(q)) == 4 and set(q) <= originals and len(words) == len(ancestors) == 2
            and words[0] == sat.flip(words[1]) and ancestors[0] == sat.flip(ancestors[1])
            and set(roles) == set(origin["paid"]) == set(origin["cuts"]) and REQUIRED_ROLES <= set(roles),
            "The enrolled source does not have the declared two signs, one grown holder, or funded comparison set")
    relation = {label: r if label_is_r == "R" else q for label, label_is_r in RESTORING.items()}
    aligned = {}
    for word in words:
        fixed = dict(zip(r, word, strict=True))
        matches = [candidate for candidate in ancestors if all(name not in fixed or candidate[i] == fixed[name]
                                                                for i, name in enumerate(q))]
        require(len(matches) == 1, "A received word does not identify one ancestral sign")
        aligned[word] = {label: word if ref == "R" else matches[0] for label, ref in RESTORING.items()}
        if "alignment" in config:
            require(config["alignment"][word] == {"R": word, "Q": matches[0]},
                    "The declared signed alignment differs from the received original coordinates")
    return {"phase": 1, "axes": r, "missing": words, "holder": g, "slots": slots, "roles": roles,
            "immediate": "bare_R", "relations": relation, "aligned": aligned}


class Receiver:
    """Keep exact payer chronology and independent literal readouts after the actual R."""

    def __init__(self, origin):
        self.start = self.age = origin["birth"]
        self.stage = tuple(map(tuple, origin["stage"]))
        self.cuts = {k: tuple(v) for k, v in origin["cuts"].items()}
        self.arms = engine._arms(origin["paid"])
        self.spec = specification(origin)
        self.book = sat.gate_book()
        self.born, self.steps, self.losses = {}, [], []
        self.decision = None
        w = 1 + max(map(max, self.stage))
        require(self.arms["physical"].stage == self.stage and not self.cuts["physical"]
                and self.cuts["bare_R"] == self.cuts["fresh_null"]
                and self.cuts["bare_R"] == (len(self.stage) - 1,)
                and len(origin["base"]) + self.age == len(self.stage), "The receiving cut does not remove the actual marked birth")
        sat.verify_maps(self.stage, self.cuts, self.arms, w)
        self.initial = {role: self.book.check(arm.stage) for role, arm in self.arms.items()}
        require(all(row["passes"] for row in self.initial.values()), "One selected paid root is already unfaithful")

    def cut(self, stage, role):
        removed = self.cuts[role]
        return tuple(knot for index, knot in enumerate(stage) if index not in removed)

    def menu(self):
        """Read every exact paid occurrence on this prefix before the next physical offer."""
        spec, stage = self.spec, self.stage
        width = 1 + max(map(max, stage))
        held = {p for law in stage for p in combinations(law, 2)}
        report = {"phase": "use", "before_birth": self.age, "next_birth": self.age + 1, "pre_stage_sha256": stamp(stage),
                  "width": width, "distinct_held_pairs": len(held), "postmark_holders": self.born.copy(),
                  "qualified": [], "qualified_spellings": 0, "pure_signed": [], "paid_refusals": [], "exact_raw_mass": [0, 1]}
        if stopped := [k for k, arm in self.arms.items() if arm.first_failure is not None]:
            report["permanent_zero"] = {"already_unpaid": stopped}
            return report
        raw = {name: self.cut(stage, name) for name in RESTORING}
        counts, active = Counter(), {}
        with ExitStack() as stack:
            pre = sat.solver(stack, stage)
            preboards = {name: sat.solver(stack, cut) for name, cut in raw.items()}
            if not sat.source_possible(preboards, spec, spec["missing"][0]):
                report["permanent_zero"] = {"one_or_more_signed_source_words_closed": True}
                return report
            if not self.born:
                return report
            twin = sat.twin(stack, raw["bare_R"], stage, width)
            source_word = spec["missing"][0]
            for h in sorted(self.born):
                for slot in spec["slots"]:
                    axes = axes_for(spec["axes"], h, slot)
                    if sat.whole_mask(pre, axes) != 65535:
                        counts["prebirth_reading_already_restricted"] += 1
                        continue
                    aligned = spec["aligned"][source_word]
                    for value in "01":
                        word = sat.at(source_word, slot, value)
                        if not sat.event_possible(spec, axes, word, aligned, preboards, twin, width):
                            counts["missing_source_or_same_original_before"] += 1
                            continue
                        forced = sat.forced_names(pre, axes, word, slot, width)
                        for a, b in combinations(forced, 2):
                            if a in axes and b in axes:
                                continue
                            law = tuple(sorted((h, a, b)))
                            if law not in stage and any(pair in held for pair in combinations(law, 2)):
                                active.setdefault(law, []).append((h, slot, axes, word))
            original_sets, solo_flips = {}, {}
            report["structural_laws"] = sorted(active)
            for law, panels in sorted(active.items()):
                signed = []
                after = stage + (law,)
                deleted = {name: cut + (law,) for name, cut in raw.items()}
                with ExitStack() as after_stack:
                    post = sat.solver(after_stack, after)
                    cut_boards = {name: sat.solver(after_stack, cut) for name, cut in deleted.items()}
                    twins = {"bare_R": sat.twin(after_stack, deleted["bare_R"], after, width)}
                    for h, slot, axes, word in sorted(panels):
                        excluded = (word, sat.flip(word))
                        target = 65535 ^ (1 << int(word, 2)) ^ (1 << int(excluded[1], 2))
                        if sat.whole_mask(post, axes) != target:
                            counts["not_exact_complement_loss"] += 1
                            continue
                        evidence = {}
                        for w, orientation in zip(excluded, spec["missing"], strict=True):
                            receipt, failure = sat.exact_sign(post, cut_boards, twins, spec, axes, w, slot,
                                                              spec["aligned"][orientation], width, stage, pre,
                                                              original_sets, solo_flips)
                            if failure:
                                counts[failure] += 1
                                break
                            evidence[w] = receipt
                        if len(evidence) == 2:
                            signed.append({"holder": h, "holder_birth": self.born[h], "slot": slot, "axes": axes,
                                           "words": tuple(sorted(excluded)), "signed": evidence})
                if not signed:
                    continue
                report["pure_signed"].append({"knot": law, "panels": signed})
                checked = {}
                for pair in combinations(law, 2):
                    if pair not in held:
                        continue
                    good, payment = sat.paid_spelling(law, pair, spec["roles"], self.arms, self.book, checked)
                    third, = set(law) - set(pair)
                    if good:
                        first = signed[0]
                        report["qualified"].append({"knot": law, "payer": pair, "third": third,
                                                    **{k: first[k] for k in ("holder", "holder_birth", "slot", "axes", "words")},
                                                    "panels": signed, "paid": payment})
                    else:
                        report["paid_refusals"].append({"knot": law, "payer": pair, "third": third, **payment})
        count = len(report["qualified"])
        mass = Fraction(9 * count, 10 * width * len(held))
        report.update(qualified_spellings=count, exact_raw_mass=[mass.numerator, mass.denominator], rejections=dict(counts))
        return report

    def signed_actual(self, before, after, axes, words, slot):
        """Score actual signed witnesses directly through original-assignment projections."""
        spec = self.spec
        g = spec["holder"]
        width = 1 + max(map(max, after))
        signatures = {}
        with ExitStack() as stack:
            intact = sat.solver(stack, after)
            boards = {role: sat.solver(stack, self.cut(after, role)) for role in RESTORING}
            for word in words:
                pin = sat.pins(axes, word)
                matches = [old for old in spec["missing"] if all(word[i] == old[i] for i in range(4) if i != slot)]
                orientation = next(iter(matches), None)
                require(len(matches) <= 1, "A target word has two complementary source signs")
                originals = engine.original_models(before, axes, word, width)
                sibling = sat.pins(axes, sat.at(word, slot, sat.flip(word[slot])))
                flipped = {}
                for u in originals:
                    if intact.solve(assumptions=sat.original_pins(u) + sibling):
                        flipped[hex(u)] = hex(sat.model(intact))
                routes, mates = {}, {}
                fixed_g = output_word(axes, word, g, sat.flip(word[axes.index(g)]))
                for role, board in boards.items():
                    axis = spec["relations"][role]
                    expected = None if orientation is None else spec["aligned"][orientation][role]
                    required = sat.pins(axis, expected) if expected is not None else ()
                    restore = engine.original_models(self.cut(after, role), axes, word, width)
                    only = bool(restore) and expected is not None and not any(
                        board.solve(assumptions=pin + (-v,)) for v in required)
                    routes[role] = {"source_sign": expected, "exclusive": only, "originals": {hex(u): hex(v) for u, v in restore.items()}}
                    if role == "bare_R" and only:
                        for u, v in restore.items():
                            if intact.solve(assumptions=sat.original_pins(u) + sat.pins(axes, fixed_g)):
                                mates[hex(u)] = {"returned_state": hex(v), "intact_same_holder_reversed_source": hex(sat.model(intact))}
                require(routes["bare_R"]["originals"].keys() == routes["fresh_null"]["originals"].keys(),
                        "Omission and matched neutral disagree on their declared real projections")
                siblings = bool(originals) and len(originals) == len(flipped)
                checks = {"aligned": orientation is not None, "all_original_siblings": siblings,
                          "each_signed_route_exclusive": all(row["exclusive"] for row in routes.values()),
                          "fixed_original_and_h_reverses_g": bool(mates)}
                signatures[word] = {"checks": checks, "source_R_word": orientation,
                                    "pre_originals": {hex(u): hex(v) for u, v in originals.items()},
                                    "opposite_h_siblings": flipped, "restorations": routes, "same_h_mates": mates}
        return signatures

    def observe(self, birth, knot, stage, *, offer):
        require(birth == self.age + 1 and self.decision is None, "The receiving observer skipped a birth or continued past its stop")
        before, law, after = self.stage, tuple(knot), tuple(map(tuple, stage))
        pair = engine.source.validate_accepted(before, law, after, offer, birth)
        paid = engine.Reader._pay(self, birth, law, pair)
        require(paid["physical"]["passes"] and paid["physical"]["gate"]["ordered_stage_sha256"] == offer["stage_sha256"],
                "The actual raw offer differs from the full physical gate")
        self.stage, self.age = after, birth
        old_width = 1 + max(map(max, before))
        if max(law) == old_width:
            self.born[old_width] = birth
        all_paid = all(row["passes"] for row in paid.values())
        row = {"birth": birth, "knot": law, "payer": pair, "third": offer["third"], "arms": paid, "panels": []}
        self.steps.append(row)
        holders = sorted(h for h in law if self.born.get(h, birth) < birth)
        if not holders:
            return None
        with ExitStack() as stack:
            pre, post = sat.solver(stack, before), sat.solver(stack, after)
            for h in holders:
                for slot in self.spec["slots"]:
                    axes = axes_for(self.spec["axes"], h, slot)
                    x, y = sat.whole_mask(pre, axes), sat.whole_mask(post, axes)
                    require((x | y) == x, "Appending a law created a target word on existing names")
                    words = tuple(read.listed(x & ~y))
                    panel = {"holder": h, "holder_birth": self.born[h], "slot": slot, "axes": axes,
                             "words": words, "before_mask": x, "after_mask": y}
                    row["panels"].append(panel)
                    if x != 65535 or y.bit_count() != 14:
                        continue
                    require(words[0] == sat.flip(words[1]), "An exact loss breaks complement symmetry")
                    canonical = past.transfer.score.native.verified(tuple(read.listed(y)), slot)
                    require(canonical["is_knot"], "The measured target failed the canonical finite tests")
                    signature = self.signed_actual(before, after, axes, words, slot)
                    complete = all_paid and all(all(s["checks"].values()) for s in signature.values())
                    result = {"phase": "use", "birth": birth, "knot": law, "payer": pair, **panel,
                              "all_paid": all_paid, "complete": complete, "signed": signature, "canonical": canonical}
                    self.losses.append(result)
                    if complete and self.decision is None:
                        result["paid_witnesses"] = self.lift_witnesses(result)
                        result["additional_older_sensitivity"] = self.older_sensitivity(after, axes, words)
                        self.decision = {k: result[k] for k in ("phase", "birth", "knot", "payer", "holder", "holder_birth", "slot", "axes", "words")}
        return self.decision

    def older_sensitivity(self, stage, axes, words):
        """Measure earlier B379 conditions without using them to rank acceptance."""
        results = {}
        for role in ("omit_M", "omit_K", "omit_M_K", "omit_D", "omit_J"):
            if role not in self.cuts:
                continue
            with ExitStack() as stack:
                board = sat.solver(stack, self.cut(stage, role))
                before = [word for word in words if board.solve(assumptions=sat.pins(axes, word))]
                for excluded in self.spec["missing"]:
                    board.add_clause([-v for v in sat.pins(self.spec["axes"], excluded)])
                after = [word for word in words if board.solve(assumptions=sat.pins(axes, word))]
            results[role] = {"restored": before, "restored_with_R_reimposed": after,
                             "exact_paid_history_required": True, "extra_semantic_veto_required": False}
        return results

    def lift_witnesses(self, result):
        """Lift every restored real witness and intact sibling into its paid history."""
        w = 1 + max(map(max, self.stage))
        sat.verify_maps(self.stage, self.cuts, self.arms, w)
        records = {}
        for word, signature in result["signed"].items():
            entries = {"restorations": {}, "siblings": {}}
            for role, values in signature["restorations"].items():
                arm = self.arms[role]
                entries["restorations"][role] = {u: past.previous.paid_lift(arm, int(state, 16), w)
                                                  for u, state in values["originals"].items()}
            for role in ("physical", "intact", "fresh_true"):
                arm = self.arms[role]
                entries["siblings"][role] = {u: past.previous.paid_lift(arm, int(state, 16), w)
                                              for u, state in signature["opposite_h_siblings"].items()}
            entries["fixed_h_true_and_neutral"] = {
                u: {"true": past.previous.paid_lift(self.arms["fresh_true"], int(row["intact_same_holder_reversed_source"], 16), w),
                    "neutral": past.previous.paid_lift(self.arms["fresh_null"], int(row["returned_state"], 16), w)}
                for u, row in signature["same_h_mates"].items()}
            records[word] = entries
        return records

    def receipts(self):
        return {"start": self.start, "end": self.age, "specification": self.spec, "stage_sha256": stamp(self.stage),
                "initial": self.initial, "steps": self.steps, "losses": self.losses, "decision": self.decision,
                "first_failures": {k: arm.first_failure for k, arm in self.arms.items()}}
