"""Rebuild both J readers from the actual physical chronology and independent gates."""

from copy import deepcopy

from inputs400 import digest, equal, require
from menu400 import (alignment, cohort, compatible_source_support, exact_form, matched_local,
                     pane, payers_of, reconstructed_menu, stage_minus, width)
from payment381 import Ancestry, Paid, audit_layout, old
from relations370 import Project, held, mask, obeys, word
from source381 import first_M
from transfer381 import ORIGINALS, reverse_at


def choose(rows):
    return min(rows, key=pane) if rows else None


def rank_word(phase, age, law, after, payer, third, row):
    if row is None:
        return None
    mark = {"phase": phase, "birth": age, "knot": law, "payer": payer,
            **{k: row[k] for k in ("holder", "holder_birth", "slot", "axes", "words")}}
    return mark | {"third": third, "stage_sha256": digest(after)} if phase == "R" else mark


def shadows_in(ancestry, demand):
    if demand is None:
        return ancestry.references.copy()
    choices = ancestry.shadows[demand]
    if not choices:
        return {name: value for name, value in ancestry.references.items() if name != "omit_D"}
    return ancestry.references | {"requested_intact": choices["intact"], "omit_D": choices["omit_D"]}


def failed(arms):
    return {name: comparison.failure["birth"] for name, comparison in arms.items() if comparison.failure}


def offer_arms(stage, arms, law, payer, age):
    mapped = {"physical": Paid(old.Arm(stage, stage, width(stage), 0, ())), **arms}
    post = {name: arm.clone() for name, arm in mapped.items()}
    checks = {name: item.append(age, law, payer, force_drawn=True) for name, item in post.items()}
    return checks, post


def checked_layouts(stage, arms, cuts):
    audits = {}
    for name, comparison in arms.items():
        require(comparison.failure is None and comparison.arm.bare == stage_minus(stage, cuts.get(name, ())),
                f"The real projection of {name} changes the declared literal roster")
        audits[name] = audit_layout(comparison.arm)
    return audits


def lifted(arm, real, axes, sign, n):
    state = arm.lift(real)
    require(word(state, arm.names(tuple(range(n)))) == word(real, tuple(range(n)))
            and word(state, arm.names(axes)) == sign and obeys(state, tuple(map(mask, arm.paid))),
            "A proved real word fails its corresponding paid lift")
    return hex(state)


def complete_controls(before, after, row, incoming, cuts, spec):
    """Count every original assignment and verify the lift of its signed witness."""
    axes, width_now, n = row["axes"], width(after), row["slot"]
    omits = tuple(spec["relations"]) if "moving" in spec else ("omit_D", "omit_J", "bare_R", "fresh_null")
    out = {}
    with Project(after) as intact:
        for sign in row["words"]:
            antecedent = cohort(before, axes, sign)
            h_reversed = reverse_at(sign, n)
            siblings = {}
            for u in antecedent:
                model = intact.obtain(axes, h_reversed, held(ORIGINALS, word(u, ORIGINALS)))
                require(model is not None, "The selected mark loses an intact sibling on a complete original assignment")
                siblings[hex(u)] = {role: lifted(incoming[role].arm, model, axes, h_reversed, width_now)
                                    for role in ("physical", "intact", "fresh_true")}
            restored = {}
            for role in omits:
                literal = stage_minus(after, cuts[role])
                models = cohort(literal, axes, sign)
                require(models, "A selected signed paid outcome lost one of its literal omissions")
                restored[role] = {hex(u): lifted(incoming[role].arm, state, axes, sign, width_now) for u, state in models.items()}
            require(restored["bare_R"].keys() == restored["fresh_null"].keys(),
                    "The omission and matched neutral have different complete possible original assignments")
            out[sign] = {"before_originals": len(antecedent), "complete_original_siblings": len(siblings),
                         "restored_originals": {k: len(v) for k, v in restored.items()},
                         "sibling_paid_witnesses": siblings, "restored_paid_witnesses": restored,
                         "signed_requirement": row["signed"][sign]}
    return out


class SourceReplay:
    def __init__(self, base, births, payers, *, complete_controls=False):
        self.base, self.births, self.payers = base, births, payers
        self.complete_controls = complete_controls
        self.initial, self.roots, self.M_proof = first_M(base, births, payers)
        require(self.initial is not None, "The archive used to initialize formation must end at an eligible M")
        initial = self.initial
        self.stage, self.age = base + births, len(births)
        self.born, self.mark, self.source, self.steps = {}, None, None, []
        q, q_words = initial["axes"], initial["forbidden"]
        self.spec = {"axes": q, "words": tuple(q_words), "slots": range(4),
                     "relations": {"omit_D": q, "omit_J": q},
                     "alignment": {word: {"omit_D": word, "omit_J": word} for word in q_words}}
        self.M = {"phase": "M", "birth": self.age, "knot": births[-1], "stage_sha256": digest(self.stage),
                  "Q": q, "Q_words": q_words, "D_index": initial["lower_index"],
                  "J": initial["prior_introduction"]["birth"], "g": initial["prior_introduction"]["holder"]}
        n = len(base)
        self.cuts = {"intact": (), "physical": (), "omit_M": (n + self.M["birth"] - 1,),
                     "omit_D": (self.M["D_index"],), "omit_J": (n + self.M["J"] - 1,)}
        self.ancestry = Ancestry(base, births, initial, self.roots)
        self.protected = set(q) | {v for role in ("omit_D", "omit_J", "omit_M") for v in self.stage[self.cuts[role][0]]}

    def cut_rosters(self):
        return {name: stage_minus(self.stage, self.cuts[name]) for name in self.spec["relations"]}

    def route(self, payer):
        if self.ancestry.request is not None:
            return self.ancestry.request["pair"]
        return None if payer in payers_of(self.ancestry.literal_D) else payer

    def closed(self, omitted):
        relevant = ("intact", "omit_M", "omit_J")
        fixed = failed({name: self.ancestry.references[name] for name in relevant})
        frozen = self.ancestry.request
        if frozen is not None:
            pair = frozen["pair"]
            if self.ancestry.shadows[pair]:
                fixed.update(failed(shadows_in(self.ancestry, pair)))
            else:
                fixed["unprepared_first_requested_pair"] = frozen["birth"]
        closed_signs = compatible_source_support(omitted, self.spec)
        return {"past_unpayable_roles": fixed, "closed_literal_signs": closed_signs} if fixed or closed_signs else None

    def policy(self, law, payer, candidates):
        demand = self.route(payer)
        if demand is not None and not self.ancestry.shadows[demand]:
            return [], {"first_request_not_prepared": demand}
        incoming = shadows_in(self.ancestry, demand)
        if stops := failed(incoming):
            return [], {"past_unpayable_roles": stops}
        checks, _ = offer_arms(self.stage, incoming, law, payer, self.age + 1)
        if refused := {name: row["reason"] for name, row in checks.items() if not row["passes"]}:
            return [], {"new_offer_unpaid": refused}
        qualified = []
        for row in candidates:
            fork, _ = matched_local(self.stage, law, payer, row, self.protected)
            if fork:
                qualified.append(row | {"D_route": demand, "anchors": fork["anchors"], "anchor_rank": fork["rank"]})
        return sorted(qualified, key=pane), None if qualified else {"all_local_anchors_refused": True}

    def menu(self):
        omitted = self.cut_rosters()
        return reconstructed_menu(self.stage, self.born, self.spec, omitted, self.policy, closed=self.closed(omitted))

    def advance(self, law, payer, third):
        require(not self.mark, "Formation continued after choosing the earliest eligible source")
        stage, age = self.stage, self.age + 1
        after = stage + (law,)
        omitted = self.cut_rosters()
        fresh = width(stage)
        _, forms = exact_form(stage, law, self.born, self.spec, omitted) if max(law) < fresh else (0, [])
        direct = [row for row in forms if row["qualifies_literally"]]
        passed, failure = self.policy(law, payer, direct) if direct else ([], None)
        chosen = choose(passed)
        route = self.route(payer)
        if chosen:
            checks, post = offer_arms(stage, shadows_in(self.ancestry, route), law, payer, age)
            require(all(r["passes"] for r in checks.values()), "The actual selected R cannot pay its own spelling")
            preparation, local = matched_local(stage, law, payer, chosen, self.protected)
            require(preparation is not None and local is not None, "The chosen source offers no matching local arms")
        kept = self.ancestry.retain(age, law, payer)
        self.stage, self.age = after, age
        self.births += (law,)
        self.payers += (payer,)
        if max(law) == fresh:
            self.born[fresh] = age
        require((self.ancestry.request["pair"] if self.ancestry.request else None) == route,
                "A hypothetical spelling mutated or preselected the actual D demand")
        mark = self.mark = rank_word("R", age, law, after, payer, third, chosen)
        self.steps.append({"birth": age, "knot": law, "payer": payer, "D_route": route,
                           "failure": failure, "exact": len(forms), "eligible_panels": tuple(map(pane, passed)),
                           "ancestral_payment": {role: {"passed": k["passes"], "actual": k.get("drew_actual")}
                                                 for role, k in kept["selected_comparisons"].items()}})
        if mark:
            for role, arm in shadows_in(self.ancestry, route).items():
                require(arm.arm.paid == post[role].arm.paid, "The actual funding order differs from its counterfactual menu")
            cuts = self.cuts | {"bare_R": (len(after) - 1,), "fresh_true": (), "fresh_null": (len(after) - 1,)}
            incoming = post | local
            layouts = checked_layouts(after, incoming, cuts)
            self.source = {"mark": mark, "stage": after, "cuts": cuts, "arms": incoming, "layouts": layouts,
                           "Q": self.spec["axes"], "Q_words": self.spec["words"], "D_route": route,
                           "preparation": preparation, "signed": chosen["signed"],
                           "first_D_request": self.ancestry.request,
                           "pre_R_aliases": [{"birth": s["birth"], "payer": s["payer"],
                                             "roles": sorted(k for k, r in s["ancestral_payment"].items() if r["passed"] and not r["actual"])}
                                            for s in self.steps if any(r["passed"] and not r["actual"] for r in s["ancestral_payment"].values())]}
            if self.complete_controls:
                self.source["complete_original_paid_controls"] = complete_controls(stage, after, chosen, incoming, cuts, self.spec)
        return mark, passed

    def sensitivity(self):
        """Replay the same fixed source and demand choices from their earliest retained write with exact payers."""
        require(self.mark, "An exact-payer sensitivity requires an already drawn R")
        selected = self.source["D_route"]
        m = self.M["birth"]
        bare = Ancestry(self.base, self.births[:m], self.initial, self.roots)
        arms = shadows_in(bare, selected)
        lower = self.roots["baseline"]["lower_chronology"]
        earlier = [{"birth": x["birth"], "drawn": x["drawn"], "used": x["actual_cut_payer"]}
                   for x in lower["old_draws"] if x["actual_cut_payer"] != x["drawn"]]
        used_at_m = lower["M_payer_in_both_genuine_comparisons"]
        if used_at_m != self.payers[m - 1]:
            earlier.append({"birth": m, "drawn": self.payers[m - 1], "used": used_at_m})
        rows = {}
        for age, (law, payer) in enumerate(zip(self.births[m:], self.payers[m:], strict=True), m + 1):
            rows[age] = {name: arm.append(age, law, payer, force_drawn=True) for name, arm in arms.items()}
        return {"earlier_selected": self.source["pre_R_aliases"], "post_M_first_exact_payer_failures": failed(arms),
                "at_or_before_M_required_aliases": earlier, "pre_R_ends_at": self.age,
                "all_exact_payers": not earlier and not failed(arms),
                "post_M_steps": rows, "fixed_before_R_cuts": self.cuts}


class ReceivingReplay:
    def __init__(self, source):
        self.stage, self.age = source["stage"], source["mark"]["birth"]
        self.cuts, self.born, self.mark, self.steps = source["cuts"], {}, None, []
        self._checks = {}
        self.arms = {name: value.clone() for name, value in source["arms"].items()}
        r, words = source["mark"]["axes"], source["mark"]["words"]
        q, older = source["Q"], source["Q_words"]
        self.spec = {"axes": r, "words": words, "slots": tuple(i for i, v in enumerate(r) if v < 27),
                     "moving": source["mark"]["holder"], "relations": {"omit_D": q, "omit_J": q, "bare_R": r, "fresh_null": r}}
        self.spec["alignment"] = {w: {role: w if axes == r else alignment({"axes": q, "words": older}, r, w)
                                     for role, axes in self.spec["relations"].items()} for w in words}
        require(len(self.spec["slots"]) == 3 and all(s for value in self.spec["alignment"].values() for s in value.values()),
                "The selected source lacks a unique signed orientation or 3 eligible originals")
        self.initial_layouts = checked_layouts(self.stage, self.arms, self.cuts)
        self.complete_original_paid_controls = None

    def cut_rosters(self):
        return {name: stage_minus(self.stage, self.cuts[name]) for name in self.spec["relations"]}

    def closed(self, omitted):
        exact_failures = failed(self.arms)
        if exact_failures:
            return {"past_unpayable_roles": exact_failures}
        signs = compatible_source_support(omitted, self.spec)
        return {"closed_literal_signs": signs} if signs else None

    def policy(self, law, payer, candidates):
        if stops := failed(self.arms):
            return [], {"past_unpayable_roles": stops}
        if (law, payer) not in self._checks:
            self._checks[law, payer] = offer_arms(self.stage, self.arms, law, payer, self.age + 1)
        checks, _ = self._checks[law, payer]
        if refused := {name: row["reason"] for name, row in checks.items() if not row["passes"]}:
            return [], {"new_offer_unpaid": refused}
        return sorted(candidates, key=pane), None

    def menu(self):
        omitted = self.cut_rosters()
        return reconstructed_menu(self.stage, self.born, self.spec, omitted, self.policy, closed=self.closed(omitted))

    def advance(self, law, payer, third):
        require(not self.mark, "Receiving continued after choosing the earliest qualifying reuse")
        before, age = self.stage, self.age + 1
        after, fresh = before + (law,), width(before)
        _, forms = exact_form(before, law, self.born, self.spec, self.cut_rosters()) if max(law) < fresh else (0, [])
        if (law, payer) not in self._checks:
            self._checks[law, payer] = offer_arms(before, self.arms, law, payer, age)
        checks, self.arms = self._checks[law, payer]
        self._checks.clear()
        require(checks["physical"]["passes"], "The registered observed receiver did not actually accept its draw")
        stopped = failed(self.arms)
        passed = [row for row in forms if row["qualifies_literally"]] if not stopped else []
        chosen = choose(passed)
        self.stage, self.age = after, age
        if max(law) == fresh:
            self.born[fresh] = age
        self.mark = rank_word("use", age, law, after, payer, third, chosen)
        self.steps.append({"birth": age, "knot": law, "payer": payer, "passed": {label: row["passes"] for label, row in checks.items()},
                           "first_failures": stopped, "independent_complete_signed_panels": forms,
                           "selected": self.mark})
        if chosen:
            self.final_layouts = checked_layouts(after, self.arms, self.cuts)
            self.complete_original_paid_controls = complete_controls(before, after, chosen, self.arms, self.cuts, self.spec)
        return self.mark, passed
