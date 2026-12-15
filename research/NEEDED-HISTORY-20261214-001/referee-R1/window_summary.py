"""Reconcile census files, the capped searches and costs of retaining the last birth."""

from collections import Counter
import json
from time import perf_counter
from support_check import Case, HERE, history, issuer, load_rows


def sums(sizes):
    return {"count": len(sizes), "sum": sum(sizes), "mean": sum(sizes) / len(sizes),
            "five_or_more": sum(x >= 5 for x in sizes), "maximum": max(sizes),
            "size_counts": dict(sorted(Counter(sizes).items()))}


def main():
    started = perf_counter()
    rows_by_seed, hashes = load_rows()
    folder = HERE.parent / "results"
    earlier = json.loads((HERE.parents[1] / "UNAIDED-CONTROL-20261214-001" /
                          "referee-R1/narrowing_first.json").read_text())
    pilot = json.loads((folder / "needed_1_3_1600.json").read_text())
    assert pilot == rows_by_seed[1] + rows_by_seed[2]
    authored = json.loads((folder / "needed_summary.json").read_text())
    supplement = json.loads((HERE / "support_censored.json").read_text())
    assert supplement["source_sha256"] == hashes
    added = {(r["seed"], r["closure"]): r for r in supplement["results"]}
    all_rows = [r for rows in rows_by_seed.values() for r in rows]
    assert len(all_rows) == len({(r["seed"], r["closure"]) for r in all_rows})
    completed = []
    for seed, rows in rows_by_seed.items():
        selected = [r for r in rows if not r["spent_parent"]]
        if not selected:
            continue
        tape, saved = history(seed, max(r["t"] for r in selected))
        ancestry = [0]
        for t, (x, y, _) in enumerate(tape[1:], 1):
            ancestry.append((1 << t) | ancestry[issuer(x)] | ancestry[issuer(y)])
        for row in selected:
            c = Case(row, tape, saved)
            t, closure = row["t"], row["closure"]
            keep = set(row["kept"] if row["needed"] is not None else added[seed, closure]["kept"])
            named = {j for j in c.inside if (ancestry[t] >> j) & 1}
            assert named <= keep
            completed.append({"seed": seed, "t": t, "closure": closure, "minimum": len(keep),
                              "inside": t in c.inside, "issued_for_last_birth": len(named),
                              "beyond_last_issuers": len(keep - named)})
    out = []
    for start, end in ((0, 200), (200, 400), (400, 800), (800, 1600)):
        rows = [r for r in all_rows if start < r["t"] <= end]
        duplicates = [r for r in pilot if start < r["t"] <= end]
        mistaken = sums([r["needed"] for r in rows + duplicates if r.get("needed") is not None])
        reported = authored[f"{start}-{end}"]
        assert mistaken["count"] == reported["narrowings"]
        assert mistaken["size_counts"] == {int(k): v for k, v in reported["needed_distribution"].items()}
        cases = [r for r in completed if start < r["t"] <= end]
        complete = sums([r["minimum"] for r in cases])
        former = sums([r["needed"] for r in rows if r.get("needed") is not None])
        spent = sum(r["spent_parent"] for r in rows)
        reference = earlier["windows"][str(end)]
        assert spent == reference["spent parent"] and len(cases) == reference["other inside"]
        assert len(rows) == spent + len(cases)
        surplus = max(r["beyond_last_issuers"] for r in cases)
        out.append({"first_birth": start+1, "last_birth": end, "all_inside": len(rows), "spent": spent,
                    "earlier_resolved": former, "completed": complete, "duplicated_pilot_rows": len(duplicates),
                    "inside_narrowing_births": sum(r["inside"] for r in cases),
                    "size_issued_for_last_birth": dict(sorted(Counter(r["issued_for_last_birth"] for r in cases).items())),
                    "size_beyond_last_issuers": dict(sorted(Counter(r["beyond_last_issuers"] for r in cases).items())),
                    "largest_extra_example": next(r for r in cases if r["beyond_last_issuers"] == surplus)})
    print(json.dumps({"source_sha256": hashes, "windows": out, "seconds": perf_counter()-started}, indent=1))


if __name__ == "__main__":
    main()
