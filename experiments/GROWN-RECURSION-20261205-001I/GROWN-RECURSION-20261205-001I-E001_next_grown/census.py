"""Exact fresh-introduction and immediate-use census at the fixed I source."""

from argparse import ArgumentParser
from collections import Counter
from contextlib import ExitStack
from copy import copy
from fractions import Fraction
from functools import cache
import gzip
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import resource
from subprocess import check_output
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT, TICKET = HERE.parents[2], HERE.parent.name
PREVIOUS = "GROWN-RECURSION-20261205-001H"
PREVIOUS_FAMILY = f"{PREVIOUS}-E001_free_after_all_grown"
H_SEAL = "f0071418c3e33f82a9d45f0a1c82bacf726de8a1"
H_TAPE = Path("artifacts", PREVIOUS, PREVIOUS_FAMILY, "history.json.gz")
H_SHA256 = "57fd160ad01cd642c41a545da980136bdeb2b87827ff2b586c27bce0f4e62080"
SOURCE_SHA256 = "54bb36cff30a9fb4c5f6ffcf0a19c48ecb4b93377705a046c4c9db413fb5a56e"
INTRO = (12, 26)
NAMED = (12, 47, 48)
CALIBRATION = ROOT / "research" / TICKET / "calibration"
ARTIFACT = ROOT / "artifacts" / TICKET / HERE.name / "census.json.gz"
CONTRACT = HERE.relative_to(ROOT) / "contract.json"
PREREG = Path("research", TICKET, "preregistration.md")


def sealed(commit, path):
    raw = check_output(["git", "show", f"{commit}:{path.as_posix()}"], cwd=ROOT)
    return raw, {"commit": commit, "path": path.as_posix(), "sha256": sha256(raw).hexdigest()}


@cache
def incumbent():
    relative = Path("experiments", PREVIOUS, PREVIOUS_FAMILY, "reading.py")
    code, _ = sealed(H_SEAL, relative)
    source = ROOT / relative
    if source.read_bytes() != code:
        raise ValueError("The amended H reader differs from its source seal")
    spec = spec_from_file_location("i_h_reader", source)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


h = incumbent()
prefix, sat, require = h.prefix, h.sat, h.require
ratio = prefix.ratio


def old_spellings(stage, new):
    """Count each unwritten present-name spelling containing this new distinction."""
    funds, written = prefix.pair_indices(stage), set(stage)
    width = max(map(max, stage)) + 1
    return sum(tuple(sorted((*pair, member))) not in written for pair in funds
               for member in (range(width) if new in pair else (new,)) if member not in pair)


def named_read(reader, menu):
    """Retain the same nominated H near miss across the donor changes."""
    stage, law, new = reader.stage, NAMED, NAMED[-1]
    if law in stage:
        return {"status": "written_by_introduction"}
    held = prefix.pair_indices(stage)
    payers = tuple(pair for pair in h.combinations(law, 2) if pair in held)
    if not payers:
        return {"status": "no_held_payer"}
    axes = h.target(new)
    candidate = stage + (law,)
    with ExitStack() as stack:
        left = sat.whole_mask(sat.solver(stack, stage), axes)
        right = sat.whole_mask(sat.solver(stack, candidate), axes)
    lost = tuple(h.read.listed(left & ~right))
    basic = {"payers": payers, "before_mask": left, "after_mask": right, "lost": lost}
    if left != h.read.FULL or right.bit_count() != 14:
        return {"status": "no_exact_16_to_14", **basic}
    row = next((panel for choice in (*menu["qualified"], *menu["raw_signed_but_unpaid"])
                if tuple(choice["knot"]) == law for panel in choice["panels"] if panel["holder"] == new), None)
    if row is None and (nearest := menu["nearest_signed_miss"]) is not None and tuple(nearest["knot"]) == law:
        row = nearest
    if row is None:
        row = h.read_loss(stage, candidate, h.literal_routes(candidate, reader.cuts), axes, lost, reader.settings)
    signed = {}
    for word, detail in row["signed"].items():
        signed[word] = {"original_sibling_count": detail["intact_siblings"]["cohort"],
                        "all_siblings": detail["intact_siblings"]["all_survive"],
                        "origins_by_omission": {role: table["count"] for role, table in detail["restorations"].items()},
                        "bypass_by_omission": {role: table["bypass"] for role, table in detail["restorations"].items()},
                        "newest": {key: value for key, value in detail["fixed_mates"]["omit_64"].items() if key != "rows"}}
    choices = [choice["payer"] for choice in menu["qualified"] if tuple(choice["knot"]) == law]
    return {"status": "qualified" if choices else "raw_only" if row["raw_primary"] else "signed_miss",
            **basic, "gates": row["gates"], "signed": signed, "qualified_payers": choices}


class Census:
    def __init__(self):
        reader = h.fixed()
        self.reader, self.stage = reader, reader.stage
        self.held = prefix.pair_indices(self.stage)
        self.indices = {role: prefix.pair_indices(arm.stage) for role, arm in reader.arms.items()}
        self.blocked = {role: prefix.closed_pairs(arm.stage) for role, arm in reader.arms.items()}
        require(reader.age == h.START == 64 and reader.origin["stage_sha256"] == SOURCE_SHA256
                and len(self.held) == 188 and len(reader.arms) == 20, "Not the registered twenty-history witness")

    def intro(self, payer):
        # Prefix.fresh implements the independently verified exact fresh theorem.
        result = prefix.Prefix.fresh(self, payer)
        law = tuple(result["offer"]["knot"])
        result["offer"].update(origin="finite_census", drawn=False, raw_draw=None)
        require(law[-1] == 48 and result["offer"]["birth"] == 65, "Not a fresh birth 65")
        return result

    def preview(self, intro, *, full_gate=False):
        require(intro["all_paid"], "An irreversibly stopped introduction has no eligible strict later use")
        law = tuple(intro["offer"]["knot"])
        reader = copy(self.reader)
        reader.stage = self.stage + (law,)
        reader.age, reader.born, reader.losses, reader._menu = 65, {48: 65}, [], None
        reader.arms = {role: arm.fork(role) for role, arm in self.reader.arms.items()}
        gates = {}
        for role, arm in reader.arms.items():
            arm.stage += (arm.names(law),)
            if full_gate:
                gates[role] = reader.book.check(arm.stage)
                require(gates[role]["passes"], "Fresh theorem disagrees with a full gate receipt")
        sat.verify_maps(reader.stage, reader.cuts, reader.arms, 49)
        return reader, gates

    def witness(self, intro, choice):
        """Recheck exact specified payers, all full gates and the native chronological panel."""
        reader, fresh_gates = self.preview(intro, full_gate=True)
        law, payer, third = h.spelling(choice)
        offer = prefix.event(reader.stage, law, payer, 66)
        offer.update(origin="finite_census", drawn=False, raw_draw=None)
        require(third == offer["third"] and 48 in law, "The closing spelling changed")
        paid = h.engine.Reader._pay(reader, 66, law, payer)
        require(all(row["passes"] for row in paid.values()), "A qualified closing spelling fails the full chronological check")
        for row in paid.values():
            row["specified_payer_used"] = row.pop("drawn_used")
        stage = reader.stage + (law,)
        reports, winners = reader._actual_panels(66, law, payer, reader.stage, stage, (48,), True)
        require(sorted(map(h.panel_order, winners)) == sorted(map(h.panel_order, choice["panels"])) and bool(winners),
                "Native H chronological panel differs from its complete prospectively defined menu")
        origins = {"original": [v for v in law if v < 27], "upper_grown": [v for v in law if v >= 27],
                   "new_after_64": [v for v in law if v == 48]}
        return {"offer": offer, "earlier_full_gates": fresh_gates, "closing_payments": paid, "native_panels": reports,
                "signed_readings": winners, "participant_origins": origins, "observed_draw": False}

    def step(self, payer, *, pilot=False):
        start = perf_counter()
        intro = self.intro(payer)
        row = {"rank": sorted(self.held).index(payer) + 1, "introduction": intro, "old_reuse_spellings": None,
               "menu": None, "named_12_47_48": None, "witnesses": [], "qualified_consecutive_raw_mass": [0, 1]}
        if intro["physical_legal"]:
            count = old_spellings(self.stage + (tuple(intro["offer"]["knot"]),), 48)
            require(count == 279, "The fresh introduction changes the exact reuse universe")
            row["old_reuse_spellings"] = count
        if intro["all_paid"]:
            reader, gates = self.preview(intro, full_gate=pilot)
            menu = reader.menu()
            row.update(menu=menu, named_12_47_48=named_read(reader, menu),
                       witnesses=[self.witness(intro, choice) for choice in menu["qualified"]],
                       qualified_consecutive_raw_mass=ratio(Fraction(*intro["exact_raw_mass"]) * Fraction(*menu["exact_raw_mass"])))
            if pilot:
                row["intro_full_gate_calibration"] = gates
        return {**row, "seconds": perf_counter() - start}


def archive():
    raw, info = sealed(H_SEAL, H_TAPE)
    require(sha256(raw).hexdigest() == H_SHA256, "Use only the sealed H tape")
    return json.loads(gzip.decompress(raw)), info


def dump(path, payload, *, exclusive):
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = gzip.compress(json.dumps(payload, separators=(",", ":")).encode(), mtime=0)
    with path.open("xb" if exclusive else "wb") as handle:
        handle.write(raw)
    return sha256(raw).hexdigest()


def calibrate():
    tape, ref = archive()
    began = perf_counter()
    root = Census()
    ready = perf_counter()
    observed = tape["physical"]["accepted_events"][0]
    require(observed["birth"] == 65 and tuple(observed["held_pair"]) == INTRO and observed["third"] == 48
            and tape["origin"]["stage_sha256"] == root.reader.origin["stage_sha256"], "Pilot must use only the recorded H birth 65")
    row = root.step(INTRO, pilot=True)
    menu = tape["exposure"]["menus"][1]["menu"]
    require(row["introduction"]["offer"]["stage_sha256"] == observed["stage_sha256"] == menu["pre_stage_sha256"]
            and h.six.normalize(row["menu"]) == menu, "The pilot menu changed a previously certified H observation")
    named = row["named_12_47_48"]
    require(named["status"] == "signed_miss" and [key for key, value in named["gates"].items() if not value] == ["omit_mark_only_aligned"],
            "The nominated H bypass no longer reproduces")
    evidence_hash = dump(CALIBRATION / "pilot.json.gz", {"sealed_h_tape": ref, "observed_birth65": observed,
                                                        "enumerated_calibration": row, "new_draws": 0}, exclusive=False)
    result = {"new_draws": 0, "source_stage_sha256": root.reader.origin["stage_sha256"], "sealed_h_tape": ref,
              "pilot_payer": INTRO, "qualified": len(row["menu"]["qualified"]), "named": named,
              "native_intro_gates": len(row["intro_full_gate_calibration"]), "physical_reuse_universe": row["old_reuse_spellings"],
              "seconds": {"source": round(ready - began, 4), "one_donor": round(row["seconds"], 4)},
              "pilot_sha256": evidence_hash, "code_sha256": sha256(Path(__file__).read_bytes()).hexdigest()}
    (CALIBRATION / "pilot_summary.json").write_text(json.dumps(result, indent=2) + "\n")
    return result


def authorize(design, code):
    check_output(["git", "merge-base", "--is-ancestor", design, code], cwd=ROOT)
    raw, contract_ref = sealed(design, CONTRACT)
    contract = json.loads(raw)
    require(contract["ticket"] == TICKET and contract["status"] == "Frozen"
            and contract["preregistration"] == PREREG.as_posix() and contract["input_revision"] == H_SEAL,
            "The exact census design must be frozen on the H source before opening a new donor")
    prereg, design_ref = sealed(design, PREREG)
    for path, expected in ((CONTRACT, raw), (PREREG, prereg)):
        require((ROOT / path).read_bytes() == sealed(code, path)[0] == expected, "The authorized design changed")
    current = Path(__file__).resolve()
    implementation, code_ref = sealed(code, current.relative_to(ROOT))
    require(current.read_bytes() == implementation, "The executing I code differs from its freeze")
    return {"contract": contract_ref, "design": design_ref, "code": code_ref}


def sweep(authority):
    require(not ARTIFACT.exists(), "The single complete census artifact already exists")
    started = perf_counter()
    root = Census()
    stage_ready = perf_counter()
    rows = [root.step(payer) for payer in sorted(root.held)]
    mass = sum((Fraction(*row["qualified_consecutive_raw_mass"]) for row in rows), Fraction())
    winners = [w for row in rows for w in row["witnesses"]]
    introduction_count = sum(row["introduction"]["all_paid"] for row in rows)
    physical_count = sum(row["introduction"]["physical_legal"] for row in rows)
    require((len(rows), physical_count, introduction_count) == (188, 185, 174), "Incomplete or changed introduction census")
    require(mass == Fraction(9 * len(winners), 10 * 188 * 10 * 190 * 49), "Exact closed-spelling mass differs from its denominator")
    qualified_knots = {(tuple(row["introduction"]["offer"]["knot"]), tuple(w["offer"]["knot"])) for row in rows for w in row["witnesses"]}
    menu_totals, named_totals = Counter(), Counter()
    for row in rows:
        if row["menu"] is None:
            continue
        menu_totals.update(row["menu"]["signed_counts"])
        menu_totals.update(structural_candidate_knots=row["menu"]["structural_candidate_knots"],
                           raw_signed_but_unpaid=len(row["menu"]["raw_signed_but_unpaid"]))
        named_totals[row["named_12_47_48"]["status"]] += 1
    summary = {"new_draws": 0, "source_stage_sha256": root.reader.origin["stage_sha256"], "frozen_source": root.reader.origin["references"],
               "introductions": len(rows), "physical_introductions": physical_count, "all_twenty_introductions": introduction_count,
               "physical_nonsyntax_old_reuse_spellings": physical_count * 279, "all_twenty_intro_reuse_universe": introduction_count * 279,
               "menu_counts": dict(menu_totals), "named_counts": dict(named_totals), "qualified_spellings": len(winners),
               "distinct_qualified_knot_paths": len(qualified_knots), "conditional_consecutive_raw_mass": ratio(mass),
               "qualified_closing_participant_counts": dict(Counter(len(w["participant_origins"]["upper_grown"]) for w in winners)),
               "seconds": {"source": round(stage_ready - started, 4), "full": round(perf_counter() - started, 4)}}
    digest = dump(ARTIFACT, {"authority": authority, "summary": summary, "all_donors": rows}, exclusive=True)
    return {**summary, "path": str(ARTIFACT), "sha256": digest}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--design-seal")
    parser.add_argument("--code-seal")
    args = parser.parse_args()
    resource.setrlimit(resource.RLIMIT_AS, (3 * 1024 ** 3, 3 * 1024 ** 3))
    if args.pilot:
        data = calibrate()
    else:
        require(args.design_seal and args.code_seal, "Full I requires both design and scientific code seals")
        data = sweep(authorize(args.design_seal, args.code_seal))
    print(json.dumps(data, indent=2))


if __name__ == "__main__":
    main()
