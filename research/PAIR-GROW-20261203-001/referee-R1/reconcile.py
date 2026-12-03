"""Cross-check independently produced counts and write the short referee inventory."""
import argparse
import json
from collections import Counter
from pathlib import Path


HERE = Path(__file__).resolve().parent


def read(name):
    return json.loads((HERE / name).read_text())


def main(pilot):
    rates = read("rates.json")
    h2 = read("height_two.json")
    states = read("pair_states.json")
    replay = read("replay.json")
    strict = read("strictness.json")
    alternate = read("alternate_birth.json")
    assert not replay["summary"]["stage_errors_by_seed_and_run"]
    assert not h2["profile disagreements"] and not strict["differences from stored summaries"]
    state_lists = 0
    for batch in states["files"][:1 if pilot else None]:
        raw = {(r["run"], kind): r[kind]["states of the layer above lost"]
               for r in read(Path("../out") / batch["file"])["rows"]
               for kind in ("grown", "thinned") if kind in r}
        assert all(raw[(s["run"], s["list"])] == s["states_lost"] for s in batch["lists"])
        state_lists += len(batch["lists"])

    necessities = {(r["file"], r["run"]): r for r in strict["thinned"]}
    completed = []
    signatures = set()
    for batch in replay["files"][:1 if pilot else None]:
        original = read(Path("../out") / batch["file"])
        for record in batch["records"]:
            if not record["finished"]:
                continue
            run = record["run"]
            saved = next(r for r in original["rows"] if r["run"] == run)
            thinned = record["thinned"]
            counts = necessities[(batch["file"], run)]
            assert all(counts[key] == thinned[key] for key in ("strict", "top bound", "knots", "crossings bound"))
            assert counts["needed at the top"] == thinned["knots needed at the top"]
            incidences = Counter(x for k in saved["thinned list"] for x in k)
            signature = len(saved["thinned list"]), tuple(sorted(incidences.values()))
            assert signature not in signatures
            signatures.add(signature)
            completed.append({"file": batch["file"], "run": run, "unit": batch["mode"],
                              "knots_grown": record["grown"]["knots"], "knots_thinned": thinned["knots"],
                              "top_needed": counts["needed at the top"],
                              "realised_upper_states": record["thinned_audit"]["upper_states_realised"],
                              "parents_with_spare": counts["parents with a spare knot"]})
    if pilot:
        return {"height_two_lists": state_lists, "height_three_finishes": len(completed)}
    assert state_lists == 428 and len(completed) == len(necessities) == 8
    ayes = [t for t in alternate["trials"] if t.get("final_unit_bound") and t["final_gate"]["pass"]]
    assert len(ayes) == 1 and not alternate["pilot"]
    h2_arms = {k: v["finished"] for k, v in rates["arms"].items() if k.startswith("h2_")}
    h4 = rates["height 4"]
    result = {
        "verdict": "Confirmed with fixes", "block_to_sampled_growth_result": False,
        "height_two": {"finish_counts": h2_arms, "strict_and_comparison_classes": h2["structural classes"],
                       "independent_state_lists_checked": state_lists},
        "height_three": {"arm_counts": replay["summary"]["outcomes_by_arm"],
                         "replay_coverage": replay["summary"]["totals"], "finished_layers": completed,
                         "distinct_finished_thinnings_by_size_and_incidence": len(signatures),
                         "substitutions": [{k: v[k] for k in ("layer above from","substitution knots","needed at the top","strict","gate")}
                                           for v in strict["written substitutions"]],
                         "size_rates": rates["height 3 matched-parent and size counts"]["pooled frequencies"],
                         "legal_off_crossing_finish": {"offer": ayes[0]["offer"], "grown_knots": ayes[0]["final_grown_knots"],
                                                     "source": alternate["source"], "certificate": "alternate_birth.json"},
                         "spare_knot_certificate": "mechanism.json"},
        "height_four": {"units_available": len(h4["unit sizes"]), "units_finished": h4["bound"]["finished units"],
                        "failed_unit_attempts": h4["bound"]["attempt frequencies among reached units"]["14"],
                        "failed_unit_seconds": h4["bound"]["failed unit seconds"],
                        "whole_growth_seconds": h4["bound"]["growth seconds"],
                        "control_units_recorded": len(h4["no check"]["unit completion records"]),
                        "control_censored": h4["no check"]["censored"]},
        "detailed_counts": ["height_two.json", "pair_states.json", "replay.json", "strictness.json",
                            "rates.json", "alternate_birth.json", "mechanism.json"],
    }
    (HERE / "counts.json").write_text(json.dumps(result, indent=2) + "\n")
    return {"height_two_lists": state_lists, "height_three_finishes": len(completed)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    print(main(parser.parse_args().pilot))
