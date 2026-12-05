"""Replay the saved sign clock through birth 348 with only birth 198 omitted."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter

from pysat.solvers import Cadical195


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
FAMILY = ROOT / "artifacts" / HERE.parents[1].name / HERE.parent.name
OUTPUT = FAMILY / "reading/omitted_clock.json"
ROSTER = FAMILY / "source_roster.json"
TERMINAL = ROOT / (
    "artifacts/FOLLOW-HOLDER-30-20261204-001/"
    "FOLLOW-HOLDER-30-20261204-001-E001_determination_and_use/stream/terminal.json"
)
FOLLOWUP = ROOT / (
    "artifacts/LOWER-AND-REPEAT-20261204-001/"
    "LOWER-AND-REPEAT-20261204-001-E001_two_tests/replication/followup.json"
)
SOURCE_SEAL = "0059679afd7a2d854e832aabaab53f5dedece7f1"
SOURCES = {
    ROSTER: "ec3ed971f707c245bf346dfffa0c4f63f6e1151a3e8659048687402be3ee6d76",
    TERMINAL: "a40ff425e2c507d37a7b5bfea353cb7c00bc054c8492dadf72de9c8056ccf350",
    FOLLOWUP: "ab256c6415f8364be2fba11608ec1a1f4cc4f60756ac1da01f58c4f901c61511",
}
ORIGINAL = tuple(range(27))
SUPPORT = (10, 11, 12, 18)
TARGETS = (0x003A53F, 0x7FC5AC0)
HOLDER, OMIT, END = 30, 198, 348
SCOPES = {"exact_anchors": ORIGINAL, "support_bins": SUPPORT}
LICENSE = ([0], [1])


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(rows):
    return sha256(json.dumps(rows, separators=(",", ":")).encode("ascii")).hexdigest()


def read_sources():
    loaded = {}
    for path, expected in SOURCES.items():
        raw = path.read_bytes()
        require(sha256(raw).hexdigest() == expected, f"Changed source {path}")
        loaded[path] = json.loads(raw)
    archived, source, roster = (loaded[path] for path in (TERMINAL, FOLLOWUP, ROSTER))
    base = tuple(map(tuple, archived["base"]))
    births = tuple(map(tuple, archived["births"]))
    require(len(base) == 33 and tuple(map(tuple, source["base"])) == base
            and tuple(map(tuple, source["births"])) == births[:OMIT]
            and archived["holder"] == source["holder"] == HOLDER
            and digest(base + births) == archived["stage_sha256"]
            and digest(base + births[:OMIT]) == source["stage_sha256"], "History and source prefix disagree")
    require(tuple(roster["anchors"]) == tuple(source["targets"]) == TARGETS
            and TARGETS[0] ^ TARGETS[1] == (1 << len(ORIGINAL)) - 1
            and roster["source_sha256"] == SOURCES[FOLLOWUP]
            and sum(1 << x for x in SUPPORT) in roster["ranked_minimal_masks"],
            "The support and exact anchors do not match the sealed source roster")
    require(births[OMIT - 1] == (11, 55, 58) and births[END - 1] == (30, 44, 74)
            and all(HOLDER not in law for law in births[OMIT:END - 1])
            and set(births[OMIT - 1]) <= {x for law in base + births[:OMIT - 1] for x in law},
            "The omitted law or the recorded later incidence changed")
    return base, births[:END]


def clauses(laws):
    for law in laws:
        yield [x + 1 for x in law]
        yield [-x - 1 for x in law]


def read_mark(solver, kept, birth, added):
    names = {x for law in kept for x in law}
    require(names == set(range(len(names))), "The retained roster must still have contiguous names")
    width = len(names)
    masks = [sum(1 << x for x in law) for law in kept]
    out = {}
    for label, scope in SCOPES.items():
        observations = []
        fixed_mask = sum(1 << x for x in scope)
        for target in TARGETS:
            fixed = [x + 1 if target & (1 << x) else -x - 1 for x in scope]
            states = {}
            for sign in (0, 1):
                if not solver.solve(assumptions=fixed + [HOLDER + 1 if sign else -HOLDER - 1]):
                    continue
                model = solver.get_model()
                require(len({abs(lit) for lit in model if 0 < abs(lit) <= width}) == width,
                        "An archived-prefix model omits a held distinction")
                state = sum(1 << (lit - 1) for lit in model if 0 < lit <= width)
                require((state & fixed_mask) == (target & fixed_mask) and (state >> HOLDER) & 1 == sign
                        and all((state & law) not in (0, law) for law in masks),
                        "A reported state violates its selected word, sign, or retained laws")
                states[str(sign)] = hex(state)
            observations.append({"input_hex": f"0x{target:07x}", "signs": list(map(int, states)), "states_hex": states})
        require(sorted(1 - sign for sign in observations[0]["signs"]) == observations[1]["signs"],
                f"Complementary queries disagree for {label} at birth {birth}")
        out[label] = observations
    for exact, bin_row in zip(out["exact_anchors"], out["support_bins"]):
        require(set(exact["signs"]) <= set(bin_row["signs"]), "An exact anchor can only narrow its support bin")
    return {"birth": birth, "added_knot": list(added) if added is not None else None,
            "laws": len(kept), "width": width, "stage_sha256": digest(kept), "observations": out}


def signs(mark):
    return {key: [row["signs"] for row in values] for key, values in mark["observations"].items()}


def status(bits, licensed):
    return {(0, 1): "open", (licensed,): "unique_licensed", (1 - licensed,): "unique_unlicensed",
            (): "no_completion"}[tuple(bits)]


def run():
    started = perf_counter()
    base, births = read_sources()
    kept = list(base + births[:OMIT - 1])
    with Cadical195(bootstrap_with=list(clauses([*kept, births[OMIT - 1]]))) as intact:
        baseline = read_mark(intact, [*kept, births[OMIT - 1]], OMIT, births[OMIT - 1])
    require(all(tuple(observed) == LICENSE for observed in signs(baseline).values()),
            "The intact source does not give the licensed zero/one reading in both scopes")

    clock, changes = [], []
    first_joint = dict.fromkeys(SCOPES)
    previous = None
    with Cadical195(bootstrap_with=list(clauses(kept))) as solver:
        for birth in (OMIT - 1, *range(OMIT + 1, END + 1)):
            added = None
            if birth > OMIT:
                added = births[birth - 1]
                kept.append(added)
                for clause in clauses((added,)):
                    solver.add_clause(clause)
            current = read_mark(solver, kept, birth, added)
            current_signs = signs(current)
            clock.append({key: value for key, value in current.items() if key != "observations"} | {"signs": current_signs})
            if previous is None:
                start_mark = current
                require(all(observed == [[0, 1], [0, 1]] for observed in current_signs.values()),
                        "The two scopes were not both open just before the omitted source birth")
            else:
                old = signs(previous)
                require(all(set(new) <= set(prior) for key in SCOPES for prior, new in zip(old[key], current_signs[key])),
                        "A new holder sign appeared when only laws were added")
                changed = [key for key in SCOPES if old[key] != current_signs[key]]
                if changed:
                    changes.append({"scopes": changed, "before": previous, "after": current})
            for key, observed in current_signs.items():
                if first_joint[key] is None and tuple(observed) == LICENSE:
                    first_joint[key] = {"birth": birth, "added_knot": current["added_knot"]}
            previous = current
    require(len(clock) == 151 and len(kept) == len(base) + END - 1, "Unexpected number of retained prefixes or laws")
    terminal_status = {key: [status(bits, sign) for sign, bits in enumerate(observed)]
                       for key, observed in signs(previous).items()}
    return {
        "source_seal": SOURCE_SEAL, "sources": {str(path.relative_to(ROOT)): value for path, value in SOURCES.items()},
        "producer_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
        "holder": HOLDER, "support": list(SUPPORT), "target_inputs": [f"0x{x:07x}" for x in TARGETS],
        "licensed_signs": [0, 1], "omitted_birth": OMIT, "omitted_knot": list(births[OMIT - 1]),
        "intact_198": baseline, "start_without_198": start_mark, "prefix_clock": clock,
        "first_joint_restoration": first_joint, "changes": changes, "terminal_without_198": previous,
        "terminal_status_in_target_order": terminal_status, "distinct_prefixes_checked": len(clock),
        "literal_signed_queries": 8 * (len(clock) + 1), "all_complements_checked": True,
        "seconds": round(perf_counter() - started, 6),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--write", action="store_true", help="Write the immutable full clock receipt")
    modes.add_argument("--replay", action="store_true", help="Check the saved full receipt")
    args = parser.parse_args()
    record = run()
    if args.write:
        OUTPUT.parent.mkdir(parents=True, exist_ok=True)
        with OUTPUT.open("x") as out:
            json.dump(record, out, indent=2)
            out.write("\n")
    if args.replay:
        saved = json.loads(OUTPUT.read_bytes())
        require({k: v for k, v in record.items() if k != "seconds"} == {k: v for k, v in saved.items() if k != "seconds"},
                "The receipt disagrees with the fresh replay")
    report = {key: record[key] for key in ("first_joint_restoration", "terminal_status_in_target_order",
                                           "distinct_prefixes_checked", "literal_signed_queries", "seconds")}
    report["changes"] = [{"birth": row["after"]["birth"], "added_knot": row["after"]["added_knot"],
                          "before": signs(row["before"]), "after": signs(row["after"])} for row in record["changes"]]
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
