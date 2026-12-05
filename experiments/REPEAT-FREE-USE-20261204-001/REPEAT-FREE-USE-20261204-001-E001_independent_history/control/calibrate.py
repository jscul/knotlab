"""Check the parameterized comparison on the issued 446 fresh-sponsor data only."""
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from time import perf_counter

import compare as new

OLD = next((new.ROOT / "experiments/FRESH-SPONSOR-446-20261204-001").glob("*/control/compare.py"))
SPEC = spec_from_file_location("archived_fresh_sponsor_446", OLD)
archived = module_from_spec(SPEC)
SPEC.loader.exec_module(archived)


class ThreeStartingKnots(new.Case):
    """The registered old raw intervention retained 3 laws; its reference kept all 33."""
    full_source = None

    @property
    def reference(self):
        return self.full_source


def run():
    data = archived.inputs()
    ThreeStartingKnots.full_source = tuple(data["reference"])
    case = ThreeStartingKnots(tuple(data["lower"]), tuple(data["births"]), 397, 157, archived.old.S,
                              archived.old.TARGETS, (75, 157))
    expected_file = next((new.ROOT / "artifacts/FRESH-SPONSOR-446-20261204-001").glob("*/control/comparison.json"))
    expected = new.previous.load(expected_file, "6115a859d684ffd6374490be945eaa507fca025eb3b06e8c545d59bf298786d4")
    core = new.previous.load(archived.old.SEALED / "cores/core-397-ascending.json", archived.CORE_SHA)
    stage = case.raw_pre + tuple(map(tuple, core["private_laws"]))
    assert case.partners() == (75, 156) and new.old_companions(case)[0] == 104
    h, ledger = new.paid_chain(case, stage, core["q"], 104)
    assert h == 228 and [z["law"] for z in ledger] == [(75,104,228), (75,227,228), (75,156,227)]
    assert new.native.whole_gate(list(stage))["passes"]
    accepted, gates, proof = new.staged_gates(case.base, stage, ledger)
    assert accepted and [g["laws"] for g in gates] == [479, 480, 481]
    assert proof["all_prefixes"]["prefixes_certified"] == 478
    for tag, count in (("before", 2), ("after", 3)):
        probe = stage + tuple(row["law"] for row in ledger[:count])
        table = new.project_signed(case, probe, core["q"])
        assert table["reference"] == [r["reference_75_156_with_q_h_157_free"] for r in expected[tag]]
        assert table["physical"] == [r["private_227_75_156"] for r in expected[tag]]
        assert table["unrestricted_physical"] == expected["private_unrestricted"][tag]
        assert new.is_expected(case, table, count == 3)
    inputs = [(None, [w for w, _ in case.anchors].index(target), m, ref)
              for _, target, _, m, ref in archived.examples()]
    complete = new.same_states(case, core, h, ledger, inputs)
    # The match entry point consumes cores before JSON serialization. Exercise
    # those integer sign keys as well as the archived JSON strings.
    in_memory = {**core, "standalone_checks": [
        {**row, "states_by_sign_hex": {int(k): val for k, val in row["states_by_sign_hex"].items()}}
        for row in core["standalone_checks"]]}
    assert new.same_states(case, in_memory, h, ledger, inputs) == complete
    assert len(complete) == 6
    for now, old in zip(complete, expected["complete_examples"], strict=True):
        assert now["raw_hex"] == old["full_raw_hex"] and now["reference_hex"] == old["full_reference_hex"]
        assert now["private_extension_hex"] == old["constructed_pre_join_extension"] and not now["post_with_q_h_free"]
    return {"prior_receipt_sha256": sha256(expected_file.read_bytes()).hexdigest(), "complete_examples": len(complete),
            "name_count": gates[-1]["names"], "admitted_offers": len(gates), "signed_tables_match": True,
            "identical_full_state_extensions": True, "inspected_new_history": False}


if __name__ == "__main__":
    start = perf_counter()
    receipt = run()
    new.previous.save(new.OUT / "calibration.json", receipt)
    print(receipt, "seconds", round(perf_counter() - start, 6))
