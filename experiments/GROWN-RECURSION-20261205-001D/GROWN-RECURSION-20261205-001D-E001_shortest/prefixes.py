"""Enumerate only fresh-introduction and immediate-use paths. No sampler is called."""

from collections import defaultdict
from copy import deepcopy
from fractions import Fraction
from functools import cache
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
from pathlib import Path
from subprocess import check_output
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
B = "GROWN-RECURSION-20261205-001B"
B_CODE = "294cccad2746a4905ff20fb89e0d6e33f4f5cd1d"
B_SAMPLE = "e0e9af3e20433c6290795083fc3a2ed225125fa2"
B_EXPERIMENT = Path("experiments") / B / f"{B}-E001_free"
B_ARTIFACT = Path("artifacts") / B / f"{B}-E001_free"
BASE_BIRTH = 58
PHASES = (1, 2)
LOCAL_SECOND = {"omit_51": "omit_second", "fresh_true": "fresh_true_second", "fresh_null": "fresh_null_second"}


def sealed(revision, relative):
    raw = check_output(["git", "show", f"{revision}:{relative.as_posix()}"], cwd=ROOT)
    return raw, {"commit": revision, "path": relative.as_posix(), "sha256": sha256(raw).hexdigest()}


@cache
def inherited(name):
    relative = B_EXPERIMENT / f"{name}.py"
    raw, _ = sealed(B_CODE, relative)
    path = ROOT / relative
    if path.read_bytes() != raw:
        raise ValueError(f"B code differs from its seal: {relative}")
    spec = spec_from_file_location(f"shortest_d_b_{name}", path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def pair_indices(stage):
    result = defaultdict(list)
    for index, law in enumerate(stage):
        for pair in combinations(law, 2):
            result[pair].append(index)
    return dict(result)


def closed_pairs(stage):
    """Index the two-old-law obstruction for each prospective fresh payer."""
    result = defaultdict(list)
    for shared, members in pair_indices(stage).items():
        thirds = sorted((next(v for v in stage[i] if v not in shared), i) for i in members)
        for (x, i), (z, j) in combinations(thirds, 2):
            result[x, z].append({"common_pair": shared, "stage_indices": (i, j)})
    return dict(result)


def ratio(value):
    return [value.numerator, value.denominator]


def event(stage, law, pair, birth):
    third, = set(law) - set(pair)
    indices = pair_indices(stage).get(pair, ())
    require(indices and law not in stage, "Enumerated spelling is not an unwritten held-pair offer")
    return {"birth": birth, "absolute_birth": birth, "birth_offset": BASE_BIRTH,
            "local_birth": birth - BASE_BIRTH, "held_pair": list(pair), "third": third,
            "knot": list(law), "verdict": "accepted", "payer_roster_indices": list(indices),
            "stage_sha256": inherited("menu").stamp(stage + (law,)),
            "origin": "licensed_alternate", "drawn": False, "raw_draw": None}


def offered_key(offer):
    return tuple(offer["knot"]), tuple(offer["held_pair"]), offer["third"]


def mark_at(choice, birth):
    """Count one raw spelling even if several readings qualify."""
    require(bool(choice["panels"]), "Paid spelling has no qualifying reading")
    first = min(choice["panels"], key=lambda row: (row["holder"], row["slot"], tuple(row["axes"]), tuple(row["lost"])))
    return {"birth": birth, "knot": choice["knot"], "payer": choice["payer"],
            **{key: first[key] for key in ("holder", "holder_birth", "slot", "axes")},
            "words": tuple(first["lost"])}


def compact_menu(raw):
    paid = sorted(raw["qualified"], key=lambda row: (row["knot"], row["payer"], row["third"]))
    keys = {(tuple(row["knot"]), tuple(row["payer"]), row["third"]) for row in paid}
    require(len(keys) == len(paid), "The same raw spelling was counted twice")
    mass = Fraction(9 * len(paid), 10 * raw["distinct_held_pairs"] * raw["width"])
    require(list(raw["exact_raw_mass"]) == ratio(mass), "Raw mass differs from the registered proposal weights")
    return {key: raw[key] for key in ("next_birth", "pre_stage_sha256", "width", "distinct_held_pairs",
            "old_payable_aliases", "structural_candidates", "pure_signed", "refused_signed_spellings", "rejections")} | {
            "permanent_zero": raw.get("permanent_zero"), "qualified": paid, "exact_raw_mass": ratio(mass)}


class Prefix:
    """One already authenticated mark and its exact retained histories."""

    def __init__(self, source, reader, births, events, phase):
        require(phase in PHASES, "Only the first two shortest transfers are implemented")
        require(reader.stage == source["base"] + births and reader.age == len(births) == len(events)
                and len(reader.arms) == (11 if phase == 1 else 14),
                "Marked source does not match its chronological history")
        self.source, self.reader, self.births, self.events, self.phase = source, reader, births, events, phase
        self.stage = reader.stage
        self.held = pair_indices(self.stage)
        self.indices = {role: pair_indices(arm.stage) for role, arm in reader.arms.items()}
        self.blocked = {role: closed_pairs(arm.stage) for role, arm in reader.arms.items()}
        self.book = inherited("menu").gate_book()
        self.reader.book = self.book

    @classmethod
    def source_58(cls):
        source = inherited("physical").fixed()
        source = {**source, "base": tuple(map(tuple, source["base"]))}
        births, events = tuple(map(tuple, source["births"])), tuple(source["events"])
        reader = inherited("receiving").first_start(source["base"], births, events)
        root = cls(source, reader, births, events, phase=1)
        require(len(root.held) == 176 and max(map(max, root.stage)) == 44, "Birth-58 root changed")
        return root

    def fresh(self, payer):
        """Return the exact fresh gate on every lawful founding arm."""
        age, width = self.reader.age + 1, 1 + max(map(max, self.stage))
        knot = (*payer, width)
        offer = event(self.stage, knot, payer, age)
        payments = {}
        for role, arm in self.reader.arms.items():
            require(arm.first_failure is None, "Fresh screen must begin on a lawful enrolled history")
            mapped, mapped_knot = arm.names(payer), arm.names(knot)
            require(tuple(sorted(set(mapped_knot))) == mapped_knot
                    and mapped_knot[-1] == width + len(arm.private_bits) > max(map(max, arm.stage)),
                    "A comparison maps the fresh distinction onto a written or reserved name")
            donors = self.indices[role].get(mapped)
            closure = self.blocked[role].get(mapped)
            result = {"mapped_payer": mapped, "mapped_knot": mapped_knot}
            if not donors:
                result.update(passes=False, reason="same_payer_unavailable")
            elif closure:
                result.update(passes=False, reason="required_mixed_word_lost", donor_indices=donors,
                              obstruction=closure)
            else:
                result.update(passes=True, donor_indices=donors)
            payments[role] = result
        physical_legal = payments["physical"]["passes"]
        offer["verdict"] = "accepted" if physical_legal else "rejected"
        return {"offer": offer, "payments": payments, "physical_legal": physical_legal,
                "all_paid": all(row["passes"] for row in payments.values()),
                "exact_raw_mass": ratio(Fraction(1, 10 * len(self.held)))}

    def native_intro(self, introduction, observed=None):
        """Replay ordinary gates on fixture controls and every successful menu path."""
        offer = introduction["offer"] if observed is None else observed
        require(offered_key(offer) == offered_key(introduction["offer"]), "Archive differs from its calibrated intro")
        law, payer, _ = offered_key(offer)
        if not introduction["physical_legal"]:
            check = self.book.check(self.stage + (law,))
            require(not check["passes"], "Fresh obstruction disagrees with the full physical gate")
            return None, {"physical": check}
        clone = deepcopy(self.reader, {id(self.book): self.book})
        result = clone.observe(offer["birth"], law, self.stage + (law,), offer=offer)
        require(result is None, "A distinction cannot be reused when it is introduced")
        exact = self.payment_steps(clone)[-1]["arms"]
        for name, row in introduction["payments"].items():
            require(row["passes"] == exact[name]["passes"], f"Fresh gate contradicts the native gate at {name}")
            if row["passes"]:
                require(exact[name]["drawn_used"] and exact[name]["required_payer"] == row["mapped_payer"],
                        "Native gate substituted an exact payer")
        return clone, exact

    def payment_steps(self, reader):
        return reader.steps if self.phase == 1 else reader.retained_steps

    def menu_at_intro(self, introduction):
        if not introduction["all_paid"]:
            return None
        raw = introduction["offer"]
        law, _, holder = offered_key(raw)
        age = raw["birth"]
        arms = {role: arm.fork(role) for role, arm in self.reader.arms.items()}
        for arm in arms.values():
            arm.stage += (arm.names(law),)
        menu = inherited("menu")
        if self.phase == 1:
            spec = menu.first()
        else:
            conf = self.reader.settings
            spec = menu.second(conf["S"], conf["S_words"], conf["h1"])
        return compact_menu(menu.build(self.stage + (law,), {holder: age}, self.reader.cuts, arms, spec, book=self.book))

    def play(self, intro_reader, choice):
        """Run the ordinary observed-style reader and its deterministic tie rule."""
        mark = mark_at(choice, intro_reader.age + 1)
        offer = event(intro_reader.stage, tuple(choice["knot"]), tuple(choice["payer"]), mark["birth"])
        require(offer["third"] == choice["third"], "Paid menu permuted its third")
        trial = deepcopy(intro_reader, {id(self.book): self.book})
        decision = trial.observe(mark["birth"], tuple(offer["knot"]), intro_reader.stage + (tuple(offer["knot"]),), offer=offer)
        key = inherited("receiving").comparison_key
        require(decision is not None and key(mark) == key(decision)
                and tuple(decision["axes"]) == tuple(mark["axes"]) and decision["holder_birth"] == mark["holder_birth"],
                "An enumerated signed spelling or its deterministic tie fails the native chronological reader")
        return trial, decision, offer

    def prepare(self, trial, decision, intro_offer, closing_offer):
        """Prepare only the deterministic marked reading on this physical spelling."""
        births = self.births + (tuple(intro_offer["knot"]), tuple(closing_offer["knot"]))
        events = self.events + (intro_offer, closing_offer)
        if self.phase == 1:
            prepared = inherited("receiving")._prepare(
                self.source["base"], births, events, trial, decision, archived_fixture=True)
            nxt = (Prefix(self.source, prepared["reader"], births, events, 2) if prepared["passes"] else None)
            return prepared["enrollment"], nxt
        local = prepare_second(self.source, trial, births, closing_offer, decision)
        return local, None


def prepare_second(source, trial, births, offer, decision):
    """Record the 17-history source disposition without testing a later write."""
    old = inherited("receiving")
    settings = old.first._fixed_origin()["configuration"]
    base, stage = source["base"], trial.stage
    age = decision["birth"]
    next_spec = {**settings, "birth": age, "R": decision["axes"], "R_words": decision["words"],
                 "N": tuple(offer["knot"]), "N_payer": tuple(offer["held_pair"]), "N_third": offer["third"],
                 "source_holder": decision["holder"], "g": decision["holder"], "replaced_slot": decision["slot"],
                 "stage_sha256": offer["stage_sha256"], "width": 1 + max(map(max, stage))}
    local = old.transfer.prepare_local(base, births, next_spec, offer)
    receipt = {"mark": {key: decision[key] for key in old.MARK_FIELDS}, "offer": offer,
               "source": next_spec, "preparation_status": local["status"], "passes": local["passes"],
               "local_preparation": local.get("selection"), "eligible_anchor_count": local["eligible_count"],
               "local_anchor_attempts": local["attempts"], "observed_mark": False}
    if local["passes"]:
        index = len(base) + age - 1
        new_cuts = {LOCAL_SECOND[name]: indices for name, indices in (("omit_51", (index,)), ("fresh_true", ()),
                                                                         ("fresh_null", (index,)))}
        layouts = {**{role: arm.export() for role, arm in trial.arms.items()},
                   **{LOCAL_SECOND[name]: layout for name, layout in local["layouts"].items()}}
        cuts = trial.cuts | new_cuts
        require(len(layouts) == len(cuts) == 17 and set(cuts) == set(layouts), "A third source requires 17 histories")
        receipt.update(cuts=cuts, paid_layouts=layouts, earlier_alignment=trial.settings,
                       new_payment_gates=local["gate_proofs"], new_projection_checks=local["projection"])
    return receipt


def sweep(prefix):
    """Exhaustively enumerate one shortest two-birth window on a frozen source."""
    rows, continued = [], []
    mass, prepared_mass = Fraction(), Fraction()
    for payer in sorted(prefix.held):
        begin = perf_counter()
        intro = prefix.fresh(payer)
        menu = prefix.menu_at_intro(intro)
        record = {"introduction": intro, "next_use_menu": menu, "mark_preparations": []}
        if menu and menu["qualified"]:
            native, payments = prefix.native_intro(intro)
            record["native_introduction_gates"] = payments
            single_path_mass = Fraction(*intro["exact_raw_mass"]) * Fraction(
                9, 10 * menu["distinct_held_pairs"] * menu["width"])
            for choice in menu["qualified"]:
                trial, chosen, offer = prefix.play(native, choice)
                enrollment, nxt = prefix.prepare(trial, chosen, intro["offer"], offer)
                marked = {"choice": offered_key(offer), "mark": chosen, "preparation": enrollment,
                          "consecutive_raw_sequence_mass": ratio(single_path_mass)}
                record["mark_preparations"].append(marked)
                if nxt is not None:
                    continued.append(((payer, offered_key(offer)), nxt, single_path_mass))
                if enrollment["preparation_status"] in ("funded_local_source", "enrolled"):
                    prepared_mass += single_path_mass
                mass += single_path_mass
        rows.append({**record, "elapsed_seconds": perf_counter() - begin})
    return {"phase": prefix.phase, "source_birth": prefix.reader.age,
            "source_stage_sha256": inherited("menu").stamp(prefix.stage),
            "fresh_spellings": len(rows), "physical_fresh_spellings": sum(row["introduction"]["physical_legal"] for row in rows),
            "paid_fresh_spellings": sum(row["introduction"]["all_paid"] for row in rows),
            "qualified_paths": sum(len(row["mark_preparations"]) for row in rows),
            "prepared_paths": sum(prepared["preparation"]["preparation_status"] == "funded_local_source"
                                  for row in rows for prepared in row["mark_preparations"]), "rows": rows,
            "qualified_consecutive_raw_sequence_mass": ratio(mass),
            "prepared_consecutive_raw_sequence_mass": ratio(prepared_mass)}, continued
