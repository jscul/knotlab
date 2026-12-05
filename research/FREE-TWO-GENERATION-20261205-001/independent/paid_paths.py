"""Check the fixed fresh pair and every reached chronological payment independently."""

from dataclasses import dataclass
from functools import cache
from itertools import product

from source_parent import MARK, Q, R, init_paths, parent
from actual_comparison import lift as lift_J, taken_step
from chronology370 import names, native_pairs
from paid370 import add_private_bits, gate, matched_layout
from relations370 import digest, mask, obeys, require


ANC = ("keep_M_K", "omit_M", "omit_K", "omit_M_K", "omit_D", "omit_J")
LOCAL = ("omit_99", "fresh_true", "fresh_null")
REMOVALS = {"keep_M_K": (), "omit_M": (18,), "omit_K": (22,), "omit_M_K": (18, 22),
            "omit_D": (), "omit_J": (13,), "omit_99": (MARK,), "fresh_true": (), "fresh_null": (MARK,)}


def raw_arm(base, births, label):
    return (base[:4] + base[5:] if label == "omit_D" else base) + tuple(
        k for age, k in enumerate(births, 1) if age not in REMOVALS[label])


def shift(axis, boundary, amount):
    return tuple(v + amount * (v >= boundary) for v in axis)


def restrict(state, at, count):
    low = (1 << at) - 1
    return (state & low) | ((state >> (at + count)) << at)


@dataclass(frozen=True)
class Arm:
    roster: tuple
    boundary: int
    amount: int
    private_laws: tuple
    lift_bits: object
    test_real_names: tuple

    def mapped(self, axis):
        return shift(axis, self.boundary, self.amount)

    def verify(self, ordinary, current=None, *, truth_table=False):
        current = self.roster if current is None else current
        private = set(range(self.boundary, self.boundary + self.amount))
        pure = tuple(k for k in current if not private.intersection(k))
        exotic = tuple(k for k in current if private.intersection(k))
        require(sorted(pure) == sorted(self.mapped(k) for k in ordinary) and exotic == self.private_laws,
                "The comparison changes another real law or includes a different private law")
        actual_pairs = {self.mapped(p) for p in native_pairs(ordinary)}
        private_pairs = {p for p in native_pairs(current) if not private.intersection(p)}
        require(actual_pairs == private_pairs, "The comparison adds or removes a real payer")
        if not truth_table:
            return None
        tested = 0
        for signs in product((0, 1), repeat=len(self.test_real_names)):
            state = sum(bit << v for v, bit in zip(self.test_real_names, signs, strict=True))
            other = self.lift_bits(state)
            require(restrict(other, self.boundary, self.amount) == state and obeys(other, tuple(map(mask, exotic))),
                    "An abstract real word cannot extend through this private layout")
            tested += 1
        return tested

    def witness(self, real, current=None):
        current = self.roster if current is None else current
        other = self.lift_bits(real)
        require(restrict(other, self.boundary, self.amount) == real and obeys(other, tuple(map(mask, current))),
                "A complete current real state lacks the proved fixed private extension")
        return hex(other)


def step(roster, law, payer, birth):
    row = taken_step(roster, law, payer)
    return row | {"birth": birth, "all_payable_pairs": sorted(p for p in native_pairs(roster) if set(p) < set(law))}


@cache
def fresh_source(retained=11, fixed_anchor=None):
    fixed = parent()
    b, base = fixed["births"], fixed["base"]
    physical = base + b
    before = physical[:-1]
    real = physical[-1]
    a99_pair = fixed["payers"][-1]
    p, q = 58, 59
    protected = set(Q + R + real + fixed["source"]["lower_law"] + b[12] + b[17] + b[21])
    ordered = sorted(pair for pair in native_pairs(before) if max(pair) < 27 and not protected.intersection(pair))
    require(names(before) == names(physical) == set(range(p)) and retained in real,
            "The 99 fresh pair has a different numbering, real referent or available raw complement")
    attempts = []
    if fixed_anchor is not None:
        require(fixed_anchor in ordered, "The source-only sensitivity changes the fixed permissible source")
    for a, b in ((fixed_anchor,) if fixed_anchor else ordered):
        sponsors = ((a, b, p), (a, p, q))
        replacement = (retained, p, q)
        current = before
        attempt = {"source_pair": (a, b), "sponsors": sponsors, "replacing_knot": replacement, "payments": []}
        attempts.append(attempt)
        for law, pair in zip(sponsors, ((a, b), (a, p)), strict=True):
            record = step(current, law, pair, MARK)
            attempt["payments"].append(record)
            if not record["passes"]:
                break
            current += (law,)
        if current != before + sponsors:
            continue
        controls = {"fresh_true": (real, a99_pair), "fresh_null": (replacement, (p, q))}
        forks = {label: step(current, knot, payer, MARK) for label, (knot, payer) in controls.items()}
        attempt["forks"] = forks
        if not all(row["passes"] for row in forks.values()):
            continue

        def lift(raw):
            return bit_shift(raw, p, 2) | ((1 - (raw >> a & 1)) << p) | ((1 - (raw >> retained & 1)) << q)

        arms = {label: Arm(current + (knot,), p, 2, sponsors + ((replacement,) if label == "fresh_null" else ()),
                           lift, (a, b, retained)) for label, (knot, _) in controls.items()}
        tables = {label: arm.verify(raw_arm(base, fixed["births"], label), truth_table=True) for label, arm in arms.items()}
        return arms, {"eligible_original_pairs": ordered, "attempts": attempts, "selected": attempt,
                      "selected_one_based_rank": ordered.index((a, b)) + 1, "universal_lift_checks": tables,
                      "retained_real_name": retained}
    return {}, {"eligible_original_pairs": ordered, "attempts": attempts, "selected": None,
                "selected_one_based_rank": None, "universal_lift_checks": {}, "retained_real_name": retained}


def bit_shift(state, at, count):
    low = (1 << at) - 1
    return (state & low) | ((state & ~low) << count)


@cache
def all_arms():
    fixed = parent()
    older = init_paths()
    w = older["M_D_mapping_boundary"]
    c, h, t = (older["M_D_" + key] for key in ("companion", "held_peer", "focus"))
    g, a = older["J_mapping_boundary"], older["J_smaller_drawn_endpoint"]
    j_pair = fixed["payers"][12]
    older_sponsors, m_alternate, _ = matched_layout(t, c, h, w)
    sponsors = tuple(k for k, _ in older_sponsors)
    J_sponsors = (fixed["births"][12], (a, g, g + 1))
    arms = {}
    for label, roster in older["rosters"].items():
        if label == "omit_J":
            arms[label] = Arm(roster, g, 1, J_sponsors, lambda x: lift_J(x, g, a), (*j_pair, g))
        else:
            ins = sponsors + ((m_alternate,) if label in ("omit_M", "omit_M_K") else ())
            arms[label] = Arm(roster, w, 3, ins, lambda x: add_private_bits(x, c, h, w), (t, c, h))
    old_tables = {label: arm.verify(raw_arm(fixed["base"], fixed["births"], label), truth_table=True)
                  for label, arm in arms.items()}
    armed, matched = fresh_source()
    arms.update(armed)
    before = fixed["base"] + fixed["births"][:-1]
    require(gate(before)["passes"] and matched["selected"] and matched["selected"]["source_pair"] == (4, 8)
            and matched["selected_one_based_rank"] == 6, "The chosen fresh source diverges from the registered first pair")
    arms["omit_99"] = Arm(before, 0, 0, (), lambda x: x, ())
    remember = older["prior_lower_payments"][14]
    require(tuple(remember["actual_cut_payer"]) == (13, 21) and remember["actual_cut_payer"] != remember["drawn"],
            "The specified earlier alternate payer is missing from the inherited comparison")
    return arms, {"ranked_fresh_source": matched, "ancestor_lift_checks": old_tables, "archived_starting_control_b15": remember,
                  "funded_root_roster_sha256": {label: digest(s.roster) for label, s in arms.items()}}


def follow(suffix, payers):
    arms, _ = all_arms()
    fixed = parent()
    root = fixed["births"]
    base = fixed["base"]
    states = {label: arm.roster for label, arm in arms.items()}
    before_failures = {}
    timeline = {}
    for n, (law, payer) in enumerate(zip(suffix, payers, strict=True), 1):
        birth = MARK + n
        full_births = root + suffix[:n]
        receipts = {}
        for label, arm in arms.items():
            if label in before_failures:
                continue
            roster = states[label]
            row = step(roster, arm.mapped(law), arm.mapped(payer), birth)
            receipts[label] = row
            if not row["passes"]:
                before_failures[label] = row
                continue
            roster += (arm.mapped(law),)
            arm.verify(raw_arm(base, full_births, label), roster)
            states[label] = roster
        timeline[birth] = {"attempted": receipts, "live": {label: label not in before_failures for label in arms}}
    return {"first_failures": before_failures, "timeline": timeline}


def candidate_roster(arm, suffix):
    return arm.roster + tuple(arm.mapped(k) for k in suffix)
