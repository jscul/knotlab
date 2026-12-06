"""Authenticate and independently audit the two observed weighted archive joins."""

from collections import Counter
import gzip
from hashlib import sha256
import json
from pathlib import Path
from subprocess import check_output
from time import perf_counter

from ancestry import digest, replay
from physical import chronological, relation, require
from signed import analyze, stage_of


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FAMILY = "artifacts/CHANGING-READINGS-20261206-001C/CHANGING-READINGS-20261206-001C-E001_join_frequency/archive"
SEALED_PARENTS = "0f709a270c4041c04c4294622c688d5f18342c05"
ARCHIVE_HASHES = {4: "2723b166442858771aebc219df1ba9f4f341457f2e252b1073fbfd3c3a4c80e6",
                  6: "91df2960bdf31c6485daf004bb5d37943b5c291395f44d94c0dd092bda55cd11"}


def sealed(ref):
    raw = check_output(["git", "show", f"{ref['seal']}:{ref['path']}"], cwd=ROOT)
    require(sha256(raw).hexdigest() == ref["sha256"], "The saved authority differs from the sealed bytes")
    return raw


def departing_laws(base, saved, certified, aged):
    events = tuple(e for e in saved["events"] if e["birth"] not in aged)
    new_stage = stage_of(base, events)
    axes = certified["axes"]
    proposed = {"before_words": list(relation(new_stage[:-1], axes)), "after_words": list(relation(new_stage, axes))}
    stage, funding = chronological(base, events, saved["fresh_ages"])
    if stage is not None:
        require(stage == new_stage, "The cut changes the remaining roster")
        signed = analyze(base, saved, certified, skipped=aged, count_originals=False)
    else:
        signed = None
    return {"omitted_accepted_births": aged, "ordinary_raw_tape_replayed_after_omission": False,
            "literal_tables_even_if_unpaid": proposed, "exact_retained_payments": funding, "complete_controls_if_paid": signed}


def one(group, archive_hash):
    archive_path = f"{FAMILY}/stratified-{group:03d}.json.gz"
    raw_archive = (ROOT / archive_path).read_bytes()
    require(sha256(raw_archive).hexdigest() == archive_hash, "The audited produced case changed")
    result = json.loads(gzip.decompress(raw_archive))
    for group_of_refs in result["authority"].values():
        for ref in group_of_refs:
            sealed(ref)
    source = result["physical"]
    require(source == result["lower"] and source["seal"] == SEALED_PARENTS and source["path"].endswith(f"/stratified/root-{group}.json.gz"),
            "The qualifying record points to a different weighted family")
    old = json.loads(gzip.decompress(sealed(source)))
    base = tuple(map(tuple, old["real_start"]))
    require(old["family"] == group and old["bias"] == "stratified" and digest(base) == source["lower_sha256"]
            and old["lower"]["selected_seed"] == source["selected_lower_seed"], "The actual enrolled lower was changed")
    key, hit = next((k, x) for k, x in result["accepted_birth_reads"].items() if x["read"]["status"] == "qualified")
    cert = hit["read"]["certificate"]
    observed = replay(old, hit["first_observed_path"], cert["actual_offer"]["raw_draw"])
    require(digest(observed["events"]) == key and cert["actual_offer"] == observed["events"][-1]
            and cert["stage_sha256"] == digest(observed["stage"]) and hit["read"]["before_sha256"] == digest(observed["stage"][:-1]),
            "The positive comparison is not attached to the actual physical prefix")
    recorded_parts = cert["part_births"]
    old_target_selections = [r for r in observed["raw"] if r["stratification"] and r["stratification"]["inside_legacy_target_guide"]]
    conditioned = [r for r in observed["raw"] if r["stratification"]]
    actual = analyze(base, observed, cert)
    require(actual["passes"], "Independent direct SAT rejects an actual paid signed comparison")
    paid_sensitivities = []
    touched = set()
    for mark in observed["legacy_marks"]:
        age = mark["mark"]["birth"]
        directly_forced = any(r["raw"][0] == mark["raw_clock"] for r in old_target_selections)
        related = [side for side, births in enumerate(recorded_parts) if age in births]
        paid_sensitivities.append({"legacy_phase": mark["phase"], "raw_draw": mark["raw_clock"], "knot": mark["mark"]["knot"],
                                   "part_indices_before_removal": related, "inside_legacy_target_guide": directly_forced,
                                   **departing_laws(base, observed, cert, (age,))})
        touched.add(age)
    for draw in conditioned:
        tick, age, _, _, law, verdict, _ = draw["raw"]
        if verdict == "accepted" and age not in touched:
            paid_sensitivities.append({"legacy_phase": draw["phase"], "raw_draw": tick, "knot": law, "a_conditioned_nonmark": True,
                                       "inside_legacy_target_guide": draw["stratification"]["inside_legacy_target_guide"],
                                       **departing_laws(base, observed, cert, (age,))})
    if len(touched) > 1:
        paid_sensitivities.append({"combined_legacy_mark_omission": True, **departing_laws(base, observed, cert, tuple(sorted(touched)))})
    previous = tuple(cert["actual_offer"]["payer_roster_indices"])
    closing_donors = [{"index": i, "accepted_birth": None if i < len(base) else i-len(base)+1,
                       "law": observed["stage"][i]} for i in previous]
    closing = observed["raw"][-1]
    return {"group": group, "compared_production_file": {"path": archive_path, "sha256": archive_hash}, "old_frame": source, "base": base,
            "actual_trace_path": hit["first_observed_path"], "actual_raw_and_accepted": observed,
            "actual_clock_counts": dict(Counter(r["raw"][5] for r in observed["raw"])),
            "hit_mass_in_old_tree": observed["terminal_mass"], "closing_event": cert["actual_offer"], "closing_payer_donors": closing_donors,
            "closing_was_the_baseline_kernel": closing["proposal"]["kernel"] == "baseline", "closing_native_proposal": closing["proposal"],
            "prior_conditional_draws": conditioned, "prior_inside_legacy_target_draws": old_target_selections,
            "selected_reading": actual, "omitting_observed_legacy_events": paid_sensitivities}


def here():
    started = perf_counter()
    evidence = {"cases": [one(group, f) for group, f in ARCHIVE_HASHES.items()], "new_physical_random_draws": 0,
                "checker_hashes": {p.name: sha256(p.read_bytes()).hexdigest() for p in sorted(HERE.glob("*.py"))}}
    elapsed = perf_counter()-started
    receipt = HERE / "replay.json.gz"
    packed = {"evidence": evidence, "wall_seconds": elapsed}
    content = json.dumps(packed, separators=(",", ":"), allow_nan=False).encode()+b"\n"
    if receipt.exists():
        require(json.loads(gzip.decompress(receipt.read_bytes()))["evidence"] == json.loads(content)["evidence"], "The independent replay no longer reproduces")
    else:
        temporary = receipt.with_suffix(".tmp")
        temporary.write_bytes(gzip.compress(content, mtime=0))
        temporary.replace(receipt)
    print(receipt, sha256(receipt.read_bytes()).hexdigest(), f"{elapsed:.3f}s")
    for case in evidence["cases"]:
        print(case["group"], case["actual_clock_counts"], case["selected_reading"]["complete_original_inputs"],
              [(d["omitted_accepted_births"], d["exact_retained_payments"]["passes"], (d["complete_controls_if_paid"] or {}).get("passes"))
               for d in case["omitting_observed_legacy_events"]])


if __name__ == "__main__":
    here()
