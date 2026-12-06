"""Check the new reader using sealed source cohorts and independent negative components."""

from contextlib import ExitStack
import gzip
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = HERE.parent.name
CODE = ROOT / "experiments" / TICKET / f"{TICKET}-E001_free"


def load(path, label):
    spec = spec_from_file_location(label, path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


reading = load(CODE / "reading.py", "b389_calibration")
physical = load(CODE / "physical.py", "b389_calibration_fixed")
read, require = reading.read, reading.require


def source_calibration(fork):
    stage, before = fork["stage"], fork["pre_mark_stage"]
    arms = reading.engine._arms(fork["paid"])
    now = reading.engine.snapshot(stage, arms, fork["cuts"])
    n = now["width"]
    tables = reading.signed_tables(now, reading.S, arms)
    output = {}
    for word in reading.S_WORDS:
        result, wrong = {}, {}
        for role, mark in reading.RESTORATIONS.items():
            aligned = reading.ALIGNED[word][mark]
            table = tables[role]["target"]
            raw, proof = reading.restoration(now, role, reading.S, word, aligned, table, arms[role])
            require(proof["aligned_only"] and proof["reimposing_source_blocks_all"], "The licensed source failed a signed reimposition")
            _, adversarial = reading.restoration(now, role, reading.S, word, aligned.translate(read.FLIP), table, arms[role])
            require(not adversarial["aligned_only"] and adversarial["aligned_bypass"] is not None, "The opposite sign passes the aligned test")
            result[role], wrong[role] = (raw, proof), adversarial["aligned_bypass"]
        require([len(result[role][0]) for role in ("omit_65", "bare_K", "omit_D", "omit_J")] == [137, 12, 1, 2],
                "An inherited original support cohort changed")
        with ExitStack() as stack:
            intact = read.Projection(stack, stage, (1 << n) - 1)
            local = reading.switched(result["omit_65"][0], intact, moving=(46, word[0]), held=(44, word[2]))
            old = reading.switched(result["bare_K"][0], intact, moving=(44, word[2]), held=(46, word[0]))
            sibling = reading.whole_siblings(before, intact, reading.S, word, 0, n)
        require(local["counts"]["fixed_h_admits_reversal"] == sibling["cohort"] == 137 and sibling["all_survive"]
                and old["counts"]["fixed_h_admits_reversal"] == 12, "A known fixed-original reversal or complete sibling changed")
        output[word] = {"returns": {role: item[1] for role, item in result.items()},
                        "wrong_sign_bypasses": wrong, "fixed_44_reverse_46": local,
                        "fixed_46_reverse_44": old, "all_original_siblings_at_65": sibling}
    return output


def wrong_h_control():
    """The stronger probe must fail if the same original can reverse only when h changes."""
    n = 49
    with ExitStack() as stack:
        intact = read.Projection(stack, (), (1 << n) - 1, ([45], [-47], [49]))
        weaker = reading.switched({0: 0}, intact, moving=(44, "0"), held=(46, "0"), h=(48, "0"))
    require(weaker["counts"]["fixed_h_admits_reversal"] == 0 and weaker["counts"]["released_h_admits_reversal"] == 1,
            "Releasing h wrongly passed the strong comparison")
    return weaker


def earlier_incompatible():
    outcomes = []
    before_58 = reading.older.archived_prefix()["stage"]
    for stream, age, expected_count in ((2, 93, 77), (3, 86, 22)):
        path = f"artifacts/{reading.FAMILY}/streams/stream-{stream}"
        payload, physical_ref = reading.archive(f"{path}/physical.json")
        receipt, reading_ref = reading.archive(f"{path}/readings.json.gz")
        births = read.laws_of(json.loads(payload)["births"])
        before = before_58 + births[:age - 59]
        after = before + (births[age - 59],)
        saved = next(row for row in json.loads(gzip.decompress(receipt))["losses"] if row["birth"] == age)
        axes, slot = tuple(saved["axes"]), saved["slot"]
        n = reading.engine.source.width(after)
        with ExitStack() as stack:
            intact = read.Projection(stack, after, (1 << n) - 1)
            rows = {word: reading.whole_siblings(before, intact, axes, word, slot, n) for word in saved["words"]}
        require(all(row["signed_counts"]["sibling"] == expected_count and not row["all_survive"] for row in rows.values()),
                "An earlier original-input failure now passes")
        outcomes.append({"birth": age, "stream": stream, "sources": (physical_ref, reading_ref),
                         "lost_words": {word: {"originals": row["cohort"], "counts": row["signed_counts"]} for word, row in rows.items()}})
    old_conflict = reading.engine.fork_certificate()
    require(not old_conflict["overlap"]["any_primary_overlap"], "The deliberately incompatible older source became compatible")
    return {"incompatible_46_fork": old_conflict["overlap"]["any_primary_overlap"], "actual_lower_stage_losses": outcomes}


def earlier_positive():
    ref = f"research/{reading.OLD_TICKET}/reader/calibrate.py"
    raw, receipt = reading.archive(ref)
    require((ROOT / ref).read_bytes() == raw, "The inherited positive calibration differs from its seal")
    known = load(ROOT / ref, "b389_old_positive").closed_before114()
    require([row["birth"] for row in known["decisions"]] == [107, 114], "The earlier free component witness does not replay")
    return {"sources": (*known["references"], receipt), "decisions": known["decisions"]}


def main():
    begun = perf_counter()
    fixed = physical.fixed()
    reader = reading.start(fixed["base"], fixed["births"], fixed["events"])
    fork = reading.fork_certificate()
    require(len(reader.arms) == 14 and reader.fork_digest == fixed["reference"]["stage_sha256"],
            "The observer and physical adapter disagree before the first draw")
    source_ready = perf_counter()
    checks = source_calibration(fork)
    signed_done = perf_counter()
    result = {"new_draws": 0, "at_65": checks, "earlier_failures": earlier_incompatible(), "earlier_positive": earlier_positive(),
              "adversarial_release_h": wrong_h_control(), "seconds": {"fork": round(source_ready - begun, 3),
              "signed_source": round(signed_done - source_ready, 3), "total": round(perf_counter() - begun, 3)}}
    (HERE / "fork.json").write_text(json.dumps(fork, indent=2) + "\n")
    (HERE / "calibration.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"roles": len(reader.arms), "stage_sha256": reader.fork_digest,
                      "counts": {word: {name: role["count"] for name, role in row["returns"].items()} for word, row in checks.items()},
                      "seconds": result["seconds"]}, indent=2))


if __name__ == "__main__":
    main()
