"""Check the frozen record and summarize the scope of archived row counts."""

import gzip
import json
import subprocess
from collections import Counter
from pathlib import Path


HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
ROOT = STUDY.parents[1]
RESEARCH = ROOT / "research"
FREEZE = "3d8ccc5a62"
CLOSE = "e6cf1399dd"


def git(*arguments):
    return subprocess.check_output(["git", "--no-optional-locks", *arguments], cwd=ROOT)


def freeze_comparison():
    readme = (STUDY / "README.md").relative_to(ROOT)
    frozen = git("cat-file", "blob", f"{FREEZE}:{readme}")
    closed = git("cat-file", "blob", f"{CLOSE}:{readme}")
    changed_sources = git("diff", "--name-only", "--no-renames", FREEZE, CLOSE, "--", "*.py")
    return {
        "freeze": FREEZE,
        "close": CLOSE,
        "frozen_readme_lines": len(frozen.splitlines()),
        "frozen_readme_is_prefix_of_closed_readme": closed.startswith(frozen),
        "appended_readme_lines": len(closed.splitlines()) - len(frozen.splitlines()),
        "changed_tracked_python_sources_between_freeze_and_close": changed_sources.decode().splitlines(),
    }


def rows(path):
    with gzip.open(path, "rt") as file:
        yield from map(json.loads, file)


def odd(reading):
    return reading.get("commutes", False) and reading.get("sign") == 1


def summarize_rows():
    by_size = {
        size: {
            "start outcomes": Counter(),
            "grown closures by round": Counter(),
            "targets by round": Counter(),
            "commuting K by round at targets": Counter(),
            "odd K by round at targets": Counter(),
            "commuting K by round at all grown closures": Counter(),
            "odd eligible-partner reading at targets": 0,
            "odd eligible-partner reading at all grown closures": 0,
            "round-one rows missing closing birth count": 0,
            "round-one rows missing clock item 3 verdict": 0,
            "round-one rows missing clock item 4 condition verdict at an all-parent birth": 0,
            "round-one rows missing clock item 4 sign verdict at a commuting all-parent birth": 0,
        }
        for size in (12, 13, 14)
    }
    for row in rows(STUDY / "rows.jsonl.gz"):
        counts = by_size[row["D"]]
        outcome = row["outcome"]
        counts["start outcomes"][outcome] += 1
        if outcome != "grown closed":
            continue
        round_number = row["rounds"]
        read_k = row["K"]
        partner_odd = odd(row["eligible-partner reading"])
        counts["grown closures by round"][round_number] += 1
        counts["commuting K by round at all grown closures"][round_number] += bool(read_k.get("commutes"))
        counts["odd eligible-partner reading at all grown closures"] += partner_odd
        if round_number == 1:
            counts["round-one rows missing closing birth count"] += "closing births" not in row
            counts["round-one rows missing clock item 3 verdict"] += "item 3 agrees" not in row
            if row.get("newborn meets every start knot"):
                counts["round-one rows missing clock item 4 condition verdict at an all-parent birth"] += (
                    "item 4 commuting condition agrees" not in row
                )
                if read_k.get("commutes"):
                    counts["round-one rows missing clock item 4 sign verdict at a commuting all-parent birth"] += (
                        "item 4 sign agrees" not in row
                    )
        if row["attains odd"] and row["whole-choice category"] == "none":
            counts["targets by round"][round_number] += 1
            counts["commuting K by round at targets"][round_number] += bool(read_k.get("commutes"))
            counts["odd K by round at targets"][round_number] += odd(read_k)
            counts["odd eligible-partner reading at targets"] += partner_odd
    return by_size


def earlier_census():
    starts = json.loads((RESEARCH / "FORBID-EDITS-20261126-001" / "starts.json").read_text())
    size_of = {
        index: sum(multiplicity for _, _, multiplicity in shared) + sum(loose)
        for index, (knots, shared, loose) in enumerate(starts)
        if knots == 5
    }
    sizes = sorted(set(size_of.values()))
    by_size = {size: Counter(starts=0, closures=0, targets=0, odd_K_at_targets=0) for size in sizes}
    for size in size_of.values():
        by_size[size]["starts"] += 1
    for row in rows(RESEARCH / "CLOCK-SELECT-20261128-001" / "rows.jsonl.gz"):
        if row["population"] != "census starts" or row["index"] not in size_of:
            continue
        counts = by_size[size_of[row["index"]]]
        counts["closures"] += 1
        if row["attains odd"] and row["kind"] == "none":
            counts["targets"] += 1
            counts["odd_K_at_targets"] += odd(row["K"])
    return by_size


if __name__ == "__main__":
    print(json.dumps({
        "source": "Saved rows summarized for the record audit. Growth was replayed separately.",
        "weighting": "One vote per five-knot start up to relabelling.",
        "growth caps": {"rounds": 4, "knots": 40},
        "freeze comparison": freeze_comparison(),
        "study rows by number of starting distinctions": summarize_rows(),
        "earlier five-knot census rows by number of starting distinctions": earlier_census(),
    }, indent=2, sort_keys=True))
