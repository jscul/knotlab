"""For each saved gate, change only the immediately preceding payment.

The alternative always pays the recorded, universally legal rival. Both
histories issue the same six names, including when the query uses a new one.
Runs the supplied schedules without selecting any gates.
"""

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter

from fixed_incidence import RESULTS, base, load, read, read_menus


def compare(actual, alternative, pair, newest, preceding_gate_paid):
    changed = Counter()
    for observed, control, paid in zip(actual, alternative, preceding_gate_paid):
        a = read(observed,pair)
        b = read(control,pair)
        if paid and a == "legal":
            changed["legal_after_actual_gate"] += 1
        if (a == "legal") != (b == "legal"):
            assert paid
            changed["histories_changed"] += 1
            if a == "legal":
                changed["permitted_only_after_gate"] += 1
            if "spent" not in (a,b):
                changed["changed_with_both_names_unpaid"] += 1
    return {"pair":pair, "uses_name_from_preceding_payment":any(name in newest for name in pair),
            "histories_changed":changed["histories_changed"],
            "legal_after_actual_gate":changed["legal_after_actual_gate"],
            "permitted_only_after_gate":changed["permitted_only_after_gate"],
            "changed_with_both_names_unpaid":changed["changed_with_both_names_unpaid"]}


def replay(row, starting, baseline):
    positions = list(starting.values())
    menus = baseline
    alternate = []
    newest = ()
    preceding_flags = []
    changes = []
    for index, gate in enumerate(row["gates"]):
        pair = gate["probe"]
        rival = gate["rival"]
        if index >= 3:
            changes.append(compare(menus,alternate,pair,newest,preceding_flags))
        flags = [read(menu,pair) == "legal" for menu in menus]
        if index < 3:
            assert flags == [((mask >> (2*index)) & 3) != 3 for mask in starting]
        else:
            assert sum(flags) == row["record"][index-3]["legal_in"]
        next_positions, next_menus, alternate = [], [], []
        if index == len(row["gates"])-1:
            break
        newest = tuple(range(gate["issued"],gate["issued"]+6))
        for pos,menu,passed in zip(positions,menus,flags):
            assert read(menu,rival) == "legal"
            control = pos.copy()
            control_six = control.pay(rival,("always rival",index))
            assert control_six == newest
            control_menu = read_menus(control.knots)
            alternate.append(control_menu)
            if passed:
                new = pos.copy()
                actual_six = new.pay(pair,("selective",index))
                assert actual_six == newest
                next_menus.append(read_menus(new.knots))
                next_positions.append(new)
            else:
                next_menus.append(control_menu)
                next_positions.append(control)
        positions, menus = next_positions, next_menus
        preceding_flags = flags
    assert len(changes) == row["levels_built"]
    return {"seed":row["seed"],"levels":len(changes),"reads":changes}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot",action="store_true")
    args = parser.parse_args()
    start = perf_counter()
    states,_ = base(3,False)
    baseline = [read_menus(pos.knots) for pos in states.values()]
    output = {}
    sources = {}
    for rule,require_unpaid,panel in [("inside",False,"101_121_8"),("any",False,"101_121_8"),
                                     ("inside",True,"101_121_8"),("inside",False,"1_9_6"),
                                     ("any",False,"1_6_6")]:
        filename = f"auto_ref_{rule}_live{int(require_unpaid)}_{panel}.json"
        rows = load(filename)
        sources[filename] = sha256((RESULTS / filename).read_bytes()).hexdigest()
        if args.pilot:
            rows = rows[:1]
        runs = [replay(row,states,baseline) for row in rows]
        reads = [record for run in runs for record in run["reads"]]
        full = [run for run in runs if run["levels"] == 8]
        key = rule + ("_always_unpaid" if require_unpaid else "")
        if not panel.startswith("101"):
            key += "_six_level_cap"
        output[key] = {
            "runs":runs, "additional_reads":len(reads),
            "reads_changed_by_previous_payment":sum(x["histories_changed"] > 0 for x in reads),
            "changed_with_both_names_unpaid":sum(x["changed_with_both_names_unpaid"] > 0 for x in reads),
            "reads_using_previous_six":sum(x["uses_name_from_preceding_payment"] for x in reads),
            "eight_level_seeds":len(full),
            "eight_levels_with_all_eight_changed":sum(
                all(x["histories_changed"] for x in run["reads"]) for run in full)}
    all_runs = [run for panel in output.values() for run in panel["runs"]]
    reads = [readout for run in all_runs for readout in run["reads"]]
    fresh = [readout for readout in reads if readout["uses_name_from_preceding_payment"]]
    def accepts_gate_product(readout):
        return readout["uses_name_from_preceding_payment"] and readout["legal_after_actual_gate"] > 0
    output["all_panels"] = {
        "runs": len(all_runs), "further_readings":len(reads), "using_preceding_six":len(fresh),
        "legal_on_a_history_where_preceding_gate_issued_the_name":sum(map(accepts_gate_product, fresh)),
        "legal_there_and_refused_under_rival":sum(row["permitted_only_after_gate"] > 0 for row in fresh),
        "consecutive_links_accepting_an_actual_gate_product":sum(
            accepts_gate_product(a) and accepts_gate_product(b)
            for run in all_runs for a,b in zip(run["reads"],run["reads"][1:]))}
    sources["preceding_payment.py"] = sha256(Path(__file__).read_bytes()).hexdigest()
    output["sources_sha256"] = sources
    output["elapsed_seconds"] = perf_counter()-start
    print(json.dumps(output,indent=2))


if __name__ == "__main__":
    main()
