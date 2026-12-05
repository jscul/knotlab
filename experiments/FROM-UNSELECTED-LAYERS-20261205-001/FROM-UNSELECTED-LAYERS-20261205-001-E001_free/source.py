"""Enroll one chronological Q, first repeat, and fully paid intermediate reading."""

from collections import Counter
from contextlib import ExitStack
from copy import deepcopy
from functools import cache
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PAIRED = "PAIRED-SOURCE-GROWTH-20261205-001"
REQUEST = "REQUEST-AND-FURTHER-USE-20261205-001"
M_CAP, K_CAP, N_CAP = 64, 64, 96
ANCESTRY = ("intact", "omit_M", "omit_K", "omit_M_K", "omit_J", "omit_D")
STRICT_CUTS = ("omit_M_K", "omit_D", "omit_J")
PAIRED_NAMES = {"intact": "keep_M_K", "omit_M": "omit_M", "omit_K": "omit_K", "omit_M_K": "omit_M_K",
                "omit_D": "omit_D", "omit_J": "omit_J"}


def load(name, path):
    spec = spec_from_file_location(name, ROOT / path)
    result = module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


paired = load("b381_pair", f"experiments/{PAIRED}/{PAIRED}-E001_free/paired.py")
request = load("b381_request", f"experiments/{REQUEST}/{REQUEST}-E001_two_tests/request.py")
actual, read, old_gates, require = paired.actual, paired.read, paired.paid, paired.require
Arm = request.Arm
ORIGINAL_WIDTH = len(read.ORIGINALS)


@cache
def transfer_adapter():
    return load("b381_local_and_continuation", HERE.relative_to(ROOT) / "transfer.py")


def width(stage):
    return max(map(max, stage)) + 1


def validate_accepted(before, knot, stage, offer, age):
    pair = tuple(offer["held_pair"])
    donors = [i for i, law in enumerate(before) if set(pair) < set(law)]
    require(tuple(offer["knot"]) == knot == tuple(sorted((*pair, offer["third"])))
            and len(set(knot)) == 3 and knot not in before and max(knot) <= width(before)
            and offer.get("absolute_birth", offer.get("birth")) == age and offer["verdict"] == "accepted"
            and donors and donors == list(offer["payer_roster_indices"])
            and stage == before + (knot,) and read.stamp(stage) == offer["stage_sha256"],
            "The source reader received a different accepted draw or whole stage")
    return pair


def request_shadows(comparison):
    core = comparison.base
    real_width = core.ctx.width
    bare_D, paid_D = core.raw["omit_starting"], core.initial_paid["omit_starting"]

    def real_pairs(stage):
        return {pair for pair in request.paid.supplement.paid_pairs(stage) if pair[-1] < real_width}

    require(real_pairs(bare_D) == real_pairs(paid_D),
            "The original lower control's private writes change its real paying pairs")
    prepared = request.prepare_pairs(comparison)
    prepared["baseline_lower_real_pairs_match_literal"] = True
    prepared["status"] = "per_pair_source_dispositions" if prepared["dispositions"] else "no_missing_pair_at_M"
    shadows = {}
    for row in prepared["dispositions"]:
        pair = tuple(row["pair"])
        shadows[pair] = {}
        if row["passes"]:
            shadows[pair] = {label: request.baseline_arm(label, row["rosters"][initial], prepared["context"], row["selection"])
                             for label, initial in (("requested_intact", "actual"), ("omit_D", "omit_starting"))}
    return prepared, shadows


def phase_marker(phase, birth, knot, stage, **details):
    return {"phase": phase, "birth": birth, "knot": knot, "stage_sha256": read.stamp(stage), **details}


def raw_signature(stage, axes, words, indices, source):
    q_axes, q_words = tuple(source["quartet"]), tuple(source["old_excluded"])
    blockers = [[-lit for lit in read.literals(q_axes, word)] for word in q_words]
    present = (1 << width(stage)) - 1
    cuts = {}
    for label, omitted in indices.items():
        if not omitted:
            continue
        raw = paired.erased(stage, omitted)
        modes = {}
        for key, options in (("open", ()), ("Q_only", blockers)):
            with ExitStack() as stack:
                solver = read.Projection(stack, raw, present, options)
                table = solver.table(axes)
            witnesses = {}
            for word in words:
                state = table[int(word, 2)]
                if state is None:
                    continue
                broken = [stage[i] for i in omitted if not paired.deep.law_holds(state, (stage[i],))]
                require(broken and paired.deep.law_holds(state, raw) and read.bits(state, axes) == word,
                        "A returned target sign fails its literal deletion")
                witnesses[word] = {"state": hex(state), "input": hex(state & read.ORIGINAL_MASK),
                                   "Q_word": read.bits(state, q_axes), "violates": broken}
            require(len(witnesses) in (0, 2), "A cut does not preserve signed complement symmetry")
            modes[key] = {"mask": read.table_mask(table), "signed": witnesses}
        returned = len(modes["open"]["signed"]) == len(words)
        cuts[label] = {"modes": modes, "restores": returned, "only_Q": returned and not modes["Q_only"]["signed"]}
    singles_absent = all(not cuts[name]["restores"] for name in ("omit_M", "omit_K"))
    strict = singles_absent and all(cuts[name]["only_Q"] for name in STRICT_CUTS)
    return {"cuts": cuts, "singles_absent": singles_absent, "raw_ancestral": strict}


def original_restorations(stage, axes, word, declared_width):
    """Use every declared original, even one left unwritten by the deletion."""
    states = []
    with ExitStack() as stack:
        solver = read.Projection(stack, stage, (1 << declared_width) - 1)
        while (witness := solver.read(axes, word)) is not None:
            state = witness & read.ORIGINAL_MASK
            states.append(state)
            block = [-lit for lit in read.literals(read.ORIGINALS, read.bits(state, read.ORIGINALS))]
            solver.sat.add_clause(block)
    require(len(set(states)) == len(states), "A restoration repeats its complete original input")
    return list(map(hex, sorted(states)))


def paid_projection(stage, axes, words, indices, arms, source, raw_signature):
    """Check exact whole-state identity and both signed target projections in every paid arm."""
    q_axes, q_words = tuple(source["quartet"]), tuple(source["old_excluded"])
    n = width(stage)
    proofs = {}
    for name, arm in arms.items():
        omitted = indices[name]
        raw = paired.erased(stage, omitted)
        proof = transfer_adapter().layout_proof(arm, stage, raw)
        panels = {}
        for label, restrictions in (("open", ()), ("Q_only", q_words)):
            real_q = [[-lit for lit in read.literals(q_axes, word)] for word in restrictions]
            paid_q = [[-lit for lit in read.literals(arm.names(q_axes), word)] for word in restrictions]
            with ExitStack() as stack:
                native = read.Projection(stack, raw, (1 << n) - 1, real_q)
                comparator = read.Projection(stack, arm.stage, (1 << (n + len(arm.private_bits))) - 1, paid_q)
                values = native.table(axes)
                paid_values = comparator.table(arm.names(axes))
                q_before = native.table(q_axes)
                q_after = comparator.table(arm.names(q_axes))
            require(read.table_mask(values) == read.table_mask(paid_values)
                    and read.table_mask(q_before) == read.table_mask(q_after), "The paid target or Q table differs from its erasure")
            if omitted:
                require(read.table_mask(values) == raw_signature["cuts"][name]["modes"][label]["mask"],
                        "The current payment proof uses a different raw omission")
            witnesses = {}
            for word in words:
                state = values[int(word, 2)]
                if state is None:
                    continue
                lift = arm.lift(state)
                require(read.bits(lift, arm.names(range(n))) == read.bits(state, range(n))
                        and read.bits(lift, arm.names(axes)) == word and paired.deep.law_holds(lift, arm.stage),
                        "A full signed raw restoration fails its paid lift")
                witnesses[word] = {"real": hex(state), "paid": hex(lift), "original": hex(state & read.ORIGINAL_MASK),
                                   "Q_word": read.bits(state, q_axes)}
            panels[label] = {"target_mask": read.table_mask(values), "Q_mask": read.table_mask(q_before), "signed": witnesses}
        proofs[name] = {"layout_sha256": read.stamp(arm.stage), "whole_state_projection": proof, "tables": panels}
    return proofs


class Source:
    """Consume the actual chronology. No candidate, cut, or private control can propose a knot."""

    def __init__(self, base, prepare_local=None):
        self.base = read.laws_of(base)
        self.stage, self.births, self.events = self.base, [], []
        self.reader = read.Reader(self.base)
        self.prepare_local = prepare_local
        self.M = self.K = self.N = None
        self.counts = Counter()
        self.source_attempts, self.prefixes, self.intermediate_attempts, self.requests = [], [], [], []
        self.request_seen = self.prepared = self.shadows = self.switches = None
        self.source = self.founder = self.comparison = self.introducing = None
        self.K_readings, self.first_Q_closures = None, {}
        self.terminal_reason = self._origin = None

    @property
    def phase(self):
        if self.N:
            return "enrolled"
        if self.K:
            return "N"
        return "K" if self.M else "M"

    @classmethod
    def replay(cls, base, births, events, prepare_local=None):
        result = cls(base, prepare_local=prepare_local)
        stage = result.stage
        for age, (law, offer) in enumerate(zip(births, events, strict=True), 1):
            stage += (tuple(law),)
            result.observe(age, law, stage, offer=offer)
        return result

    def observe(self, age, knot, stage, *, offer):
        require(age == len(self.births) + 1 and self.terminal_reason is None, "Enrollment exceeded its physical clock or stop")
        before, knot, stage = self.stage, tuple(knot), read.laws_of(stage)
        pair = validate_accepted(before, knot, stage, offer, age)
        self.stage = stage
        self.births.append(knot)
        self.events.append(deepcopy(offer))
        if self.M is None:
            return self._find_M(age, knot, stage, offer)
        self._advance_ancestry(age, knot, pair, before, offer)
        if self.K is None:
            if self.switches.first_repeat:
                first = self.switches.first_repeat
                self.K = phase_marker("K", age, knot, stage, payer=pair)
                require(first["birth"] == age and first["knot"] == knot, "First K depends on a later reading")
                self.K_readings = {phase: {name: self._Q_panel(roster, snapshot["width"])
                                          for name, roster in snapshot["raw"].items()}
                                   for phase, snapshot in (("before", self.switches.before), ("after", self.switches.after))}
                return self.K
            if age == self.M["birth"] + K_CAP:
                self.terminal_reason = "no_K_at_cap"
            return None
        found = self._find_N(age, knot, pair, before, offer)
        if found is None and age == self.K["birth"] + N_CAP:
            self.terminal_reason = "no_N_at_cap"
        return found

    def _find_M(self, age, knot, stage, offer):
        candidates = self.reader.source_candidates(age, knot, stage, offer=offer)
        ordered = sorted(candidates, key=lambda row: (tuple(row["quartet"]), row["word"], row["starting_index"]))
        self.counts["M_candidates"] += len(ordered)
        for row in ordered:
            founders = sorted(actual.formation(self.base, self.births, row, self.events), key=lambda f: f["g"])
            trial = {"birth": age, "Q": row["quartet"], "Q_words": row["old_excluded"], "D_index": row["starting_index"],
                     "founders": [], "status": "no_earlier_grown_operand" if not founders else "J_raw_restore_failed"}
            self.source_attempts.append(trial)
            if not any(founder["raw_passes"] for founder in founders):
                continue
            comparison = actual.parent_module("paid").Paid(self.base, self.births, row, self.events)
            baseline = comparison.prepare(False)
            trial.update(baseline_status=baseline["status"], status=baseline["status"])
            if not baseline["passes"]:
                continue
            for founder in founders:
                candidate = {"birth": founder["founder_birth"], "name": founder["g"], "raw_passes": founder["raw_passes"]}
                trial["founders"].append(candidate)
                if not founder["raw_passes"]:
                    continue
                introducing = actual.Actual(self.base, self.births, row, self.events, founder)
                lock = introducing.lock()
                candidate.update(status=lock["status"], first_failure=lock.get("first_failure"))
                if not lock["passes"]:
                    continue
                self.reader.select_source(row)
                self.source, self.founder = row, founder
                self.comparison, self.introducing = comparison, introducing
                self.switches = paired.Paired(self.base, self.births, row, comparison, introducing)
                self.prepared, self.shadows = request_shadows(comparison)
                trial["status"] = "enrolled_M"
                self.M = phase_marker("M", age, knot, stage, Q=tuple(row["quartet"]), Q_words=tuple(row["old_excluded"]),
                                      D_index=row["starting_index"], J=founder["founder_birth"], g=founder["g"])
                return self.M
            trial["status"] = "J_paid_restore_failed"
        if age == M_CAP:
            self.reader.close()
            self.terminal_reason = "no_M_at_cap"
        return None

    def _advance_ancestry(self, age, knot, pair, before, offer):
        md = self.comparison.advance(knot, offer)["baseline"]
        j = self.introducing.advance(knot, offer)
        marker = self.switches.advance(age, knot, offer, md, j)
        if self.request_seen is None:
            raw = paired.erased(before, (self.source["starting_index"],))
            pay = old_gates.funding(raw, knot, width(before), pair)
            pairs = {tuple(row["held_pair"]) for row in pay["aliases"]}
            record = {"birth": age, "knot": knot, "payer": pair, "held_in_plain_D": pair in pairs, "aliases": pay["aliases"],
                      "some_alias_available": bool(pairs), "stage_sha256": read.stamp(self.stage)}
            self.requests.append(record)
            if pair not in pairs:
                require(pair in self.shadows, "The first unsupported actual pair was not source-precomputed")
                self.request_seen = record
        targets = self.shadows.items() if self.request_seen is None else ((self.request_seen["payer"], self.shadows[self.request_seen["payer"]]),)
        for _, arms in targets:
            for arm in arms.values():
                locked_here = bool(self.request_seen and self.request_seen["birth"] == age)
                arm.retain(self.comparison.book, age, knot, pair, width(before), require_drawn=locked_here)
        if self.request_seen and self.request_seen["birth"] == age:
            chosen = self.shadows[pair]
            self.request_seen["shadow_at_trigger"] = {label: self._shadow_step(arm, age) for label, arm in chosen.items()}
            self.request_seen["both_shadows_paid_actual"] = bool(chosen) and all(
                step.get("drawn_used", False) for step in self.request_seen["shadow_at_trigger"].values())
            if not chosen:
                self.request_seen["shadow_unavailable"] = "selected_pair_has_no_passing_source_template"
        available = {}
        actual = self.switches.after
        for name in STRICT_CUTS:
            if name not in actual["raw"]:
                continue
            if name == "omit_M_K":
                available[name] = marker["double_Q_both_available"]
            elif name in self.first_Q_closures:
                available[name] = False
            else:
                signs = paired.source_signs(actual["raw"][name], actual["width"],
                                            tuple(self.source["quartet"]), tuple(self.source["old_excluded"]))
                available[name] = all(value is not None for value in signs.values())
            if not available[name] and name not in self.first_Q_closures:
                self.first_Q_closures[name] = {"birth": age, "knot": knot, "payer": pair,
                                              "before_sha256": read.stamp(before), "after_sha256": read.stamp(self.stage)}
        prefix = {"birth": age, "payer": pair, "knot": knot, "double_Q_both_available": marker.get("double_Q_both_available"),
                  "Q_signs_live": available, "first_request": self.request_seen is not None and self.request_seen["birth"] == age}
        if self.K is not None:
            payment, _ = self._at_N_payments(age)
            live = all(available[name] for name in STRICT_CUTS)
            prefix.update(common_actual_payment=payment["passes"], all_restoring_Q_cuts_live=live,
                          common_actual_payment_and_Q_live=payment["passes"] and live)
            self.counts["N_actual_payment_prefixes"] += payment["passes"]
            self.counts["N_Q_live_prefixes"] += live
            self.counts["N_actual_payment_and_Q_live_prefixes"] += payment["passes"] and live
        self.prefixes.append(prefix)

    def _Q_panel(self, roster, names):
        axes = tuple(self.source["quartet"])
        with ExitStack() as stack:
            solver = read.Projection(stack, roster, (1 << names) - 1)
            return paired.Paired._values(solver.table(axes))

    @staticmethod
    def _shadow_step(arm, age):
        latest = arm.steps[-1] if arm.steps else None
        if latest and latest["birth"] == age:
            return latest
        return {"birth": age, "passes": False, "drawn_used": False, "reason": "shadow_stopped_earlier",
                "first_failure": arm.first_failure}

    def _at_N_payments(self, age):
        current = self.switches.steps[-1]["arms"]
        rows = {name: current[paired_name] for name, paired_name in PAIRED_NAMES.items()}
        used = {name: bool(row.get("passes") and row.get("actual_pair_used")) for name, row in rows.items()}
        route = "baseline_lower"
        chosen = None
        if self.request_seen is not None:
            route = "first_request_shadow"
            chosen = self.shadows[self.request_seen["payer"]]
            for name in ("omit_D", "requested_intact"):
                rows[name] = (self._shadow_step(chosen[name], age) if name in chosen else
                              {"birth": age, "passes": False, "reason": "selected_pair_has_no_passing_source_template"})
                used[name] = bool(rows[name].get("passes") and rows[name].get("drawn_used"))
        return {"route": route, "actual_pair_at_endpoint": used, "passes": all(used.values()), "steps": rows}, chosen

    def _paid_layouts(self, shadows, *, before=False):
        context = self.prepared["context"]
        at = (self.switches.before if before else self.switches.after)["paid"]
        require(all(at[key] is not None for name, key in PAIRED_NAMES.items() if name != "omit_D" or shadows is None),
                "An ancestral endpoint was used past its terminal receipt")
        arms = {name: request.baseline_arm(name, at[key], context) for name, key in PAIRED_NAMES.items()
                if name != "omit_J" and (name != "omit_D" or shadows is None)}
        g, payer = self.introducing.g, self.founder["founder_payer"]
        arms["omit_J"] = Arm("omit_J", at["omit_J"], ((g, 1),), ((g, payer[0], 1),))
        if shadows is not None:
            require(all(arm.first_failure is None for arm in shadows.values()), "The selected request arm stopped before its endpoint")
            arms.update({name: Arm(name, arm.before, arm.shifts, arm.private_bits) if before else arm
                         for name, arm in shadows.items()})
        return arms

    def _cuts(self, age_N=None):
        n = len(self.base)
        m_index = n + self.M["birth"] - 1
        k_index = n + self.K["birth"] - 1
        result = {"physical": (), "intact": (), "omit_M": (m_index,), "omit_K": (k_index,),
                  "omit_M_K": (m_index, k_index), "omit_J": (n + self.founder["founder_birth"] - 1,),
                  "requested_intact": (), "omit_D": (self.source["starting_index"],)}
        if age_N is not None:
            omit = (n + age_N - 1,)
            result.update(omit_51=omit, fresh_true=(), fresh_null=omit)
        return result

    def _find_N(self, age, knot, pair, before, offer):
        self.counts["N_births"] += 1
        q = tuple(self.source["quartet"])
        n = width(before)
        holders = [name for name in knot if ORIGINAL_WIDTH <= name < n]
        self.counts["N_direct_panels"] += len(holders) * 4
        if not holders or max(knot) == n:
            return None
        exact_losses = []
        present = (1 << n) - 1
        with ExitStack() as stack:
            old = read.Projection(stack, before, present)
            new = read.Projection(stack, self.stage, present)
            for h in holders:
                for slot in range(4):
                    axes = (*q[:slot], h, *q[slot + 1:])
                    first = old.table(axes)
                    old_mask = read.table_mask(first)
                    if old_mask != read.FULL:
                        continue
                    latter = new.table(axes, prior=first, new_mask=read.law_mask(knot))
                    after_mask = read.table_mask(latter)
                    if after_mask.bit_count() != 14:
                        continue
                    words = tuple(read.listed(old_mask ^ after_mask))
                    shape = read.quartet_shape(after_mask)
                    require(len(words) == 2 and words[1] == words[0].translate(read.FLIP) and shape["is_knot"],
                            "An exact complementary loss fails the canonical finite reading")
                    exact_losses.append((h, slot, words, axes, after_mask, shape))
        winner = None
        for h, slot, words, axes, after_mask, shape in exact_losses:
            cohorts = [read.support_counts(before, self.stage, present, axes, word, slot) for word in words]
            all_survive = all(row["all_supports_survive"] for row in cohorts)
            signature = raw_signature(self.stage, axes, words, self._cuts(), self.source)
            payments, shadows = self._at_N_payments(age)
            row = {"birth": age, "knot": knot, "payer": pair, "holder": h, "slot": slot, "axes": axes, "words": words,
                   "before_mask": read.FULL, "after_mask": after_mask, "canonical": shape,
                   "original_supports": cohorts, "all_survive": all_survive, **signature,
                   "raw_full": all_survive and signature["raw_ancestral"], "payments": payments,
                   "first_failure": None, "passes": False}
            self.counts["N_exact"] += 1
            self.counts["N_all_original_siblings"] += all_survive
            self.counts["N_raw_full"] += row["raw_full"]
            if row["raw_full"]:
                cuts = self._cuts()
                row["restoring_inputs"] = {label: {word: original_restorations(paired.erased(self.stage, cuts[label]), axes, word, n)
                                                  for word in words}
                                            for label in STRICT_CUTS}
            if not all_survive:
                row["first_failure"] = "original_sibling_missing"
            elif not signature["raw_ancestral"]:
                row["first_failure"] = "raw_ancestral_restore_or_reimpose_failed"
            elif not payments["passes"]:
                row["first_failure"] = "ancestral_actual_payment_failed"
            else:
                self.counts["N_ancestral_paid"] += 1
                source = self._new_source(age, knot, pair, offer["third"], h, slot, axes, words)
                arms = self._paid_layouts(shadows)
                row["ancestral_paid_proof"] = paid_projection(self.stage, axes, words, self._cuts(), arms, self.source, signature)
                earlier = self._paid_layouts(shadows, before=True)
                row["prior_ancestral_projection"] = {name: transfer_adapter().layout_proof(arm, before, paired.erased(before, self._cuts()[name]))
                                                       for name, arm in earlier.items()}
                row["intact_signed_lifts"] = {}
                for name in ("intact", "requested_intact"):
                    if name not in arms:
                        continue
                    row["intact_signed_lifts"][name] = self._intact_lifts(cohorts, earlier[name], arms[name])
                local = self._prepare_local(source, offer)
                row["matched_local"] = {key: value for key, value in local.items() if key != "layouts"}
                if not local["passes"]:
                    row["first_failure"] = "no_lawful_matched_null_at_N"
                else:
                    row["passes"] = True
                    self.counts["N_fully_paid"] += 1
                    if winner is None:
                        winner = source, arms, local, row
            self.intermediate_attempts.append(row)
        if winner is not None:
            source, arms, local, row = winner
            layouts = {"physical": Arm("physical", self.stage, (), ()).export(), **{key: arm.export() for key, arm in arms.items()},
                       **local["layouts"]}
            require(set(layouts) >= {"physical", *ANCESTRY, "omit_51", "fresh_true", "fresh_null"},
                    "The chosen source did not supply every future-paid control")
            cuts = {key: value for key, value in self._cuts(age).items() if key in layouts}
            for label, layout in layouts.items():
                arm = Arm(label, layout["roster"], layout["shifts"], layout["private_bits"])
                transfer_adapter().layout_proof(arm, self.stage, paired.erased(self.stage, cuts[label]))
            self.N = phase_marker("N", age, knot, self.stage, holder=source["source_holder"], slot=source["replaced_slot"],
                                  axes=source["R"], words=source["R_words"], payer=pair, lower_route=row["payments"]["route"])
            route = {"kind": row["payments"]["route"], "requested_pair": self.request_seen["payer"] if self.request_seen else None,
                     "trigger_birth": self.request_seen["birth"] if self.request_seen else None}
            source["frozen_D_route"] = route
            self._origin = {"base": self.base, "donor": self.base, "stage": self.stage, "births": tuple(self.births),
                            "events": tuple(self.events), "source": source, "cuts": cuts, "paid_layouts": layouts,
                            "source_stage_sha256": read.stamp(self.stage), "marker": self.N, "frozen_D_route": route}
            self.terminal_reason = "fully_paid_N"
        return self.N

    @staticmethod
    def _intact_lifts(cohorts, earlier, later):
        lifts = {}
        for count in cohorts:
            example = count["example_surviving_original"]
            shown = {}
            for key, arm in (("before_lost", earlier), ("after_sibling", later)):
                real = int(example[key]["actual_state_hex"], 16)
                lifted = arm.lift(real)
                require(paired.deep.law_holds(lifted, arm.stage)
                        and read.bits(real, read.ORIGINALS) == read.bits(lifted, arm.names(read.ORIGINALS)),
                        "A signed intact original sibling failed its exact paid extension")
                shown[key] = {"real": hex(real), "paid": hex(lifted), "original": hex(real & read.ORIGINAL_MASK)}
            lifts[count["word"]] = shown
        return lifts

    def _new_source(self, age, knot, pair, third, holder, slot, axes, words):
        index = self.source["starting_index"]
        return {"birth": age, "R": axes, "R_words": words, "Q": tuple(self.source["quartet"]),
                "Q_words": tuple(self.source["old_excluded"]), "M": self.M["birth"], "K": self.K["birth"],
                "J": self.founder["founder_birth"], "D_index": index, "D": self.base[index], "N": knot,
                "N_payer": pair, "N_third": third, "source_holder": holder, "g": holder, "replaced_slot": slot,
                "stage_sha256": read.stamp(self.stage), "base_count": len(self.base), "width": width(self.stage)}

    def _prepare_local(self, source, offer):
        if self.prepare_local is None:
            self.prepare_local = transfer_adapter().prepare_local
        return self.prepare_local(self.base, tuple(self.births), source, offer)

    def origin(self):
        require(self.N is not None, "There is no fully qualified source for a later continuation")
        return deepcopy(self._origin)

    def make_controls(self):
        """Construct the fixed exact-payer state for the marked future."""
        return transfer_adapter().make_controls(self.origin())

    def receipt(self):
        paid = None if self.switches is None else self.switches.receipts()
        shadows = [] if self.shadows is None else [{"pair": pair, "arms": {label: {
            "first_failure": arm.first_failure, "steps": arm.steps, "last_valid_stage_sha256": read.stamp(arm.stage),
        } for label, arm in controls.items()}} for pair, controls in self.shadows.items()]
        return deepcopy({"phase": self.phase, "M": self.M, "K": self.K, "N": self.N, "terminal_reason": self.terminal_reason,
                         "birth": len(self.births), "stage_sha256": read.stamp(self.stage), "counts": dict(self.counts),
                         "M_attempts": self.source_attempts, "M_prefixes": self.reader.prefixes,
                         "source": self.source, "founder": self.founder, "first_K": self.switches.first_repeat if paid else None,
                         "K_source_readings": self.K_readings, "first_Q_closures": self.first_Q_closures,
                         "prepared_pairs": self.prepared, "first_D_request": self.request_seen, "request_search": self.requests,
                         "shadow_chronologies": shadows, "prefixes": self.prefixes, "N_attempts": self.intermediate_attempts,
                         "ancestral_chronology": paid, "origin": self._origin})
