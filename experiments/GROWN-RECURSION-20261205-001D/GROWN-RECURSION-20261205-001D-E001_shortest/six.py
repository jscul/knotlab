"""Resume an exact ordered six-birth census from all sealed four-birth roots."""

from argparse import ArgumentParser
from copy import copy, deepcopy
from dataclasses import dataclass
from fractions import Fraction
from functools import cache
import gzip
import json
import os
from pathlib import Path
import resource
from subprocess import check_output
from time import perf_counter

import job
import prefixes as prefix


DESIGN = "1fa826fc527c67aa25f8f300f8c93144002a6e55"
FIRST_CODE = "ca293483163cae7e6b9e42f63219ff771d88858c"
FOUR_RECEIPT = "652b7518bdd70cffd23ccfe921d696fb7a5ac77e"
TICKET = prefix.HERE.parent.name
ARTIFACT = Path("artifacts") / TICKET / prefix.HERE.name / "shortest.json.gz"


def normalize(value):
    """Use the same array representation as the sealed JSON scientific receipt."""
    return json.loads(json.dumps(value))


def bindings(code):
    prefix.require(code and code != FIRST_CODE, "Seal the sixth-level implementation before using the launcher")
    inherited = job.bound_seals(DESIGN, FIRST_CODE)
    check_output(["git", "merge-base", "--is-ancestor", FOUR_RECEIPT, code], cwd=prefix.ROOT)
    new_code = []
    for name in ("six.py", "third.py"):
        path = prefix.HERE / name
        raw, ref = prefix.sealed(code, path.relative_to(prefix.ROOT))
        prefix.require(path.read_bytes() == raw, f"Unsealed executing code: {name}")
        new_code.append(ref)
    return {"inherited": inherited, "third_level_code": new_code, "four_birth_receipt": paths()[0]}


def choice_key(row):
    return tuple(row["knot"]), tuple(row["payer"]), row["third"]


def stable_key(row, mark):
    return tuple(row["knot"]), tuple(row["payer"]), mark["holder"], mark["slot"]


@dataclass(frozen=True)
class Branch:
    first_intro: dict
    first_choice: dict
    first_mark: dict
    second_intro: dict
    second_choice: dict
    second_mark: dict
    mass: Fraction

    def key(self):
        return (tuple(self.first_intro["offer"]["held_pair"]), *stable_key(self.first_choice, self.first_mark["mark"]),
                tuple(self.second_intro["offer"]["held_pair"]), *stable_key(self.second_choice, self.second_mark["mark"]))


def prepared_choices(row):
    """Retrieve each scoped full menu spelling alongside its frozen deterministic mark."""
    choices = {choice_key(c): c for c in row["next_use_menu"]["qualified"]}
    marks = row["mark_preparations"]
    for mark in marks:
        if mark["preparation"]["preparation_status"] == "funded_local_source":
            key = (tuple(mark["choice"][0]), tuple(mark["choice"][1]), mark["choice"][2])
            yield choices[key], mark


@cache
def paths():
    raw, seal = prefix.sealed(FOUR_RECEIPT, ARTIFACT)
    receipt = json.loads(gzip.decompress(raw))
    prefix.require(receipt["draws"] == 0 and not receipt["unrun_second_sources"] and receipt["first"]["fresh_spellings"] == 176
                   and receipt["total_prepared_first_spellings"] == len(receipt["second"]) == 6,
                   "The prior census does not cover all shortest histories through 62")
    first_by_path = {}
    for row in receipt["first"]["rows"]:
        if not row["mark_preparations"]:
            continue
        for choice, mark in prepared_choices(row):
            key = tuple(row["introduction"]["offer"]["held_pair"]), choice_key(choice)
            first_by_path[key] = row["introduction"], choice, mark
    result = []
    for group in receipt["second"]:
        a, (knot, pair, third) = group["after_first_path"]
        first_intro, first_choice, first_mark = first_by_path[tuple(a), (tuple(knot), tuple(pair), third)]
        for row in group["sweep"]["rows"]:
            if not row["mark_preparations"]:
                continue
            for choice, mark in prepared_choices(row):
                mass = Fraction(*first_mark["consecutive_raw_sequence_mass"]) * Fraction(*mark["consecutive_raw_sequence_mass"])
                result.append(Branch(first_intro, first_choice, first_mark, row["introduction"], choice, mark, mass))
    result.sort(key=Branch.key)
    prefix.require(len(result) == len({b.key() for b in result}) == 109
                   and sum(b.mass for b in result) == Fraction(*receipt["second_prepared_sequence_mass"]),
                   "Four-birth path order, multiplicity or raw mass differs from the seal")
    return seal, result


def retained_choice(choice):
    """Turn frozen menu arrays back into the ordinary chronological reading interface."""
    return {**choice, "knot": tuple(choice["knot"]), "payer": tuple(choice["payer"])}


def replay_introduction(root, sealed):
    intro = root.fresh(tuple(sealed["offer"]["held_pair"]))
    prefix.require(normalize(intro) == sealed, "A sealed earlier introduction no longer has the same exact payment")
    reader, _ = root.native_intro(intro)
    return reader


def licensed_root(root, branch):
    """Recheck exactly the four legal writes and authenticate all 17 ancestral arms."""
    import third

    trial = replay_introduction(root, branch.first_intro)
    first, mark, offer = root.play(trial, retained_choice(branch.first_choice))
    prefix.require(normalize(mark) == branch.first_mark["mark"], "The first enrolled mark changed")
    preparation, following = root.prepare(first, mark, branch.first_intro["offer"], offer)
    prefix.require(following is not None and normalize(preparation["local_preparation"])
                   == branch.first_mark["preparation"]["local_preparation"], "First true or neutral preparation changed")
    trial = replay_introduction(following, branch.second_intro)
    second, mark, offer = following.play(trial, retained_choice(branch.second_choice))
    prefix.require(normalize(mark) == branch.second_mark["mark"], "The second enrolled mark changed")
    births = following.births + (tuple(branch.second_intro["offer"]["knot"]), tuple(offer["knot"]))
    offers = following.events + (branch.second_intro["offer"], offer)
    prepared = third.prepare(root.source["base"], births, offers, second, mark)
    prefix.require(prepared["passes"], "An enrolled four-birth history lost its full third-phase preparation")
    reader = prepared["reader"]
    expected = branch.second_mark["preparation"]
    prefix.require(normalize(prepared["enrollment"]["local_preparation"]) == expected["local_preparation"]
                   and normalize(reader.cuts) == expected["cuts"]
                   and normalize({name: arm.export() for name, arm in reader.arms.items()}) == expected["paid_layouts"],
                   "Frozen third-phase paid or literal histories differ from the independent re-enrollment")
    return reader, offers[-4:]


class FifthStage:
    """Apply the already established exact fresh gate on each of 17 paid histories."""

    def __init__(self, reader):
        self.reader, self.stage = reader, reader.stage
        self.held = prefix.pair_indices(reader.stage)
        self.indices = {role: prefix.pair_indices(arm.stage) for role, arm in reader.arms.items()}
        self.blocked = {role: prefix.closed_pairs(arm.stage) for role, arm in reader.arms.items()}

    def menu(self, intro):
        import third

        preview = copy(self.reader)
        law, _, fresh = prefix.offered_key(intro["offer"])
        preview.stage += (law,)
        preview.age += 1
        preview.born = {fresh: preview.age}
        preview.arms = {name: arm.fork(name) for name, arm in self.reader.arms.items()}
        for arm in preview.arms.values():
            arm.stage += (arm.names(law),)
        menu = third.menu(preview, book=self.reader.book)
        menu["old_payable_aliases"] = menu["distinct_held_pairs"] * (menu["width"] - 2) - 3 * len(preview.stage)
        return prefix.compact_menu(menu)

    def witness(self, introduction, choice):
        reader = deepcopy(self.reader, {id(self.reader.book): self.reader.book})
        intro = introduction["offer"]
        law = tuple(intro["knot"])
        prefix.require(reader.observe(intro["birth"], law, reader.stage + (law,), offer=intro) is None,
                       "A fresh introduction triggered the third-level mark")
        age = reader.age + 1
        law, pair, real_third = choice_key(choice)
        offer = prefix.event(reader.stage, law, pair, age)
        prefix.require(offer["third"] == real_third, "Closure has a different exact spelling")
        selected = prefix.mark_at(choice, age)
        observed = reader.observe(age, law, reader.stage + (law,), offer=offer)
        key = prefix.inherited("receiving").comparison_key
        prefix.require(observed is not None and key(observed) == key(selected)
                       and tuple(selected["axes"]) == tuple(observed["axes"]),
                       "Native third read disagrees with the deterministic first menu reading")
        return {"mark": observed, "closing_offer": offer, "native_receipts": reader.receipts(),
                "observed_mark": False, "new_draws": 0}


def stage_step(physical, payer, ordinal, branch_mass):
    started = perf_counter()
    intro = prefix.Prefix.fresh(physical, payer)
    summary = {"ordinal": ordinal, "introduction": intro, "next_use_menu": None, "witness": None,
               "qualified_menu_raw_mass": [0, 1], "certified_stop_path_raw_mass": [0, 1]}
    if intro["all_paid"]:
        menu = physical.menu(intro)
        summary["next_use_menu"] = menu
        raw_intro = Fraction(*intro["exact_raw_mass"])
        summary["qualified_menu_raw_mass"] = prefix.ratio(branch_mass * raw_intro * Fraction(*menu["exact_raw_mass"]))
        if menu["qualified"]:
            choice = menu["qualified"][0]
            summary["witness"] = physical.witness(intro, choice)
            raw_close = Fraction(9, 10 * menu["distinct_held_pairs"] * menu["width"])
            summary["certified_stop_path_raw_mass"] = prefix.ratio(branch_mass * raw_intro * raw_close)
    return {**summary, "seconds": perf_counter() - started}


def append(path, row):
    """Keep each assessed stage durable before advancing to the next payer."""
    with path.open("ab") as handle:
        handle.write((json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n").encode())
        handle.flush()
        os.fsync(handle.fileno())


def load_rows(path):
    return [json.loads(line) for line in path.read_bytes().splitlines()] if path.exists() else []


def aggregate(root, branches, seals, cap, pilot):
    per_root, witness = [], None
    mass, witness_mass = Fraction(), Fraction()
    for i, branch in enumerate(branches[:cap], 1):
        folder = root / f"prefix-{i:03d}"
        if not (folder / "source.json").exists():
            break
        source = json.loads((folder / "source.json").read_bytes())
        rows = load_rows(folder / "stages.jsonl")
        total_payers = len(source["fresh_payers"])
        pairs = [row["introduction"]["offer"]["held_pair"] for row in rows]
        prefix.require(source["prepared_prefix_key"] == normalize(branch.key()) and pairs == source["fresh_payers"][:len(rows)]
                       and all(row["ordinal"] == j for j, row in enumerate(rows, 1))
                       and not any(row["witness"] is not None for row in rows[:-1]),
                       "Stage journal differs from the frozen prefix or payer order")
        per_root.append({"rank": i, "candidate_shortest_prefix": branch.key(), "offered_fresh_payers": len(rows),
                         "licensed_fresh_payers": total_payers, "complete": len(rows) == total_payers,
                         "physical_fresh_payers": sum(row["introduction"]["physical_legal"] for row in rows),
                         "fully_paid_fresh_payers": sum(row["introduction"]["all_paid"] for row in rows),
                         "old_spelling_aliases_in_reached_paid_menus": sum(row["next_use_menu"]["old_payable_aliases"] for row in rows
                                                                          if row["next_use_menu"] is not None),
                         "paid_qualified_closings_in_reached_menus": sum(len(row["next_use_menu"]["qualified"]) for row in rows
                                                                        if row["next_use_menu"] is not None),
                         "seconds": sum(row["seconds"] for row in rows) + source["setup_seconds"]})
        mass += sum((Fraction(*row["qualified_menu_raw_mass"]) for row in rows), Fraction())
        if rows and rows[-1]["witness"] is not None:
            witness = {"root_rank": i, "fresh_intro_rank": rows[-1]["ordinal"],
                       "mark": rows[-1]["witness"]["mark"], "journal": f"prefix-{i:03d}/stages.jsonl"}
            witness_mass = Fraction(*rows[-1]["certified_stop_path_raw_mass"])
            break
    return {"seals": seals, "observed_marks_from_census": 0, "new_draws": 0, "prepared_depth_four_paths": len(branches),
            "root_cap": cap, "calibration_only": pilot, "full_witness": witness, "scanned_roots": per_root,
            "untouched_roots": len(branches) - len(per_root),
            "exhaustive_without_witness": witness is None and len(per_root) == len(branches)
                                           and all(record["complete"] for record in per_root),
            "qualified_raw_mass_in_reached_menus": prefix.ratio(mass),
            "verified_first_stop_raw_mass": prefix.ratio(witness_mass)}


def run(directory, code, cap, budget, pilot):
    refs = bindings(code)
    resource.setrlimit(resource.RLIMIT_AS, (3 * 1024 ** 3, 3 * 1024 ** 3))
    _, branches = paths()
    prefix.require(0 < cap <= len(branches) and budget > 0, "Specify a positive resource limit and an ordered root prefix")
    prefix.require(not pilot or cap == 1, "Only the first fully prepared root is authorized for calibration")
    directory.mkdir(parents=True, exist_ok=True)
    binding = {"seals": refs, "calibration_only": pilot}
    binding_path = directory / "binding.json"
    if binding_path.exists():
        prefix.require(json.loads(binding_path.read_bytes()) == binding, "A restart must use the same run and evidence")
    else:
        job.write(binding_path, binding, overwrite=False)
    started_ranks = [int(path.name.partition("-")[2]) for path in directory.glob("prefix-*") if path.is_dir()]
    prefix.require(not started_ranks or max(started_ranks) <= cap, "A resumed run cannot narrow its already examined root order")
    checkpoint = directory / "stop.json"
    status = aggregate(directory, branches, refs, cap, pilot)
    if status["full_witness"] is not None:
        return status
    start = perf_counter()
    root = prefix.Prefix.source_58()
    for rank, branch in enumerate(branches[:cap], 1):
        folder = directory / f"prefix-{rank:03d}"
        header = folder / "source.json"
        journal = folder / "stages.jsonl"
        rows = load_rows(journal)
        if header.exists() and len(rows) == len(json.loads(header.read_bytes())["fresh_payers"]):
            continue
        setup = perf_counter()
        reader, offers = licensed_root(root, branch)
        stage = FifthStage(reader)
        payers = sorted(stage.held)
        source = {"prepared_prefix_key": branch.key(), "disposition": reader.enrollment,
                  "base_stage_sha256": prefix.inherited("menu").stamp(reader.stage), "licensed_offers": offers,
                  "path_raw_mass_through_four": prefix.ratio(branch.mass), "fresh_payers": payers}
        if header.exists():
            old_source = json.loads(header.read_bytes())
            prefix.require({k: v for k, v in old_source.items() if k != "setup_seconds"} == normalize(source),
                           "A resumed source has a different legal chronology")
        else:
            job.write(header, {**source, "setup_seconds": perf_counter() - setup}, overwrite=False)
        for position, pair in enumerate(payers[len(rows):], len(rows) + 1):
            if perf_counter() - start >= budget:
                status = aggregate(directory, branches, refs, cap, pilot)
                job.write(checkpoint, {**status, "stop_reason": "wall_budget", "wall_seconds_this_run": perf_counter() - start},
                          overwrite=checkpoint.exists())
                return status
            row = stage_step(stage, pair, position, branch.mass)
            append(journal, row)
            if row["witness"] is not None:
                status = aggregate(directory, branches, refs, cap, pilot)
                job.write(checkpoint, {**status, "stop_reason": "verified_witness", "wall_seconds_this_run": perf_counter() - start},
                          overwrite=checkpoint.exists())
                return status
        print(f"Completed root {rank} with {len(payers)} fresh spellings", flush=True)
    status = aggregate(directory, branches, refs, cap, pilot)
    reason = "all_roots" if status["exhaustive_without_witness"] else "root_cap"
    job.write(checkpoint, {**status, "stop_reason": reason, "wall_seconds_this_run": perf_counter() - start},
              overwrite=checkpoint.exists())
    return status


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--code-seal", required=True)
    parser.add_argument("--root-cap", type=int, required=True)
    parser.add_argument("--wall-seconds", type=float, required=True)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    run(args.output, args.code_seal, args.root_cap, args.wall_seconds, args.pilot)


if __name__ == "__main__":
    main()
