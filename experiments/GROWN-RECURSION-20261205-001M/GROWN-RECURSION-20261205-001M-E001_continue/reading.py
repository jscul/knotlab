"""Chronological receiving reads with dynamically enrolled signed ancestry."""

from collections import Counter, defaultdict
from contextlib import ExitStack
from copy import deepcopy
from fractions import Fraction
from functools import cache
import gzip
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
import json
from pathlib import Path
from subprocess import check_output
from types import SimpleNamespace


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PREFIX = "GROWN-RECURSION-20261205-001"
L_SOURCE = Path("research", PREFIX + "L", "next_source/source.json.gz")
L_SOURCE_SHA = "2d3ec4963beb199f6155d9306bea94b9686727fe66b4f5250729b415778dab6b"
L_STAGE = "b27bf55fa09f6e32eebf6fc5837587d116ae46707ece543c9d3db1be6a4a9070"
J_SEAL = "75ad2235357e8b9abe8fe18001ce6758b01d8e4f"
D_SEAL = "d22476d6d8a548c8cefddce3c66db1eebd66f6d6"
MARK_FIELDS = ("birth", "knot", "payer", "holder", "holder_birth", "slot", "axes", "words")
RUNGS = {1: "two_grown", 2: "three_grown", 3: "four_grown", 4: "replace_youngest"}


def imported(letter, family, name, seal):
    ticket = PREFIX + letter
    relative = Path("experiments", ticket, f"{ticket}-E001_{family}", f"{name}.py")
    path = ROOT / relative
    evidence = check_output(["git", "show", f"{seal}:{relative.as_posix()}"], cwd=ROOT)
    if path.read_bytes() != evidence:
        raise ValueError(f"An inherited scientific implementation differs from its seal: {relative}")
    spec = spec_from_file_location(f"m_{letter}_{name}", path)
    loaded = module_from_spec(spec)
    spec.loader.exec_module(loaded)
    return loaded


third = imported("D", "shortest", "third", D_SEAL)
prior = imported("J", "unselected", "source", J_SEAL)
engine, sat, read, require = third.engine, third.sat, third.read, third.require


@cache
def _fixed():
    blob = (ROOT / L_SOURCE).read_bytes()
    require(sha256(blob).hexdigest() == L_SOURCE_SHA, "The sole birth-80 source preparation differs from its immutable receipt")
    receipt = json.loads(gzip.decompress(blob))
    origin = receipt["origin"]
    require(receipt["enrollment_passes"] and receipt["new_draws"] == 0 and origin["birth"] == 80
            and origin["stage_sha256"] == L_STAGE, "The registered continuation requires exactly the first sealed L mark")
    return origin


def fixed():
    """Return the one already measured and paid start, without any future offer."""
    return deepcopy(_fixed())


def panel_key(row):
    return row["holder_birth"], row["holder"], row["slot"], tuple(row["axes"]), tuple(sorted(row["words"]))


def mark_key(row):
    return row["birth"], tuple(row["knot"]), tuple(row["payer"]), panel_key(row)


def without(stage, indices):
    return tuple(law for i, law in enumerate(stage) if i not in indices)


def replace(axes, slot, holder):
    return axes[:slot] + (holder,) + axes[slot + 1:]


def matching_sign(words, word, slot):
    matched = [old for old in words if all(old[i] == word[i] for i in range(4) if i != slot)]
    require(len(matched) <= 1, "The retained three values cannot match both complementary antecedents")
    return next(iter(matched), None)


def aligned_models(stage, width, axes, word, source_axes, sign):
    assignment = dict(zip(axes, word, strict=True))
    for name, value in zip(source_axes, sign, strict=True):
        if assignment.setdefault(name, value) != value:
            return {}
    return engine.original_models(stage, tuple(assignment), "".join(assignment.values()), width)


def mate_pins(axes, word, moving, source_axes, sign, *, pre=False, shift=0, incoming=None):
    """For the sole replaced grown holder use the H amended post-write mate."""
    if moving in axes:
        other = third.census.moved(axes, word, moving)
        return sat.pins(axes, other, shift)
    other = word if pre else third.census.moved(axes, word, incoming)
    return sat.pins(axes, other, shift) + (sat.lit(moving, sat.flip(sign[source_axes.index(moving)]), shift),)


def fixed_mates(states, before, after, axes, word, slot, route, aligned):
    """Record the exact same-original endpoint for one grown ancestor."""
    moving = route["holder"]
    if moving in axes:
        old = third.fixed_mates(states, after, axes, word, moving, slot)
        return {"kind": "keep_new_holder", "count": old["counts"].get("same_h_reversal", 0), "proof": old}
    after_pins = mate_pins(axes, word, moving, route["axes"], aligned, incoming=axes[slot])
    before_pins = mate_pins(axes, word, moving, route["axes"], aligned, pre=True)
    rows = {}
    for u, restored in states.items():
        pinned = sat.original_pins(u)
        mate = after.read_units(pinned + after_pins)
        pre = before.read_units(pinned + before_pins)
        rows[hex(u)] = {"restored": hex(restored), "post_both_reversed": None if mate is None else hex(mate),
                        "pre_same_new_reversed_old": None if pre is None else hex(pre)}
    return {"kind": "post_both_reversed", "count": sum(row["post_both_reversed"] is not None for row in rows.values()),
            "pre_same_holder_count": sum(row["pre_same_new_reversed_old"] is not None for row in rows.values()), "proof": rows}


def read_signed(before, after, literal, routes, alignment, source_words, axes, words, slot):
    """Read complete original cohorts, separate source exclusivity, and all grown mates."""
    width = engine.source.width(after)
    signed = {}
    with ExitStack() as stack:
        old = read.Projection(stack, before, (1 << width) - 1)
        intact = read.Projection(stack, after, (1 << width) - 1)
        for word in words:
            aligned = matching_sign(source_words, word, slot)
            siblings = third.all_grown.siblings(before, intact, axes, word, slot, width)
            checks = {"aligned": aligned is not None, "all_original_siblings": siblings["all_survive"]}
            cuts, mates = {}, {}
            for role, route in routes.items():
                ref = None if aligned is None else alignment[aligned][role]
                states, detail = third.signed_return(literal[role], width, axes, word, ref, route["axes"])
                cuts[role] = detail
                checks[role + "_only_aligned"] = detail["only_aligned"]
                if route["holder"] is None:
                    continue
                if ref is None:
                    mates[role] = {"count": 0, "proof": {}}
                else:
                    if detail["bypass"] is not None:
                        states = aligned_models(literal[role], width, axes, word, route["axes"], ref)
                    mates[role] = fixed_mates(states, old, intact, axes, word, slot, route, ref)
                checks[role + "_fixed_original_mate"] = mates[role]["count"] > 0
            signed[word] = {"checks": checks, "source_word": aligned, "intact_siblings": siblings,
                            "restorations": cuts, "fixed_mates": mates}
    return signed


def enroll(origin, *, verified_parent=None):
    if verified_parent is not None:
        require(mark_key(verified_parent) == mark_key(origin["mark"]), "The independently verified receiving mark changed")
    return Reader(deepcopy(origin))


class Reader:
    """One rung. Future state is supplied only by accepted actual offers."""

    def __init__(self, origin):
        self.origin = origin
        self.start = self.age = origin["birth"]
        self.stage, self.base, self.births = (read.laws_of(origin[key]) for key in ("stage", "base", "births"))
        self.events = list(origin["events"])
        self.axes, self.words = tuple(origin["axes"]), tuple(origin["words"])
        self.routes = {role: {**row, "axes": tuple(row["axes"])} for role, row in origin["routes"].items()}
        self.alignment = origin["alignment"]
        self.neutral = origin["neutral_roles"]
        self.cuts = {role: tuple(indices) for role, indices in origin["cuts"].items()}
        self.arms = engine._arms(origin["layouts"])
        self.roles = tuple(self.arms)
        self.basis = set(origin["original_basis"])
        self.slots = tuple(i for i, name in enumerate(self.axes) if name in self.basis)
        self.grown_count = 4 - len(self.slots)
        self.rung = RUNGS[self.grown_count]
        if not self.slots:
            self.slots = (self.axes.index(origin["youngest"]),)
        require(origin["phase"] == self.rung and self.stage == self.base + self.births and sat.stamp(self.stage) == origin["stage_sha256"]
                and len(self.births) == len(self.events) == self.age and self.basis == set(range(27))
                and len(set(self.axes)) == 4 and len(self.words) == 2 and sat.flip(self.words[0]) == self.words[1]
                and set(self.cuts) == set(self.roles) and self.stage == self.arms["physical"].stage,
                "The actual marked origin, chronology, or named roles differ")
        require({name for role, info in self.routes.items() if (name := info["holder"]) is not None} == set(self.axes) - self.basis
                and set(self.routes) <= set(self.cuts) and set(self.neutral) <= set(self.cuts)
                and all(self.cuts[a] == self.cuts[b] for a, b in self.neutral.items())
                and all(set(row) == set(self.routes) for row in self.alignment.values())
                and all(sat.flip(w) == self.alignment[self.words[1]][role] for role, w in self.alignment[self.words[0]].items()),
                "Grown holders, matched neutral roles or signed correspondence differ")
        self.book = sat.gate_book()
        self.born, self.steps, self.losses = {}, [], []
        self.decision = None
        self.first_paid_failure, self.first_lost_slot = None, {}
        self.initial = {role: self.book.check(arm.stage) for role, arm in self.arms.items()}
        require(all(row["passes"] for row in self.initial.values()), "A required enrolled source is unlawful")
        sat.verify_maps(self.stage, self.cuts, self.arms, engine.source.width(self.stage))

    def literal(self, stage):
        return {role: without(stage, self.cuts[role]) for role in self.routes}

    def signs(self, raw):
        """An irreversible signed failure is about an old word, not an absent unborn holder."""
        with ExitStack() as stack:
            boards = {role: sat.solver(stack, laws) for role, laws in raw.items()}
            openings = {}
            for slot in self.slots:
                names = self.axes[:slot] + self.axes[slot + 1:]
                signs = {}
                for word in self.words:
                    values = word[:slot] + word[slot + 1:]
                    pins = sat.pins(names, values)
                    signs[word] = {}
                    for role, board in boards.items():
                        refs = sat.pins(self.routes[role]["axes"], self.alignment[word][role])
                        signs[word][role] = hex(sat.model(board)) if board.solve(assumptions=pins + refs) else None
                blocked = [{"role": role, "source_word": word, "ancestor_word": self.alignment[word][role]}
                           for word, reads in signs.items() for role, witness in reads.items() if witness is None]
                openings[slot] = {"names": names, "witnesses": signs, "blocked": blocked}
            return openings

    def _structural(self, raw, held, slots, counts):
        n, stage = engine.source.width(self.stage), self.stage
        active = defaultdict(set)
        with ExitStack() as stack:
            intact = sat.solver(stack, stage)
            boards = {role: sat.solver(stack, laws) for role, laws in raw.items()}
            twins = {role: sat.twin(stack, raw[role], stage, n) for role, route in self.routes.items() if route["holder"] is not None}
            source_word = self.words[0]
            aligned = self.alignment[source_word]
            for holder in sorted(self.born):
                for slot in slots:
                    axes = replace(self.axes, slot, holder)
                    if sat.whole_mask(intact, axes) != read.FULL:
                        counts["prebirth_reading_already_restricted"] += 1
                        continue
                    for val in "01":
                        word = sat.at(source_word, slot, val)
                        core = sat.pins(axes, word)
                        route_pins = {role: core + sat.pins(ref["axes"], aligned[role]) for role, ref in self.routes.items()}
                        if any(not board.solve(assumptions=route_pins[role]) for role, board in boards.items()):
                            counts["missing_source_sign_with_holder_before"] += 1
                            continue
                        viable = True
                        for role, board in twins.items():
                            ref = self.routes[role]
                            mate = mate_pins(axes, word, ref["holder"], ref["axes"], aligned[role], shift=n, incoming=holder)
                            if not board.solve(assumptions=route_pins[role] + mate):
                                counts["missing_fixed_original_mate_before"] += 1
                                viable = False
                                break
                        if not viable:
                            continue
                        forced = sat.forced_names(intact, axes, word, slot, n)
                        require(forced == sat.forced_names(intact, axes, sat.flip(word), slot, n), "The two forced-name tests disagree")
                        for pair in combinations(forced, 2):
                            law = tuple(sorted((*pair, holder)))
                            require(law not in stage, "A possible word violates an old written knot")
                            if any(payer in held for payer in combinations(law, 2)):
                                active[law].add((holder, slot, axes, word))
                            else:
                                counts["no_payer"] += 1
        return active

    def menu(self):
        """Enumerate all exact signed and same-payer spellings before the next offer."""
        require(self.decision is None, "There is no new menu past the first actual mark")
        stage, width = self.stage, engine.source.width(self.stage)
        held = prior.held(stage)
        report = {"phase": "use", "rung": self.rung, "before_birth": self.age, "next_birth": self.age + 1,
                  "pre_stage_sha256": sat.stamp(stage), "width": width, "distinct_held_pairs": len(held),
                  "postmark_holders": self.born.copy(), "qualified": [], "qualified_spellings": 0,
                  "pure_signed": [], "paid_refusals": [], "exact_raw_mass": [0, 1]}
        if stopped := [role for role, arm in self.arms.items() if arm.first_failure is not None]:
            report["permanent_zero"] = {"already_unpaid": stopped, "first_paid_failure": self.first_paid_failure}
            return report
        raw = self.literal(stage)
        openings = self.signs(raw)
        report["source_signs_by_slot"] = openings
        slots = [slot for slot in self.slots if not openings[slot]["blocked"]]
        if not slots:
            report["permanent_zero"] = {"every_slot_has_an_irrevocable_source_sign_loss": True,
                                        "slot_failures": {slot: info["blocked"] for slot, info in openings.items()}}
            return report
        if not self.born:
            return report
        counts = Counter()
        structural = self._structural(raw, held, slots, counts)
        report["structural_laws"] = sorted(structural)
        nearest = None
        for law, cases in sorted(structural.items()):
            after = stage + (law,)
            deleted = {role: laws + (law,) for role, laws in raw.items()}
            panels = []
            with ExitStack() as stack:
                post = sat.solver(stack, after)
                for holder, slot, axes, word in sorted(cases):
                    excluded = tuple(sorted((word, sat.flip(word))))
                    mask = read.FULL ^ (1 << int(excluded[0], 2)) ^ (1 << int(excluded[1], 2))
                    if sat.whole_mask(post, axes) != mask:
                        counts["not_exact_complement_loss"] += 1
                        continue
                    signed = read_signed(stage, after, deleted, self.routes, self.alignment, self.words, axes, excluded, slot)
                    panel = {"holder": holder, "holder_birth": self.born[holder], "slot": slot,
                             "axes": axes, "words": excluded, "signed": signed}
                    failures = [key for row in signed.values() for key, passes in row["checks"].items() if not passes]
                    counts.update(failures)
                    if not failures:
                        panels.append(panel)
                    elif nearest is None or len(failures) < nearest["signed_failures"]:
                        nearest = {"knot": law, "panel": panel, "signed_failures": len(failures)}
            if not panels:
                continue
            panels.sort(key=panel_key)
            report["pure_signed"].append({"knot": law, "panels": panels})
            tested = {}
            for pair in combinations(law, 2):
                if pair not in held:
                    continue
                good, payment = sat.paid_spelling(law, pair, self.roles, self.arms, self.book, tested)
                nominated, = set(law) - set(pair)
                common = {"knot": law, "payer": pair, "third": nominated}
                if good:
                    report["qualified"].append({**common, **{k: panels[0][k] for k in ("holder", "holder_birth", "slot", "axes", "words")},
                                                "panels": panels, "paid": payment})
                else:
                    report["paid_refusals"].append({**common, **payment})
        mass = Fraction(9 * len(report["qualified"]), 10 * width * len(held))
        report.update(qualified_spellings=len(report["qualified"]), exact_raw_mass=[mass.numerator, mass.denominator],
                      rejections=dict(counts), nearest_signed_miss=nearest)
        return report

    def observe(self, birth, knot, stage, *, offer):
        """Read every actual eligible holder on the unchanged chronology."""
        require(self.decision is None and birth == self.age + 1 and self.first_paid_failure is None,
                "An actual accepting event skipped the chronology or followed a terminal condition")
        before, law, after = self.stage, tuple(knot), read.laws_of(stage)
        pair = engine.source.validate_accepted(before, law, after, offer, birth)
        require(type(offer["raw_draw"]) is int and offer["raw_draw"] > 0 and offer.get("drawn", True) is not False,
                "A supplied write cannot mark the free future")
        paid = engine.Reader._pay(self, birth, law, pair)
        require(paid["physical"]["passes"] and paid["physical"]["gate"]["ordered_stage_sha256"] == offer["stage_sha256"],
                "The physical accepted event differs from its whole-stage payment")
        n, older_n = engine.source.width(after), engine.source.width(before)
        require(n in (older_n, older_n + 1), "A genuinely fresh distinction was skipped")
        if n != older_n:
            self.born[older_n] = birth
        self.stage, self.age, self.births = after, birth, self.births + (law,)
        self.events.append(deepcopy(offer))
        live = {role: arm for role, arm in self.arms.items() if paid[role]["passes"]}
        sat.verify_maps(after, self.cuts, live, n)
        failed = {role: info for role, info in paid.items() if not info["passes"]}
        if failed:
            self.first_paid_failure = {"birth": birth, "knot": law, "payer": pair, "raw_draw": offer["raw_draw"], "arms": failed}
        literal = self.literal(after)
        openings = self.signs(literal)
        for slot, info in openings.items():
            if info["blocked"]:
                self.first_lost_slot.setdefault(slot, {"birth": birth, "knot": law, "failed_signs": info["blocked"]})
        step = {"birth": birth, "knot": law, "payer": pair, "third": offer["third"], "raw_draw": offer["raw_draw"],
                "arms": paid, "source_signs_by_slot": openings, "panels": [],
                "closing_participants": {"original": [v for v in law if v in self.basis],
                                         "grown": [v for v in law if v not in self.basis]}}
        self.steps.append(step)
        holders = sorted(name for name in law if self.born.get(name, birth) < birth)
        winners = []
        if holders:
            with ExitStack() as stack:
                old, new = (sat.solver(stack, laws) for laws in (before, after))
                for holder in holders:
                    for slot in self.slots:
                        axes = replace(self.axes, slot, holder)
                        x, y = sat.whole_mask(old, axes), sat.whole_mask(new, axes)
                        require(x | y == x, "A new knot reopened a word on existing distinctions")
                        words = tuple(read.listed(x & ~y))
                        panel = {"holder": holder, "holder_birth": self.born[holder], "slot": slot, "axes": axes,
                                 "words": words, "before_mask": x, "after_mask": y}
                        step["panels"].append(panel)
                        if x != read.FULL or y.bit_count() != 14:
                            continue
                        canonical = third.transfer.score.native.verified(tuple(read.listed(y)), slot)
                        require(canonical["is_knot"] and sat.flip(words[0]) == words[1], "An actual exact loss failed K1–K3")
                        signed = read_signed(before, after, literal, self.routes, self.alignment, self.words, axes, words, slot)
                        complete = not failed and all(all(row["checks"].values()) for row in signed.values())
                        result = {"phase": "use", "rung": self.rung, "birth": birth, "knot": law, "payer": pair, **panel,
                                  "all_paid": not failed, "complete": complete, "signed": signed, "canonical": canonical,
                                  "grown_closing_participants": len(step["closing_participants"]["grown"]),
                                  "all_closing_participants_grew": not step["closing_participants"]["original"],
                                  "paid_proof": self._paid_proof(before, after, axes, signed, live)}
                        self.losses.append(result)
                        if complete:
                            winners.append(result)
        if winners:
            chosen = min(winners, key=panel_key)
            self.decision = {"phase": "use", **{key: chosen[key] for key in MARK_FIELDS}}
        return self.decision

    def _paid_proof(self, before, after, axes, signed, live):
        n, result, originals = engine.source.width(after), {}, {}
        for role in self.roles:
            cut = self.cuts[role]
            arm = live.get(role)
            raw_before, raw_after = without(before, cut), without(after, cut)
            if cut not in originals:
                originals[cut] = {word: {label: {hex(u): hex(value) for u, value in engine.original_models(laws, axes, word, n).items()}
                                         for label, laws in (("before", raw_before), ("after", raw_after))} for word in signed}
            raw_originals = originals[cut]
            if arm is None:
                result[role] = {"reached_after": False, "raw_originals_by_sign": raw_originals}
                continue
            projection = third.transfer.layout_proof(arm, after, raw_after)
            route = self.neutral.get(role, role)
            if route in self.routes:
                require(all(raw_originals[word]["after"].keys() == item["restorations"][route]["originals"].keys()
                            for word, item in signed.items()), "A matched paid comparison changed one signed original cohort")
            sibling_models = ({word: {row["original_input"]: row["after_sibling"] for row in item["intact_siblings"]["rows"]
                                      if row["after_sibling"] is not None} for word, item in signed.items()}
                              if not cut else {})
            lifted, siblings = {}, {}
            for word, distribution in raw_originals.items():
                lifted[word], siblings[word] = {}, {}
                for original, value in distribution["after"].items():
                    complete = arm.lift(int(value, 16))
                    require(third.transfer.deep.law_holds(complete, arm.stage), "A signed literal witness has no issued lift in its paid role")
                    lifted[word][original] = hex(complete)
                for original, value in sibling_models.get(word, {}).items():
                    complete = arm.lift(int(value, 16))
                    require(third.transfer.deep.law_holds(complete, arm.stage), "An intact sibling has no issued paid lift")
                    siblings[word][original] = hex(complete)
            result[role] = {"reached_after": True, "real_projection": projection, "raw_originals_by_sign": raw_originals,
                            "paid_witnesses": lifted, "intact_siblings": siblings}
        return result

    def prepare_next(self, verified_mark):
        """Freeze the deterministic comparisons of the first independently verified actual mark."""
        require(self.decision is not None and mark_key(verified_mark) == mark_key(self.decision)
                and all(arm.first_failure is None for arm in self.arms.values()), "Enrollment cannot switch actual mark or admit a failed arm")
        if self.rung == "replace_youngest":
            return {"passes": True, "status": "registered_final_rung_reached", "enrollment": None, "origin": None}
        chosen = next(row for row in self.losses if row["complete"] and mark_key(row) == mark_key(verified_mark))
        before = self.stage[:-1]
        source = SimpleNamespace(stage=before, width=engine.source.width(before), pairs=prior.held(before),
                                 Q=tuple(self.origin["root_Q"]), cuts=self.origin["context_role"])
        prep = prior.local_fork(source, tuple(chosen["knot"]), tuple(chosen["payer"]), chosen, self.book, full=True)
        enrollment = {"birth": self.age, "mark": self.decision, "preparation": prep}
        if not prep["passes"]:
            return {"passes": False, "status": "actual_mark_cannot_enroll", "enrollment": enrollment, "origin": None}
        roles = {"bare_R": f"bare_{self.age}", "fresh_true": f"fresh_true_{self.age}", "fresh_null": f"fresh_null_{self.age}"}
        new_bare = roles["bare_R"]
        cut = (len(self.stage) - 1,)
        cuts = {**self.cuts, new_bare: cut, roles["fresh_true"]: (), roles["fresh_null"]: cut}
        layouts = {name: arm.export() for name, arm in self.arms.items()} | {roles[name]: lay for name, lay in prep["layouts"].items()}
        routes = {new_bare: {"axes": chosen["axes"], "holder": chosen["holder"], "birth": self.age}, **self.routes}
        alignment = {word: {new_bare: word, **self.alignment[detail["source_word"]]} for word, detail in chosen["signed"].items()}
        origin = {**self.origin, "birth": self.age, "phase": RUNGS[self.grown_count + 1], "stage": self.stage,
                  "stage_sha256": sat.stamp(self.stage), "births": self.births, "events": tuple(self.events), "mark": self.decision,
                  "axes": chosen["axes"], "words": chosen["words"], "youngest": chosen["holder"], "routes": routes,
                  "alignment": alignment, "neutral_roles": {**self.neutral, roles["fresh_null"]: new_bare},
                  "cuts": cuts, "layouts": layouts, "local_preparation": prep}
        return {"passes": True, "status": "new_scientific_source_enrolled", "enrollment": enrollment, "origin": origin}

    def receipts(self):
        return {"start": self.start, "end": self.age, "rung": self.rung, "stage_sha256": sat.stamp(self.stage),
                "initial": self.initial, "required_roles": self.roles, "cuts": self.cuts, "routes": self.routes,
                "alignment": self.alignment, "steps": self.steps, "losses": self.losses, "decision": self.decision,
                "first_failures": {role: arm.first_failure for role, arm in self.arms.items()},
                "first_paid_failure": self.first_paid_failure, "first_lost_slot": self.first_lost_slot,
                "ancestry_payment_exception": self.origin["ancestry_payment_exception"], "past_all_exact": self.origin["past_all_exact"],
                "whole_stage_certificates": self.book.proofs}
