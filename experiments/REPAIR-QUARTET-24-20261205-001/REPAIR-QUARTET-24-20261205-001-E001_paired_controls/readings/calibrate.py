"""Replay the sealed B356 control through the new exact comparison."""
import importlib.util
import json
from hashlib import sha256
from pathlib import Path
from time import perf_counter

import compare


HERE = Path(__file__).resolve().parent
FUNDING = HERE.parent / "funding/reach.py"


def reference(path):
    return {"path": str(path.relative_to(compare.ROOT)), "sha256": sha256(path.read_bytes()).hexdigest()}


def run():
    spec = importlib.util.spec_from_file_location("repair_quartet_archived_layout", FUNDING)
    funding = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(funding)
    layout = funding.layout(30, None)
    archived = json.loads(compare.PRIOR.OUT.read_bytes())
    read = compare.score_variant(layout)
    available = {phase: {name: row["available"] for name, row in arms.items()}
                 for phase, arms in read["tables"].items()}
    compare.require(available == archived["available_by_constructive_extension"]
                    and read["direct_quartet_decisions"] == 224
                    and read["first_difference"]["word"] == archived["first_differing_word"] == "0001",
                    "The earlier unpinned comparison did not reproduce")
    compare.require(read["signed_calibration"]["matches"] and read["full_state_preserves"]
                    and not read["projected_exact"] and not read["on_switch_16_to_14"]
                    and not read["restorations_pass"], "The archived comparison changed its source verdict")
    for context in read["restorations"].values():
        for test in context.values():
            compare.require(test["off_preserves_each_restored_state"]["passes"]
                            and not test["on_excludes_each_restored_state"]["passes"],
                            "An earlier actual cut no longer reproduces the expected off/on result")
    escaped = read["restorations"]["intact"]["0001"]["on_excludes_each_restored_state"]["first_mismatch"]
    state = escaped["private_extension"]
    physical30 = int(state["actual_state_hex"], 16) >> 30 & 1
    copied = int(state["private_state_hex"], 16) >> read["q"] & 1
    compare.require((physical30, copied) == (1, 0), "The archive no longer demonstrates independent holders")
    return {
        "archive": reference(compare.PRIOR.OUT), "producer": reference(HERE / "compare.py"),
        "layout_source": reference(FUNDING), "holder": read["holder"], "extra_shared": read["extra_shared"],
        "shared": read["shared"], "interface": read["interface"], "quartet_order": read["order"],
        "reproduced_direct_quartet_decisions": read["direct_quartet_decisions"],
        "available_words_per_phase": {phase: {name: len(words) for name, words in rows.items()}
                                      for phase, rows in available.items()},
        "first_difference": read["first_difference"]["word"],
        "first_difference_comparisons": read["first_difference"]["differences"],
        "signed_calibration_matches": read["signed_calibration"]["matches"],
        "full_state_preserves": read["full_state_preserves"], "restorations_pass": read["restorations_pass"],
        "independent_holder_counterexample": {"physical_30": physical30, "private_holder": copied, **state},
        "repair_candidates_scored": 0,
    }


if __name__ == "__main__":
    start = perf_counter()
    receipt = compare.store(compare.OUTPUT / "archived_calibration.json", run())
    print(json.dumps({"receipt": receipt, "elapsed_seconds": round(perf_counter() - start, 6)}))
