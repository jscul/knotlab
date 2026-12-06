"""Independent signed reader and exact paid-menu compiler from either real R mark."""

from collections import Counter, defaultdict
from contextlib import ExitStack
from fractions import Fraction
from itertools import combinations, count

from origin402 import ORIGINALS, ORIGINAL_MASK, ROLES, change, erase, mask_of, models, old_sign, slots
from chronology370 import names
from count import closing_partners, remap, two_histories
from pilot394 import exact_fraction, spellings
from relations370 import FLIP, Project, blocked, digest, held, require, word
from replay379 import native
from retained_originals import Comparison


FULL = (1 << 16) - 1


def reads(base_axes, h, i):
    return base_axes[:i] + (h,) + base_axes[i + 1:]


def distinct_key(row):
    return row["holder"], row["slot"], tuple(row["axes"]), tuple(row["words"])


def sibling_rule(before, prior, intact, axes, value, i, holder):
    opposite = value[i].translate(FLIP)
    conflicting = [tuple(v for v in law if v != holder) for law in before if holder in law]
    local_only = all(prior.obtain(axes, value, held(pair, opposite * 2)) is None for pair in conflicting)
    if local_only:
        return {"passes": True, "proof": "every preexisting completion can flip h alone"}
    support = models(before, axes, value)
    sibling = change(value, i)
    goes = {hex(u): x for u in sorted(support)
            if (x := intact.obtain(axes, sibling, held(ORIGINALS, word(u, ORIGINALS)))) is not None}
    return {"passes": bool(support) and len(support) == len(goes), "proof": "projected original inputs",
            "before_originals": len(support), "matched_originals": len(goes), "original_sha256": digest(sorted(support)),
            "missing": [hex(u) for u in sorted(support) if hex(u) not in goes]}


class Reader:
    def __init__(self, origin):
        self.origin = origin
        self.initial_age = self.age = origin["mark"]["birth"]
        self.stage = origin["stage"]
        cfg = origin["configuration"]
        self.r, self.q = tuple(cfg["R"]), tuple(cfg["Q"])
        self.r_signs, self.q_signs = tuple(cfg["R_words"]), tuple(cfg["Q_words"])
        self.g = cfg["source_holder"]
        self.slots = slots(self.r)
        self.ancestors = {"bare_R": self.r, "fresh_null": self.r, "omit_D": self.q, "omit_J": self.q}
        self.arms = {k: Comparison(origin["arms"][k]) for k in ROLES}
        self.born, self.steps, self.losses, self.winner = {}, [], [], None
        self.credit = {}

    def alignment(self, axes, val):
        r_value = old_sign(axes, val, self.r, self.r_signs)
        return (r_value, {} if r_value is None else {
            k: self.origin["configuration"]["alignment"][r_value]["R" if axis == self.r else "Q"] for k, axis in self.ancestors.items()
        })

    def cuts(self, stage):
        return {k: erase(stage, self.origin["cuts"][k]) for k in self.ancestors}

    def find_permanent_empty(self):
        result = {k: v.first_failure["birth"] for k, v in self.arms.items() if v.first_failure is not None}
        if result:
            return {"already_unpaid": result}
        missing = []
        for role, roster in self.cuts(self.stage).items():
            axes = self.ancestors[role]
            with Project(roster) as q:
                for signed_r in self.r_signs:
                    _, words = self.alignment(self.r, signed_r)
                    if q.obtain(axes, words[role]) is None:
                        missing.append({"role": role, "source_sign": signed_r, "axes": axes, "word": words[role]})
        return {"closed_source_words": missing} if missing else None

    def pay(self, law, payer):
        key = law, payer
        if key not in self.credit:
            copies = {role: a.clone() for role, a in self.arms.items()}
            checks = {role: a.write(self.age + 1, law, payer, exact=True) for role, a in copies.items()}
            self.credit[key] = checks, copies
        return self.credit[key]

    def exact_panels(self, law, considered=None, *, full=True):
        before, after = self.stage, self.stage + (law,)
        until = sorted(set(law) & self.born.keys())
        if not until:
            return [], []
        seen, claims = [], []
        with Project(before) as p, Project(after) as q:
            for h in until:
                for slot in self.slots:
                    axes = reads(self.r, h, slot)
                    if considered is not None and (h, slot) not in considered:
                        continue
                    old, new = p.table(axes), q.table(axes)
                    require(new.keys() <= old.keys(), "A physical constraint makes a new word on preexisting names")
                    lost = tuple(sorted(old.keys() - new.keys()))
                    pane = {"holder": h, "holder_birth": self.born[h], "slot": slot, "axes": axes, "words": lost,
                            "before_mask": mask_of(old), "after_mask": mask_of(new)}
                    seen.append(pane)
                    if len(old) == 16 and len(new) == 14:
                        require(lost[0].translate(FLIP) == lost[1], "A two-word loss breaks complementation")
                        if considered is not None and lost[0] not in considered[(h, slot)]:
                            continue
                        signed = self.signed_change(law, axes, lost, h, slot, p, q, all_reports=full)
                        claims.append(pane | {"signed": signed, "literal_ok": all(all(v["checks"].values()) for v in signed.values())})
        return seen, claims

    def signed_change(self, law, axes, missing, h, slot, pre, post, *, all_reports):
        before, after = self.stage, self.stage + (law,)
        relations = self.cuts(after)
        result = {}
        n = len(names(before)) + 1
        for val in missing:
            orientation, expectation = self.alignment(axes, val)
            returns, state_pairs = {}, {}
            checks = {"aligned": orientation is not None}
            if orientation is None and not all_reports:
                return {val: {"checks": checks}}
            for role, stage in relations.items():
                ref, want = self.ancestors[role], expectation.get(role)
                with Project(stage) as candidate:
                    fit = candidate.obtain(axes, val)
                with Project(stage, blocked(ref, (want,)) if want is not None else ()) as guarded:
                    bypass = guarded.obtain(axes, val)
                only = fit is not None and want is not None and bypass is None
                returns[role] = {"expected": want, "exact": only, "return": None if fit is None else hex(fit),
                                 "bypass": None if bypass is None else {"state": hex(bypass), "source_word": word(bypass, ref)}}
            require(returns["bare_R"] == returns["fresh_null"], "The matched neutral changes the literal receiving table")
            checks["each_signed_route_exclusive"] = all(v["exact"] for v in returns.values())
            changed_old_holder = change(val, axes.index(self.g))
            possible = False
            if returns["bare_R"]["exact"]:
                with two_histories(relations["bare_R"], after, n) as twin:
                    possible = twin.solve(assumptions=held(axes, val) + held(remap(axes, n), changed_old_holder))
                    if possible:
                        raw = sum(1 << (v - 1) for v in twin.get_model() if v > 0)
                        left = raw & ((1 << n) - 1)
                        right = raw & ORIGINAL_MASK | ((raw >> n) & (((1 << n) - 1) ^ ORIGINAL_MASK))
                        require(left & ORIGINAL_MASK == right & ORIGINAL_MASK, "The fixed mate changes an original assignment")
                        state_pairs = {"original": hex(left & ORIGINAL_MASK), "returned": hex(left), "intact_same_h_reversed_g": hex(right)}
            checks["fixed_original_and_h_reverses_g"] = possible
            if all_reports or all(checks.values()):
                siblings = sibling_rule(before, pre, post, axes, val, slot, h)
                checks["all_original_siblings"] = siblings["passes"]
            else:
                siblings = None
            result[val] = {"checks": checks, "source_R_word": orientation, "restorations": returns,
                           "same_h_certificate": state_pairs, "siblings": siblings}
            if not all_reports and not all(checks.values()):
                return result
        return result

    def compiled_laws(self, stage_cuts, available):
        structure = defaultdict(lambda: defaultdict(set))
        reasons = Counter()
        width = len(names(self.stage))
        guard = count(width + 1)
        with ExitStack() as stack:
            pre = stack.enter_context(Project(self.stage))
            cuts = {k: stack.enter_context(Project(v)) for k, v in stage_cuts.items()}
            twin = stack.enter_context(two_histories(stage_cuts["bare_R"], self.stage, width))
            for h in sorted(self.born):
                for slot in self.slots:
                    axes = reads(self.r, h, slot)
                    if len(pre.table(axes)) != 16:
                        reasons["before_incomplete"] += 1
                        continue
                    for bit in "01":
                        r_sign = self.r_signs[0]
                        val = r_sign[:slot] + bit + r_sign[slot + 1:]
                        _, expectation = self.alignment(axes, val)
                        if not all(board.obtain(axes, val, held(self.ancestors[r], expectation[r])) is not None for r, board in cuts.items()):
                            reasons["missing_ancestral_before"] += 1
                            continue
                        other = change(val, axes.index(self.g))
                        if not twin.solve(assumptions=held(axes, val) + held(self.r, r_sign) + held(remap(axes, width), other)):
                            reasons["missing_fixed_mate_before"] += 1
                            continue
                        forced = closing_partners(pre.sat, held(axes, val), h, bit, width, guard)
                        for x, y in combinations(forced, 2):
                            if x in axes and y in axes:
                                continue  # Three measured operands would exclude four words on the free reading.
                            law = tuple(sorted((h, x, y)))
                            require(law not in self.stage, "An allowed word contradicts a written knot")
                            if any(paid in available for paid in combinations(law, 2)):
                                structure[law][h, slot].add(min(val, val.translate(FLIP)))
        return structure, reasons

    def menu(self):
        stage = self.stage
        available = spellings(stage)
        clock = {"before_birth": self.age + 1, "pre_stage_sha256": digest(stage), "width": len(names(stage)),
                 "held_pairs": len(available), "eligible_names": dict(self.born), "permanent": self.find_permanent_empty()}
        if clock["permanent"] or not self.born:
            return clock | {"qualified": [], "literal": [], "refused": [], "structural_laws": [], "raw_mass": [0, 1]}
        structural, reasons = self.compiled_laws(self.cuts(stage), available)
        qualified, literal, refused = [], [], []
        for law, options in sorted(structural.items()):
            _, evaluated = self.exact_panels(law, options, full=False)
            hits = sorted((r for r in evaluated if r["literal_ok"]), key=distinct_key)
            if not hits:
                continue
            literal.append({"knot": law, "panels": [distinct_key(r) for r in hits]})
            for payer in combinations(law, 2):
                if payer not in available:
                    continue
                checks, _ = self.pay(law, payer)
                row = {"knot": law, "payer": payer, "third": next(x for x in law if x not in payer), "panels": [distinct_key(r) for r in hits]}
                failed = [k for k, v in checks.items() if not v["passes"]]
                if failed:
                    refused.append(row | {"failed_roles": failed})
                else:
                    qualified.append(row)
        mass = Fraction(9 * len(qualified), 10 * clock["width"] * clock["held_pairs"])
        return clock | {"qualified": qualified, "literal": literal, "refused": refused, "structural_laws": sorted(structural),
                        "structural_reasons": reasons, "raw_mass": exact_fraction(mass)}

    def advance(self, law, payer, third):
        before, after = self.stage, self.stage + (law,)
        require(self.winner is None and law not in before and payer in spellings(before) and tuple(sorted((*payer, third))) == law,
                "A replayed actual knot changes the accepted chronology or required payer")
        width = len(names(before))
        examined, exact = self.exact_panels(law)
        payments, paid = self.pay(law, payer)
        require(payments["physical"]["passes"], "An actual accepted physical write fails the independent native gate")
        succeeds = all(x["passes"] for x in payments.values())
        selected = sorted((x for x in exact if x["literal_ok"] and succeeds), key=distinct_key)
        hits = []
        for panel in exact:
            for v in panel["signed"].values():
                pair = v["same_h_certificate"]
                if pair:
                    # Two copies already prove both full rosters. Re-read the observed words from each payload.
                    returned = int(pair["returned"], 16)
                    intact = int(pair["intact_same_h_reversed_g"], 16)
                    axes = panel["axes"]
                    require(word(intact, axes) == change(word(returned, axes), axes.index(self.g)), "An actual fixed mate changes the replacement or retained values")
            hits.append(panel | {"all_paid": succeeds, "complete": panel in selected})
        self.stage, self.age, self.arms = after, self.age + 1, paid
        self.credit.clear()
        if third == width:
            self.born[width] = self.age
        step = {"birth": self.age, "knot": law, "payer": payer, "third": third, "payments": payments,
                "panels": examined, "exact": hits, "stage_sha256": digest(after)}
        self.steps.append(step)
        self.losses += [{"birth": self.age, "knot": law, "payer": payer, **row} for row in hits]
        if selected:
            first, = selected[:1]
            with Project(after) as q:
                native(first["axes"], q.table(first["axes"]), first["slot"])
            self.winner = {"phase": "use", "birth": self.age, "knot": law, "payer": payer,
                           **{k: first[k] for k in ("holder", "holder_birth", "slot", "axes", "words")}}
        return step
