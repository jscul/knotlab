"""The five anchor cases and the two strongest already nominated literal cases."""

from argparse import ArgumentParser
from collections import Counter
from itertools import combinations
import gzip
import json
from pathlib import Path
from time import perf_counter, process_time

from pysat.solvers import Glucose4

import job
from paid_views import matched_literal_cuts, rematch_eight
from views import cnf, pins


RAW = "5edfae19be7c6329232dd175db11fea37e1c8baf606f2b4a3c3aa9f0b2046cca"
CAUSAL = "ab372dd0c3be330e6812680996a63f663d4aeacb817ff038c9b0433afd129651"
STRONGEST = {
    "26-literal": ("stream-2-thinned-eight-03919476", 2, "011001010110"),
    "24-literal": ("stream-2-thinned-eight-03663717", 30, "10011010110"),
}


def docket(root, folder, expected):
    blob = (root / folder / "results.jsonl.gz").read_bytes()
    assert job.digest(blob) == expected
    pieces = [json.loads(row) for row in gzip.decompress(blob).splitlines()]
    assert len(pieces) == 214 and all(item["status"] == "ok" for item in pieces)
    return {item["case"]: item["result"] for item in pieces}


def observe(root):
    old = {candidate["case_id"]: candidate for candidate in job.source()}
    raw, signed = docket(root, "sweep", RAW), docket(root, "causal", CAUSAL)
    return old, raw, signed


def anchors(old, raw, signed):
    result = []
    for case, table in signed.items():
        pending = [(row["swap_index"], cut) for row in table["spectra"] for cut in row["literal"]
                   if cut["attribution"]["status"] == "alternate_measurement_intersects_recorded_anchor"]
        if not pending:
            continue
        history, _ = job.load_history(old[case])
        for at, pair in pending:
            axes = tuple(raw[case]["swaps"][at]["axes"])
            timer = perf_counter()
            test = rematch_eight(history, axes, pair)
            result.append({"case": case, "swap_index": at, "axes": axes, "words": pair["words"],
                           "prior_conflicting_anchors": pair["attribution"]["conflicting_original_anchors"],
                           "passes": test["passes"], "native": test, "seconds": perf_counter() - timer})
    assert len(result) == 5
    return result


def original_held_pair_screen(old, signed):
    selected = []
    for case, table in signed.items():
        candidates = [(row["swap_index"], pair) for row in table["spectra"] for pair in row["literal"]
                      if len(pair["literal_original_returns"]) >= 16]
        if not candidates:
            continue
        history, _ = job.load_history(old[case])
        inventory = Counter(pair for knot in history.base for pair in combinations(knot, 2))
        for index, candidate in candidates:
            returns = tuple(entry["lower_index"] for entry in candidate["literal_original_returns"])
            eligible = tuple(i for i in returns if any(inventory[p] > 1 for p in combinations(history.base[i], 2)))
            selected.append({"case": case, "swap_index": index, "words": candidate["words"],
                             "literal_lower_rows": returns, "rows_with_another_original_payer": eligible})
    assert len(selected) == 198
    assert sum(len(row["rows_with_another_original_payer"]) >= 16 for row in selected) == 50
    return selected


def strongest(mode, old, raw, signed):
    case, index, primary = STRONGEST[mode]
    one, = [row for row in signed[case]["spectra"] if row["swap_index"] == index]
    pair, = [pair for pair in one["literal"] if pair["words"][0] == primary]
    panel = raw[case]["swaps"][index]
    history, mapping = job.load_history(old[case])
    axes = tuple(panel["axes"])
    independent = []
    for i in range(len(history.base)):
        erased = history.base[:i] + history.base[i + 1:] + history.actual
        with Glucose4(bootstrap_with=cnf(erased)) as board:
            signs = [board.solve(assumptions=pins(axes, w)) for w in pair["words"]]
        assert signs[0] == signs[1]
        if signs[0]:
            independent.append(i)
    assert independent == [r["lower_index"] for r in pair["literal_original_returns"]]
    priced = matched_literal_cuts(history, axes, pair)
    return {"case": case, "swap_index": index, "axes": axes, "original_name_map": mapping, "panel": panel,
            "literal": pair, "independent_both_signs": independent, "paid": priced}


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--root", required=True, type=Path)
    cli.add_argument("--mode", choices=("anchors", "screen", *STRONGEST), required=True)
    cli.add_argument("--out", required=True, type=Path)
    args = cli.parse_args()
    started, cpu = perf_counter(), process_time()
    old, raw, signed = observe(args.root)
    if args.mode == "anchors":
        result = anchors(old, raw, signed)
    elif args.mode == "screen":
        result = original_held_pair_screen(old, signed)
    else:
        result = strongest(args.mode, old, raw, signed)
    report = {"mode": args.mode, "raw_sweep_sha256": RAW, "causal_sweep_sha256": CAUSAL,
              "results": result, "elapsed_seconds": perf_counter() - started, "CPU_seconds": process_time() - cpu}
    data = gzip.compress((json.dumps(report, separators=(",", ":")) + "\n").encode(), mtime=0)
    with args.out.open("xb") as output:
        output.write(data)
    summary = {"mode": args.mode, "sha256": job.digest(data), "seconds": report["elapsed_seconds"]}
    if args.mode == "anchors":
        summary["paid"] = sum(r["passes"] for r in result)
    elif args.mode in STRONGEST:
        summary["literal"], summary["chronology"], summary["paid"] = (
            len(result["independent_both_signs"]), result["paid"]["literal_chronology_count"],
            result["paid"]["matched_paid_count"]
        )
    print(json.dumps(summary))
