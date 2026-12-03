"""Replay birth rounds and holder steps from the reach engine's knot places."""

import argparse
from collections import Counter, defaultdict
import gzip
from itertools import combinations
import json
from pathlib import Path
import resource
import sys
from time import monotonic


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REACH = ROOT / "experiments" / "KNOTS-WITHIN-REACH-20261125-001A"
sys.path.insert(0, str(REACH / "KNOTS-WITHIN-REACH-20261125-001A-E001_knots_within_reach"))
import kwr


LAWS = {
    "L0": ("ORD", "STALL"),
    "L9": ("ORD", "CANCEL-RETIRE"),
    "L11": ("CAP-4", "CANCEL-RETIRE"),
    "L6": ("CAP-3", "CANCEL-RETIRE"),
    "L1": ("CAP-3", "CANCEL-WAIT"),
}
ROWS = (
    ("row 1", (19, 164, 172, 214, 1350, 2086, 2216, 2772, 3075), (10, 20, 40, 66)),
    ("row 2", (177, 218, 3195, 3288), (8, 14, 20, 26)),
    ("row 3", (178, 179, 219, 1382, 2218, 2231, 2694, 3077), (10, 20)),
    ("row 4", (1964, 2236), (10, 20)),
)
PILOT = {
    ("L1", "census:177"),
    ("L0", "census:19"),
    ("L0", "census:177"),
    ("L9", "census:178"),
    ("L0", "touching-5"),
}
KNOT_BOUND = 50_000
READ = "knots whose holder steps differ from their round"


def cases():
    for law in LAWS:
        for row, starts, rounds in ROWS:
            for start in starts:
                yield law, row, f"census:{start}", rounds
        yield law, "five mutually sharing", "touching-5", (6, 9, 12)


def five_mutually_sharing():
    places = [[] for _ in range(5)]
    for distinction, (a, b) in enumerate(combinations(range(5), 2)):
        places[a].append(distinction)
        places[b].append(distinction)
    for knot in range(5):
        places[knot].extend((10 + 2 * knot, 11 + 2 * knot))
    return kwr.pm.from_stars(places)


def holder_incidence(places):
    holders = defaultdict(list)
    for knot, distinctions in enumerate(places):
        for distinction in distinctions:
            holders[distinction].append(knot)
    return holders


def holder_neighbours(holders, knots):
    neighbours = [set() for _ in range(knots)]
    for members in holders.values():
        for a, b in combinations(members, 2):
            neighbours[a].add(b)
            neighbours[b].add(a)
    return neighbours


def step_counts(neighbours, sources):
    reached = {source: 0 for source in sources}
    wave = set(sources)
    steps = 0
    while wave:
        steps += 1
        wave = {knot for current in wave for knot in neighbours[current]} - reached.keys()
        reached.update(dict.fromkeys(wave, steps))
    return reached


def roster_details(live, neighbours):
    witnessed = {knot: set() for knot in live}
    for near in neighbours:
        for a, b in combinations(near & live, 2):
            witnessed[a].add(b)
            witnessed[b].add(a)
    remaining = set(live)
    parts = []
    while remaining:
        part = step_counts(witnessed, [min(remaining)])
        remaining.difference_update(part)
        parts.append(part)
    largest = max(parts, key=len, default=())
    return {
        "parts": len(parts),
        "part sizes": sorted(map(len, parts), reverse=True)[:6],
        "members in the largest part": len(largest),
        "extra members": sum(len(witnessed[knot]) == 1 for knot in largest),
    }


def measure(stage):
    holders = holder_incidence(stage.places)
    neighbours = holder_neighbours(holders, len(stage.places))
    reached = step_counts(neighbours, range(stage.n_start))
    births = stage.made
    different = [knot for knot, birth in enumerate(births) if reached.get(knot) != birth]
    first = None
    if different:
        knot = min(different, key=lambda knot: (births[knot], knot))
        first = {"knot": knot, "born": births[knot], "holder steps": reached.get(knot)}
    counts = {"knots": len(births), READ: len(different), "first": first}
    live = {
        members[0] for distinction, members in holders.items()
        if len(members) == 1 and not stage.barred[distinction] and members[0] not in stage.removed
    }
    born_this_round = {knot for knot, birth in enumerate(births) if birth == stage.round}
    at_this_step = {knot for knot, steps in reached.items() if steps == stage.round}
    gaps = Counter(
        births[new] - births[old]
        for old, near in enumerate(neighbours)
        for new in near
        if old < new and births[new] > 0
    )
    return {
        "p1": counts,
        "roster vs births": len(live ^ born_this_round),
        "roster vs holder steps": len(live ^ at_this_step),
        "post-start holder steps by gap in rounds": dict(sorted(gaps.items())),
        **roster_details(live, neighbours),
    }


def replay(law, row, start, rounds):
    ration, treatment = LAWS[law]
    rule = kwr.pm.Law(ration=ration, treatment=treatment, knot_law="nae", release="RELEASE")
    stage = five_mutually_sharing() if start == "touching-5" else kwr.make_start(start)
    measured = {}
    waiting_trace = {}
    inspect_waiting = law == "L1" and start == "census:177"

    def observe(growth, rec):
        current = growth.S
        if current.round in rounds:
            measured[current.round] = measure(current)
        if inspect_waiting and current.round <= 8:
            waiting_trace[current.round] = {
                "waiting knots": rec["waiting"],
                "births from the first-round join": [
                    birth["id"] for birth in rec["births"] if current.n_start in birth["parents"]
                ],
                "p1": measure(current)["p1"],
            }

    growth = kwr.Grown(
        start, rule, max(rounds), knot_bound=KNOT_BOUND,
        on_round=observe, S=stage, parts_every_round=False,
    )
    output = {
        "law": law, "row": row, "start": start, "start knots": stage.n_start,
        "last round asked": max(rounds), "last round reached": stage.round,
        "stop": growth.stop or "rounds",
        "reached": measured,
        "unreached": {t: growth.stop or growth.ended for t in rounds if t not in measured},
    }
    if waiting_trace:
        output["waiting trace"] = waiting_trace
    return output


def key(record):
    return tuple(record[field] for field in ("law", "row", "start", "round"))


def compare(record, raw):
    discrepancies = []
    aggregate = [0, 0, 0]
    observations = 0
    last = set(record["reached"]) | set(record["unreached"])
    for round_number in sorted(last):
        stage_key = key({**record, "round": round_number})
        expected = raw.get(stage_key)
        if expected is None:
            discrepancies.append({"stage": stage_key, "problem": "No raw record"})
            continue
        if round_number in record["unreached"]:
            actual = {"not reached": record["unreached"][round_number]}
        else:
            measured = record["reached"][round_number]
            actual = {
                field: measured[field] for field in
                ("p1", "parts", "part sizes", "members in the largest part", "extra members")
            }
            counts = measured["p1"]
            bad = counts[READ]
            aggregate[0] += 1
            aggregate[1] += int(bad > 0)
            aggregate[2] += bad
            observations += counts["knots"]
        for field, value in actual.items():
            if value != expected.get(field):
                discrepancies.append({
                    "stage": stage_key, "field": field,
                    "recount": value, "raw": expected.get(field),
                })
    return aggregate, observations, discrepancies


def run(pilot):
    with gzip.open(HERE.parent / "a.json.gz", "rt") as handle:
        raw_rows = json.load(handle)
    raw = {key(record): record for record in raw_rows}
    assert len(raw) == len(raw_rows), "Repeated stage keys in the raw data"
    planned = {
        (law, row, start, round_number)
        for law, row, start, rounds in cases() for round_number in rounds
    }
    mismatches = [
        {"stage": stage, "problem": "Raw record outside the frozen plan"}
        for stage in sorted(raw.keys() - planned)
    ]
    mismatches += [
        {"stage": stage, "problem": "Frozen stage missing from the raw data"}
        for stage in sorted(planned - raw.keys())
    ]
    aggregates = defaultdict(lambda: [0, 0, 0])
    observations = 0
    rows = []
    for law, row, start, rounds in cases():
        if pilot and (law, start) not in PILOT:
            continue
        clock = monotonic()
        result = replay(law, row, start, rounds)
        counts, knots, differences = compare(result, raw)
        record = aggregates[f"{law} {row}"]
        for index, count in enumerate(counts):
            record[index] += count
        observations += knots
        mismatches.extend(differences)
        result["wall seconds"] = round(monotonic() - clock, 3)
        rows.append(result)
        print(f"{law} {start} {row}: {counts} in {result['wall seconds']} s", file=sys.stderr, flush=True)
    summary_key = "P1 stages, stages with a knot off its round, knots off, by law and row"
    if not pilot:
        with (HERE.parent / "summary.json").open() as handle:
            recorded_summary = json.load(handle)[summary_key]
        if aggregates != recorded_summary:
            mismatches.append({"field": summary_key, "recount": aggregates, "raw": recorded_summary})
    return {
        "run": "pilot" if pilot else "full",
        "knot bound": KNOT_BOUND,
        "raw keys": len(raw),
        "planned keys": len(planned),
        "stages compared": sum(r[0] for r in aggregates.values()),
        "knot observations across stages": observations,
        "mismatches": mismatches,
        summary_key: aggregates,
        "peak memory MiB": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1),
        "cases": rows,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    clock = monotonic()
    result = run(args.pilot)
    result["wall seconds"] = round(monotonic() - clock, 3)
    if args.pilot:
        print(json.dumps({field: value for field, value in result.items() if field != "cases"}, indent=2))
    else:
        with (HERE / "round_counts.json").open("w") as handle:
            json.dump(result, handle, indent=2)
            handle.write("\n")
    if result["mismatches"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
