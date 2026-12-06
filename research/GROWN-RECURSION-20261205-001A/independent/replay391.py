"""Reproduce the actually released B391 continuations without starting another stream."""

import argparse
from collections import Counter
from hashlib import sha256
from subprocess import run

from attest391 import certify, role
from clock391 import ARTIFACTS, checked_trace, frozen_inputs, path
from chronology370 import names
from origin391 import GROUPS, ROOT, git_bytes, origin, read_at, require, save
from read391 import scan
from replay385 import equal


def brief(candidate):
    panel = candidate["panel"]
    return {"birth": candidate["birth"], "knot": candidate["knot"], "payer": candidate["payer"], **panel,
            "gates": candidate["gates"], "signed": {w: {"alignment": row["source_sign"],
                       "intact_siblings": row["siblings"]["signed_counts"],
                       "returns": {k: (v["count"], v["only_aligned"]) for k, v in row["restorations"].items()},
                       "same_input_mates": {k: v["counts"] for k, v in row["mates"].items()}}
                       for w, row in candidate["signed"].items()}}


def inspect(case, group, release, stop):
    physical = read_at(release, path(group, "physical"))
    reads = read_at(release, path(group, "readings"))
    require(reads["end"] == stop["end"] and reads["decision"] == stop["winner"], "Issued physical and signed stops differ")
    suffix, payers, clock = checked_trace(case, group, physical, stop)
    independent = scan(case, suffix, payers)
    checked = certify(case, suffix, independent, reads)
    equal(independent["decision"], stop["winner"], "first exact singly-grown continuation")
    readings, signed = independent["tally"].copy(), independent["signed_tally"]
    disposition = clock["dispositions"]
    readings.update(new_offers=clock["raw_draws"], accepted=len(suffix), rejected=disposition.get("rejected", 0),
                    repeated_offers=disposition.get("repeat", 0), streams=1,
                    new_distinctions=len(names(case["stage"] + suffix)) - len(names(case["stage"])),
                    births_with_exact_loss=len({r["birth"] for r in independent["losses"]}))
    hashes = {path(group, key): sha256(git_bytes(release, path(group, key))).hexdigest()
              for key in ("physical", "readings", "stop")}
    checkpoint = save(f"stream-{group}-referee.json.gz", {"seal": release, "clock": clock, "stop": stop,
                       "archive_sha256": hashes, "independent_readings": independent, "counts": readings,
                       "signed": signed, "issued_evidence": checked}, compressed=True)
    refusal = {k: v["birth"] for k, v in independent["first_failures"].items() if v is not None}
    return {"stream": group, "stop": stop, "counts": readings, "signed": signed, "archive_evidence": checkpoint,
            "verified_issued_evidence": checked, "first_unpaid": refusal, "source_first_closed": independent["source_word_first_closed"],
            "held_source_first_closed": independent["source_word_with_grown_first_closed"],
            "exact": [brief(row) for row in independent["losses"]]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seal", required=True)
    parser.add_argument("--through", choices=GROUPS, type=int, required=True)
    options = parser.parse_args()
    release = options.seal
    stops = [read_at(release, path(i, "stop")) for i in range(options.through + 1)]
    design, code = stops[0]["design_seal"], stops[0]["code_seal"]
    inputs = frozen_inputs(design, code, release)
    case = origin()
    total, signs, checks = Counter(), Counter(), Counter()
    by_stream = []
    for i, stop in enumerate(stops):
        require(stop["design_seal"] == design and stop["code_seal"] == code, "An opened seed changes the frozen contract")
        row = inspect(case, i, release, stop)
        require(not stop["winner"] or i == options.through, "A later seed opened beyond an independently verified stop")
        total.update(row["counts"])
        signs.update(row["signed"])
        checks.update(row["verified_issued_evidence"])
        by_stream.append(row)
        print(i, dict(row["counts"]), dict(row["verified_issued_evidence"]), row["archive_evidence"], flush=True)
    summary = f"{ARTIFACTS}/summary.json"
    if run(["git", "cat-file", "-e", f"{release}:{summary}"], cwd=ROOT, capture_output=True).returncode == 0:
        shown = read_at(release, summary)
        equal(shown["streams_reached"], len(by_stream), "aggregate authorized stops")
        equal(shown["counts"], total, "all raw, paid and exact scientific denominators")
        equal(shown["signed_counts"], signs, "all gated signed denominators")
        for a, b in zip(shown["streams"], by_stream, strict=True):
            for key in ("stream", "counts", "source_first_closed", "held_source_first_closed"):
                equal(a[key], b[key], "per-seed aggregate counts and first source closures")
            equal({role(k): v for k, v in a["first_unpaid"].items()}, b["first_unpaid"], "per-seed first irreversible payment failures")
        reported = []
        for row in by_stream:
            for q in row["exact"]:
                keys = ("birth", "knot", "payer", "holder", "holder_birth", "slot", "axes", "gates")
                reported.append({"stream": row["stream"], **{k: q[k] for k in keys}, "words": q["words_lost"], "primary": q["gates"]["primary"]})
        equal(shown["candidates"], reported, "all reached exact candidate summaries")
        winner = None if not stops[-1]["winner"] else {"stream": stops[-1]["stream"], **stops[-1]["winner"]}
        equal(shown["winner"], winner, "the whole experiment decision")
    print(save("replay_referee.json", {"science_seal": release, "design_seal": design, "executed_code_seal": code, "frozen_inputs": inputs,
                                     "counts": total, "signed_tallies": signs, "verified_issued_evidence": checks,
                                     "streams": by_stream, "no_new_raw_draws": True}))


if __name__ == "__main__":
    main()
