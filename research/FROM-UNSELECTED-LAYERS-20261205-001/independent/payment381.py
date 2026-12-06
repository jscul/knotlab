"""Independent payment clocks for the old cuts and the matched fresh pair."""

from dataclasses import dataclass
from itertools import combinations, product
import sys

from records381 import ROOT
from actual_comparison import taken_step
from chronology370 import names, native_pairs
from paid370 import gate
from paid_paths import restrict
from relations370 import Project, blocked, digest, mask, obeys, require, word

PRIOR = ROOT / "research/PAIRED-SOURCE-GROWTH-20261205-001/payment_audit"
sys.path.insert(0, str(PRIOR))
try:
    from audit374 import audit as old
finally:
    sys.path.pop(0)


@dataclass
class Paid:
    arm: object
    failure: dict | None = None

    def choices(self, law):
        offered = self.arm.names(law)
        return sorted(set(combinations(offered, 2)) & native_pairs(self.arm.paid))

    def append(self, age, law, drawn, *, force_drawn=False, reference=None):
        if self.failure:
            return {"birth": age, "already_refused": self.failure["birth"], "passes": False}
        proposal, preferred = self.arm.names(law), self.arm.names(drawn)
        options = self.choices(law)
        chosen = reference if reference is not None else preferred
        if reference is None and not force_drawn and preferred not in options and options:
            chosen = options[0]
        step = taken_step(self.arm.paid, proposal, chosen)
        step.update(birth=age, drawn=drawn, law=law, mapped_drawn=preferred, all_choices=options,
                    drew_actual=step["passes"] and chosen == preferred)
        if step["passes"]:
            self.arm = self.arm.append(law)
        else:
            self.failure = step
        return step

    def clone(self):
        return Paid(self.arm, self.failure)


def audit_layout(arm):
    private = {p for p, _, _ in arm.private_bits}
    real_word = {v for k in arm.bare for v in k}
    forward = dict(zip(sorted(real_word), arm.names(sorted(real_word)), strict=True))
    inverse = {v: k for k, v in forward.items()}
    translated = [arm.names(law) for law in arm.bare]
    exotic = [law for law in arm.paid if private.intersection(law)]
    require(sorted(k for k in arm.paid if not private.intersection(k)) == sorted(translated),
            "A paid arm changes an unremoved real law")
    footprint = sorted({inverse[x] for k in exotic for x in k if x not in private} | {v for _, v, _ in arm.private_bits})
    for signs in product((0, 1), repeat=len(footprint)):
        w = sum(t << v for v, t in zip(footprint, signs, strict=True))
        y = arm.lift(w)
        require(restrict(y, arm.pivot, arm.offset) == w and obeys(y, tuple(map(mask, exotic))),
                "The prescribed private bits do not extend an arbitrary real assignment")
    return {"complete_lift_rows": 1 << len(footprint), "extra_private_laws": exotic, "roster_sha256": digest(arm.paid)}


class Ancestry:
    """Pay the actual sequence with all prefix-locked references and D alternatives."""

    def __init__(self, base, at_m, source, roots):
        self.base, self.m = base, len(at_m)
        self.source, self.k = source, None
        native = old.baseline_arms(roots["baseline"])
        self.references = {"intact": Paid(native["actual"]), "omit_M": Paid(native["omit_M"]), "omit_D": Paid(native["omit_starting"])}
        j = roots["J"]
        self.references["omit_J"] = Paid(old.Arm(j["bare_J_omission_roster"], j["paid_roster"], j["founder"], 1,
                                                  ((j["founder"], j["smaller"], 1),)))
        d = source["lower_law"]
        options = old.missing_original_pairs(roots["baseline"], d)
        excluded = set(source["axes"]) | set(source["law"]) | set(d)
        self.prepared, self.shadows = {}, {}
        for pair in options:
            repaired, checks = old.repair_pair(native, pair, excluded)
            self.prepared[pair] = {"pair": pair, "choice": repaired, "trials": checks}
            if repaired:
                revised = old.baseline_arms(roots["baseline"], (repaired,))
                for arm in revised.values():
                    audit_layout(arm)
                self.shadows[pair] = {"intact": Paid(revised["actual"]), "omit_D": Paid(revised["omit_starting"])}
            else:
                self.shadows[pair] = {}
        for ref in self.references.values():
            audit_layout(ref.arm)
        self.request = None
        self.steps = []
        idx = source["lower_index"]
        self.literal_D = base[:idx] + base[idx + 1:] + at_m
        self.age = len(at_m)

    def retain(self, age, law, pair, *, first_K=False):
        require(age == self.age + 1, "A paid ancestry branch skips a physical birth")
        if first_K:
            require(self.k is None, "A second K replaces the registered first one")
            self.k = age
            self.references["omit_K"] = self.references["intact"].clone()
            self.references["omit_M_K"] = self.references["omit_M"].clone()
        original = {label: self.references[label].append(age, law, pair, force_drawn=(label == "omit_J"))
                    for label in ("intact", "omit_M", "omit_D", "omit_J")}
        if self.k is not None and not first_K:
            for twin, ref in (("omit_K", "intact"), ("omit_M_K", "omit_M")):
                if original[ref].get("payer") is None:
                    cause = self.references[ref].failure
                    if self.references[twin].failure is None:
                        self.references[twin].failure = cause
                    original[twin] = {"birth": age, "passes": False, "reference_unavailable": True}
                else:
                    original[twin] = self.references[twin].append(age, law, pair, reference=original[ref]["payer"])
        first_request = self.request is None and pair not in native_pairs(self.literal_D)
        if first_request:
            require(pair in self.prepared, "A required actual pair was absent from the source-only frozen donor list")
            self.request = {"birth": age, "law": law, "pair": pair, "literal_D_before_sha256": digest(self.literal_D),
                            "some_literal_alias": bool(set(combinations(law, 2)) & native_pairs(self.literal_D))}
        compare = self.shadows if self.request is None else {self.request["pair"]: self.shadows[self.request["pair"]]}
        shadow_steps = {prepared: {k: p.append(age, law, pair, force_drawn=first_request)
                                   for k, p in ready.items()} for prepared, ready in compare.items()}
        if first_request:
            self.request["shadow_reached"] = bool(compare[pair])
            self.request["selected_first_write"] = shadow_steps[pair]
        self.literal_D += (law,)
        self.age = age
        use = {label: original[label] for label in ("intact", "omit_M", "omit_D", "omit_J")}
        if self.k is not None and not first_K:
            use.update({label: original[label] for label in ("omit_K", "omit_M_K")})
        if self.request is not None:
            selection = shadow_steps[self.request["pair"]]
            use["requested_intact"] = selection.get("intact", {"passes": False})
            use["omit_D"] = selection.get("omit_D", {"passes": False})
        else:
            use["requested_intact"] = use["intact"]
        report = {"birth": age, "law": law, "pair": pair, "original_references": original, "selected_comparisons": use,
                  "first_request_here": first_request}
        self.steps.append(report)
        return report

    def selected(self):
        base = {k: self.references[k] for k in ("intact", "omit_M", "omit_D", "omit_J", "omit_K", "omit_M_K")}
        if self.request is None:
            return base | {"requested_intact": base["intact"]}
        shadows = self.shadows[self.request["pair"]]
        if not shadows:
            raise ValueError("The frozen requested pair has no prepared lawful comparison")
        return base | {"requested_intact": shadows["intact"], "omit_D": shadows["omit_D"]}


def matched_N(before, new, draw, source, repeated, R):
    p = max(names(before)) + 1
    q = p + 1
    third, = set(new) - set(draw)
    protected = set(source["axes"] + source["law"] + source["lower_law"] + source["prior_introduction"]["erased"]
                    + repeated["knot"] + R + new)
    ranked = sorted(pair for pair in native_pairs(before) if max(pair) < 27 and not set(pair).intersection(protected))
    require(new not in before and set(new) <= names(before), "The N match requires a genuinely new knot on held physical distinctions")
    receipts = []
    for a, b in ranked:
        common = ((a, b, p), (a, p, q))
        candidate = {"rank": len(receipts) + 1, "anchors": (a, b), "written": [], "actual_third": third}
        receipts.append(candidate)
        stage = before
        for knot, pair in zip(common, ((a, b), (a, p)), strict=True):
            step = taken_step(stage, knot, pair)
            candidate["written"].append(step)
            if not step["passes"]:
                break
            stage += (knot,)
        if stage != before + common:
            continue
        null = (third, p, q)
        a_true = taken_step(stage, new, draw)
        a_off = taken_step(stage, null, (p, q))
        candidate.update(fresh_true=a_true, fresh_null=a_off)
        if not a_true["passes"] or not a_off["passes"]:
            continue
        bits = ((p, a, 1), (q, third, 1))
        arms = {"omit_N": old.Arm(before, before, p, 0, ()), "fresh_true": old.Arm(before + (new,), stage + (new,), p, 2, bits),
                "fresh_null": old.Arm(before, stage + (null,), p, 2, bits)}
        for label, arm in arms.items():
            candidate[label + "_whole_state_projection"] = audit_layout(arm)
            relevant = {pair for pair in native_pairs(arm.paid) if not {p, q}.intersection(pair)}
            require(native_pairs(arm.bare) == relevant, "The private N fork changes held real pair inventory")
        require(gate(before)["passes"], "The bare N omission does not start from the authenticated pre-N stage")
        return arms, {"ranked": ranked, "attempts": receipts, "first_success": candidate}
    return None, {"ranked": ranked, "attempts": receipts, "first_success": None}


def exact_paid_read(arms, measured, signs, filters, *, only_states=True):
    output = {}
    for k, arm in arms.items():
        layout = audit_layout(arm)
        results = {}
        for label, spec in filters.items():
            raw_block = blocked(*spec) if spec else ()
            translated = blocked(arm.names(spec[0]), spec[1]) if spec else ()
            with Project(arm.bare, raw_block) as a, Project(arm.paid, translated) as b:
                words = tuple(signs) if only_states else tuple("".join(x) for x in product("01", repeat=len(measured)))
                exact = {}
                for s in words:
                    u, z = a.obtain(measured, s), b.obtain(arm.names(measured), s)
                    require((u is None) == (z is None), "A matched paid roster changes its registered real projection")
                    if u is not None:
                        lift = arm.lift(u)
                        require(obeys(lift, tuple(map(mask, arm.paid))) and word(lift, arm.names(measured)) == s
                                and restrict(lift, arm.pivot, arm.offset) == u
                                and (spec is None or word(lift, arm.names(spec[0])) not in spec[1]),
                                "An exact positive raw state has no valid full extension through its matched comparison")
                        exact[s] = {"raw": hex(u), "fixed_lift": hex(lift), "any_paid": hex(z)}
                results[label] = {"possible": sorted(exact), "full_witnesses": exact}
        output[k] = {"proved_layout": layout, "results": results}
    return output
