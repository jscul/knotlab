"""Replay the fixed source and adversarial signed components without new draws."""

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


def module(name):
    spec = spec_from_file_location(f"b391_source_calibration_{name}", CODE / f"{name}.py")
    loaded = module_from_spec(spec)
    spec.loader.exec_module(loaded)
    return loaded


reading, physical = module("reading"), module("physical")
read, require = reading.read, reading.require


def licensed_source(fork):
    """Repeat the five original cohorts and all three earlier movements at the frozen tip."""
    arms = reading.engine._arms(fork["paid"])
    snapshot = reading.engine.snapshot(fork["stage"], arms, fork["cuts"])
    views = reading.signed_tables(snapshot, reading.T, arms)
    n, result = snapshot["width"], {}
    for word in reading.T_WORDS:
        states, records = {}, {}
        for name in reading.RESTORATIONS:
            states[name], records[name] = reading.restoration(snapshot, name, reading.T, word, word, views[name]["target"], arms[name])
        roles = ("omit_99", "omit_65", "bare_K", "omit_D", "omit_J")
        require([records[name]["count"] for name in roles] == [91, 104, 12, 1, 1]
                and all(row["aligned_only"] and row["reimposing_source_blocks_all"] for row in records.values()),
                "The five signed cohorts at the licensed source differ")
        with ExitStack() as stack:
            board = read.Projection(stack, fork["stage"], (1 << n) - 1)
            siblings = reading.siblings(fork["pre_mark_stage"], board, reading.T, word, 3, n)
            moves = {age: reading.fixed_mates(states[literal], board, reading.T, word, moving)
                     for age, (literal, _, _, moving) in reading.REVERSALS.items()}
        require(siblings["cohort"] == 91 and siblings["all_survive"]
                and [row["counts"]["fixed_h_admits_reversal"] for row in moves.values()] == [91, 104, 12],
                "The source loses a preserved sibling or an ancestral same-original reversal")
        result[word] = {"restorations": records, "original_siblings": siblings, "fixed_original_mates": moves}
    return result


def opposite_only_Q():
    """Build a signed fixture where blocking the full pair falsely suggests the required orientation."""
    stage = ((4, 44, 46), (18, 44, 46), (3, 4, 18), (4, 18, 25))
    axes, target = (46, 60, 44, 58), "0000"
    expected = reading.ALIGNMENT[target]["Q"]
    wrong = reading.reimposed_witness(stage, 61, axes, target, reading.Q, (expected,))
    blocked = reading.reimposed_witness(stage, 61, axes, target, reading.Q, reading.SOURCES["Q"][1])
    require(wrong is not None and read.bits(wrong, reading.Q) == expected.translate(read.FLIP) and blocked is None,
            "The opposite-Q bypass fixture does not distinguish the single aligned word")
    return {"target": target, "axes": axes, "needed_Q": expected, "actual_Q": read.bits(wrong, reading.Q),
            "allowed_after_blocking_aligned_only": hex(wrong), "allowed_after_blocking_both": None}


def archived_bypass():
    raw, reference = reading.archived(f"research/{reading.PARENT}/signed_options/evidence.json.gz")
    cases = json.loads(gzip.decompress(raw))["options"]
    wanted = (7, 77, (3, 13, 48))
    choice = next(r for r in cases if (r["stream"], r["before_birth"], tuple(r["candidate"])) == wanted)
    target = (46, 4, 44, 48)
    expected = next(panel for panel in choice["panels"] if tuple(panel["axes"]) == target)
    old = reading.older.archived_prefix()
    blob, tape_ref = reading.archived(f"{reading.TAPE}/physical.json")
    added = read.laws_of(json.loads(blob)["births"][:wanted[1] - 66])
    stage = old["stage"] + added + (wanted[2],)
    n = reading.engine.source.width(stage)
    omitted = len(old["base"]) + 64
    literal = stage[:omitted] + stage[omitted + 1:]
    hits = {}
    for word in expected["lost"]:
        bypass = reading.reimposed_witness(literal, n, target, word, reading.S, reading.SOURCES["S"][1])
        need = expected["signed"][word]["cuts"]["omit_65"]["after_reimpose"]
        require(not expected["signed"][word]["gates"]["newest_only_S"] and need is not None and bypass is not None,
                "An archived same-source bypass is no longer observed")
        hits[word] = {"bypass": hex(bypass), "S": read.bits(bypass, reading.S)}
    return {"source": reference, "tape": tape_ref, "target": target, "stream": wanted[0], "birth": wanted[1],
            "alternative": wanted[2], "observed_bypasses": hits}


def main():
    start = perf_counter()
    fixed = physical.fixed()
    reader = reading.start(fixed["base"], fixed["births"], fixed["events"])
    fork = reading.fork_certificate()
    require(reader.fork_digest == fixed["reference"]["stage_sha256"] and len(reader.arms) == 17,
            "The physical and signed readers have different fixed origins")
    initialized = perf_counter()
    at_99 = licensed_source(fork)
    signed_done = perf_counter()
    previous, ref = reading.archived(f"research/{reading.PARENT}/reader/calibration.json")
    positive = json.loads(previous)["earlier_positive"]["decisions"]
    require([row["birth"] for row in positive] == [107, 114] and all(row["all_eleven_paid"] for row in positive),
            "The sealed free predecessor calibration is missing")
    result = {"new_draws": 0, "signed_source": at_99, "opposite_aligned_Q_adversarial": opposite_only_Q(),
              "archived_S_bypass": archived_bypass(), "archived_free_positive": {"reference": ref, "decisions": positive},
              "seconds": {"physical_and_paid_fork": round(initialized - start, 3), "signed_source": round(signed_done - initialized, 3),
                          "total": round(perf_counter() - start, 3)}}
    (HERE / "fork.json").write_text(json.dumps(fork, indent=2) + "\n")
    (HERE / "calibration.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"roles": len(reader.arms), "stage_sha256": reader.fork_digest,
                      "signed_counts": {s: {k: v["count"] for k, v in row["restorations"].items()} for s, row in at_99.items()},
                      "seconds": result["seconds"]}, indent=2))


if __name__ == "__main__":
    main()
