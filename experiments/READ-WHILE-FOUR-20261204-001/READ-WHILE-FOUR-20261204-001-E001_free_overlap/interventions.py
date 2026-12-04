"""Replay fixed-support lower deletions and matched controls from sealed eligibility."""

import argparse
from functools import cache
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ARTIFACTS = ROOT / "artifacts" / HERE.parent.name / HERE.name
CONTROL_DIR = ARTIFACTS / "controls"
GROWTH_DIR = ARTIFACTS / "growth"
PREVIOUS = Path("FOUR-FROM-A-GROWN-LAYER-20261204-001/FOUR-FROM-A-GROWN-LAYER-20261204-001-E001_independent_start")
MATCHER_PATH = ROOT / "experiments" / PREVIOUS / "controls.py"
MATCHER_SHA256 = "1b3c3422384ba0d24dfefdd6253255f92f14aa9e87d66825c0e3ffc5ae567970"
START_SHA256 = "aca5be93ba4df62845baf6b89607a23fc5061a5020dd486095bc8736128af93b"
ORDERS = ("ascending", "descending")
START_LAWS = 32
HISTORIES = 100
HORIZON = 600


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(raw):
    return sha256(raw).hexdigest()


def rows_digest(rows):
    return digest(json.dumps(rows, separators=(",", ":")).encode("ascii"))


@cache
def matcher():
    require(digest(MATCHER_PATH.read_bytes()) == MATCHER_SHA256, "The frozen predecessor matcher has changed")
    spec = spec_from_file_location("read_while_four_frozen_controls", MATCHER_PATH)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def normalize_laws(stage):
    return matcher()._prior().referee._triples(stage)


def save_once(path, record):
    raw = (json.dumps(record, indent=2) + "\n").encode("utf-8")
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, prefix=f".{path.name}.", delete=False) as spool:
        spool.write(raw)
        staged = Path(spool.name)
    try:
        os.link(staged, path)
    finally:
        staged.unlink()
    return digest(raw)


def phase(name, binding, build):
    path = CONTROL_DIR / f"{name}.json"
    if path.exists():
        raw = path.read_bytes()
        record = json.loads(raw)
        require(record.get("binding") == binding, f"The existing {name} receipt binds a different input or producer")
        return record, digest(raw)
    started = perf_counter()
    result = build()
    record = {"binding": binding, **result, "seconds": round(perf_counter() - started, 6)}
    return record, save_once(path, record)


def start_roster(base):
    base = normalize_laws(base)
    require(len(base) == START_LAWS and len(set(base)) == START_LAWS
            and {x for law in base for x in law} == set(range(27)),
            "Expected the fixed 32-law start on original names 0 through 26")
    return base


def history(raw, base, case, *, archived=False):
    entry = json.loads(raw)
    start_key, weighting = ("base_sha256", "pair") if archived else ("start_sha256", "W_pair")
    require(entry["case"] == case and entry[start_key] == rows_digest(base) == START_SHA256
            and entry["weighting"] == weighting and entry["old_probability"] == 0.9 and entry["cadence"] == 1,
            f"History {case} has a different identity, start or offer rule")
    births = normalize_laws(matcher()._prior().off.unpack(entry["births_zlib"], entry["births_sha256"]))
    require(entry["accepted_births"] == len(births) == HORIZON and len(set(base + births)) == len(base + births),
            f"History {case} repeats a law or disagrees with its accepted count")
    return entry, births


def checked_sources(manifest):
    actual = {}
    for name, expected in manifest.items():
        path = Path(name)
        resolved = (ROOT / path).resolve()
        require(not path.is_absolute() and resolved.is_relative_to(ROOT), f"Invalid sealed source path {name!r}")
        fingerprint = digest(resolved.read_bytes())
        require(fingerprint == expected, f"Source digest mismatch for {name}")
        actual[name] = fingerprint
    return actual


def eligible_input(ledger):
    base = start_roster(ledger["base"])
    rows = ledger["eligible"]
    cases = {f"h{index:04d}": GROWTH_DIR / "histories" / f"h{index:04d}.json" for index in range(HISTORIES)}
    sealed_paths = {str(path.relative_to(ROOT)) for path in cases.values()}
    require(rows_digest(base) == ledger["base_sha256"] == START_SHA256
            and ledger["fixed_inputs"] == list(range(27))
            and ledger["history_count"] == HISTORIES and ledger["horizon"] == HORIZON
            and ledger["weighting"] == "W_pair" and ledger["old_probability"] == 0.9 and ledger["cadence"] == 1
            and set(ledger["histories"]) == sealed_paths and set(ledger["raw_hashes"]) == cases.keys()
            and ledger["counts"].get("eligible_uses", 0) == len(rows),
            "Expected the complete sealed 100-history population on the fixed start")
    keys = [(row["index"], row["use"], row["holder"]) for row in rows]
    require(keys == sorted(set(keys)), "Eligibility is unordered or contains duplicate identities")
    histories = {}
    sources = {}
    eligible_cases = {row["case"] for row in rows}
    for index, (case, path) in enumerate(cases.items()):
        source = str(path.relative_to(ROOT))
        raw = path.read_bytes()
        fingerprint = digest(raw)
        require(fingerprint == ledger["histories"][source], f"Unsealed history bytes for {case}")
        entry, births = history(raw, base, case)
        lineage = ledger["raw_hashes"][case]
        prefix = entry["independent_gate_and_prefixes"]
        require(entry["index"] == index and entry["seed"] == ledger["seed_base"] + index
                and entry["births_sha256"] == lineage["births_sha256"]
                and entry["twins_sha256"] == lineage["disagreement_states_sha256"]
                and prefix["prefixes"]["prefixes_certified"] == HORIZON and not prefix["offers"]["failures"],
                f"History {case} disagrees with the sealed lineage or full-prefix receipt")
        if case in eligible_cases:
            histories[case] = (entry, births)
        sources[source] = fingerprint

    for row in rows:
        case, index, use, holder = (row[key] for key in ("case", "index", "use", "holder"))
        require(type(index) is int and 0 <= index < HISTORIES and case == f"h{index:04d}"
                and type(use) is int and type(holder) is int and holder >= 27,
                f"Malformed eligible identity for {case}")
        source = str(cases[case].relative_to(ROOT))
        require(row["history_path"] == source, f"Eligible use {case}/{use}/{holder} has a different archive path")
        entry, births = histories[case]
        require(1 <= row["determined_at"] < use <= len(births) and holder in births[use - 1]
                and holder in {x for law in births[:use - 1] for x in law}
                and tuple(row["joining"]) == births[use - 1] and row["births_sha256"] == entry["births_sha256"],
                f"Eligible use {case}/{use}/{holder} disagrees with the accepted history")
        pre = base + births[:use - 1]
        require(tuple(map(tuple, row["pre_use_stage"])) == pre and row["pre_use_stage_sha256"] == rows_digest(pre),
                f"Eligible use {case}/{use}/{holder} has a mismatched pre-use stage")
    return base, histories, sources, checked_sources(ledger["inputs"])


def identity(row):
    result = {key: row[key] for key in ("case", "index", "use", "holder", "joining", "determined_at",
                                       "pre_use_stage_sha256", "history_path", "births_sha256")}
    if "new_at_use" in row:
        result["new_at_use"] = row["new_at_use"]
    return result


def supported(base, births, row):
    """Select both supports from the intact prefix before any deletion is read."""
    started = perf_counter()
    chooser = matcher()._prior().off.choose_support
    prefix = base + births[:row["use"] - 1]
    fixed = {}
    for order in ORDERS:
        names, minimality = chooser(prefix, row["holder"], order == "descending")
        require(tuple(sorted(set(names))) == tuple(names) and set(names) <= set(range(27))
                and set(minimality) == {str(x) for x in names},
                f"Invalid support certificate for {row['case']}/{row['use']}/{row['holder']}/{order}")
        fixed[order] = {"names": names, "minimality_witness_pairs": minimality}
    new = sorted(set(row["joining"]) - {name for law in prefix for name in law})
    return {**identity(row), "supports": fixed, "new_at_use": new, "seconds": round(perf_counter() - started, 6)}


def panel_matcher(base, births, row, order, *, compare):
    support = row["supports"][order]["names"]
    return matcher().test_use(base, births, row["holder"], row["use"], order, support=support, compare=compare)


def original_panels(base, histories, chosen):
    rows = []
    for entry in chosen:
        births = histories[entry["case"]][1]
        for order in ORDERS:
            direct = panel_matcher(base, births, entry, order, compare=False)
            panel = direct["panel"]
            if panel is None or panel["deletions_checked"] != START_LAWS or panel["equal_word_checks"] != 2 * START_LAWS:
                status = "unresolved_original_panel"
            else:
                status = "actual_release" if direct["candidate"] else "zero_actual_release"
            rows.append({
                **identity(entry), "order": order, "support": entry["supports"][order]["names"],
                "status": status, "reason": direct["reason"], "actual_held_pairs": direct.get("actual_held_pairs", []),
                "panel": panel, "seconds": direct["seconds"],
            })
    return rows


def comparable(value):
    # Python API tuples and their durable JSON arrays encode the same witness.
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


def literal_panel(base, additions, join, holder):
    """Check the written upper knot directly with no substituted reading."""
    read = matcher()._prior().independent.panel(base, additions, join, holder)
    require(read["deletions_checked"] == START_LAWS and not read["needed_start"],
            "Literal control disagrees with the written law on a lower deletion")
    return read


def private_comparisons(base, histories, chosen, panels):
    rows = []
    by_use = {(row["case"], row["use"], row["holder"]): row for row in chosen}
    for entry in panels:
        if entry["status"] != "actual_release":
            continue
        item = by_use[entry["case"], entry["use"], entry["holder"]]
        births = histories[entry["case"]][1]
        result = panel_matcher(base, births, item, entry["order"], compare=True)
        require(comparable(result["panel"]) == comparable(entry["panel"]),
                f"The private pass changed the sealed actual panel for {entry['case']}/{entry['use']}/{entry['order']}")
        join = births[entry["use"] - 1]
        literal_actual = literal_panel(base, births[:entry["use"] - 1], join, entry["holder"])
        literal_private = None
        if result["verified"]:
            status = "controlled"
            private = result["private"]
            expected = 2 * len(entry["panel"]["needed_start"])
            require(private["panel"]["deletions_checked"] == START_LAWS
                    and not private["panel"]["needed_start"] and all(private["gates"].values())
                    and private["whole_releases_preserved"] == private["support_port_releases_preserved"] == expected
                    and private["written_prefixes"]["prefixes_certified"] == len(private["added_comparator_laws"]) + 1,
                    f"The frozen result lacks a complete matched control for {entry['case']}/{entry['use']}")
            literal_private = literal_panel(base, tuple(private["added_comparator_laws"]), join, entry["holder"])
        elif result["unresolved"] or result["private"] is None:
            status = "unresolved_private_comparison"
        else:
            status = "finite_templates_exhausted"
        rows.append({
            **identity(entry), "order": entry["order"], "support": entry["support"], "status": status,
            "actual_released_start_indices": entry["panel"]["needed_start"], "result": result,
            "literal_actual": literal_actual, "literal_private": literal_private,
        })
    return rows


def tally(panels, private):
    comparisons = {(row["case"], row["use"], row["holder"], row["order"]): row for row in private}
    classifications = []
    for row in panels:
        key = (row["case"], row["use"], row["holder"], row["order"])
        checked = comparisons.get(key)
        status = checked["status"] if checked is not None else row["status"]
        record = {name: row[name] for name in ("case", "index", "use", "holder", "order", "support", "new_at_use")}
        reason = checked["result"]["reason"] if checked is not None else row["reason"]
        record.update(status=status, reason=reason, released=(row["panel"] or {}).get("needed_start", []))
        if checked is not None and status == "controlled":
            match = checked["result"]["private"]
            record.update(whole_releases_matched=match["whole_releases_preserved"],
                          private_released=match["panel"]["needed_start"], template=match["template"])
        classifications.append(record)
    statuses = ("controlled", "finite_templates_exhausted", "unresolved_private_comparison",
                "unresolved_original_panel", "zero_actual_release")
    return {
        "by_status": {name: sum(row["status"] == name for row in classifications) for name in statuses},
        "first_controlled_use": next((row for row in classifications if row["status"] == "controlled"), None),
        "controlled_uses": [row for row in classifications if row["status"] == "controlled"],
        "unresolved": [row for row in classifications if row["status"].startswith("unresolved")],
        "classifications": classifications,
    }


def run(expected_digest):
    path = GROWTH_DIR / "eligibility.json"
    raw = path.read_bytes()
    fingerprint = digest(raw)
    if expected_digest is not None:
        require(fingerprint == expected_digest, "Eligibility bytes do not match the approved digest")
    ledger = json.loads(raw)
    base, histories, sources, input_hashes = eligible_input(ledger)
    binding = {
        "eligibility_path": str(path.relative_to(ROOT)), "eligibility_sha256": fingerprint,
        "matcher_sha256": MATCHER_SHA256, "producer_sha256": digest(Path(__file__).read_bytes()),
    }
    supports, supports_sha = phase("supports", binding, lambda: {
        "base_sha256": rows_digest(base), "histories": sources, "source_file_sha256": input_hashes,
        "rows": [supported(base, histories[row["case"]][1], row) for row in ledger["eligible"]],
    })
    binding = {**binding, "supports_sha256": supports_sha}
    panels, panels_sha = phase("panels", binding, lambda: {
        "rows": original_panels(base, histories, supports["rows"]),
    })
    binding = {**binding, "panels_sha256": panels_sha}
    comparisons, private_sha = phase("private", binding, lambda: {
        "rows": private_comparisons(base, histories, supports["rows"], panels["rows"]),
    })
    binding = {**binding, "private_sha256": private_sha}
    summary, _ = phase("summary", binding, lambda: {
        "eligible_uses": len(ledger["eligible"]), "fixed_support_orders": len(panels["rows"]),
        "sealed_history_hashes_checked": len(sources), "sealed_input_hashes_checked": len(input_hashes),
        "complete_actual_panels": sum(row["status"] != "unresolved_original_panel" for row in panels["rows"]),
        "private_comparisons": len(comparisons["rows"]),
        "phase_seconds": {"supports": supports["seconds"], "panels": panels["seconds"], "private": comparisons["seconds"]},
        **tally(panels["rows"], comparisons["rows"]),
    })
    return summary


def calibrate():
    old = ROOT / "artifacts" / PREVIOUS / "growth"
    start_path = old / "start.json"
    case_path = old / "histories/h0009.json"
    start_raw, case_raw = start_path.read_bytes(), case_path.read_bytes()
    base = start_roster(json.loads(start_raw)["base"])
    archived, births = history(case_raw, base, "h0009", archived=True)
    require(archived["births_sha256"] == "18272acc599268e7350633e008c802b529cb1651b3b4effe010453e9b530ed08"
            and births[378] == (27, 52, 77),
            "The calibration does not identify the sealed h0009 use")
    row = {
        "case": "h0009", "index": 9, "use": 379, "holder": 27, "joining": (27, 52, 77),
        "determined_at": None, "pre_use_stage_sha256": rows_digest(base + births[:378]),
        "history_path": str(case_path.relative_to(ROOT)), "births_sha256": archived["births_sha256"],
    }
    binding = {
        "matcher_sha256": MATCHER_SHA256, "producer_sha256": digest(Path(__file__).read_bytes()),
        "sources": {str(start_path.relative_to(ROOT)): digest(start_raw), str(case_path.relative_to(ROOT)): digest(case_raw)},
    }

    def build():
        chosen = supported(base, births, row)
        histories = {"h0009": (archived, births)}
        panels = original_panels(base, histories, [chosen])
        private = private_comparisons(base, histories, [chosen], panels)
        ascending = next(entry for entry in private if entry["order"] == "ascending")
        require(chosen["supports"]["ascending"]["names"] == [1, 14, 15, 16, 19, 23]
                and ascending["status"] == "controlled" and ascending["actual_released_start_indices"] == [4, 23, 30, 31]
                and ascending["result"]["private"]["whole_releases_preserved"] == 8,
                "Frozen calibration failed to reproduce the sealed ascending intervention")
        return {"support": chosen, "panels": panels, "private": private, **tally(panels, private)}

    name = "calibration"
    original_report = CONTROL_DIR / f"{name}.json"
    if original_report.exists() and json.loads(original_report.read_bytes())["binding"] != binding:
        name = f"calibration-{binding['producer_sha256'][:12]}"
    report, _ = phase(name, binding, build)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("calibrate", "run"))
    parser.add_argument("--eligibility-sha256", help="Require this exact SHA-256 in run mode")
    args = parser.parse_args()
    if args.mode == "calibrate":
        require(args.eligibility_sha256 is None, "The archive calibration has no scored eligibility input")
        report = calibrate()
        output = {key: report[key] for key in ("by_status", "first_controlled_use", "unresolved", "seconds")}
    else:
        report = run(args.eligibility_sha256)
        output = {key: report[key] for key in ("eligible_uses", "fixed_support_orders", "complete_actual_panels",
                                              "private_comparisons", "sealed_history_hashes_checked",
                                              "sealed_input_hashes_checked", "by_status", "first_controlled_use",
                                              "unresolved", "phase_seconds")}
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
