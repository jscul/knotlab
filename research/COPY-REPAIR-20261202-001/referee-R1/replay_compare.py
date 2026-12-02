"""Compare independent repair replays with the archived round records."""

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
import json
from multiprocessing import get_context
from pathlib import Path
import re
import resource
from time import perf_counter

from replay_rule import run


HERE = Path(__file__).resolve().parent
ARCHIVE = HERE.parent / "out"
GROUPS = ("least8", "spare30", "notower", "strict", "founder")
TOLD_UNHELD = ((0, 3, 6), (0, 3, 7), (1, 4, 6), (1, 4, 7), (2, 5, 6), (2, 5, 7))
REQUIRED_THIRD = ("cls:106", "B", 7), ("cls:106", "A", 6), ("P6-3", "B", 3)
MAX_PROCESS_BYTES = 1400 * 1024**2


def archived_second():
    expected = {}
    for group in GROUPS:
        for arm in ("A", "B"):
            archive = ARCHIVE / f"batch_{group}_{arm}_r2_s10.json"
            for entry in json.loads(archive.read_text())["runs"]:
                key = (entry["start"], arm, entry["seed"])
                if key in expected:
                    raise ValueError(f"duplicate archived run {key}")
                expected[key] = (group, entry)
    return expected


def archived_third():
    expected = {}
    for path in sorted((ARCHIVE / "logs").glob("r3_*_s*.log")):
        start, arm, seed = re.fullmatch(r"r3_(.+)_([AB])_s(\d+)\.log", path.name).groups()
        if start.startswith("cls"):
            start = f"cls:{start[3:]}"
        rows = [json.loads(line) for line in path.read_text().splitlines()]
        rounds = [{k: v for k, v in row.items() if k != "seconds"} for row in rows[:-1]]
        expected[(start, arm, int(seed))] = {"rounds": rounds, **rows[-1]["readings of the last round"]}
    return expected


def differences(got, expected, path=()):
    """Compare every saved field, allowing the new replay to save more."""
    if isinstance(expected, dict) and isinstance(got, dict):
        for key, value in expected.items():
            if key in got:
                yield from differences(got[key], value, (*path, key))
            else:
                yield {"field": (*path, key), "saved": value, "replay missing": True}
    elif isinstance(expected, list) and isinstance(got, list) and len(expected) == len(got):
        for index, (value, want) in enumerate(zip(got, expected)):
            yield from differences(value, want, (*path, index))
    elif got != expected:
        yield {"field": path, "saved": expected, "replay": got}


def retained_details(row, trace):
    stops = Counter(parent["repair stop"] for parent in trace)
    offers = Counter(offer["outcome"] for parent in trace for offer in parent["repair offers"])
    if (sum(stops.values()) != row["covers laid"]["covers"]
            or sum(stops.values()) - stops["not triggered"] != row["repairs"]
            or offers["kept"] != row["laws kept in repair"]
            or offers["kept"] + offers["refused"] != row["laws offered in repair"]
            or offers["met nothing held"] != row["offers that met nothing held"]
            or sum(len(p["copy refused"]) for p in trace) + offers["refused"] != row["refused and skipped"]
            or sum(len(p["copy never legal"]) for p in trace) != row["births never legal"]):
        raise ValueError((row, stops, offers))

    new_least = [p for p in trace if p["new"] and p["least binding alone"]]
    if (len(new_least) != row["covers laid"]["new and least binding"]
            or sum(p["copied unchanged"] for p in trace) != row["covers laid"]["copied unchanged"]
            or sum(p["least binding alone"] for p in trace) != row["covers laid"]["least binding (alone)"]
            or sum(p["new"] for p in trace) != row["covers laid"]["new laws"]):
        raise ValueError((row, trace))

    return {
        "repair stops": dict(stops),
        "repair offer outcomes": dict(offers),
        "covers with a kept repair law": sum(bool(p["repair kept"]) for p in trace),
        "new covers with a kept repair law": sum(bool(p["new"] and p["repair kept"]) for p in trace),
        "new least covers with a kept repair law": sum(bool(p["repair kept"]) for p in new_least),
        "new least covers differing from the read cover": sum(not p["copied unchanged"] for p in new_least),
        "new least covers with a law absent from the read cover": sum(
            not set(p["read"]).issuperset(p["laid"]) for p in new_least
        ),
        "new spare covers": sum(p["new"] and p["bound alone"] and not p["least binding alone"] for p in trace),
        "new unbound covers": sum(p["new"] and not p["bound alone"] for p in trace),
    }


def replay_case(job):
    key, rounds, group, expected, previous = job
    start, arm, seed = key
    began = perf_counter()
    data = run(start, arm, rounds, seed, trace=True)
    traces = data.pop("per-parent")
    per_round = [retained_details(row, trace) for row, trace in zip(data["rounds"], traces)]
    if rounds == 3:
        data["per-parent"] = traces
    data = json.loads(json.dumps(data))
    mismatch = list(differences(data, expected))
    if previous is not None:
        mismatch.extend(differences(data["rounds"][:2], previous["rounds"], ("round-2 archive",)))
        mismatch.extend(differences(data["first cover laid (slots)"], previous["first cover laid (slots)"],
                                    ("round-2 archive", "first cover laid (slots)")))
    return {"group": group, "elapsed seconds": round(perf_counter() - began, 6), "comparison mismatches": mismatch,
            "replay": data, "observed repair details": per_round}


def read_again(key, trace):
    prior, following = trace[1:]
    by_origin = defaultdict(list)
    for child in following:
        by_origin[tuple(child["read origin"])].append(child)
    rows = []
    for cover in prior:
        if not (cover["new"] and cover["least binding alone"]):
            continue
        readers = by_origin[tuple(cover["parent"])]
        if len(readers) != len(cover["laid"]) or any(c["read"] != cover["laid"] for c in readers):
            raise ValueError((key, cover, readers))
        changed = [c for c in readers if not c["copied unchanged"]]
        rows.append({
            "run": key, "round-2 parent": cover["parent"], "cover": cover["laid"],
            "readers": len(readers), "unchanged": len(readers) - len(changed),
            "changed readers": [{k: c[k] for k in ("parent", "copy refused", "copy never legal", "repair stop",
                                                    "repair kept", "laid")} for c in changed],
        })
    return rows


def summarize(panel, results):
    totals = defaultdict(lambda: defaultdict(Counter))
    followed = []
    for result in results:
        group = result["group"]
        data = result["replay"]
        if panel == "round3":
            key = (data["start"], data["arm"], data["seed"])
            followed.extend(read_again(key, data["per-parent"]))
        summary = totals[f"{group} {data['arm']}"]
        summary["runs"].update({"total": 1, "top bound": data["top bound"], "strict": data["strict"],
                                "all crossings bound": all(c["bound"] == c["crossings"] for c in data["crossings"]),
                                "any repair": any(r["repairs"] for r in data["rounds"])})
        for row, observed in zip(data["rounds"], result["observed repair details"]):
            number = row["round"]
            count = summary[f"round {number}"]
            count.update({k: v for k, v in row["covers laid"].items() if isinstance(v, int)})
            count.update({k: v for k, v in observed.items() if isinstance(v, int)})
            count.update({"knots": row["knots"], "runs with new least covers": bool(row["covers laid"]["new and least binding"]),
                          "births never legal": row["births never legal"], "refused and skipped": row["refused and skipped"]})
            summary[f"round {number} repair stops"].update(observed["repair stops"])

    delivered = {"totals by start group and arm": totals}
    if panel == "round3":
        core = [row for row in followed if row["run"][0].startswith("cls:")]
        delivered["round-2 new least covers tracked into round 3"] = followed
        delivered["round-2 new least covers from the 38 refused starts"] = {
            "covers": len(core), "covers all readers copied unchanged": sum(row["unchanged"] == row["readers"] for row in core),
            "knots that read the covers": sum(row["readers"] for row in core),
            "knots that copied unchanged": sum(row["unchanged"] for row in core),
        }
    return delivered


def jobs_for(panel, pilot):
    second = archived_second()
    if panel == "round2":
        if not pilot:
            keys = list(second)
        else:
            keys = [max((key for key, (g, _) in second.items() if g == group and key[1] == arm),
                        key=lambda key: second[key][1]["rounds"][-1]["knots"])
                    for group in GROUPS for arm in ("A", "B")]
        return [(key, 2, *second[key], None) for key in keys]

    third = archived_third()
    keys = list(third)
    if pilot:
        heaviest = sorted(third, key=lambda key: third[key]["rounds"][-1]["births"], reverse=True)[:3]
        keys = list(dict.fromkeys((*REQUIRED_THIRD, *heaviest)))
    return [(key, 3, second[key][0], third[key], second[key][1]) for key in keys]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("panel", choices=("round2", "round3"))
    parser.add_argument("--workers", type=int, choices=(1, 2, 3), default=3)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()

    # The limit is inherited by the workers and includes the coordinating process.
    # The maximum of four processes leaves over 400 MiB beneath the 6 GiB cap.
    current, _ = resource.getrlimit(resource.RLIMIT_AS)
    limit = MAX_PROCESS_BYTES if current == resource.RLIM_INFINITY else min(current, MAX_PROCESS_BYTES)
    resource.setrlimit(resource.RLIMIT_AS, (limit, limit))
    jobs = jobs_for(args.panel, args.pilot)
    began = perf_counter()
    with ProcessPoolExecutor(max_workers=args.workers, mp_context=get_context("fork")) as pool:
        results = list(pool.map(replay_case, jobs, chunksize=1))
    elapsed = perf_counter() - began
    rss = max(resource.getrusage(kind).ru_maxrss for kind in (resource.RUSAGE_SELF, resource.RUSAGE_CHILDREN))
    mismatches = sum(len(r["comparison mismatches"]) for r in results)
    summary = {
        "panel": args.panel, "pilot": args.pilot, "workers": args.workers, "compared runs": len(results),
        "mismatched runs": sum(bool(r["comparison mismatches"]) for r in results), "mismatched fields": mismatches,
        "elapsed seconds": round(elapsed, 6), "maximum RSS in any one process (KiB)": rss,
        "address-space ceiling per process (bytes)": limit,
        "slowest replay (seconds)": max(r["elapsed seconds"] for r in results),
        "totals": summarize(args.panel, results),
    }
    suffix = "_pilot" if args.pilot else ""
    path = HERE / f"replay_{args.panel}{suffix}.json"
    with path.open("w") as file:
        file.write(json.dumps(summary, indent=2).removesuffix("\n}"))
        file.write(',\n  "runs": [\n')
        for index, run_result in enumerate(results):
            if index:
                file.write(",\n")
            json.dump(run_result, file, separators=(",", ":"))
        file.write("\n]}\n")
    print(f"{args.panel}{suffix}: {len(results)} runs, {mismatches} mismatched fields, {elapsed:.3f}s, {rss} KiB per-process peak")
    return bool(mismatches)


if __name__ == "__main__":
    raise SystemExit(main())
