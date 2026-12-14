"""Check the merged mark catalogue, accounting and previous-reader API."""

import argparse
from fractions import Fraction
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(name):
    return json.loads((HERE/name).read_text())


def accounting(search):
    valid = ("no_live_cause_probability", "too_small_probability",
             "terminal_other_width_probability", "tested_final_probability")
    cuts = search["statistics"]
    assert sum(Fraction(row[key]) for row in cuts for key in valid if key in row) == 1
    assert sum(Fraction(counts["payments"]) for counts in search["target_widths"][-1].values()) == Fraction(
        cuts[-1].get("tested_final_probability",0))
    for widths in search["target_widths"]:
        for counts in widths.values():
            assert Fraction(counts.get("reached_losses",0)) <= Fraction(counts.get("actual_losses",0))
            assert sum(Fraction(value) for key,value in counts.items() if key.startswith("type ")) == Fraction(
                counts.get("reached_losses",0))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay",action="store_true")
    args = parser.parse_args()
    source, reopened, merged = (load(name) for name in ("service-five.json","reopened.json","reachable.json"))
    assert source["candidates"] == reopened["candidates"][:117] == merged["candidates"][:117]
    assert reopened["candidates"] == merged["candidates"][:123]
    assert [r["type"] for r in merged["candidates"]] == list(range(126))
    assert [len(r["prepayment_names"]) for r in merged["candidates"][112:]] == [20]*12+[22,24]
    assert set(reopened["fixed_family_restarts"]) == set(map(str,range(112,123)))
    assert set(merged["fixed_family_restarts"]) == set(map(str,range(112,126)))
    for type_id,record in merged["fixed_family_restarts"].items():
        last = Fraction(1,11704) if type_id == "113" else 0
        assert [Fraction(v) for v in record["fresh_means"]] == [0,0,0,last]
    accounting(source["search"])
    for branch in reopened["search"].values():
        accounting(branch)

    if args.replay:
        spec = spec_from_file_location("verified_discover_for_merged_ledger",HERE/"discover.py")
        discovery = module_from_spec(spec)
        spec.loader.exec_module(discovery)
        base,catalogue = discovery.FRESH.reload_candidates(merged)
        assert len(base) == 35 and len(catalogue.entries) == 126
    print("Verified the merged 126-type ledger and exact finite accounting.")


if __name__ == "__main__":
    main()
