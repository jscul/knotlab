"""Verify and summarize the frozen continuations. Optional seed replay uses saved case indices."""
import argparse
from collections import Counter
import json
from pathlib import Path

import job


def summarize(replay_indices):
    folder = job.ARTIFACTS
    run = folder / "run"
    receipts = [json.loads(line) for line in (run / "results.jsonl").read_text().splitlines()]
    assert len(receipts) == 100 and {r["status"] for r in receipts} == {"ok"}
    by_case = {r["case"]: r["result"] for r in receipts}
    assert len(by_case) == len(receipts)
    weights = {0.6: Counter(), 0.9: Counter()}
    produced = []
    multi_change = []
    fixed = []
    replay = []
    for i in range(100):
        name = f"case-{i:03d}"
        path = folder / "continuations" / f"{name}.json"
        row = json.loads(path.read_text())
        b = 0.6 if i % 2 == 0 else 0.9
        assert row["parent_sha256"] == job.PARENT_SHA
        assert row["weight_old"] == b and row["seed"] == job.SEED + i and row["index"] == i
        suffix = tuple(map(tuple, row["suffix"]))
        h = job.digest(suffix)
        assert row["suffix_sha256"] == h == by_case[name]["suffix_sha256"]
        assert len(suffix) == job.HORIZON and row["growth"]["accepted_batches"] == len(suffix)
        uses = [j for j, knot in enumerate(suffix, job.START_AT + 1) if job.READING in knot]
        assert uses == row["uses_92"] == by_case[name]["uses_92"]
        d = row["determination"]
        assert d == by_case[name]["determination"]
        counts = weights[b]
        counts.update(branches=1, accepted_births=len(suffix), offers=row["growth"]["raw_offers"],
                      uses_of_92=len(uses), branches_using_92=int(bool(uses)))
        if d["fixed"]:
            fixed.append(name)
            counts["determined"] += 1
        else:
            pair = tuple(int(v, 16) for v in d["certificate"]["states_hex"])
            checked = job.checked_pair(pair, job.PARENT + suffix, job.READING, job.OLDER)
            assert checked == d["certificate"]
            counts["witness_pairs"] += 1
            if checked["only_92_differs"]:
                counts["single_flips"] += 1
            else:
                multi_change.append(name)
        if i in replay_indices:
            replayed, _ = job.generate(job.PARENT, "pair", 1, b, row["seed"], job.HORIZON)
            assert job.digest(replayed) == h
            replay.append({"case": name, "suffix_sha256": h})
        produced.append(h)
    assert len(set(produced)) == len(produced)
    for cell in weights.values():
        for key in ("determined", "single_flips", "witness_pairs"):
            cell.setdefault(key, 0)
    state = json.loads((run / "state.json").read_text())
    assert state["complete"] and state["error"] is None and state["counts"]["ok"] == 100
    return {
        "parent_sha256": job.PARENT_SHA, "source": str(job.SOURCE.relative_to(job.ROOT)),
        "terminal_source_names": list(job.OLDER), "target": job.READING,
        "branch_count": len(produced), "suffix_length": job.HORIZON, "total_births": len(produced) * job.HORIZON,
        "old_third_probabilities": weights, "terminal_determined_cases": fixed,
        "need_more_than_one_changed_name": multi_change, "seed_opens_replayed_exactly": replay,
        "ordered_suffix_digests_sha256": job.digest(produced),
        "runner_started_utc": state["started"], "runner_finished_utc": state["heartbeat"],
        "peak_worker_rss_mib": state["peak_rss_mb"], "runner_outcomes": state["counts"],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay-indices", type=int, nargs="*", default=[0, 1, 7])
    parser.add_argument("--out", type=Path, default=job.ARTIFACTS / "summary.json")
    args = parser.parse_args()
    summary = summarize(set(args.replay_indices))
    args.out.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    print(summary["old_third_probabilities"])
