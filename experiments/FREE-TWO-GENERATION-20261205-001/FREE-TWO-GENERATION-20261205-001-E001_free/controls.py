"""Build the archived birth-99 source and replay exact payers in eleven histories."""

import argparse
from contextlib import ExitStack
from copy import deepcopy
from functools import cache
import gzip
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations, product
import json
from pathlib import Path
from subprocess import check_output
from time import perf_counter


ROOT = Path(__file__).resolve().parents[3]
DIRECT = "DIRECT-DEEP-REUSE-20261205-001"
PAIRED = "PAIRED-SOURCE-GROWTH-20261205-001"
OLDER_REQUEST = "REQUEST-AND-FURTHER-USE-20261205-001"
ARCHIVE = f"artifacts/{DIRECT}/{DIRECT}-E001_direct"
UPPER_SEAL = "fc18fbfec51c7dc89f395eb28b792bc6d3f6120f"
INTERPRETATION_SEAL = "1892d54410f291b4dda81eb3b2bc5326ce3a0267"
PREFIX_SHA256 = "b6ff40d5f36fb2c623f2c02592beac011d4b8c4a999ee0b6cdbb001df18ac7c3"
GROUP, SOURCE_BIRTH, M, K, J, D_INDEX = 6, 99, 18, 22, 13, 4
D, N, N_PAYER, N_THIRD, HOLDER = (1, 11, 21), (11, 42, 45), (42, 45), 11, 45
Q, Q_WORDS = (0, 1, 6, 10), ("0101", "1010")
R, R_WORDS = (0, 1, 45, 10), ("0111", "1000")
ANCESTRAL = ("intact", "omit_M", "omit_K", "omit_M_K", "omit_J", "requested_intact", "omit_D")
LOCAL = ("omit_51", "fresh_true", "fresh_null")  # Historical label omit_51 means omit the intermediate birth, here 99.


def load(name, filename):
    spec = spec_from_file_location(name, ROOT / filename)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


paired = load("b379_paired", f"experiments/{PAIRED}/{PAIRED}-E001_free/paired.py")
request = load("b379_request", f"experiments/{OLDER_REQUEST}/{OLDER_REQUEST}-E001_two_tests/request.py")
actual, deep, exact, paid, require = paired.actual, paired.deep, paired.read, paired.paid, paired.require
Arm = request.Arm


def archive(seal, path):
    raw = check_output(["git", "show", f"{seal}:{path}"], cwd=ROOT)
    return raw, {"path": path, "seal": seal, "sha256": sha256(raw).hexdigest()}


def record(seal, path):
    raw, reference = archive(seal, path)
    return json.loads(gzip.decompress(raw) if path.endswith(".gz") else raw), reference


def array_prefix(raw, name, count):
    start = f'"{name}":['
    at = raw.index(start) + len(start)
    decode = json.JSONDecoder().raw_decode
    values = []
    for i in range(count):
        if i:
            require(raw[at] == ",", f"The sealed {name} array ends before its required prefix")
            at += 1
        value, at = decode(raw, at)
        values.append(value)
    return values


def width(stage):
    return max(map(max, stage)) + 1


def plain(value):
    return json.loads(json.dumps(value))


def validate_offer(before, law, offer, age):
    payer = tuple(offer["held_pair"])
    donors = [i for i, earlier in enumerate(before) if set(payer) < set(earlier)]
    require(offer.get("absolute_birth", offer.get("birth")) == age and offer["verdict"] == "accepted"
            and tuple(offer["knot"]) == law == tuple(sorted((*payer, offer["third"])))
            and len(set(law)) == 3 and law not in before and max(law) <= width(before)
            and donors and donors == offer["payer_roster_indices"]
            and exact.stamp(before + (law,)) == offer["stage_sha256"], "An accepted physical draw differs from its history")
    return payer


def archived_prefix():
    donor, donor_ref = record(UPPER_SEAL, f"{ARCHIVE}/donors/group-6.json")
    archived, control_ref = record(UPPER_SEAL, f"{ARCHIVE}/source-control/group-6.json.gz")
    raw, tape_ref = archive(UPPER_SEAL, f"{ARCHIVE}/later/group-6.json")
    body = raw.decode("ascii")
    events = array_prefix(body, "accepted_events", SOURCE_BIRTH)
    accepted = [row for row in array_prefix(body, "raw", events[-1]["raw_draw"]) if row[5] == "accepted"]
    births = exact.laws_of(array_prefix(body, "births", SOURCE_BIRTH))
    base = exact.laws_of(donor["base"])
    require(len(base) == 30 and base[D_INDEX] == D and exact.stamp(base + births) == PREFIX_SHA256
            and births[M - 1] == (3, 7, 28) and births[K - 1] == (6, 13, 21)
            and births[J - 1] == (20, 27, 28) and births[-1] == N, "The archived donor or its source roles differ")
    stage = base
    for age, (law, event, row) in enumerate(zip(births, events, accepted, strict=True), 1):
        payer = validate_offer(stage, law, event, age)
        require(row == [event["raw_draw"], age, list(payer), event["third"], list(law), "accepted", event["gate_reason"]],
                "An accepted event differs from the sealed raw draw")
        stage += (law,)
    final = events[-1]
    require(tuple(final["held_pair"]) == N_PAYER and final["third"] == N_THIRD and N_THIRD != HOLDER
            and final["raw_draw"] == 275 and width(stage) == width(stage[:-1]) == 58,
            "The intermediate birth no longer has the archived actual payer, drawn third and width")
    raw_readings, readings_ref = archive(UPPER_SEAL, f"{ARCHIVE}/later-readings/group-6.json.gz")
    reading = array_prefix(gzip.decompress(raw_readings).decode("ascii"), "readings", SOURCE_BIRTH - M)[-1]
    loss, = [row for row in reading["losses"] if tuple(row["axes"]) == R and tuple(row["lost_by_bin"]) == R_WORDS]
    require(reading["birth"] == SOURCE_BIRTH, "The archived selected source reading occurs at a different birth")
    return base, births, events, archived, loss, [donor_ref, control_ref, tape_ref, readings_ref]


def replay_inherited(base, births, events, archived, loss):
    source = archived["source"]
    require(source["source_birth"] == M and source["starting_index"] == D_INDEX
            and (tuple(source["quartet"]), tuple(source["old_excluded"])) == (Q, Q_WORDS),
            "The original source chooses a different quartet, lower knot or signs")
    founder, = actual.formation(base, births[:M], source, events[:M])
    comparison = actual.parent_module("paid").Paid(base, births[:M], source, events[:M])
    j = actual.Actual(base, births[:M], source, events[:M], founder)
    baseline, j_source = comparison.prepare(False), j.lock()
    require(baseline["passes"] and j_source["passes"] and founder["founder_birth"] == J
            and plain(baseline["selection"]) == archived["source_decision"]["baseline"]
            and plain(j_source["selection"]) == archived["source_decision"]["J_choice"],
            "An inherited paid source setup differs from the pre-growth enrollment")
    replay = paired.Paired(base, births[:M], source, comparison, j)
    for age in range(M + 1, SOURCE_BIRTH + 1):
        law, offer = births[age - 1], events[age - 1]
        replay.advance(age, law, offer, comparison.advance(law, offer)["baseline"], j.advance(law, offer))
    result = replay.test(loss)
    require(replay.first_repeat["birth"] == K and result["primary"] and result["all_actual_post_M"]
            and result["all_six_actual_at_N"] and result["survivors_and_supports"] == [(34, 34), (34, 34)],
            "The archived positive no longer supplies a complete intermediate source")
    alias = {"intact": "keep_M_K", "omit_M": "omit_M", "omit_K": "omit_K", "omit_M_K": "omit_M_K",
             "omit_J": "omit_J", "requested_intact": "keep_M_K", "omit_D": "omit_D"}
    q = comparison.setups["baseline"]
    c, h = (baseline["selection"][key] for key in ("c", "h"))
    older = (((q.boundary, q.extra),), ((q.boundary, c, 1), (q.boundary + 1, h, 0), (q.boundary + 2, h, 1)))
    intro = (((j.g, 1),), ((j.g, founder["founder_payer"][0], 1),))
    states = {phase: {name: (snap["paid"][key], *(intro if name == "omit_J" else older))
                      for name, key in alias.items()} for phase, snap in (("before", replay.before), ("after", replay.after))}
    match, ref_m = record(INTERPRETATION_SEAL, f"research/{DIRECT}/paired_source/receipt.json.gz")
    separate, ref_d = record(INTERPRETATION_SEAL, f"research/{DIRECT}/near_99_paid/receipt.json")
    accepted = match["comparisons"]
    endings = {a: accepted[b]["suffix"][-1]["gate"]["ordered_stage_sha256"]
               for a, b in (("intact", "actual_with_22"), ("omit_M", "omit_M_with_22"),
                            ("omit_K", "actual_without_22"), ("omit_M_K", "omit_M_without_22"))}
    endings.update(omit_D=separate["chronology"][-1]["D"]["stage_sha256"],
                   omit_J=separate["chronology"][-1]["J"]["stage_sha256"], requested_intact=endings["intact"])
    require(endings == {name: exact.stamp(state[0]) for name, state in states["after"].items()},
            "The reconstructed ancestral endpoints differ from the archived independent checks")
    b15 = separate["chronology"][14]
    require(b15["actual"]["payer"] == [1, 21] and b15["lower_prefix"]["payer"] == [13, 21],
            "The inherited lower-cut payer disposition differs")
    report = {"first_repeat": replay.first_repeat, "source_check": replay.uses[-1], "paid_prefixes": replay.receipts(),
              "through_M_templates": {"M_D": baseline["selection"], "J": j_source["selection"]},
              "inherited_D_b15": {"actual": b15["actual"], "lower_prefix": b15["lower_prefix"]},
              "matched_D_intact_shares_ancestral_intact": True, "ancestral_endpoints": endings}
    return states, report, [ref_m, ref_d]


def matched_local(physical_before, physical_after, old_knots, book):
    boundary = width(physical_before)
    p, q = boundary, boundary + 1
    require(boundary == width(physical_after), "A fresh intermediate birth uses a different private-name clock")
    source_names = set(R + Q + N).union(*old_knots)
    eligible = sorted({pair for law in physical_before for pair in combinations(law, 2)
                       if pair[-1] < len(exact.ORIGINALS) and source_names.isdisjoint(pair)})
    attempts = []
    selection = None
    for rank, (a, b) in enumerate(eligible, 1):
        roster = physical_before
        trial = {"rank": rank, "anchors": (a, b), "common": [], "arms": {}}
        attempts.append(trial)
        for size, law, payer in ((p, (a, b, p), (a, b)), (q, (a, p, q), (a, p))):
            row = deep.paid_step(book, roster, law, size, payer, "introduce_private_name")
            trial["common"].append(row)
            if not row["passes"]:
                break
            roster += (law,)
        if len(trial["common"]) != 2 or not all(row["passes"] for row in trial["common"]):
            continue
        null_law = (N_THIRD, p, q)
        trial["arms"]["fresh_true"] = deep.paid_step(book, roster, N, q + 1, N_PAYER, "retain_intermediate")
        trial["arms"]["fresh_null"] = deep.paid_step(book, roster, null_law, q + 1, (p, q), "replace_intermediate")
        if not all(row["passes"] for row in trial["arms"].values()):
            continue
        sensitivity = deep.paid_step(book, roster, (HOLDER, p, q), q + 1, (p, q), "retain_affected_holder_sensitivity")
        selection = {"rank": rank, "anchors": (a, b), "private_names": (p, q), "exact_drawn_third": N_THIRD,
                     "affected_holder_in_real_payer": HOLDER, "holder_sensitivity": sensitivity,
                     "true": trial["arms"]["fresh_true"], "null": trial["arms"]["fresh_null"]}
        move = ((p, 2),)
        bits = ((p, a, 1), (q, N_THIRD, 1))
        sides = {"before": {label: (roster, move, bits) for label in ("fresh_true", "fresh_null")},
                 "after": {"fresh_true": (roster + (N,), move, bits), "fresh_null": (roster + (null_law,), move, bits)}}
        break
    require(selection is not None and selection["anchors"] == (4, 8) and selection["rank"] == 6,
            "The registered exact-third matched source pair fails or changes rank")
    return sides, {"eligible_count": len(eligible), "attempts": attempts, "selection": selection}


def layout_proof(arm, physical, raw):
    n = width(physical)
    real_names = arm.names(range(n))
    private = {name: (ref, flip) for name, ref, flip in arm.private_bits}
    real = {name: ref for ref, name in enumerate(real_names)}
    require(len(real) == n and real.keys().isdisjoint(private)
            and set(real).union(private) == set().union(*arm.stage), "The paid name injection no longer covers its roster")
    require(sorted(law for law in arm.stage if private.keys().isdisjoint(law)) == sorted(map(arm.names, raw)),
            "A paid arm changes a retained real law")
    dependencies = real | {name: ref for name, (ref, _) in private.items()}
    tables = []
    for law in arm.stage:
        if private.keys().isdisjoint(law):
            continue
        refs = sorted({dependencies[name] for name in law})
        rows = []
        for bits in product((0, 1), repeat=len(refs)):
            state = sum(bit << ref for ref, bit in zip(refs, bits, strict=True))
            lift = arm.lift(state)
            require(exact.bits(lift, real_names) == exact.bits(state, range(n)) and deep.law_holds(lift, (law,)),
                    "A fixed private write changes or excludes a complete real state")
            rows.append(("".join(map(str, bits)), exact.bits(lift, law)))
        tables.append({"private_law": law, "real_dependencies": refs, "lift_rows": rows})
    return {"real_name_map": real_names, "private_bits": arm.private_bits, "private_law_lifts": tables,
            "full_projection_exact": True}


def cuts_for(base):
    def birth(age):
        return len(base) + age - 1

    return {"physical": (), "intact": (), "omit_M": (birth(M),), "omit_K": (birth(K),),
            "omit_M_K": (birth(M), birth(K)), "omit_J": (birth(J),), "requested_intact": (), "omit_D": (D_INDEX,),
            "omit_51": (birth(SOURCE_BIRTH),), "fresh_true": (), "fresh_null": (birth(SOURCE_BIRTH),)}


def removed_at(stage, cut):
    return tuple(stage[i] for i in cut if i < len(stage))


def read_table_pairs(snapshot, axes, words):
    """Independently read each sign under each reinstatement, then lift full real states."""
    labels = {"target": tuple(axes), "R": R, "Q": Q}
    rules = {"open": (), "R_only": ((R, R_WORDS),), "Q_only": ((Q, Q_WORDS),)}
    n = snapshot["width"]
    result = {}
    for name, raw in snapshot["raw"].items():
        roster = snapshot["paid"][name]
        layout = snapshot["maps"][name]
        arm = Arm(name, roster, layout["shifts"], layout["private_bits"]) if roster is not None else None
        private = set(layout["private_names"])
        if arm is not None:
            require(sorted(law for law in roster if private.isdisjoint(law)) == sorted(map(arm.names, raw)),
                    "A reachable paid arm changes its real roster after the registered deletion")
        panels = {label: {} for label in labels}
        for mode, forbidden in rules.items():
            raw_clauses = [[-lit for lit in exact.literals(names, word)] for names, bad in forbidden for word in bad]
            with ExitStack() as stack:
                bare = exact.Projection(stack, raw, (1 << n) - 1, raw_clauses)
                if arm is not None:
                    paid_clauses = [[-lit for lit in exact.literals(arm.names(names), word)]
                                    for names, bad in forbidden for word in bad]
                    copy = exact.Projection(stack, roster, (1 << (n + len(private))) - 1, paid_clauses)
                for label, names in labels.items():
                    observed = paired.Paired._values(bare.table(names))
                    table = {"raw": observed}
                    if arm is not None:
                        checked = paired.Paired._values(copy.table(arm.names(names)))
                        require(checked.keys() == observed.keys(), "A paid word table differs from its literal reference")
                        for word, value in observed.items():
                            state = int(value, 16)
                            lift = arm.lift(state)
                            require(exact.bits(lift, arm.names(range(n))) == exact.bits(state, range(n))
                                    and exact.bits(lift, arm.names(names)) == word and deep.law_holds(lift, roster)
                                    and all(exact.bits(lift, arm.names(restriction)) not in bad for restriction, bad in forbidden),
                                    "A complete literal witness fails its fixed private extension")
                        table["paid"] = checked
                    panels[label][mode] = table
        signed = {}
        for word in words:
            model = panels["target"]["open"]["raw"].get(word)
            if model is None:
                continue
            state = int(model, 16)
            item = {"real": model, "original": hex(state & exact.ORIGINAL_MASK),
                    "R_word": exact.bits(state, R), "Q_word": exact.bits(state, Q),
                    "violated_omissions": [law for law in snapshot["omissions"][name] if not deep.law_holds(state, (law,))]}
            if arm is not None:
                canonical = arm.lift(state)
                all_extensions = [canonical ^ sum(bit << v for bit, v in zip(bits, sorted(private), strict=True))
                                  for bits in product((0, 1), repeat=len(private))]
                extensions = [model for model in all_extensions if deep.law_holds(model, roster)]
                require(canonical in extensions and all(exact.bits(extension, arm.names(range(n))) == exact.bits(state, range(n))
                                                        for extension in extensions), "A paid signed restoration changes its real state")
                item.update(canonical_paid_lift=hex(canonical), paid_extensions=list(map(hex, extensions)),
                            keeping_each_deleted_law=[sum(deep.law_holds(extension, (arm.names(law),)) for extension in extensions)
                                                      for law in snapshot["omissions"][name]])
            signed[word] = item
        result[name] = {"tables": panels, "signed": signed, "paid_reached": arm is not None}
    return result


def make_snapshot(age, stage, arms, cuts):
    return {"birth": age, "stage": stage, "width": width(stage),
            "raw": {name: paired.erased(stage, cuts[name]) for name in arms},
            "paid": {name: arm.stage if arm.first_failure is None else None for name, arm in arms.items()},
            "first_failures": {name: arm.first_failure for name, arm in arms.items()},
            "maps": {name: {"shifts": arm.shifts, "private_bits": arm.private_bits,
                            "private_names": tuple(bit[0] for bit in arm.private_bits)} for name, arm in arms.items()},
            "omissions": {name: removed_at(stage, cuts[name]) for name in arms}}


def source_proof(cuts, stage, arms):
    full = {name: layout_proof(arm, stage, paired.erased(stage, cuts[name])) for name, arm in arms.items()}
    return {"rosters": {name: {**arm.export(), "sha256": exact.stamp(arm.stage), "projection": full[name]}
                        for name, arm in arms.items()},
            "roster_count": len(arms)}


@cache
def source_bundle():
    base, births, events, archived, loss, refs = archived_prefix()
    states, old, old_refs = replay_inherited(base, births, events, archived, loss)
    after, before = base + births, base + births[:-1]
    book = paid.GateBook()
    actual_stage = base
    actual_gates = [{"birth": 0, "gate": book.check(base)}]
    for age, (law, offer) in enumerate(zip(births, events, strict=True), 1):
        actual_stage += (law,)
        gate = book.check(actual_stage)
        require(gate["passes"] and gate["ordered_stage_sha256"] == offer["stage_sha256"],
                "A physical ancestor failed its unconditioned whole-stage gate")
        actual_gates.append({"birth": age, "gate": gate})
    require(actual_gates[0]["gate"]["passes"], "The independently grown archived donor fails its gate")
    local, local_report = matched_local(before, after, tuple(births[i - 1] for i in (M, K, J)) + (D,), book)
    cuts = cuts_for(base)
    per_phase = {}
    for phase, stage in (("before", before), ("after", after)):
        layouts = {"physical": (stage, (), ()), **states[phase],
                   "omit_51": (before, (), ()), **local[phase]}
        arms = {name: Arm(name, *layout) for name, layout in layouts.items()}
        certificates = {name: book.check(arm.stage) for name, arm in arms.items()}
        require(all(receipt["passes"] for receipt in certificates.values()), "A frozen source control fails its whole-stage gate")
        snapshot = make_snapshot(SOURCE_BIRTH - (phase == "before"), stage, arms, cuts)
        projections = read_table_pairs(snapshot, R, R_WORDS)
        proof = source_proof(cuts, stage, arms)
        per_phase[phase] = {"snapshot": snapshot, "layout": layouts, "certificates": certificates,
                            **proof, "source_panels": projections}
    moment = per_phase["after"]["source_panels"]
    for name in ("omit_M_K", "omit_D", "omit_J"):
        tables = moment[name]["tables"]["target"]
        require(set(R_WORDS) <= tables["open"]["paid"].keys()
                and set(R_WORDS).isdisjoint(tables["Q_only"]["paid"]), "A paid source restoration no longer needs Q")
    for name in ("physical", "intact", "fresh_true", "requested_intact", "omit_M", "omit_K"):
        require(set(R_WORDS).isdisjoint(moment[name]["tables"]["target"]["open"]["paid"]),
                "The intact or singly omitted source unexpectedly restores an excluded sign")
    for name in ("omit_51", "fresh_null"):
        require(set(R_WORDS) <= moment[name]["tables"]["target"]["open"]["paid"].keys(),
                "The new matched source deletion fails to keep both signs open")
    source = {"group": GROUP, "birth": SOURCE_BIRTH, "R": R, "R_words": R_WORDS, "Q": Q, "Q_words": Q_WORDS,
              "M": M, "K": K, "D": D, "D_index": D_INDEX, "J": J, "N": N, "N_payer": N_PAYER,
              "N_third": N_THIRD, "source_holder": HOLDER, "base_count": len(base), "width": width(after)}
    return {"base": base, "donor": base, "births": births, "events": events, "stage": after, "source": source,
            "cuts": cuts, "references": refs + old_refs, "source_stage_sha256": PREFIX_SHA256,
            "actual_gate_steps": actual_gates, "inherited": old, "matched_local": local_report,
            "phases": per_phase, "gate_proofs": book.proofs}


def fixed_origin():
    """Return the reproducible real prefix and the two paid endpoint snapshots."""
    return deepcopy(source_bundle())


origin = fixed_origin


def require_matches(supplied, fixed):
    require(exact.laws_of(supplied["stage"]) == fixed["stage"]
            and exact.laws_of(supplied.get("base", supplied.get("donor", ()))) == fixed["base"]
            and exact.laws_of(supplied["births"]) == fixed["births"],
            "The supplied physical origin is outside the frozen paid source")
    for earlier, later in zip(supplied["events"], fixed["events"], strict=True):
        for field in ("held_pair", "third", "knot", "raw_draw", "stage_sha256"):
            require(plain(earlier[field]) == plain(later[field]), "An authenticated physical origin changes an old exact draw")


class Controls:
    """Continue the enrolled real and paid stages on the same actual draws only."""

    def __init__(self, origin=None):
        fixed = source_bundle()
        if origin is not None:
            require_matches(origin, fixed)
        self.source = dict(fixed["source"])
        self.stage, self.age, self.cuts = fixed["stage"], SOURCE_BIRTH, fixed["cuts"].copy()
        self.arms = {name: Arm(name, *layout) for name, layout in fixed["phases"]["after"]["layout"].items()}
        self.before = deepcopy(fixed["phases"]["before"]["snapshot"])
        self.book, self.steps = paid.GateBook(), []

    def advance(self, age, law, offer):
        law = tuple(law)
        require(type(age) is int and age == self.age + 1, "The comparison received an out-of-order accepted birth")
        payer = validate_offer(self.stage, law, offer, age)
        self.before = self.snapshot()
        n = width(self.stage)
        rows = {}
        for name, arm in self.arms.items():
            checked = arm.retain(self.book, age, law, payer, n, require_drawn=True)
            if checked is None:
                rows[name] = {"passes": False, "reason": "already_stopped", "first_failure_birth": arm.first_failure["birth"]}
            else:
                required = checked["mapped_drawn"]
                require(checked["passes"] == checked["drawn_used"] and checked["required_payer"] == required,
                        "A live comparison attempts payment on a different pair")
                donors = [i for i, old in enumerate(self.before["paid"][name]) if set(required) < set(old)]
                require(bool(donors) == checked["drawn_held"], "A paid donor receipt disagrees with its preceding roster")
                rows[name] = {**checked, "required_payer_donor_indices": donors}
        require(rows["physical"]["passes"] and rows["physical"]["gate"]["ordered_stage_sha256"] == offer["stage_sha256"],
                "The actually accepted physical birth does not replay")
        self.age, self.stage = age, self.stage + (law,)
        result = {"birth": age, "knot": law, "payer": payer, "arms": rows,
                  "paid_coverage": all(row["passes"] for row in rows.values()),
                  "stage_sha256": exact.stamp(self.stage)}
        self.steps.append(result)
        return result

    def snapshot(self):
        return make_snapshot(self.age, self.stage, self.arms, self.cuts)

    def prove(self, snapshot, axes, words):
        axes, words = tuple(axes), tuple(words)
        require(snapshot == self.snapshot()
                and len(set(axes)) == 4 and len(words) == 2
                and all(len(word) == 4 and set(word) <= {"0", "1"} for word in words)
                and words[0].translate(exact.FLIP) == words[1], "The nominated signs are outside the current proof context")
        before = read_table_pairs(self.before, axes, words)
        after = read_table_pairs(snapshot, axes, words)
        target = {label: panel["tables"]["target"] for label, panel in after.items()}

        def absent(name, mode="open"):
            return set(words).isdisjoint(target[name][mode]["raw"])

        def strict(name, modes):
            return set(words) <= target[name]["open"]["raw"].keys() and all(absent(name, mode) for mode in modes)

        semantic_local = strict("omit_51", ("R_only",)) and strict("fresh_null", ("R_only",))
        semantic_old = (absent("omit_M") and absent("omit_K")
                        and all(strict(name, ("R_only", "Q_only")) for name in ("omit_M_K", "omit_D", "omit_J")))
        old_paid = semantic_old and all(after[name]["paid_reached"] for name in ANCESTRAL)
        local_paid = semantic_local and all(after[name]["paid_reached"] for name in LOCAL)
        true_before = before["physical"]["tables"]["target"]["open"]["raw"]
        true_after = target["physical"]["open"]["raw"]
        exact_loss = len(true_before) == 16 and set(true_before).difference(true_after) == set(words)
        coverage = all(row["paid_reached"] for row in after.values())
        return {"birth": self.age, "axes": axes, "words": words, "paid_coverage": coverage,
                "raw_local": semantic_local, "raw_ancestral": semantic_old, "paid_local": local_paid,
                "paid_ancestral": old_paid, "paid_both": coverage and exact_loss and old_paid and local_paid,
                "exact_16_to_14": exact_loss, "before": before, "after": after}

    def receipts(self, include_certificates=False):
        report = {"steps": self.steps, "first_failures": self.snapshot()["first_failures"],
                  "last_birth": self.age, "last_valid_stage_sha256": {name: exact.stamp(arm.stage)
                                                                       for name, arm in self.arms.items()}}
        if include_certificates:
            report["gate_proofs"] = self.book.proofs
        return deepcopy(report)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, help="Write the archived source-only receipt")
    args = parser.parse_args()
    start = perf_counter()
    fixed = fixed_origin()
    timing = perf_counter() - start
    if args.out:
        raw = (json.dumps(fixed, indent=2) + "\n").encode()
        args.out.write_bytes(gzip.compress(raw, mtime=0) if args.out.suffix == ".gz" else raw)
    print(json.dumps({"source": fixed["source"], "ancestral_paid_histories": len(ANCESTRAL),
                      "comparison_rosters": len(fixed["phases"]["after"]["rosters"]),
                      "anchors": fixed["matched_local"]["selection"]["anchors"],
                      "source_sha256": fixed["source_stage_sha256"], "seconds": round(timing, 3)}))


if __name__ == "__main__":
    main()
