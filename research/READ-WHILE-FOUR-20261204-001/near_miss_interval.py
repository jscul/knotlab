"""Check the interval of exact separation and later changes on one observed raw reuse."""

from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import json
import sys

from first_holder import DATA, HERE, ROOT, GeometryStage, _spacing, compact, read_history
from first_holder_flips import single_flip

sys.path.append(str(HERE / "independent"))
from flips import one_more_fresh


def interval(base, births, holder, first, last, knot_ids):
    """Compare exact SAT projections to direct enumeration on every intervening prefix."""
    source = ROOT / "research/FOUR-FROM-A-GROWN-LAYER-20261204-001/independent/short_bond_audit.py"
    spec = spec_from_file_location("independent_interval_reader", source)
    reader = module_from_spec(spec)
    spec.loader.exec_module(reader)
    members = {v for i in knot_ids for v in base[i]}
    rows = []
    for step in range(first, last + 1):
        prefix = base + births[:step]
        stage = GeometryStage(prefix)
        try:
            direct = reader.exact_early_distances(prefix, holder, members)
            pairs = {}
            for v in sorted(members):
                pair = stage.measure(holder, v)
                pairs[v] = {key: pair[key] for key in ("status", "lower_distance", "upper_distance", "ranks", "bond")}
                if not pair["lower_distance"] == direct["exact"][v]["distance"] == pair["upper_distance"]:
                    raise ValueError("complete states and SAT projections disagree")
            whole = [i for i in knot_ids if all(pairs[v]["lower_distance"] == 4 for v in base[i])]
            rows.append({
                "birth": step, "prefix_sha256": sha256(compact(prefix)).hexdigest(),
                "whole_four_ids": whole, "members": pairs, "complete_state_enumeration": direct,
                "name_order": stage.names, "full_states": [hex(x) for x in stage.reader.states],
            })
        finally:
            stage.reader.close()
    return rows


def change_boundary(base, births, holder, start, budget):
    """Two later states restrict to two earlier states with at most as many changes."""
    def disagreement(step):
        stage = tuple(map(tuple, base + births[:step]))
        solo = single_flip(stage, holder)
        if solo["single_flip_exists"]:
            return solo["states"]
        if budget:
            pair = one_more_fresh(stage, holder)
            if pair:
                return pair["states"]
        return None

    lo, hi = start, len(births)
    if disagreement(lo) is None or disagreement(hi) is not None:
        raise ValueError("recorded earlier freedom and terminal obstruction do not bracket")
    while hi - lo > 1:
        middle = (lo + hi) // 2
        if disagreement(middle) is None:
            hi = middle
        else:
            lo = middle
    previous = disagreement(lo)
    if previous is None or disagreement(hi) is not None:
        raise ValueError("the first prefix excluding the bounded change did not replay")
    # Bond distance is read again. The restriction argument applied only to change counts.
    stage = GeometryStage(base + births[:hi])
    try:
        names = sorted({v for law in base for v in law})
        pairs = {v: stage.measure(holder, v) for v in names}
        for row in pairs.values():
            row.pop("seconds")
        verdicts = [_spacing.all_four([pairs[v] for v in law]) for law in base]
        return {
            "max_other_names_changed": budget, "last_with_pair": lo, "states_before": previous,
            "first_without_pair": hi, "birth": births[hi - 1],
            "scope": "Distances here apply only immediately after this birth.",
            "whole_four_ids": [i for i, verdict in enumerate(verdicts) if verdict == "yes"],
            "unresolved_ids": [i for i, verdict in enumerate(verdicts) if verdict == "unresolved"],
            "pairs": pairs, "name_order": stage.names, "full_states": [hex(x) for x in stage.reader.states],
        }
    finally:
        stage.reader.close()


def main():
    frozen = json.loads((DATA / "growth/eligibility.json").read_bytes())
    early = json.loads((HERE / "early_reuse.json").read_bytes())
    first = json.loads((HERE / "first_holder.json").read_bytes())
    found = early["measurements"][0]
    case = early["winner"]
    baseline = next(row for row in first["rows"] if row["case"] == case)
    start, end, holder = baseline["appearance"], found["first_reuse"] - 1, baseline["holder"]
    if (case, start, end, holder) != ("h0000", 4, 14, 27):
        raise ValueError("unexpected recorded near miss")
    ids = sorted(set(baseline["whole_four_ids"]) & set(found["whole_four_ids"]))
    base = frozen["base"]
    path = DATA / "growth/histories" / (case + ".json")
    _, births = read_history(path, frozen["histories"][str(path.relative_to(ROOT))])
    rows = interval(base, births, holder, start, end, ids)
    uninterrupted = [i for i in ids if all(i in row["whole_four_ids"] for row in rows)]
    boundaries = [change_boundary(base, births, holder, start, k) for k in (0, 1)]
    result = {
        "scope": "Exploratory on the observed raw-reuse example, after the primary null.",
        "case": case, "holder": holder, "introduction": start, "pre_use": end,
        "whole_four_at_both_endpoints": ids, "whole_four_at_every_prefix": uninterrupted,
        "knots": {i: base[i] for i in ids}, "rows": rows, "change_boundaries": boundaries,
    }
    (HERE / "near_miss_interval.json").write_text(json.dumps(result, indent=2) + "\n")
    print("Uninterrupted original knots", uninterrupted)
    print("First births excluding the bounded changes", [r["first_without_pair"] for r in boundaries])


if __name__ == "__main__":
    main()
