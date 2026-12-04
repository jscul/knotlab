"""Collect the local independent counts and compare the stored logs with their data."""
import ast
import json
from itertools import product
from math import isclose
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out"


def read(name):
    return json.loads((HERE / (name + "_counts.json")).read_text())


def saved_logs():
    checked = []
    for name, data_name in (("nine_S6", "nine_S6_P6"), ("nine_P6_S6", "nine_P6_S6"),
                            ("t27", "t27_P6_P6"), ("prefix27", "prefix27")):
        logged = ast.literal_eval((OUT / (name + ".log")).read_text()) if name == "prefix27" else json.loads(
            (OUT / (name + ".log")).read_text())
        assert logged == json.loads((OUT / (data_name + ".json")).read_text())
        checked.append(name)
    chance = json.loads((OUT / "chance.json").read_text())
    for line in (OUT / "chance.log").read_text().splitlines():
        key, probability, scaled = line.split()
        assert isclose(float(probability), chance[key]["log10 chance, written order"])
        assert isclose(float(scaled), next(v for k, v in chance[key].items() if "18!" in k))
    checked.append("chance")
    return checked


def deletion_table(stages):
    results = {}
    for name, stage in stages.items():
        groups = stage["lower deletions grouped by identical slot results"]
        upper = stage["upper deletions"]
        def tally(field):
            lower_laws = sum(len(g["slots"]) * sum(i < 36 for i in g[field]) for g in groups)
            lower_holdings = sum(len(g["slots"]) * sum(i >= 36 for i in g[field]) for g in groups)
            upper_laws = sum(r[field] and r["kind and names"][0] == "law" for r in upper)
            upper_holdings = sum(r[field] and r["kind and names"][0] != "law" for r in upper)
            return dict(lower_laws=lower_laws, lower_holding_knots=lower_holdings,
                        upper_laws=upper_laws, upper_holding_knots=upper_holdings)
        summary = {"upper top on original readings": tally("breaks upper top binding"),
                   "own-top lower law counts per slot": sorted({sum(i < 36 for i in g["breaks own top binding"])
                                                                for g in groups}),
                   "slots checked": sum(len(g["slots"]) for g in groups)}
        if "breaks upper output equality" in groups[0]:
            summary["O equals original upper C"] = tally("breaks upper output equality")
        results[name] = summary
    return results


def final_join(equality_words):
    # All three components can realize either output.  Only the first one is perturbed.
    return sorted({str(x) + str(y) + str(z)
                   for o, x in equality_words for y, z in product("01", repeat=2)
                   if len({o, y, z}) == 2})


def main():
    gate, law, chances, sample, interface, prediction, plain = map(
        read, ("gate", "law", "chance", "sample", "interface", "prediction", "plain"))
    assert all(not item["differences"] for item in law["saved comparisons"].values())
    assert interface["joining_three_of_nine_held_outputs_at_the_next_birth"]["local_accepted_old_pairs"] == (
        chances["completed stage"]["accepted distinct old pairs with one fresh"])
    assert interface["joining_three_of_nine_held_outputs_at_the_next_birth"]["local_accepted_old_triples"] == (
        chances["completed stage"]["accepted distinct old triples"])
    census = prediction["reverse any of the nine pairs on the original two lists"]["maximizing orders"]
    best = {str(r["mask"]): r["spare A/B slots"] for r in census if not r["spare C slots"]}
    assert best == interface["held_missing_by_order"]
    gate_census = prediction["reverse any of the nine pairs on the original two lists"]["gate checks of maximizing orders"]
    assert gate_census["orders"] == len(census) and not gate_census["failures"]
    assert len(final_join(["00", "11"])) == 6 and len(final_join(["00", "01", "10", "11"])) == 8
    totals = deletion_table(law["stages"])
    local_held = next(v["O equals original upper C"] for v in totals.values() if "O equals original upper C" in v)
    triple_assembly = plain["three assemblies of nine towers and one knot"]
    raw = sample["raw recount"]
    replay = sample["replay"]["per weighting"]
    assert all(v["rows checked"] == 1000 and not v["rows with a mismatch"] for v in replay.values())
    log_names = saved_logs()
    positions = {name: row["gate prefixes"]["prefixes read"] for name, row in gate["composed stages"].items()
                 if row["whole stage"] == "kept"}
    result = {
        "stored semantic fields matched, excluding gates and budget rows": sum(
            len(r["fields compared"]) for r in law["saved comparisons"].values()),
        "direct whole-stage controls": sum(len(r["unfactored controls agreeing with exact projections"])
                                          for r in law["stages"].values()),
        "nonempty execution logs compared with saved data": log_names,
        "gate-passing outside prefixes": positions,
        "S6 own-pair first refusal": gate["S6 failure"]["first refused birth"],
        "single deletions by stage and reading": totals,
        "27 towers written holding, one law from each of slots 9 and 14": next(
            s["two individually spare slots, read together"]["two-deletion choices releasing the upper top"]
            for s in law["stages"].values() if "two individually spare slots, read together" in s),
        "interleaved upper holding, deletions": {k:{p:v[p] for p in ("total", "upper top needs",
                                                                      "O equals upper C top needs")}
            for k,v in prediction["literal whole-stage deletion checks"]["per part"].items()},
        "role orders": {"total": interface["orders"], "best with one spare slot": len(best),
                        "best retained tower laws": 26*36},
        "plain A and B, three assemblies": triple_assembly["single deletions"],
        "three intact 27-tower assemblies, consequence from their two-place relations": {
            "pattern laws needed at one joining knot on original C readings":
                3*(local_held["lower_laws"]+local_held["upper_laws"]),
            "pattern laws in three assemblies": 3*(972+36), "whole 81-tower simulation run": False},
        "written-order log10 chance": {k:v["log10 written order"] for k,v in chances["birth chances"].items()},
        "legal orders by proposal rule": chances["orders"]["legal orders"],
        "first-19 all-order lower bound divided by 18 factorial times written chance, one(0.3)":
            chances["lower bounds for the named recipe in all legal orders in the first 19 births"]["one(0.3)"][
                "ratio to scaled written probability as a decimal"],
        "sample": {"rows recounted and replayed": raw["rows"], "stages with a hold":raw["stages with a held reading"],
                   "recipe overlap histogram": raw["recipe overlap counts"],
                   "rows per weighting": {name: v["rows checked"] for name,v in replay.items()}},
        "upper word counts": interface["words_on_nine_outputs"], "join chance at nine": interface[
            "joining_three_of_nine_held_outputs_at_the_next_birth"],
    }
    (HERE / "counts.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
