"""Audit the sealed shared-runner receipts without generating any new tapes."""

from base64 import b64decode
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
import gzip
from hashlib import sha256
from itertools import accumulate
import json
from math import isclose, isfinite, log
from pathlib import Path
import re
from statistics import median
import subprocess


HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
RUN = REPO / "artifacts" / HERE.parent.name / HERE.name / "run"
OUT = HERE / "panel_audit.json"
SIZES = (1953, 3906, 7813, 15625, 31250, 62500, 125000, 250000, 500000, 1000000)
TAPES = tuple(range(16))
WEIGHTS = (100, 200, *range(360, 391, 2), 800)
ROOT_QUOTA = 2
GROUP_SALTS = {
    "grown": 0xA4093822299F31D0, "closed": 0x13198A2E03707344,
    "selvage": 0x243F6A8885A308D3, "deepest": 0x082EFA98EC4E6C89,
}
MASK = (1 << 64) - 1


def file_digest(path):
    with path.open("rb") as stream:
        digest = sha256()
        for chunk in iter(lambda: stream.read(1048576), b""):
            digest.update(chunk)
    return digest.hexdigest()


def seed_for_tape(tape):
    text = f"ROUGH-CLOSING-WEIGHTS-20261206-001A|accretion|tape_{tape:02d}"
    return int(sha256(text.encode("utf-8")).hexdigest()[:16], 16)


def mix(word):
    word = ((word ^ (word >> 30)) * 0xBF58476D1CE4E5B9) & MASK
    word = ((word ^ (word >> 27)) * 0x94D049BB133111EB) & MASK
    return word ^ (word >> 31)


def root_rank(seed, group, name):
    return mix(seed ^ GROUP_SALTS[group] ^ name)


def all_name_roots(seed):
    """Compute the lowest two ranks from every grown-name population independently."""
    key = seed ^ GROUP_SALTS["grown"]
    lowest = second = (MASK + 1, -1)
    prior = 3
    panels = {}
    for size in SIZES:
        for v in range(prior, size):
            rank = mix(key ^ v)
            if rank < lowest[0]:
                second = lowest
                lowest = (rank, v)
            elif rank < second[0]:
                second = (rank, v)
        panels[size] = [lowest[1], second[1]]
        prior = size
    return panels


def check_shells(shells, size, count_at_zero):
    assert isinstance(shells, list) and shells and shells[0] == count_at_zero
    assert all(type(tally) is int and tally > 0 for tally in shells)
    assert sum(shells) == size


def degree_count(raw, group, expected):
    hist = {int(key): value for key, value in raw.items()}
    assert set(raw) == {str(key) for key in hist}
    assert all(d >= 1 and type(tally) is int and tally > 0 for d, tally in hist.items())
    if group == "closed":
        assert all(d >= 4 and d % 2 == 0 for d in hist)
    assert sum(hist.values()) == expected
    return hist


def check_seed_union(union_shells, *one_name):
    """The union lies between the largest single ball and their sum."""
    assert len(one_name) == 3
    curves = [list(accumulate(shells)) for shells in one_name]
    final_size = sum(union_shells)
    for radius, union in enumerate(accumulate(union_shells)):
        balls = [curve[radius] if radius < len(curve) else final_size for curve in curves]
        assert max(balls) <= union <= sum(balls)
        assert all(union <= (curve[radius + 1] if radius + 1 < len(curve) else final_size) for curve in curves)


def check_roots(row, seed, expected_grown_roots, depth, closed, open_names):
    size = row["names"]
    strata = row["root_groups"]
    assert set(strata) == {"seed", "grown", "closed", "selvage", "deepest"}
    assert strata["seed"] == [0, 1, 2]
    assert strata["grown"] == expected_grown_roots
    assert len(strata["deepest"]) == 1
    names = [root["name"] for root in row["roots"]]
    assert names == sorted({v for group in strata.values() for v in group})
    assert all(type(v) is int and 0 <= v < size for v in names)
    assert all(v >= 3 for group in ("grown", "closed", "selvage") for v in strata[group])
    roots = {root["name"]: root for root in row["roots"]}
    seen_depths = Counter()
    selected_degrees = {"closed": Counter(), "selvage": Counter()}
    for root in roots.values():
        nearest = root["selvage_depth"]
        assert type(nearest) is int and 0 <= nearest < len(depth)
        shells = root["shells"]
        check_shells(shells, size, 1)
        incident = root["incident"]
        assert type(incident) is int and incident >= 1
        assert shells[1] == incident + (nearest == 0)
        selected_degrees["selvage" if nearest == 0 else "closed"][incident] += 1
        seen_depths[nearest] += 1
    assert all(tally <= depth[d] for d, tally in seen_depths.items())
    for group, hist in (("closed", closed), ("selvage", open_names)):
        assert all(tally <= hist.get(d, 0) for d, tally in selected_degrees[group].items())
        members = [v for v, root in roots.items() if (root["selvage_depth"] == 0) == (group == "selvage")]
        seed_count = sum(v < 3 for v in members)
        assert len(strata[group]) == min(ROOT_QUOTA, sum(hist.values()) - seed_count)
        ranked = sorted((v for v in members if v >= 3), key=lambda v: root_rank(seed, group, v))
        assert strata[group] == ranked[:len(strata[group])]
    deepest = min((v for v in roots if roots[v]["selvage_depth"] == len(depth) - 1),
                  key=lambda v: root_rank(seed, "deepest", v))
    assert strata["deepest"] == [deepest]
    seeds = [roots[v] for v in (0, 1, 2)]
    assert min(root["selvage_depth"] for root in seeds) == row["seed_union_nearest_selvage"]
    assert all(row["seed_union_radius"] <= len(root["shells"]) - 1 <= row["seed_union_radius"] + 1
               for root in seeds)
    check_seed_union(row["seed_union_shells"], *(root["shells"] for root in seeds))
    return len(roots)


def check_snapshot(row, previous, n, seed, width, expected_grown_roots):
    assert row["names"] == n
    knots = row["knots"]
    pairs = row["pairs"]
    boundary = row["selvage_names"]
    assert all(type(v) is int for v in (n, knots, pairs, boundary,
               row["fresh_offers"], row["old_offers"], row["twice_held_pairs"],
               row["closed_names"], row["seed_union_radius"], row["parent_route_max"],
               row["seed_union_nearest_selvage"], row["write_hash"]))
    assert 0 <= row["write_hash"] <= MASK
    assert n + knots == pairs + 1
    assert 3 <= boundary <= n and 0 <= row["old_offers"] <= row["fresh_offers"] == boundary
    assert row["closed_names"] == n - boundary == knots - n + 2
    assert row["twice_held_pairs"] == pairs - boundary and 3 * knots == pairs + row["twice_held_pairs"]
    closed = degree_count(row["closed_incident"], "closed", n - boundary)
    open_names = degree_count(row["selvage_incident"], "selvage", boundary)
    assert open_names.get(1, 0) >= 1
    assert sum(d * k for hist in (closed, open_names) for d, k in hist.items()) == 3 * knots
    depth = row["selvage_depth_shells"]
    union = row["seed_union_shells"]
    check_shells(depth, n, boundary)
    check_shells(union, n, 3)
    assert len(union) - 1 == row["seed_union_radius"]
    assert row["seed_union_radius"] <= row["parent_route_max"] < n
    assert 0 <= row["seed_union_nearest_selvage"] < len(depth)
    initial = {"names": 3, "knots": 1, "expected_old_sum": 0, "parent_route_max": 0, "seconds_growth": 0}
    before = previous if previous is not None else initial
    assert knots - before["knots"] >= n - before["names"]
    actual_old = knots - before["knots"] - (n - before["names"])
    assert row["closed_names"] == before.get("closed_names", 0) + actual_old
    assert before["parent_route_max"] <= row["parent_route_max"] <= before["parent_route_max"] + n - before["names"]
    assert isfinite(row["expected_old_sum"]) and isfinite(row["expected_selvage_change_sum"])
    assert isfinite(row["seconds_growth"]) and isfinite(row["seconds_metrics"])
    assert row["seconds_growth"] >= before["seconds_growth"] and row["seconds_metrics"] >= 0
    old_delta = row["expected_old_sum"] - before["expected_old_sum"]
    assert 0 <= old_delta <= (knots - before["knots"]) * width / (100 + width) + 1e-7
    assert isclose(row["expected_selvage_change_sum"], (knots - 1) - 2 * row["expected_old_sum"],
                   rel_tol=0, abs_tol=1e-8)
    return check_roots(row, seed, expected_grown_roots, depth, closed, open_names)


def journal_resources(unit, start, finish):
    def stamp(dt):
        return dt.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

    command = ["journalctl", "--user", "--unit", f"{unit}.service", "--no-pager", "-o", "json",
               "--since", stamp(start - timedelta(seconds=1)), "--until", stamp(finish + timedelta(seconds=3))]
    try:
        result = subprocess.run(command, check=True, capture_output=True, text=True)
    except (FileNotFoundError, subprocess.CalledProcessError):
        return None
    receipts = [json.loads(line) for line in result.stdout.splitlines()]
    for row in receipts:
        msg = row.get("MESSAGE", "")
        found = re.search(r"Consumed (?:(\d+)h )?(?:(\d+)min )?(\d+(?:\.\d+)?)s CPU time, ([^ ]+) memory peak", msg)
        if found:
            hours, minutes, seconds, memory = found.groups()
            total = 3600 * int(hours or 0) + 60 * int(minutes or 0) + float(seconds)
            return {"source": "systemd user service journal", "cpu_seconds": total,
                    "reported_cgroup_memory_peak": memory, "message": msg}
    return None


def preflight():
    contract = json.loads((HERE / "contract.json").read_text())
    config = json.loads((RUN / "job.json").read_text())
    state = json.loads((RUN / "state.json").read_text())
    assert contract["status"] == "Frozen"
    assert contract["weights_hundredths"] == list(WEIGHTS)
    assert contract["seed_ids"] == list(TAPES)
    assert contract["names_at_first_attainment"] == list(SIZES)
    assert contract["roots_per_stratum"] == ROOT_QUOTA
    assert state["final"] and state["complete"] and not state["stopped"] and state["error"] is None
    assert state["counts"] == {"ok": len(WEIGHTS) * len(TAPES), "error": 0,
                               "timeout": 0, "memory": 0, "crashed": 0}
    hashes = contract["input_sha256"]
    assert all(file_digest(REPO / filename) == digest for filename, digest in hashes.items())
    assert (Path(config["job"]).resolve() == HERE / "job.py"
            and state["job_sha"] == config["job_sha"] == file_digest(HERE / "job.py"))
    assert not config["params"] and not config["retry"]
    return hashes, state, config


def audit():
    hashes, state, config = preflight()
    source_sha = hashes[str((HERE / "accretion.cpp").relative_to(REPO))]
    run_start = datetime.fromisoformat(state["started"])
    run_finish = datetime.fromisoformat(state["heartbeat"])
    encoded = RUN / "results.jsonl"
    stream_digest = sha256()
    data = defaultdict(dict)
    resource_rows = []
    root_curves = 0
    cached_grown = {}
    formation_stats = Counter()
    with encoded.open("rb") as stream:
        for line in stream:
            assert line.endswith(b"\n")
            stream_digest.update(line)
            result = json.loads(line)
            assert result["status"] == "ok" and result["error"] is None and result["attempt"] == 1
            assert result["job_sha"] == state["job_sha"]
            payload = result["result"]
            tape, width = payload["tape"], payload["weight_hundredths"]
            assert type(tape) is int and type(width) is int and tape in TAPES and width in WEIGHTS
            assert tape not in data[width]
            assert result["case"] == f"tape_{tape:02d}_weight_{width:03d}"
            seed = payload["seed"]
            assert type(seed) is int and 0 <= seed <= MASK and seed == seed_for_tape(tape)
            assert payload["sizes"] == list(SIZES) and payload["roots"] == ROOT_QUOTA
            assert payload["accretion_cpp_sha256"] == source_sha
            packed = b64decode(payload["metrics_jsonl_gzip_base64"], validate=True)
            content = gzip.decompress(packed)
            assert sha256(content).hexdigest() == payload["metrics_jsonl_sha256"]
            rows = [json.loads(j) for j in content.splitlines()]
            assert content.endswith(b"\n") and len(rows) == len(SIZES)
            if seed not in cached_grown:
                cached_grown[seed] = all_name_roots(seed)
            prior = None
            height = []
            for size, row in zip(SIZES, rows, strict=True):
                try:
                    root_curves += check_snapshot(row, prior, size, seed, width, cached_grown[seed][size])
                except AssertionError as e:
                    raise AssertionError(f"{result['case']}, checkpoint name count {size}") from e
                height.append(len(row["seed_union_shells"]) - 1)
                prior = row
                formation_stats["checkpoints"] += 1
            assert prior is not None
            data[width][tape] = (height, prior["selvage_names"])
            stage_wall = sum(row["seconds_metrics"] for row in rows)
            assert 0 < prior["seconds_growth"] + stage_wall <= result["seconds"] + 1e-6
            assert result["seconds"] <= config["case_timeout"]
            assert isfinite(result["peak_rss_mb"]) and 0 < result["peak_rss_mb"] < 1024
            finished_at = datetime.fromisoformat(result["finished_at"])
            assert finished_at <= run_finish
            resource_rows.append((prior["seconds_growth"], stage_wall, result["seconds"], result["peak_rss_mb"], finished_at))
            formation_stats["gzip_checkpoint_bytes"] += len(packed)
    assert set(data) == set(WEIGHTS) and all(set(cases) == set(TAPES) for cases in data.values())
    assert len(cached_grown) == len(TAPES)
    assert formation_stats["checkpoints"] == len(WEIGHTS) * len(TAPES) * len(SIZES)
    weight_table = []
    for width, cases in sorted(data.items()):
        heights = [cases[t][0] for t in TAPES]
        small = [series[SIZES.index(250000)] for series in heights]
        big = [series[SIZES.index(1000000)] for series in heights]
        alpha = [log(h_full / h_quarter) / log(4) for h_quarter, h_full in zip(small, big, strict=True)]
        weight_table.append({
            "weight_hundredths": width, "tapes": len(cases),
            "median_H_250k": median(small), "median_H_1M": median(big),
            "median_paired_factor_four_alpha": median(alpha),
            "paired_alpha_range": [min(alpha), max(alpha)],
            "median_L_1M": median(cases[t][1] for t in TAPES),
        })
    start_line = next(line for line in (RUN / "runner.log").read_text().splitlines() if " run pid=" in line)
    first_start = datetime.fromisoformat(start_line.split()[0])
    assert first_start < run_start
    foreground = [r for r in resource_rows if r[4] < run_start]
    control_curves = {str(width): [median(data[width][t][0][i] for t in TAPES) for i in range(len(SIZES))]
                      for width in (100, 200, 800)}
    return {
        "status": "verified frozen panel",
        "case_count": len(resource_rows),
        "checkpoint_count": formation_stats["checkpoints"],
        "audited_individual_root_curves": root_curves,
        "checkpoint_names": SIZES,
        "run_hashes": {"results_jsonl_sha256": stream_digest.hexdigest(), "job_sha256": state["job_sha"],
                       "accretion_cpp_sha256": source_sha, "frozen_inputs_verified": len(hashes)},
        "weight_table": weight_table,
        "control_finite_median_H_curves": control_curves,
        "resources": {
            "foreground_case_count": len(foreground),
            "background_case_count": len(resource_rows) - len(foreground),
            "background_wall_start_to_final_heartbeat_seconds": (run_finish - run_start).total_seconds(),
            "foreground_start_to_last_case_receipt_seconds": (max(r[4] for r in foreground) - first_start).total_seconds(),
            "first_runner_start_to_final_heartbeat_seconds": (run_finish - first_start).total_seconds(),
            "native_growth_elapsed_seconds_summed_over_cases": sum(r[0] for r in resource_rows),
            "native_checkpoint_elapsed_seconds_summed_over_cases": sum(r[1] for r in resource_rows),
            "worker_case_elapsed_seconds_summed_over_cases": sum(r[2] for r in resource_rows),
            "max_case_peak_rss_mib": max(r[3] for r in resource_rows),
            "runner_reported_peak_rss_mib": state["peak_rss_mb"],
            "background_service_journal": journal_resources(config["unit"], run_start, run_finish),
            "results_jsonl_bytes": encoded.stat().st_size,
            "gzip_checkpoint_bytes": formation_stats["gzip_checkpoint_bytes"],
        },
    }


def main():
    audited = audit()
    pending = OUT.with_suffix(".json.partial")
    pending.write_text(json.dumps(audited, indent=2) + "\n")
    pending.replace(OUT)
    print(f"{audited['case_count']} cases, {audited['checkpoint_count']} checkpoints, "
          f"{audited['audited_individual_root_curves']} individual root curves verified")


if __name__ == "__main__":
    main()
