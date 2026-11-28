"""Compare the frozen study to its closing commit and audit coverage in its saved rows."""

from collections import Counter
import gzip
import json
from pathlib import Path
import subprocess


HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
ROOT = STUDY.parents[1]
FREEZE = "5f1662344"
CLOSE = "dd2d638a5a"


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def source(ref, name):
    return ref + ":" + (STUDY / name).relative_to(ROOT).as_posix()


def run():
    code_blobs = [git("rev-parse", source(ref, "clockselect.py")).decode().strip() for ref in (FREEZE, CLOSE)]
    assert code_blobs[0] == code_blobs[1]
    before, after = (git("show", source(ref, "README.md")) for ref in (FREEZE, CLOSE))
    assert after.startswith(before) and after[len(before):].lstrip().startswith(b"## Results (")
    records = [json.loads(line) for line in gzip.open(STUDY / "rows.jsonl.gz", "rt")]
    counts = {}
    for pop in sorted({r["population"] for r in records}):
        rows = [r for r in records if r["population"] == pop]
        first = [r for r in rows if r["rounds"] == 1]
        later = [r for r in rows if r["rounds"] > 1]
        all_parents = [r for r in first if r["newborn meets every start knot"]]
        counts[pop] = {
            "rows": len(rows),
            "duplicate indices": len(rows) - len({r["index"] for r in rows}),
            "round-one item 3 checks": sum("item 3 agrees" in r for r in first),
            "later decision-round checks": sum("K equals the decision-round pairs" in r for r in later),
            "round-one last-decision selection differs from K": sum(
                r["start knots' whole choice"]["pairs"] > 0 for r in first),
            "applicable sign additivity checks": sum("item 2 additivity agrees" in r for r in first),
            "all-start-parent condition checks": sum("item 4 commuting condition agrees" in r for r in rows),
            "all-start-parent sign checks": sum("item 4 sign agrees" in r for r in rows),
            "among all-start-parent closures": {
                "total": len(all_parents), "K nonempty": sum(r["K"]["pairs"] > 0 for r in all_parents),
                "commuting": sum(r["K"]["commutes"] for r in all_parents),
                "odd": sum(r["K"]["sign"] == 1 for r in all_parents)},
        }
    focus = [r for r in records if r["population"] == "census starts" and r["attains odd"] and r["kind"] == "none"]
    structural = [r for r in focus if r["rounds"] == 1 and r["newborn meets every start knot"]]
    assert all(r["K"]["sign"] != 1 for r in focus)
    return {
        "freeze": FREEZE, "study close": CLOSE, "summary and register commit": "54b3540f3d",
        "identical executable blob": code_blobs[0],
        "README changes": {"original lines preserved as an exact prefix": len(before.splitlines()),
                           "appended lines": len(after.splitlines()) - len(before.splitlines())},
        "stored check coverage": counts,
        "frozen structural implication on its target": {
            "target": len(focus), "by round": dict(sorted(Counter(r["rounds"] for r in focus).items())),
            "satisfy predicted structural condition": len(structural),
            "could violate the implication if odd": len(focus) - len(structural),
            "commute and close odd": sum(r["K"]["sign"] == 1 for r in focus)},
    }


if __name__ == "__main__":
    (HERE / "record_counts.json").write_text(json.dumps(run(), indent=2) + "\n")
