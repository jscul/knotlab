"""Run the two independently stopped controls without inspecting later candidates."""
from __future__ import annotations

import gzip
import hashlib
import importlib.util
import json
from collections import Counter
from pathlib import Path

FAMILY = Path(__file__).resolve().parent
ROOT = FAMILY.parents[2]
OUT = ROOT / "artifacts" / FAMILY.parent.name / FAMILY.name
EXTRAS = tuple(sorted(set(range(31)) - {3, 6, 22, 24, 28, 30}))


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, FAMILY / path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def store(relative, value):
    target = OUT / relative
    target.parent.mkdir(exist_ok=True, parents=True)
    data = (json.dumps(value, separators=(",", ":"), sort_keys=True)+"\n").encode()
    if target.suffix == ".gz":
        data = gzip.compress(data, compresslevel=6, mtime=0)
    if target.exists():
        if target.read_bytes() != data:
            raise RuntimeError(f"Immutable receipt differs on replay: {target}")
    else:
        tmp = target.with_suffix(target.suffix+".partial")
        tmp.write_bytes(data)
        tmp.replace(target)
    return {"file": str(target.relative_to(ROOT)), "sha256": hashlib.sha256(data).hexdigest()}


def test_one(gates, reader, holder, extra, rank, arm):
    checked = gates.check(holder,extra)
    receipt = gates.issue(checked)
    tag = f"{arm}-{rank:02d}"
    out = {"rank":rank, "holder_in_source":holder, "extra_shared":extra,
           "q":checked["layout"]["q"],"h":checked["layout"]["h"],"gate_passed":checked["passes"],
           "funding_receipt":receipt,"first_failure":checked["first_failure"],"checked_paid_gates":checked["checked_paid_gates"],
           "comparison_performed":False,"qualified":False}
    if not checked["passes"]:
        out["verdict"]="structural_failure" if checked["first_failure"]["phase"]=="source_structure" else "growth_failure"
        return out
    model = checked["layout"]
    detail = reader.score_variant(model)
    out["reading_receipt"] = store(f"cases/{tag}.json.gz",detail)
    out.update(comparison_performed=True,calibration_passes=detail["signed_calibration"]["matches"])
    for k in ("projected_exact","on_switch_16_to_14","restorations_pass","full_state_preserves"):
        out[k]=detail[k]
    out["first_differing_word"]=detail["first_difference"]["word"] if detail["first_difference"] else None
    out["surviving_words"]={phase:{ctx:len(table["available"]) for ctx,table in contexts.items()}
                            for phase,contexts in detail["tables"].items()}
    out["cut_allowed_states_all_preserved"]={k:v["passes"] for k,v in detail["allowed_cut_states_diagnostic"].items()}
    # Restored full states must survive OFF and the two missing words must be excluded ON.
    switch = (out["calibration_passes"] and out["projected_exact"] and out["on_switch_16_to_14"]
              and out["restorations_pass"])
    out["qualified"] = switch and (arm=="holder" or out["full_state_preserves"])
    if out["qualified"]:
        out["verdict"]="registered_switch"
    elif not out["calibration_passes"]:
        out["verdict"]="signed_calibration_failure"
    elif not out["projected_exact"]:
        out["verdict"]="quartet_mismatch"
    elif not out["restorations_pass"]:
        out["verdict"]="restoration_failure"
    else:
        out["verdict"]="full_state_failure"
    return out


def run():
    gates = load("quartet_repairs_funding","funding/reach.py")
    reader = load("quartet_repairs_readings","readings/compare.py")
    assert len(EXTRAS)==25 and 14 in EXTRAS and 30 not in EXTRAS
    holder = test_one(gates,reader,14,None,1,"holder")
    attempts=[]
    for rank,extra in enumerate(EXTRAS,1):
        candidate = test_one(gates,reader,30,extra,rank,"sharing")
        attempts.append(candidate)
        if candidate["qualified"]:
            break
    summary = {"menu":EXTRAS,"tested":len(attempts),"untested":list(EXTRAS[len(attempts):]),
               "verdict_counts":dict(Counter(x["verdict"] for x in attempts)),
               "gate_passes":sum(x["gate_passed"] for x in attempts),
               "quartet_matches":sum(x.get("projected_exact",False) for x in attempts),
               "first_qualified_share":attempts[-1]["extra_shared"] if attempts[-1]["qualified"] else None}
    assert summary["first_qualified_share"] is not None or not summary["untested"]
    r={"actual_terminal_birth":24,"two_independent_stops":True,"holder_swap":holder,
       "single_extra_shared":summary,"single_extra_results":attempts}
    store("result.json",r)
    return r


if __name__=="__main__":
    result=run()
    print(json.dumps({"holder_swap": {k:result["holder_swap"].get(k) for k in
                      ("verdict","gate_passed","projected_exact","full_state_preserves","first_failure")},
                      "single_extra_shared":result["single_extra_shared"]},indent=2))
