"""Price each prospectively read spelling on the same real pre-offer stage."""

from collections import Counter
from fractions import Fraction
from itertools import combinations
from time import perf_counter


ARMS = ("uniform", "newest_pair")
ORIGINAL_WIDTH = 27


def require(test, reason):
    if not test:
        raise ValueError(reason)


def fraction(value):
    return [value.numerator, value.denominator]


def held(stage):
    return {pair for law in stage for pair in combinations(law, 2)}


def spelling(knot, pair, third):
    return tuple(knot), tuple(pair), third


def read_key(row):
    return row["holder"], row["slot"], tuple(row["axes"]), tuple(sorted(row["words"]))


class Distribution:
    """Both raw proposal distributions on one real roster, including refusals."""

    def __init__(self, stage):
        self.pairs = held(stage)
        self.width = max(map(max, stage)) + 1
        self.newest = self.width - 1 if self.width > ORIGINAL_WIDTH else None
        self.incident = {p for p in self.pairs if self.newest in p}
        require(self.pairs and (self.newest is None or self.incident) and
                {v for law in stage for v in law} == set(range(self.width)),
                "The raw price needs a contiguous native name roster and held pairs")
        self.uniform = Fraction(1, len(self.pairs))

    def pair_price(self, pair):
        pair = tuple(pair)
        require(pair in self.pairs, "A raw payer was not held before the offer")
        mixture = self.uniform
        if self.incident:
            mixture = self.uniform / 2
            if pair in self.incident:
                mixture += Fraction(1, 2 * len(self.incident))
        return {"uniform": self.uniform, "newest_pair": mixture}

    def price(self, pair, third):
        require(type(third) is int and 0 <= third <= self.width, "Third outside the real raw name roster")
        third_price = Fraction(1, 10) if third == self.width else Fraction(9, 10 * self.width)
        return {arm: weight * third_price for arm, weight in self.pair_price(pair).items()}

    def metadata(self):
        return {"held_pairs": len(self.pairs), "present_real_names": self.width,
                "most_recent_real_upper_name": self.newest, "held_pairs_on_newest": len(self.incident),
                "uniform_fallback": not self.incident}


def as_prices(prices):
    return {arm: fraction(price) for arm, price in prices.items()}


def menu_choices(stage, distribution, menu):
    """Every distinct listed paying spelling has one exact price under each kernel."""
    choices = {spelling(row["knot"], row["payer"], row["third"]): row for row in menu["qualified"]}
    require(len(choices) == len(menu["qualified"]) == menu["qualified_spellings"],
            "A menu prices one raw spelling more than once")
    existing = set(map(tuple, stage))
    masses = dict.fromkeys(ARMS, Fraction())
    for law, pair, third in choices:
        require(third < distribution.width and len(set(law)) == 3 and law not in existing
                and tuple(sorted((*pair, third))) == law, "A menu includes an impossible raw spelling")
        for arm, price in distribution.price(pair, third).items():
            masses[arm] += price
    require(Fraction(*menu["exact_raw_mass"]) == masses["uniform"], "The J uniform menu mass changed")
    return choices, masses


def payment_opportunities(reader, phase, menu, distribution, qualified):
    """Audit pair availability for every signed spelling reached by the J menu."""
    rows, counts, missing_mass = [], Counter(), dict.fromkeys(ARMS, Fraction())
    by_layout = {}
    for candidate in menu["pure_signed"]:
        law = tuple(candidate["knot"])
        for pair in combinations(law, 2):
            if pair not in distribution.pairs:
                continue
            third, = set(law) - set(pair)
            key = spelling(law, pair, third)
            demand = reader.route(pair) if phase == "R" else None
            if demand not in by_layout:
                arms, previously_unavailable = reader.arms(demand) if phase == "R" else (reader.arms, [])
                by_layout[demand] = ({role: (arm, held(arm.stage)) for role, arm in arms.items()}, previously_unavailable)
            layouts, previous = by_layout[demand]
            missing = {role: arm.names(pair) for role, (arm, pairs) in layouts.items() if arm.names(pair) not in pairs}
            counts["signed_spelling_with_real_payer"] += 1
            if not missing and not previous:
                continue
            require(key not in qualified, "A qualified spelling lacks a paid payer or a live comparison")
            gate = reader.book.check(reader.stage + (law,))
            row = {"knot": law, "payer": pair, "third": third, "D_route": demand, "physical_gate": gate,
                   "mapped_pair_missing_in": missing, "prior_unavailable_roles": previous,
                   "raw_prices": as_prices(distribution.price(pair, third))}
            rows.append(row)
            counts["signed_with_prior_comparison_unavailable"] += bool(previous)
            counts["signed_with_payer_missing_in_live_arm"] += bool(missing)
            counts["physically_legal_signed_with_prior_comparison_unavailable"] += bool(previous) and gate["passes"]
            if missing and gate["passes"]:
                counts["physically_legal_signed_with_payer_missing_in_live_arm"] += 1
                for arm, price in distribution.price(pair, third).items():
                    missing_mass[arm] += price
    return {"counts": dict(counts), "physically_legal_missing_payer_raw_mass": as_prices(missing_mass),
            "rows": rows}


def receiving_pair_risk(reader, distribution):
    """Price all real payers missing in at least one live required history, before any third."""
    dead = [role for role, arm in reader.arms.items() if arm.first_failure is not None]
    if dead:
        return {"measured": False, "cause": "prior_paid_history_failure", "roles": dead}
    available = {role: (arm, held(arm.stage)) for role, arm in reader.arms.items()}
    absent = [(pair, tuple(role for role, (arm, pairs) in available.items() if arm.names(pair) not in pairs))
              for pair in sorted(distribution.pairs)]
    absent = [(pair, roles) for pair, roles in absent if roles]
    prices = dict.fromkeys(ARMS, Fraction())
    for pair, _ in absent:
        for arm, price in distribution.pair_price(pair).items():
            prices[arm] += price
    return {"measured": True, "roles": tuple(available), "missing_pairs_and_roles": absent,
            "count": len(absent), "count_incident_on_newest": sum(pair in distribution.incident for pair, _ in absent),
            "any_missing_pair_probability_marginal_over_third": as_prices(prices)}


def phase_totals(phase, counts=None, **values):
    keys = ("accepted_births", "raw_offers", "refused_or_repeated_offers", "stages_with_qualified_offer",
            "raw_offers_at_qualified_stage", "qualified_offers_drawn", "qualified_offers_accepted",
            "qualified_spellings_across_stages", "structurally_signed_spellings_across_stages",
            "physically_legal_missing_payer_stages", "physically_legal_missing_payer_spellings_across_stages",
            "receiving_raw_offers_with_measured_pair_risk", "receiving_raw_offers_selecting_missing_pair",
            "receiving_accepted_births_selecting_missing_pair", "receiving_stages_with_missing_newest_pair")
    return {"phase": phase, **dict.fromkeys(keys, 0), **(counts or {}), **values}


class DualMenus:
    """Issue a menu before accepting any offer in a phase and link its raw tape."""

    def __init__(self, phase, reader, cap, digest):
        self.phase, self.reader, self.cap, self.digest = phase, reader, cap, digest
        self.start = reader.age
        self.entries, self.choices, self.distributions = {}, {}, {}
        self.terminal = None
        self.disagreements = []
        self.before_draw()

    def before_draw(self):
        reader, phase = self.reader, self.phase
        began = perf_counter()
        menu = reader.menu()
        birth = reader.age + 1
        require(menu["phase"] == phase and menu["before_birth"] == reader.age and menu["next_birth"] == birth
                and birth <= self.cap and birth not in self.entries and menu["pre_stage_sha256"] == self.digest(reader.stage),
                "A menu must precede the exact next physical birth")
        distribution = Distribution(reader.stage)
        require(menu["distinct_held_pairs"] == len(distribution.pairs) and menu["width"] == distribution.width,
                "The menu and the real offer roster disagree")
        choices, masses = menu_choices(reader.stage, distribution, menu)
        opportunity = payment_opportunities(reader, phase, menu, distribution, choices)
        receipt = {"serial": len(self.entries) + 1, "phase": phase, "next_birth": birth,
                   "pre_stage_sha256": menu["pre_stage_sha256"], "menu_sha256": self.digest(menu), "menu": menu,
                   "raw_roster": distribution.metadata(), "qualified_raw_mass": as_prices(masses),
                   "payment_opportunities": opportunity, "menu_elapsed_seconds": perf_counter() - began}
        if phase == "use":
            receipt["receiving_pair_risk"] = receiving_pair_risk(reader, distribution)
        if reason := menu.get("permanent_zero"):
            require(not choices, "An irrevocable stop still has an eligible paid spelling")
            decision = {"phase": phase, "status": "irreversible", "birth": reader.age,
                        "next_birth": birth, "reason": reason, "stage_sha256": menu["pre_stage_sha256"]}
            self.terminal = {"decision": decision, "unused_next_offer_menu": receipt}
            return decision
        self.entries[birth] = receipt
        self.choices[birth] = choices
        self.distributions[birth] = distribution
        return None

    def observe(self, birth, knot, stage, *, offer):
        reader = self.reader
        entry = self.entries[birth]
        require(entry["pre_stage_sha256"] == self.digest(reader.stage)
                and entry["menu_sha256"] == self.digest(entry["menu"]), "The issued pre-offer menu changed")
        pair, third = offer["held_pair"], offer["third"]
        choice = self.choices[birth].get(spelling(offer["knot"], pair, third))
        decision = reader.observe(birth, knot, stage, offer=offer)
        disagreement = None
        if bool(choice) != bool(decision):
            disagreement = {"kind": "menu_reader_membership", "menu_mark": choice, "actual_mark": decision}
        elif decision and (decision["phase"] != self.phase or read_key(decision) != read_key(choice)):
            disagreement = {"kind": "different_selected_reading", "menu_mark": read_key(choice), "actual_mark": decision}
        entry["accepted"] = {"raw_draw": offer["raw_draw"], "knot": knot, "payer": pair, "third": third,
                             "qualified_choice": choice is not None, "actual_reader_mark": decision,
                             "prices": as_prices(self.distributions[birth].price(pair, third))}
        if disagreement:
            self.disagreements.append({"birth": birth, "raw_draw": offer["raw_draw"], **disagreement})
            return {"phase": self.phase, "status": "menu_audit_error", "birth": birth, "reason": disagreement}
        if decision:
            return decision
        if birth < self.cap:
            return self.before_draw()
        return None

    def receipt(self, tape=None):
        counts, links = Counter(), []
        stage_mass, raw_mass, missing_mass, pair_mass = (dict.fromkeys(ARMS, Fraction()) for _ in range(4))
        missing_pairs_by_birth = {}
        for birth, entry in self.entries.items():
            require("accepted" in entry and entry["next_birth"] == birth, "An issued menu has no accepted write")
            opportunity = entry["payment_opportunities"]
            count = opportunity["counts"].get("physically_legal_signed_with_payer_missing_in_live_arm", 0)
            counts.update(accepted_births=1, stages_with_qualified_offer=bool(self.choices[birth]),
                          qualified_spellings_across_stages=len(self.choices[birth]),
                          structurally_signed_spellings_across_stages=opportunity["counts"].get("signed_spelling_with_real_payer", 0),
                          physically_legal_missing_payer_stages=bool(count),
                          physically_legal_missing_payer_spellings_across_stages=count)
            risk = entry.get("receiving_pair_risk", {})
            if risk.get("measured"):
                missing_pairs_by_birth[birth] = dict(risk["missing_pairs_and_roles"])
                counts["receiving_stages_with_missing_newest_pair"] += bool(risk["count_incident_on_newest"])
            for arm in ARMS:
                stage_mass[arm] += Fraction(*entry["qualified_raw_mass"][arm])
        raw = [row for row in tape["raw"] if row[1] > self.start] if tape else []
        for draw, birth, pair, third, knot, verdict, *_ in raw:
            entry = self.entries[birth]
            qualifies = spelling(knot, pair, third) in self.choices[birth]
            missing = missing_pairs_by_birth.get(birth, {}).get(tuple(pair), ())
            links.append({"raw_draw": draw, "next_birth": birth, "menu_serial": entry["serial"],
                          "qualified_choice": qualifies, "prices": as_prices(self.distributions[birth].price(pair, third)),
                          "pair_missing_in_receiving_roles": missing if birth in missing_pairs_by_birth else None})
            counts.update(raw_offers=1, raw_offers_at_qualified_stage=bool(self.choices[birth]),
                          refused_or_repeated_offers=verdict != "accepted", qualified_offers_drawn=qualifies,
                          qualified_offers_accepted=qualifies and verdict == "accepted")
            if birth in missing_pairs_by_birth:
                counts.update(receiving_raw_offers_with_measured_pair_risk=1, receiving_raw_offers_selecting_missing_pair=bool(missing),
                              receiving_accepted_births_selecting_missing_pair=bool(missing) and verdict == "accepted")
            for arm in ARMS:
                raw_mass[arm] += Fraction(*entry["qualified_raw_mass"][arm])
                missing_mass[arm] += Fraction(*entry["payment_opportunities"]["physically_legal_missing_payer_raw_mass"][arm])
                if birth in missing_pairs_by_birth:
                    pair_mass[arm] += Fraction(*entry["receiving_pair_risk"]["any_missing_pair_probability_marginal_over_third"][arm])
            if qualifies and verdict != "accepted":
                self.disagreements.append({"kind": "qualified_offer_refused", "birth": birth, "raw_draw": draw, "verdict": verdict})
        require(len(self.entries) == self.reader.age - self.start
                and sum(row[5] == "accepted" for row in raw) == len(self.entries)
                and (tape is not None or self.terminal is not None), "The raw offers and menus have different chronological coverage")
        totals = phase_totals(self.phase, counts, entered=True, starting_birth=self.start, ending_birth=self.reader.age,
                              sum_raw_mass_across_stages=as_prices(stage_mass), sum_raw_mass_across_draws=as_prices(raw_mass),
                              sum_signed_legal_missing_payer_mass_across_draws=as_prices(missing_mass),
                              first_qualified_menu=next(({"after_birth": birth - 1, "next_birth": birth,
                                                            "raw_mass": entry["qualified_raw_mass"]}
                                                           for birth, entry in self.entries.items() if self.choices[birth]), None),
                              sum_missing_pair_marginal_mass_across_measured_draws=as_prices(pair_mass) if self.phase == "use" else None)
        return {"phase": self.phase, "menus": list(self.entries.values()), "raw_to_menu": links,
                "totals": totals, "irreversible": self.terminal, "disagreements": self.disagreements,
                "raw_sha256": tape["raw_sha256"] if tape else None}
