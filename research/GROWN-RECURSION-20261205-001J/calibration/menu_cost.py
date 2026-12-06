"""Time prescribed old formation stages and count already impossible old menus."""

import argparse
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
from time import perf_counter

import literal_layers as old


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = HERE.parent.name
source_path = ROOT / "experiments" / TICKET / (TICKET + "-E001_unselected") / "source.py"
spec = spec_from_file_location("archived_source_cost",source_path)
producer = module_from_spec(spec)
spec.loader.exec_module(producer)


def closed_groups():
    result = []
    for group in range(8):
        filename = f"group-{group}.json"
        origin = old.archived(old.P / "sources" / (filename+".gz"))
        stop = "intermediate" if origin["K"] else "repeat"
        tape = old.archived(old.P / stop / filename)
        m = origin["M"]["birth"]
        width_at_m = 1 + max(map(max,tape["births"][:m]))
        first_holder = next((age for age,law in enumerate(tape["births"],1)
                             if age > m and max(law) >= width_at_m), m+64)
        failures = origin["ancestral_chronology"]["first_failure"]
        upper = min([m+64] + [v["birth"] for k,v in failures.items() if k in ("keep_M_K","omit_M","omit_J")]
                    + [v["birth"] for k,v in origin["first_Q_closures"].items() if k in ("omit_D","omit_J")])
        result.append({"group":group,"M":m,"first_post_M_holder":first_holder,"end_exclusive":upper,
                       "possibly_nonempty_stages":max(0,upper-first_holder)})
    assert sum(v["possibly_nonempty_stages"] for v in result) == 181
    return result


def time_fixed_offsets(group):
    filename = f"group-{group}.json"
    donor, tape = [old.archived(old.P / part / filename) for part in ("donors","repeat")]
    source = producer.Source(donor["base"],historical_actual_only=True)
    stage, samples = source.stage, []
    for event in tape["accepted_events"]:
        if source.M and source.age-source.M["birth"] in (8,16,24,32,40,48,56,63):
            start = perf_counter()
            menu = source.menu()
            samples.append({"age":source.age,"spellings":menu["qualified_spellings"],
                            "gate_certificates":menu["counts"]["gate_certificates"],
                            "seconds":round(perf_counter()-start,3)})
        knot = tuple(event["knot"])
        stage += (knot,)
        source.observe(event["birth"],knot,stage,offer=event)
    assert source.R is None
    return samples


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--time",action="store_true",help="Also replay the actual menus at eight offsets on two closed layers.")
    args = parser.parse_args()
    report = {"seal":old.SEAL,"old_layers":closed_groups()}
    if args.time:
        report["samples"] = {group:time_fixed_offsets(group) for group in (4,7)}
    print(json.dumps(report,indent=2))
