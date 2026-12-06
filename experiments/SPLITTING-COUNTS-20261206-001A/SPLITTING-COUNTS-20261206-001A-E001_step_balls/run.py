"""Run the fixed native lower archive and the verified closed-weave comparison."""

from argparse import ArgumentParser
from collections import Counter
from csv import writer
from gzip import GzipFile
from hashlib import sha256
from io import TextIOWrapper
import json
from pathlib import Path
from resource import RUSAGE_SELF, getrusage
from subprocess import check_output
from time import perf_counter, process_time

from archive import HERE, ROOT, TICKET, collect, digest, require
from steps import calibrated_controls, profile, spread, weave_check


def release_evidence(release):
    revision = check_output(["git", "rev-parse", "--verify", f"{release}^{{commit}}"], cwd=ROOT).decode().strip()
    contract = HERE / "contract.json"
    design = ROOT / "research" / TICKET / "preregistration.md"
    for p in (contract, design):
        registered = check_output(["git", "show", f"{revision}:{p.relative_to(ROOT)}"], cwd=ROOT)
        require(p.read_bytes() == registered, f"Frozen bytes changed at {p}")
    doc = json.loads(contract.read_bytes())
    require(doc["status"] == "Frozen" and doc["experiment_id"] == TICKET+"-E001", "Incorrect archive contract")
    for path, expected in doc["input_sha256"].items():
        require(sha256((ROOT / path).read_bytes()).hexdigest() == expected, f"Changed contract input {path}")
    return {"release": revision, "frozen_inputs": doc["input_sha256"],
            "implementation_sha256": {p.name: sha256(p.read_bytes()).hexdigest() for p in (HERE / "archive.py", HERE / "steps.py", Path(__file__))}}


def run_profiles(catalogue):
    shared, roster = {}, {}
    for stage_id, data in catalogue.states.items():
        pairs = data.pairs
        key = digest((data.centres, pairs))
        if key not in shared:
            shared[key] = profile(data.centres, pairs)
        roster[stage_id] = {"profile_sha256": key, "knots": len(data.knots), "original_names": len(data.names),
                            "centres": len(data.centres), "omitted_from_routes": data.omitted_from_routes,
                            "held_pairs": len(pairs), "representative_alias": catalogue.state_aliases[stage_id][0]}
    return shared, roster


def profile_records(ids, roster, profiles):
    for state_id in ids:
        row = roster[state_id]
        yield row, profiles[row["profile_sha256"]]


def group_stats(ids, roster, profiles):
    rows = list(profile_records(ids, roster, profiles))
    connected = sum(s["connected_whole"] for _, s in rows)
    whole_centres = Counter(c["whole_first_fill"] for _, s in rows if s["connected_whole"] for c in s["centres"])
    largest = Counter(s["whole_diameter"] for _, s in rows if s["connected_whole"])
    within = Counter()
    shapes = Counter()
    for _, summary in rows:
        within.update(summary["component_first_fill_histogram"])
        if not summary["connected_whole"]:
            shapes[tuple(sorted((x["size"] for x in summary["components"]), reverse=True))] += 1
    return {"physical_states": len(rows), "distinct_pair_profiles": len({x["profile_sha256"] for x,_ in rows}),
            "physical_names": spread(row["original_names"] for row,_ in rows), "written_knots": spread(row["knots"] for row,_ in rows),
            "connected_states": connected, "disconnected_states": len(rows)-connected,
            "disconnected_component_size_histogram": [{"sizes": k,"physical_states": c} for k,c in sorted(shapes.items())],
            "centres": sum(row["centres"] for row,_ in rows),
            "connected_whole_diameter_histogram": sorted(largest.items()), "whole_first_fill_histogram": sorted(whole_centres.items()),
            "component_first_fill_histogram": sorted(within.items()),
            "whole_fill_across_centres_of_connected_states": spread(whole_centres.elements()),
            "component_fill_across_centres": spread(within.elements()),
            "connected_states_with_some_centre_needing_more_than_four_steps": sum(n for r,n in largest.items() if r > 4),
            "connected_states_with_all_centres_in_three_or_four": sum(s["connected_whole"] and
                    3 <= s["whole_fill_across_centres"]["minimum"] <= s["whole_diameter"] <= 4 for _,s in rows),
            "centres_filling_connected_whole_in_three_or_four": whole_centres[3]+whole_centres[4]}


def grouping(catalogue, roster, profiles):
    result = {}
    for group, labels in catalogue.groups.items():
        ids = tuple(dict.fromkeys(catalogue.aliases[label]["state_sha256"] for label in labels))
        result[group] = {"alias_count": len(labels), **group_stats(ids, roster, profiles)}
    return result


def named_stats(catalogue, roster, profiles):
    out = []
    for name in catalogue.named:
        alias = catalogue.aliases[name]
        case = roster[alias["state_sha256"]]
        steps = profiles[case["profile_sha256"]]
        out.append({"alias": name, "group": alias["group"], "state_sha256": alias["state_sha256"], **case,
                    "source": alias["source"], "component_sizes": [c["size"] for c in steps["components"]],
                    "largest_finite_steps_apart": steps["largest_finite_steps_apart"],
                    "whole_diameter": steps["whole_diameter"], "first_whole_fill": steps["whole_fill_across_centres"],
                    "component_fill": steps["component_fill_across_centres"], "radii": steps["radii"]})
    return out


def archive_payload(catalogue):
    orderings, records = {}, {}
    for name, alias in catalogue.aliases.items():
        chron = alias["physical_ordered_knots_sha256"]
        orderings.setdefault(chron, alias["ordered_knots"])
        records[name] = {k:v for k,v in alias.items() if k != "ordered_knots"}
    assert all(digest(rows) == key for key,rows in orderings.items())
    return {"sources": catalogue.sources, "ordered_rosters": orderings, "aliases": records,
            "alias_groups_in_archive_order": catalogue.groups, "named_comparisons": catalogue.named}


def checksum(path):
    h = sha256()
    with path.open("rb") as file:
        for block in iter(lambda: file.read(1 << 18), b""):
            h.update(block)
    return {"filename": path.name, "sha256": h.hexdigest(), "bytes": path.stat().st_size}


def write_json(path, value):
    raw = (json.dumps(value, separators=(",", ":"), allow_nan=False) + "\n").encode("ascii")
    with path.open("xb") as file:
        if path.suffix == ".gz":
            with GzipFile(fileobj=file, mode="wb", filename="", mtime=0, compresslevel=6) as zipped:
                zipped.write(raw)
        else:
            file.write(raw)
    return checksum(path)


def write_csv(path, header, records):
    with path.open("xb") as file:
        with GzipFile(fileobj=file, mode="wb", filename="", mtime=0, compresslevel=6) as zipped:
            with TextIOWrapper(zipped, encoding="utf-8", newline="") as plain:
                table = writer(plain)
                table.writerow(header)
                table.writerows(records)
    return checksum(path)


def centre_rows(roster, profiles):
    for state_id, state in roster.items():
        key = state["profile_sha256"]
        sample = profiles[key]
        for centre in sample["centres"]:
            yield (state_id, key, state["representative_alias"], centre["physical_name"], centre["component"],
                   sample["components"][centre["component"]]["size"], centre["component_first_fill"], centre["whole_first_fill"],
                   json.dumps(centre["balls_by_radius"], separators=(",", ":")))


def alias_rows(catalogue, roster, profiles):
    for name, alias in catalogue.aliases.items():
        state_id = alias["state_sha256"]
        state = roster[state_id]
        counts = profiles[state["profile_sha256"]]
        whole = counts["whole_fill_across_centres"] or dict.fromkeys(("minimum", "median", "maximum"))
        within = counts["component_fill_across_centres"]
        groups = sorted((x["size"] for x in counts["components"]), reverse=True)
        yield (name, alias["group"], alias["source"], state_id, state["profile_sha256"], alias["physical_ordered_knots_sha256"],
               alias.get("trace"), alias.get("retained_birth"), alias.get("terminal_state"), state["original_names"], state["knots"],
               state["centres"], state["held_pairs"], ",".join(map(str,groups)), whole["minimum"], whole["median"], whole["maximum"],
               within["minimum"], within["median"], within["maximum"], counts["whole_diameter"], counts["largest_finite_steps_apart"])


def execute(output, release):
    init, cpu = perf_counter(), process_time()
    evidence = release_evidence(release)
    toys = calibrated_controls()
    catalogue, weave = collect()
    print(json.dumps({"stage":"archive_read", "aliases":len(catalogue.aliases), "states":len(catalogue.states),
                      "seconds":perf_counter()-init}), flush=True)
    start_counts = perf_counter()
    profiles, roster = run_profiles(catalogue)
    we = catalogue.aliases["closed-one-pair-weave/9-by-9"]["state_sha256"]
    comparison = weave_check(weave, profiles[roster[we]["profile_sha256"]])
    counts_time = perf_counter()-start_counts
    summary = grouping(catalogue, roster, profiles)
    named = named_stats(catalogue, roster, profiles)
    print(json.dumps({"stage":"all_centres_checked", "profiles":len(profiles), "weave":comparison,
                      "seconds":counts_time}), flush=True)
    output.mkdir(parents=True, exist_ok=True)
    files = []
    files.append(write_json(output/"archive.json.gz", archive_payload(catalogue)))
    files.append(write_json(output/"balls.json.gz", {"rosters":roster, "profiles":profiles}))
    files.append(write_csv(output/"centres.csv.gz", ("physical_state_sha256", "pair_profile_sha256", "representative_alias", "physical_centre",
                                                   "component_index", "component_size", "component_first_fill", "whole_first_fill",
                                                   "ball_counts_from_radius_zero_json"), centre_rows(roster, profiles)))
    files.append(write_csv(output/"rosters.csv.gz", ("alias", "group", "source", "physical_state_sha256", "pair_profile_sha256", "chronological_sha256",
                                                   "trace", "retained_birth", "terminal_state", "original_names", "written_knots", "centres", "co_knotted_pairs",
                                                   "component_sizes", "whole_min_fill", "whole_median_fill", "whole_max_fill", "component_min_fill",
                                                   "component_median_fill", "component_max_fill", "whole_diameter", "largest_finite_steps_apart"),
                           alias_rows(catalogue, roster, profiles)))
    result = {"ticket":TICKET, **evidence, "archived_sources":len(catalogue.sources), "archived_aliases":len(catalogue.aliases),
              "distinct_physical_states":len(roster), "distinct_pair_profiles":len(profiles), "group_summaries":summary,
              "named_comparisons":named, "closed_weave":comparison, "timing_controls":toys, "new_growth_draws":0,
              "replay": {"method":"two independent bitset and queue walks for every pair profile",
                         "unique_profile_centres_replayed":sum(len(r["centres"]) for r in profiles.values()),
                         "physical_roster_centres_in_csv":sum(r["centres"] for r in roster.values()),
                         "missing_whole_fill_convention":"null for disconnected full roster, with finite component counts and no whole diameter"},
              "intake_seconds":start_counts-init, "all_centre_and_weave_checks_seconds":counts_time,
              "elapsed_seconds_including_archive_writes":perf_counter()-init, "CPU_seconds":process_time()-cpu,
              "peak_rss_kib":getrusage(RUSAGE_SELF).ru_maxrss, "outputs":files}
    print(json.dumps(write_json(output/"summary.json", result)), flush=True)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--release", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    execute(args.output, args.release)


if __name__ == "__main__":
    main()
