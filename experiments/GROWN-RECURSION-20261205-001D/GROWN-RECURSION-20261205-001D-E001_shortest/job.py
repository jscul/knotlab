"""Calibrate or exhaust the registered shortest distinct-payer histories."""

from argparse import ArgumentParser
from fractions import Fraction
import gzip
from hashlib import sha256
import json
from pathlib import Path
from subprocess import check_output
from time import perf_counter

import prefixes as p


PILOT = ((4, (3, 12)), (3, (15, 38)), (None, (15, 44)))
NEXT_PILOT = (3, 26)
PLAN = Path("research") / p.HERE.parent.name / "preregistration.md"


def archived_tape(index):
    raw, reference = p.sealed(p.B_SAMPLE, p.B_ARTIFACT / "streams" / f"stream-{index}" / "physical.json")
    return json.loads(raw), reference


def pilot():
    started = perf_counter()
    root = p.Prefix.source_58()
    elapsed_root = perf_counter() - started
    reports = []
    for stream, payer in PILOT:
        clock = perf_counter()
        intro = root.fresh(payer)
        elapsed_fresh = perf_counter() - clock
        actual, reference = None, None
        if stream is not None:
            tape, reference = archived_tape(stream)
            actual = tape["accepted_events"][0]
            p.require(actual["birth"] == 59 and actual["held_pair"] == list(payer) and actual["third"] == 45
                      and tape["raw"][actual["raw_draw"] - 1][2:6] == [list(payer), 45, actual["knot"], "accepted"],
                      "Pilot introduction differs from the observed B archive")
        clock = perf_counter()
        menu = root.menu_at_intro(intro)
        elapsed_menu = perf_counter() - clock
        clock = perf_counter()
        native, native_gates = root.native_intro(intro, observed=actual)
        elapsed_native = perf_counter() - clock
        report = {"payer": payer, "introduction": intro, "observed_event": actual, "archive": reference,
                  "gates_checked_natively": native_gates, "menu": menu,
                  "seconds": {"exact_fresh_screen": elapsed_fresh, "complete_next_use_menu": elapsed_menu,
                              "native_introduction_gates": elapsed_native}}
        if stream == 4:
            saved, menu_reference = p.sealed(p.B_SAMPLE, p.B_ARTIFACT / "streams/stream-4/pre_offer_menus.json.gz")
            pre_60 = next(row for row in json.loads(gzip.decompress(saved))["menus"] if row["before_birth"] == 60)
            p.require(json.loads(json.dumps(menu)) == json.loads(json.dumps(p.compact_menu(pre_60["menu"]))),
                      "Nominated pre-offer menu disagrees with sealed B values")
            choice, = menu["qualified"]
            p.require((choice["knot"], choice["payer"], choice["third"]) == ((3, 44, 45), (3, 45), 44),
                      "Pilot must not continue any other mark")
            clock = perf_counter()
            trial, decision, offer = root.play(native, choice)
            elapsed_mark = perf_counter() - clock
            clock = perf_counter()
            enrollment, second = root.prepare(trial, decision, actual, offer)
            elapsed_prepare = perf_counter() - clock
            report.update(known_b60_menu_reference=menu_reference, licensed_mark=decision, licensed_offer=offer,
                          preparation=enrollment)
            report["seconds"].update(scored_paid_mark=elapsed_mark, local_preparation=elapsed_prepare)
            if second is not None:
                clock = perf_counter()
                next_intro = second.fresh(NEXT_PILOT)
                elapsed_screen = perf_counter() - clock
                clock = perf_counter()
                next_menu = second.menu_at_intro(next_intro)
                elapsed_next_menu = perf_counter() - clock
                clock = perf_counter()
                _, gates = second.native_intro(next_intro)
                elapsed_next_native = perf_counter() - clock
                report["hypothetical_b61"] = {
                    "introduction": next_intro, "native_gates": gates, "next_use_menu": next_menu,
                    "held_pairs_on_pre_b61_stage": len(second.held),
                    "seconds": {"exact_fresh_screen": elapsed_screen, "complete_next_use_menu": elapsed_next_menu,
                                "native_introduction_gates": elapsed_next_native},
                }
        reports.append(report)
    return {"mode": "calibration", "draws": 0, "full_sweep_run": False, "source": root.source["reference"], "B_code": p.B_CODE,
            "source_held_pairs": len(root.held), "setup_seconds": elapsed_root, "reports": reports}


def bound_seals(design, code):
    p.require(design and code and design != code, "The full census requires separate design and code seals")
    raw, plan = p.sealed(design, PLAN)
    p.require((p.ROOT / PLAN).read_bytes() == raw, "The design on disk differs from the supplied seal")
    p.require(check_output(["git", "merge-base", "--is-ancestor", design, code], cwd=p.ROOT) == b"",
              "The design must precede the implementation seal")
    modules = []
    for name in ("prefixes.py", "job.py"):
        path = p.HERE / name
        raw, seal = p.sealed(code, path.relative_to(p.ROOT))
        p.require(path.read_bytes() == raw, "The executing code differs from the supplied seal")
        modules.append(seal)
    return {"design": plan, "code": modules}


def full(output, design, code, second_max_sources):
    seals = bound_seals(design, code)
    root = p.Prefix.source_58()
    first, referred = p.sweep(root)
    p.require(first["fresh_spellings"] == 176, "The first exact census must reach every registered payer")
    receipt = {"mode": "registered_census", "draws": 0, "seals": seals, "source": root.source["reference"], "B_code": p.B_CODE,
               "first": first, "second": [], "total_prepared_first_spellings": len(referred),
               "second_max_sources": second_max_sources, "second_source_sequence_mass": [0, 1],
               "second_prepared_sequence_mass": [0, 1],
               "unrun_second_sources": [{"path": key, "introductory_spellings": len(q.held)} for key, q, _ in referred],
               "third_phase": "not_run"}
    write(output, receipt, overwrite=False)
    total, prepared_total = Fraction(), Fraction()
    for index, (key, next_source, first_mass) in enumerate(referred[:second_max_sources]):
        second, further = p.sweep(next_source)
        p.require(not further, "Third phase requires a separately admitted gate")
        total += first_mass * Fraction(*second["qualified_consecutive_raw_sequence_mass"])
        prepared_total += first_mass * Fraction(*second["prepared_consecutive_raw_sequence_mass"])
        receipt["second_source_sequence_mass"] = p.ratio(total)
        receipt["second_prepared_sequence_mass"] = p.ratio(prepared_total)
        receipt["second"].append({"after_first_path": key, "raw_first_path_mass": p.ratio(first_mass), "sweep": second})
        receipt["unrun_second_sources"] = receipt["unrun_second_sources"][1:]
        write(output, receipt, overwrite=True)
        print(f"Completed {index + 1}/{len(referred)} retained first spellings", flush=True)


def write(path, receipt, *, overwrite):
    path.parent.mkdir(parents=True, exist_ok=True)
    data = (json.dumps(receipt, sort_keys=True, separators=(",", ":")) + "\n").encode()
    if path.suffix == ".gz":
        data = gzip.compress(data, mtime=0)
    if overwrite:
        checkpoint = path.with_name(f".{path.name}.{sha256(data).hexdigest()[:16]}.tmp")
        with checkpoint.open("xb") as file:
            file.write(data)
        checkpoint.replace(path)
    else:
        with path.open("xb") as file:
            file.write(data)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--design-seal")
    parser.add_argument("--code-seal")
    parser.add_argument("--second-max-sources", type=int, default=0)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    p.require(args.second_max_sources >= 0 and not args.output.exists(), "Invalid cap or output already exists")
    if args.pilot:
        p.require(not (args.design_seal or args.code_seal or args.second_max_sources),
                  "The named calibration cannot run any part of the new census")
        write(args.output, pilot(), overwrite=False)
    else:
        full(args.output, args.design_seal, args.code_seal, args.second_max_sources)


if __name__ == "__main__":
    main()
