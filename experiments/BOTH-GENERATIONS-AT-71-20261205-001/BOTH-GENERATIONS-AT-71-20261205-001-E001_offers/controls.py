"""Exact same-payer comparisons at the sealed group-2 prefix through birth 71."""

import argparse
from copy import deepcopy
from functools import cache
import gzip
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from pathlib import Path
from subprocess import check_output
import sys
from time import perf_counter
from types import MappingProxyType


ROOT = Path(__file__).resolve().parents[3]
PRIOR = "REQUEST-AND-FURTHER-USE-20261205-001"
OLDER_FAMILY = f"{PRIOR}-E001_two_tests"
OLDER_CODE = Path("experiments", PRIOR, OLDER_FAMILY)
OLDER_RECORD = Path("research", PRIOR)
CLOSURE = "0df8f46fa0a547115446f38c02031701245773f7"
TAPE_SEAL = "1bf063ebf602413cba3251bb4f72175bc6d577b6"
REQUEST_PLAN = "1865be41f100416b3ee205ed5c7f5e4cf2a77a4f"
REQUEST_LOCK = "c2546362d29c8423c29a0393013d2d131738a925"
TAPE = Path("artifacts", PRIOR, OLDER_FAMILY, "physical", "group-2.json")
START, AGE, HOLDER = 51, 71, 46
EXPECTED_STAGE = "5d9923804a8bb14b7fd48407590ec64f957d7a864755598674a5bf11f0e26e23"
ANCESTRAL = ("intact", "omit_M", "omit_K", "omit_M_K", "omit_J", "requested_intact", "omit_D")
LOCAL = ("omit_51", "fresh_true", "fresh_null")


def load(name, path):
    spec = spec_from_file_location(name, ROOT / path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def check_closed(path):
    sealed = check_output(["git", "show", f"{CLOSURE}:{path.as_posix()}"], cwd=ROOT)
    if (ROOT / path).read_bytes() != sealed:
        raise ValueError(f"Inherited comparator differs from the closed record: {path}")


check_closed(OLDER_CODE / "request.py")
check_closed(OLDER_RECORD / "request" / "ancestry.py")
ancestry = load("b377_ancestry", OLDER_RECORD / "request" / "ancestry.py")
request, exact, require = ancestry.request, ancestry.exact, ancestry.require
Arm, paired = ancestry.Arm, ancestry.paired
R, R_SIGNS = ancestry.R, ancestry.R_SIGNS
Q, Q_SIGNS = ancestry.Q, ancestry.Q_SIGNS


def sealed_code(name, path):
    check_closed(path)
    return load(name, path)


def archived_tape():
    """Decode only the births and raw offers through 71."""
    branches = sealed_code("b377_known_branches", OLDER_CODE / "branches.py")
    b51 = branches.origin()
    raw = request.git_bytes(TAPE_SEAL, TAPE.as_posix())
    body = raw.decode("ascii")
    count = AGE - START
    require(body.startswith(f'{{"seed":{branches.SEED_START + 2},'), "The suffix is not sealed group 2")
    births = ancestry.normalized(branches._array_prefix(body, "births", count))
    events = branches._array_prefix(body, "accepted_events", count)
    rows = branches._array_prefix(body, "raw", events[-1]["raw_draw"])
    stage71 = b51["stage"] + births
    require(births[-1] == (12, 15, HOLDER) and tuple(events[-1]["held_pair"]) == (12, 15)
            and HOLDER not in set().union(*stage71[:-1])
            and set().union(*stage71) == set(range(HOLDER + 1))
            and exact.stamp(stage71) == events[-1]["stage_sha256"] == EXPECTED_STAGE,
            "The archived birth-71 holder, payer or stage differs")
    prefix = {"whole_source_stage": exact.stamp(b51["stage"]), "origin": b51["reference"],
              "raw": rows, "births": births, "accepted_events": events, "stage_sha256": EXPECTED_STAGE}
    return b51, prefix, {"path": TAPE.as_posix(), "seal": TAPE_SEAL, "sha256": sha256(raw).hexdigest(),
                        "accepted_suffix_births": count, "raw_offers_through_71": len(rows),
                        "raw_prefix_sha256": exact.stamp(rows)}


def physical_width(stage):
    return max(map(max, stage)) + 1


def verify_projection(arm, physical, raw):
    """Check both directions for all real states using the registered private lift."""
    width = physical_width(physical)
    real_names = arm.names(range(width))
    private = {name: (source, flip) for name, source, flip in arm.private_bits}
    private_names = set(private)
    reverse = {name: (source, 0) for source, name in enumerate(real_names)}
    require(len(set(real_names)) == width and set(real_names).isdisjoint(private_names)
            and (set(real_names) | private_names) == set().union(*arm.stage), "The fixed name map is not injective")
    mapped_real = [law for law in arm.stage if private_names.isdisjoint(law)]
    require(sorted(mapped_real) == sorted(map(arm.names, raw)), "A paid roster changes an uncut real law")
    reverse.update(private)
    checks = []
    for law in arm.stage:
        if private_names.isdisjoint(law):
            continue
        dependencies = sorted({reverse[v][0] for v in law})
        rows = []
        for values in product((0, 1), repeat=len(dependencies)):
            state = sum(bit << v for v, bit in zip(dependencies, values, strict=True))
            lifted = arm.lift(state)
            require(exact.bits(lifted, real_names) == exact.bits(state, range(width))
                    and paired.deep.law_holds(lifted, (law,)), "A private law restricts a complete real state")
            rows.append({"real": "".join(map(str, values)), "paid": exact.bits(lifted, law)})
        checks.append({"private_law": law, "real_dependencies": dependencies, "rows": rows})
    return {"real_names_in_order": real_names, "private_bits": arm.private_bits,
            "mapped_real_roster_checked": True, "private_law_lift_tables": checks}


def check_physical_start(book, b51):
    base, stage = b51["donor"], b51["stage"]
    gate = book.check(base)
    require(gate["passes"], "The archived starting layer failed the entire-stage gate")
    steps = [{"birth": 0, "gate": gate}]
    for age, event in enumerate(b51["events"], 1):
        gate = book.check(stage[:len(base) + age])
        require(gate["passes"] and gate["ordered_stage_sha256"] == event["stage_sha256"],
                "An archived actual ancestor no longer passes its whole-stage gate")
        steps.append({"birth": age, "law": event["knot"], "payer": event["held_pair"],
                      "payer_roster_indices": event["payer_roster_indices"], "gate": gate})
    return steps


def checked_b51():
    origin, arms, cuts, references = ancestry.frozen_origins()
    previous, _ = request.recorded(ancestry.PARENT_SEAL, (OLDER_RECORD / "request" / "receipt.json.gz").as_posix())
    regenerated = request.replay(REQUEST_PLAN, REQUEST_LOCK)
    chronology = json.loads(json.dumps(regenerated["primary_chronology"]))
    require(regenerated["paid_passes"] and chronology == previous["primary_chronology"]
            and json.loads(json.dumps(regenerated["chosen_context"])) == previous["chosen_context"],
            "Replaying B375 changed an inherited chronological paid receipt")
    return origin, arms, cuts, references, chronology


def local_b51_control(b51):
    sys.path.insert(0, str(ROOT / OLDER_CODE))
    try:
        module = sealed_code("b377_b51_fresh", OLDER_CODE / "fresh_pair.py")
    finally:
        sys.path.pop(0)
    control = module.Control(b51)
    require(control.selection["pair"] == (4, 6) and control.selection["private_names"] == (40, 41)
            and control.selection["final_writes"] == {"true": ((7, 19, 32), (7, 19)),
                                                       "null": ((32, 40, 41), (40, 41))},
            "The original matched private true/null option changed")
    return control


def check_local_suffix(b51, tape, book):
    fresh = local_b51_control(b51)
    omit = Arm("omit_51", b51["stage"][:-1], (), ())
    omit_origin = book.check(omit.stage)
    require(omit_origin["passes"], "The literal birth-51 omission fails at its initial stage")
    physical = b51["stage"]
    for age, (law, event) in enumerate(zip(tape["births"], tape["accepted_events"], strict=True), START + 1):
        row = omit.retain(book, age, law, tuple(event["held_pair"]), physical_width(physical), require_drawn=True)
        retained = fresh.advance(law, event)
        require(row["passes"] and row["drawn_used"] and retained["both_arms_lawful"],
                "A required literal or matched local comparison stopped before 71")
        physical += (law,)
    mapping = ((40, 2),)
    bits = ((40, 4, 1), (41, 32, 1))
    return {"omit_51": omit, "fresh_true": Arm("fresh_true", fresh.stages["true"], mapping, bits),
            "fresh_null": Arm("fresh_null", fresh.stages["null"], mapping, bits)}, {
                "literal_origin_gate": omit_origin, "literal_steps": omit.steps, "matched": fresh.summary()}


@cache
def fixed_prefix():
    b51, tape, tape_reference = archived_tape()
    origin, arms, cuts, references, initial_chronology = checked_b51()
    require(origin == b51["stage"] and tuple(arms) == ANCESTRAL, "The physical or paid B375 origins diverge")
    book = request.paid.old.GateBook()
    core_start = check_physical_start(book, b51)
    result = ancestry.replay(origin, arms, tape, ())
    require(all(arm.first_failure is None and len(arm.steps) == AGE - START for arm in arms.values()),
            "An ancestral paid roster stopped before the selected prefix")
    local, local_receipt = check_local_suffix(b51, tape, book)
    physical = origin + tape["births"]
    cuts = {"physical": (), **cuts, "omit_51": (32 + START - 1,), "fresh_true": (), "fresh_null": (32 + START - 1,)}
    arms = {"physical": Arm("physical", physical, (), ()), **arms, **local}
    stage_exports = {}
    layouts = {}
    source_readings = {}
    for name, arm in arms.items():
        raw = paired.erased(physical, cuts[name])
        proof = verify_projection(arm, physical, raw)
        layouts[name] = (arm.stage, arm.shifts, arm.private_bits, raw)
        stage_exports[name] = {**arm.export(), "stage_sha256": exact.stamp(arm.stage),
                               "raw_stage_sha256": exact.stamp(raw), "omitted_roster_indices": cuts[name],
                               "full_real_projection": proof}
        source_readings[name] = {label: ancestry.projections(raw, axes, arm.stage, arm)
                                 for label, axes in (("R", R), ("Q", Q))}
    for name in ("omit_51", "omit_M_K", "omit_D", "omit_J", "fresh_null"):
        require(set(R_SIGNS) <= source_readings[name]["R"]["open"]["paid"].keys(),
                "A necessary restoring comparison already excludes an R sign before the offer")
    receipt = {"birth": AGE, "holder": HOLDER, "physical_stage_sha256": exact.stamp(physical),
               "coverage": {"physical_births": AGE, "registered_ancestral_arms": len(ANCESTRAL),
                            "registered_literal_and_matched_arms": len(LOCAL), "total_rosters": len(arms),
                            "same_actual_payer_births_per_comparison_from_52": AGE - START},
               "B375_sources": references, "B376_tape": tape_reference, "B375_origin": b51["reference"],
               "starting_and_true_births_through_51": core_start, "B375_chronology": initial_chronology,
               "actual_births_52_to_71": result["actual_steps"],
               "ancestral_chronology_52_to_71": {name: arm.steps for name, arm in arms.items() if name in ANCESTRAL},
               "local_chronology": local_receipt, "rosters": stage_exports, "source_readings": source_readings,
               "gate_certificates": {**book.proofs, **result["gate_proofs"]}}
    return physical, MappingProxyType(layouts), MappingProxyType(cuts), receipt


def proposed(offer, width):
    knot = tuple(offer["knot"])
    payers = {tuple(offer[key]) for key in ("payer", "held_pair", "pair") if key in offer}
    require(len(payers) == 1, "Supply exactly one offered payer")
    payer, = payers
    require(len(knot) == 3 and knot == tuple(sorted(set(knot))) and all(type(v) is int and 0 <= v < width for v in knot)
            and HOLDER in knot and len(payer) == 2 and all(type(v) is int for v in payer)
            and payer == tuple(sorted(set(payer))) and set(payer) < set(knot),
            "The one-birth input needs an old three-name knot and one ascending paying pair")
    if "third" in offer:
        require(type(offer["third"]) is int and set(knot) - set(payer) == {offer["third"]},
                "The one-birth input specifies a different third name")
    return knot, payer


def ordered_reading(reading, width):
    axes = tuple(reading["axes"])
    choices = reading.get("words", reading.get("signs", reading.get("lost_by_bin")))
    if choices is None:
        choices = reading["word"], reading["complement"]
    words = tuple(choices)
    require(len(axes) == len(set(axes)) == 4 and all(type(v) is int and 0 <= v < width for v in axes)
            and len(words) == 2 and all(len(word) == 4 and set(word) <= {"0", "1"} for word in words)
            and words[0].translate(exact.FLIP) == words[1], "The selected reading needs four real names and both signs")
    slot = reading.get("slot", axes.index(HOLDER) if HOLDER in axes else None)
    require(type(slot) is int and 0 <= slot < len(R) and axes == R[:slot] + (HOLDER,) + R[slot + 1:],
            "The target must replace its registered R slot by holder 46")
    return axes, words, slot


class Controls:
    """Hold eleven fixed histories and evaluate one offered payer at a time."""

    def __init__(self, origin=None):
        self.stage, self._layouts, self.cuts, self._prefix = fixed_prefix()
        if origin is not None:
            if isinstance(origin, dict):
                origin = origin["stage"]
            require(ancestry.normalized(origin) == self.stage, "The supplied offer origin differs from the sealed prefix")
        self.width = physical_width(self.stage)
        self.rosters = MappingProxyType({name: layout[0] for name, layout in self._layouts.items()})
        self._gate_knot = None
        self._gate_book = None
        self._gate_offers = {}

    def prefix_receipt(self):
        return deepcopy(self._prefix)

    def _arm(self, name):
        return Arm(name, *self._layouts[name][:3])

    def gate(self, offer, *, include_certificates=False):
        """Test the specified real payer and the whole stage of each payable arm."""
        knot, payer = proposed(offer, self.width)
        require(knot not in self.stage, "The nominated physical knot has already been written")
        if self._gate_knot != knot:
            self._gate_knot = knot
            self._gate_book = request.paid.old.GateBook()
            self._gate_offers.clear()
        if payer not in self._gate_offers:
            arms = {}
            for name in self.rosters:
                arm = self._arm(name)
                row = arm.retain(self._gate_book, AGE + 1, knot, payer, self.width, require_drawn=True)
                require(row["passes"] == row["drawn_used"] and row["before_sha256"] == exact.stamp(self.rosters[name]),
                        "A paid offer changes the prefix or substitutes a different payer")
                row["required_payer_donor_indices"] = [i for i, law in enumerate(self.rosters[name])
                                                        if set(row["mapped_drawn"]) <= set(law)]
                require(bool(row["required_payer_donor_indices"]) == row["drawn_held"],
                        "A payer availability receipt disagrees with its fixed roster")
                arms[name] = row
            self._gate_offers[payer] = {"birth": AGE + 1, "knot": knot, "payer": payer, "proof_prefix_sha256": EXPECTED_STAGE,
                                       "passes": all(row["passes"] for row in arms.values()), "arms": arms}
        result = self._gate_offers[payer]
        if "payer_roster_indices" in offer:
            require(list(offer["payer_roster_indices"]) == result["arms"]["physical"]["required_payer_donor_indices"],
                    "The offered payer donor indices differ from the frozen physical prefix")
        if include_certificates:
            keys = {row["gate"]["gate_key"] for row in result["arms"].values() if "gate" in row}
            result = {**result, "gate_certificates": {key: self._gate_book.proofs[key] for key in sorted(keys)}}
        return deepcopy(result)

    def score(self, offer, reading, gates=None):
        """Read the four-name loss and each ancestral restriction in both phases."""
        knot, payer = proposed(offer, self.width)
        checked = self.gate(offer)
        if gates is not None:
            require(tuple(gates["knot"]) == knot and tuple(gates["payer"]) == payer
                    and gates["proof_prefix_sha256"] == EXPECTED_STAGE,
                    "The supplied gate receipt is for a different offered payer")
        axes, words, slot = ordered_reading(reading, self.width)
        panels = {}
        for name, layout in self._layouts.items():
            arm, raw = self._arm(name), layout[3]
            raw_after = raw + (knot,)
            paid_after = (arm.stage + (arm.names(knot),)) if checked["arms"][name]["passes"] else None
            phases = {}
            for phase, raw_stage, paid_stage in (("before", raw, arm.stage), ("after", raw_after, paid_after)):
                phases[phase] = {label: ancestry.projections(raw_stage, names, paid_stage, arm)
                                 for label, names in (("target", axes), ("R", R), ("Q", Q))}
            after = phases["after"]["target"]
            signs = {mode: {branch: [word in goals for word in words] for branch, goals in table.items()}
                     for mode, table in after.items()}
            signed_raw = []
            for word in words:
                model = after["open"]["raw"].get(word)
                state = None if model is None else int(model, 16)
                signed_raw.append(None if state is None else {"state": model, "R": exact.bits(state, R),
                                                               "Q": exact.bits(state, Q)})
            full_signed = ancestry.signed_lifts(raw_after, self.stage + (knot,), paid_after,
                                                 [self.stage[i] for i in self.cuts[name]], arm, axes, words,
                                                 after, signed_raw)
            restores = all(signs["open"]["raw"])
            panels[name] = {"tables": phases, "signed_availability": signs, "full_signed": full_signed,
                            "restores": restores, "only_R": restores and not any(signs["R_only"]["raw"]),
                            "only_Q": restores and not any(signs["Q_only"]["raw"])}
        true = panels["physical"]["tables"]
        before = tuple(true["before"]["target"]["open"]["raw"])
        after = tuple(true["after"]["target"]["open"]["raw"])
        shape = exact.quartet_shape(sum(1 << int(word, 2) for word in after))
        exact_loss = len(before) == 16 and set(before).difference(after) == set(words) and shape["is_knot"]
        old_raw = (all(not any(panels[key]["signed_availability"]["open"]["raw"]) for key in ("omit_M", "omit_K"))
                   and all(panels[key]["only_R"] and panels[key]["only_Q"] for key in ("omit_M_K", "omit_D", "omit_J")))
        local_raw = panels["omit_51"]["only_R"] and panels["fresh_null"]["only_R"]
        old_paid = old_raw and all(checked["arms"][name]["passes"] for name in ("physical", *ANCESTRAL))
        local_paid = local_raw and all(checked["arms"][name]["passes"] for name in ("physical", *LOCAL))
        absent_true = all(not any(panels[name]["signed_availability"]["open"]["raw"])
                          for name in ("physical", "intact", "requested_intact", "fresh_true"))
        return {"birth": AGE + 1, "knot": knot, "payer": payer, "axes": axes, "words": words, "slot": slot,
                "full_16_to_14": exact_loss, "canonical_shape": shape, "direct": HOLDER in knot,
                "retains_32": 32 in axes, "archived_101_axes": axes == (0, 3, 32, 46),
                "raw_local": local_raw, "raw_ancestral": old_raw, "paid_local": local_paid,
                "paid_ancestral": old_paid, "paid_coverage": checked["passes"],
                "paid_both": exact_loss and absent_true and old_paid and local_paid,
                "gates": checked, "arms": panels}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, help="Write the archived prefix receipt")
    args = parser.parse_args()
    started = perf_counter()
    controls = Controls()
    receipt = controls.prefix_receipt()
    if args.out:
        raw = (json.dumps(receipt, indent=2) + "\n").encode()
        args.out.write_bytes(gzip.compress(raw, mtime=0) if args.out.suffix == ".gz" else raw)
    print(json.dumps({"birth": AGE, "sha256": receipt["physical_stage_sha256"],
                      "rosters": {key: row["stage_sha256"] for key, row in receipt["rosters"].items()},
                      "elapsed_seconds": round(perf_counter() - started, 3)}))


if __name__ == "__main__":
    main()
