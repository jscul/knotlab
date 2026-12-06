"""Independent reading and same-payer chronological controls at each M rung."""

from fractions import Fraction
from itertools import combinations

from root404 import ORIGINALS, bind_event, digest, enroll, equal, erase, gate, old_sign, pairs, require, validate_layout
from actual_comparison import taken_step
from payment381 import old
from retained_originals import Comparison
from signed404 import alignment, candidate_laws, check_ancestry, fresh_cannot_remove_old, replace, score, slot_support


def axes_key(row):
    return row["holder"], row["slot"], tuple(row["axes"]), tuple(sorted(row["words"]))


def priority(row):
    return row["holder_birth"], *axes_key(row)


def translate_initial():
    root = enroll()
    alias = {"omit_80": "bare_80"}
    arms = {alias.get(k, k): v for k, v in root["arms"].items()}
    cuts = {alias.get(k, k): v for k, v in root["cuts"].items()}
    ancestry = tuple(s | {"required_return": tuple(alias.get(k, k) for k in s["required_return"])} for s in root["ancestry"])
    return root | {"arms": arms, "cuts": cuts, "ancestry": ancestry}


def snapshot(arm):
    return {"roster": arm.paid, "shifts": ((arm.pivot, arm.offset),) if arm.offset else (), "private_bits": arm.private_bits}


def verify_origin(root, recorded):
    ancestry, stage = root["ancestry"], root["stage"]
    mark = root["mark"]
    equal((recorded["stage"], recorded["stage_sha256"], recorded["birth"], recorded["mark"], recorded["axes"], recorded["words"]),
          (stage, digest(stage), mark["birth"], mark, mark["axes"], mark["words"]), "the complete frozen real receiving root")
    require(recorded["youngest"] == mark["holder"] and set(recorded["original_basis"]) == set(ORIGINALS),
            "The receiving policy changes original distinctions or the outgoing latest holder")
    require(len(recorded["births"]) == len(recorded["events"]) == mark["birth"],
            "The receiving source has an incomplete actual history")
    equal(recorded["base"] + recorded["births"], stage, "the kept lower roster and ordered actual births")
    equal(recorded["cuts"], root["cuts"], "the exact comparison erasures")
    equal(recorded["layouts"], {r: snapshot(a) for r, a in root["arms"].items()}, "the actual real/paid roster and shifts in every history")
    literal = {r["required_return"][0] for r in ancestry if "holder" in r} | {"omit_D", "omit_J"}
    observed = {role: {"axes": r["axes"], "birth": r["birth"], "holder": r.get("holder")}
                for r in ancestry for role in r["required_return"] if role in literal}
    equal(recorded["routes"], observed, "the complete literal signed ancestry")
    for value in mark["words"]:
        fake = max(map(max, stage)) + 1
        old = ancestry[-1]["axes"]
        expectation = alignment(ancestry, replace(old, 0, fake), value)
        equal(recorded["alignment"][value], {r: data[1] for r, data in expectation.items() if r in literal},
              "the recursively composed signed word on each distinct older omission")
    expected_neutral = {r["required_return"][1]: r["required_return"][0] for r in ancestry if "holder" in r}
    equal(recorded["neutral_roles"], expected_neutral, "the registered matched neutral branch for every grown source")
    for neutral, erased in expected_neutral.items():
        require(root["cuts"][erased] == root["cuts"][neutral], "The matched neutral changes its literal source deletion")
    expected_alias = [{"birth": 12, "physical_drawn_pair": (22, 28), "mapped_alternates": {"omit_M": (3, 28)}}]
    require(recorded["past_all_exact"] is False, "The earlier chronology is incorrectly marked all-exact")
    equal(recorded["ancestry_payment_exception"], expected_alias, "the fixed earlier omit-M payer substitution")


def compile_payment(before, law, payer):
    n = max(map(max, before)) + 1
    third, = set(law) - set(payer)
    return n, third, (third, n, n + 1)


def prepare(stage, mark, cuts, ancestry):
    """Try every registered original anchor up to the first lawful true/neutral fork."""
    before = stage[:-1]
    law, payer = tuple(mark["knot"]), tuple(mark["payer"])
    n, third, neutral = compile_payment(before, law, payer)
    forbidden = set(ancestry[0]["axes"]) | set(mark["axes"]) | set(law)
    for role in ("omit_M", "omit_D", "omit_J"):
        forbidden.update(v for index in cuts[role] for v in stage[index])
    ranked = sorted(p for p in pairs(before) if p[1] in ORIGINALS and not forbidden.intersection(p))
    tested = []
    for rank, (a, b) in enumerate(ranked, 1):
        one, two = (a, b, n), (a, n, n + 1)
        current = before
        report = {"rank": rank, "anchors": (a, b), "steps": {}}
        tested.append(report)
        for label, written, paid in (("first", one, (a, b)), ("second", two, (a, n)),
                                     ("true", law, payer), ("neutral", neutral, (n, n + 1))):
            step = taken_step(current, written, paid, gate_check=gate)
            report["steps"][label] = step
            if not step["passes"]:
                break
            if label in ("first", "second"):
                current += (written,)
        else:
            private = ((n, a, 1), (n + 1, third, 1))
            roles = {f"bare_{mark['birth']}": old.Arm(before, before, n, 0, ()),
                     f"fresh_true_{mark['birth']}": old.Arm(stage, current + (law,), n, 2, private),
                     f"fresh_null_{mark['birth']}": old.Arm(before, current + (neutral,), n, 2, private)}
            for arm in roles.values():
                validate_layout(arm.bare, arm, preserve_payers=True)
            return roles, {"anchors": (a, b), "rank": rank, "private_names": (n, n + 1), "true_knot": law,
                           "null_knot": neutral, "drawn_third": third, "eligible": len(ranked), "tried": tested}
    return None, {"eligible": len(ranked), "tried": tested}


class Rung:
    def __init__(self, root):
        self.stage = root["stage"]
        self.age = self.start = root["mark"]["birth"]
        self.ancestry = root["ancestry"]
        self.axes, self.words = self.ancestry[-1]["axes"], self.ancestry[-1]["words"]
        self.slots = tuple(i for i, name in enumerate(self.axes) if name in ORIGINALS)
        self.rung = ("three_grown", "four_grown", "replace_youngest")[2 - len(self.slots)]
        if not self.slots:
            self.slots = (self.axes.index(root["mark"]["holder"]),)
        self.cuts = root["cuts"]
        self.arms = {k: Comparison(a) for k, a in root["arms"].items()}
        self.mates = tuple(x["birth"] for x in self.ancestry if "holder" in x)
        self.eligible = {}
        self.selected = None
        self.steps = []
        self.cached_payers = {}
        self.start_open = slot_support(self.stage, self.ancestry, self.cuts, self.slots)
        check_ancestry(self.ancestry)

    def disposition(self, slots):
        stopped = {role: arm.first_failure for role, arm in self.arms.items() if arm.first_failure}
        if stopped:
            return {"cause": "exact_past_payment", "first_failures": stopped}
        if not any(r["remains_possible"] for r in slots.values()):
            return {"cause": "all_eligible_signed_slots_closed", "slot_support": slots}
        return None

    def payments_for(self, law, payer):
        key = law, payer
        if key not in self.cached_payers:
            arms = {name: arm.clone() for name, arm in self.arms.items()}
            checks = {name: arm.write(self.age + 1, law, payer, exact=True) for name, arm in arms.items()}
            self.cached_payers[key] = checks, arms
        return self.cached_payers[key]

    def read(self, law, h, slot, *, full):
        axes = replace(self.axes, slot, h)
        read = score(self.stage, law, axes, slot, self.ancestry, self.cuts, self.mates, (), complete=full)
        return read | {"holder_birth": self.eligible[h]} if read else None

    def menu(self):
        require(self.selected is None, "The independent menus must stop on the first marked actual offer")
        open_slots = slot_support(self.stage, self.ancestry, self.cuts, self.slots)
        closure = self.disposition(open_slots)
        allowed = pairs(self.stage)
        report = {"phase": "use", "rung": self.rung, "before_birth": self.age, "next_birth": self.age + 1,
                  "pre_stage_sha256": digest(self.stage), "width": max(map(max, self.stage)) + 1,
                  "distinct_held_pairs": len(allowed), "postmark_holders": dict(self.eligible), "slots": open_slots,
                  "closure": closure, "qualified": [], "pure_signed": [], "paid_refusals": [], "exact_raw_mass": (0, 1)}
        if closure or not self.eligible:
            return report
        possible = tuple(slot for slot, proof in open_slots.items() if proof["remains_possible"])
        structural = candidate_laws(self.stage, self.eligible, self.ancestry, self.cuts, possible, allowed)
        near = None
        for law, targets in sorted(structural.items()):
            signed = []
            for h, slot, canonical in sorted(targets):
                panel = self.read(law, h, slot, full=False)
                if panel is None or canonical != panel["words"][0]:
                    continue
                if panel["literal_ok"]:
                    signed.append(panel)
                elif near is None:
                    near = {"knot": law, "reading": panel}
            if not signed:
                continue
            signed.sort(key=priority)
            report["pure_signed"].append({"knot": law, "panels": signed})
            for payer in combinations(law, 2):
                if payer not in allowed:
                    continue
                third, = set(law) - set(payer)
                checks, _ = self.payments_for(law, payer)
                bad = {role: row for role, row in checks.items() if not row["passes"]}
                row = {"knot": law, "payer": payer, "third": third}
                if bad:
                    report["paid_refusals"].append(row | {"failures": bad})
                else:
                    report["qualified"].append(row | {"panels": signed})
        mass = Fraction(9 * len(report["qualified"]), 10 * report["distinct_held_pairs"] * report["width"])
        return report | {"exact_raw_mass": (mass.numerator, mass.denominator), "first_near_signed": near}

    def advance(self, event):
        require(self.selected is None, "The accepted tape goes past the first qualified draw")
        law = tuple(event["knot"])
        age = self.age + 1
        payer = bind_event(self.stage, law, age, event)
        before, after = self.stage, self.stage + (law,)
        fresh = fresh_cannot_remove_old(before, law)
        rows = []
        if not fresh:
            for h in sorted(set(self.eligible) & set(law)):
                for slot in self.slots:
                    if result := self.read(law, h, slot, full=True):
                        rows.append(result)
        checks, self.arms = self.payments_for(law, payer)
        require(checks["physical"]["passes"], "An actual accepting offer fails the independent exact gate")
        all_paid = all(p["passes"] for p in checks.values())
        qualified = sorted((r for r in rows if r["literal_ok"] and all_paid), key=priority)
        if qualified:
            selected = qualified[0]
            self.selected = {"phase": "use", "birth": age, "knot": law, "payer": payer,
                             **{k: selected[k] for k in ("holder", "holder_birth", "slot", "axes", "words")}}
        if fresh:
            self.eligible[max(law)] = age
        self.stage, self.age = after, age
        self.cached_payers.clear()
        step = {"birth": age, "law": law, "payer": payer, "third": event["third"], "raw_draw": event["raw_draw"],
                "checks": checks, "evaluated": rows, "issue": self.selected,
                "qualified_panels": tuple(axes_key(x) for x in qualified)}
        self.steps.append(step)
        return step

    def new_source(self):
        mark = self.selected
        require(mark is not None, "Only the independently verified first actual selection can enroll")
        arms, proof = prepare(self.stage, mark, self.cuts, self.ancestry)
        if arms is None:
            return None, proof
        age = mark["birth"]
        bare, true, neutral = f"bare_{age}", f"fresh_true_{age}", f"fresh_null_{age}"
        new = (len(self.stage) - 1,)
        old_stage = self.ancestry[-1]
        axes, values = mark["axes"], mark["words"]
        alignment_map = {w: old_sign(axes, w, old_stage["axes"], old_stage["words"]) for w in values}
        row = {"axes": axes, "words": values, "birth": age, "mapping": alignment_map,
               "holder": mark["holder"], "required_return": (bare, neutral)}
        layout = {k: a.arm for k, a in self.arms.items()} | arms
        cuts = self.cuts | {bare: new, true: (), neutral: new}
        require(all(a.bare == erase(self.stage, cuts[k]) for k, a in layout.items()), "One measured next source changed a real roster at the fork")
        return {"stage": self.stage, "mark": mark, "arms": layout, "cuts": cuts, "ancestry": self.ancestry + (row,)}, proof
