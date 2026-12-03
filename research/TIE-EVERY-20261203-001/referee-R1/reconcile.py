"""Reconcile the independent counts with the archived diagnostic JSON and logs."""

import ast
import json
from collections import Counter
from pathlib import Path

from construction import s2


HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out"


def read(path):
    return json.loads(path.read_text())


def verify_logs():
    for name in ("sub3", "paper3", "B4", "B4alt"):
        raw = read(OUT / f"run_{name}.json")
        lines = (OUT / f"run_{name}.log").read_text().splitlines()
        top, _ = json.JSONDecoder().raw_decode(lines[0])
        assert all(value == raw[key] for key, value in top.items())
        for index, value in ((1, False), (2, None)):
            names = ast.literal_eval(lines[index].split(": ", 1)[1])
            assert set(names) == {n for n, r in raw["parts"].items() if r["rest restricts it"] is value}
        total = sum(v["rest restricts it"] is True for v in raw["parts"].values())
        assert lines[3].startswith(f"restricted: {total} of {len(raw['parts'])} ")
    height = read(OUT / "height3.json")
    lines = (OUT / "height3.log").read_text().splitlines()
    assert lines[0].startswith("height 2: unrestricted parts by outside autarky: 0 []")
    for line, row in zip(lines[1:], height["rows"], strict=True):
        logged, _ = json.JSONDecoder().raw_decode(line)
        for key, value in logged.items():
            want = row[key]
            if isinstance(want, list) and len(want) >= 12:
                want = f"{len(want)} items"
            assert value == want
    last = (OUT / "diag4.log").read_text().splitlines()[-1].rsplit(" ", 1)[0]
    assert ast.literal_eval(last) == read(OUT / "diag4.json")


def verify_deletions(deletions):
    whole = deletions["tied_height_four"]
    own = whole["isolated_copy"]
    source = read(OUT / "diag4.json")
    expected = [list(t) for t in s2()]
    actual = whole["layer_two"]["one_per_group"]["bound"]
    assert actual == expected and len(actual) == source["B4: bound layer-2 triples"]
    assert len(actual) == source["B4: of them knots of S2"]
    assert not whole["layer_two"]["other_distinct_triples"]["bound"]
    control = deletions["plain_height_four"]["layer_two"]
    assert len(control["one_per_group"]["bound"]) == source["P6^4: bound layer-2 triples"]
    assert not control["other_distinct_triples"]["bound"]
    copies = {tuple(row["height_two_knot"]): row for row in whole["copies"]}
    for row in source["B4: top bound without the copy beneath a knot"]:
        assert row["top bound without its copy"] == copies[tuple(row["knot"])]["top_bound_without_whole_copy"]
    preserved = []
    for row in read(OUT / "diag4b.json"):
        new = copies[tuple(row["knot"])]["own_crossing_bound_after_one_deletion_in_whole"]
        assert new == row["crossing bound in the whole without one knot beneath (of 48)"]
        assert row["bound by its copy alone"] == own["bound"]
        assert row["bound by its copy alone without one knot (of 48)"] == own["bound_after_deletion"]
        preserved.append(new)
    return preserved


def main():
    stages = read(HERE / "stage_counts.json")
    parts = read(HERE / "part_counts.json")
    census = read(HERE / "height_two_counts.json")
    carried = read(HERE / "carried_counts.json")
    structure = read(HERE / "structural_counts.json")
    deletions = read(HERE / "deletion_counts.json")
    labels = read(HERE / "label_counts.json")
    verification = read(HERE / "label_verification.json")
    assert labels["classes tested"] == labels["top-bound cases with a spare knot"] == verification["full check"]["classes checked"]
    assert labels["classes omitted"] == 0
    assert not stages["comparison"]["differences"] and not parts["comparison"]["disagreements"]
    assert not census["generalised search"]["mismatches with independent census"]
    before = {(x["copy mask"], x["joining mask"], x["knots"]) for x in census["unrestricted parts"]}
    after = {(x["upper copy mask"], x["upper joining mask"], x["upper knots"]) for x in carried["rows"]}
    assert before == after and len(before) == len(carried["rows"])
    verify_logs()

    preserved = verify_deletions(deletions)
    placements = [r for r in stages["rows"] if r["stage"] == "A"]
    needed = Counter(r["knots needed"] for r in placements)
    assert needed == {int(k): v for k, v in structure["number needed to number of placements"].items()}
    assert all(r["gate"] and r["shared-pair components"] == 1 and not r["strict"] for r in placements)
    assert {r["knots"] for r in placements} == {289}
    sampled_placements = []
    for sample in read(OUT / "ruleA_parts.json"):
        special = sample["special"]
        row = parts["stages"][f"A at {special}"]["rows"]
        q = (special[1] - 9) // 3
        assert row[f"knot {special}"]["restricted"] and not row[f"Q_{q}"]["restricted"]
        sampled_placements.append({
            "placement": special, "special cover restricted": True, "own Q restricted": False,
            "restricted covers": sum(v["restricted"] for k, v in row.items() if k.startswith("knot ")),
            "restricted upper Q parts": [k for k, v in row.items() if k.startswith("Q_") and v["restricted"]],
        })
    whole = deletions["tied_height_four"]
    own_needed = sum((48 - int(kept)) * n for kept, n in whole["whole_stage_own_crossing_counts"].items())
    forced = structure["all law deletions"]["forced by the other knots"]
    assert {tuple(t) for t in structure["eight knots preventing single births with a gate after each birth"]} <= set(map(tuple, forced))
    keys = ("height", "knots", "top bound", "knots needed", "crossings bound", "gate", "shared-pair piece sizes")
    summary = {
        "reported rows": {"stage comparisons": stages["comparison"], "part comparisons": parts["comparison"]},
        "products": {r["stage"]: {k: r[k] for k in keys} for r in stages["rows"] if r["stage"] != "A"},
        "rule A, original labelling": {"placements": len(placements), "rotations": structure["rotation classes of placements"],
                                        "top needed counts, with placement multiplicities": dict(sorted(needed.items())),
                                        "part samples": sampled_placements},
        "rule A, all permutations of roles and slots": {
            "individual labelled placements": verification["individual labelled placements represented"],
            "classes with a spare knot, independently reread": verification["full check"]["classes checked"],
            "classes omitted": labels["classes omitted"], "evidence": ["label_counts.json", "label_verification.json"],
        },
        "named parts": {k: r["counts"] for k, r in parts["stages"].items()},
        "height two": {"parts": census["parts classified"], "counts": census["counts of directed parts"],
                       "unrestricted by size": census["unrestricted sizes"],
                       "checked generalisations": census["generalised search"]["generalised blocks checked"],
                       "undecided": census["generalised search"]["undecided"]},
        "rule B, old unrestricted census parts now restricted": sum(r["restricted"] for r in carried["rows"]),
        "rule B, whole copies whose individual deletion frees top": whole["whole_copy_deletions_unbinding_top"],
        "rule B, own crossing retained in the three recorded samples": preserved,
        "rule B, leaves needed for own crossing": own_needed,
        "rule B, individually implied written knots": len(forced),
        "rule B, layer two, bound triples among 729 one per group and 2196 others": [
            len(whole["layer_two"][family]["bound"]) for family in ("one_per_group", "other_distinct_triples")
        ],
        "stage and part counts": ["stage_counts.json", "part_counts.json", "height_two_counts.json"],
        "deletions, fixed-depth maps and carried witnesses": ["deletion_counts.json", "structural_counts.json", "carried_counts.json"],
    }
    (HERE / "counts.json").write_text(json.dumps(summary, indent=2) + "\n")
    print("Reconciled stage fields, named parts, height-two census, diagnostic rows and logs.")


if __name__ == "__main__":
    main()
