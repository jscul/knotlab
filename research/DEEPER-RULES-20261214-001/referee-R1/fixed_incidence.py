"""Replay saved physical payments, then intervene on the two-gadget comparison.

From the repository root, use timeout 1200 taskset -c CORE prlimit
--as=8589934592 .venv/bin/python -B PATH [--pilot]. JSON goes to stdout.
"""

import argparse
import json
import sys
from collections import Counter
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from time import perf_counter

HERE = Path(__file__).resolve().parent
RESULTS = HERE.parent / "results"
RESEARCH = HERE.parents[1]
EARLIER = RESEARCH / "THREE-INPUTS-20261214-001" / "referee-R1"
sys.path.insert(0, str(EARLIER))
from exact_replay import Position, histories
from sample_engine import read_menus


def load(name):
    return json.loads((RESULTS / name).read_bytes())


def base(g, pilot):
    record = load(f"gadgets_base_{g}.json")
    initial = Position()
    issued = [initial.pay(pair, "prelude") for pair in record["prelude"]]
    choices = [issued[i] for i in record["contrib"]]
    private = set().union(*choices)
    for j in range(len(choices)):
        start = 9 + 6 * len(issued) + 12 * j
        private.update(range(start, start + 12))
    states = {}
    for mask, position, moved in histories(initial, choices, "B"):
        if pilot and mask not in (0, 2 ** len(choices) - 1):
            continue
        assert set(moved).isdisjoint(set().union(*record["tape"]))
        for step, pair in enumerate(record["tape"]):
            position.pay(pair, (mask, step))
        states[mask] = position
    return dict(sorted(states.items())), private


def read(menu, pair):
    x, y = pair
    if x not in menu or y not in menu:
        return "spent"
    if menu[x] & (1 << y):
        return "legal"
    return "live apart"


def gate_steps(g):
    return load(f"levels_ref_g{g}_g{g}_{'two_gates' if g == 2 else 'four_levels'}_live0.json")["gates"]


def gate_value(stage, inputs):
    a, b = inputs[:2]
    if stage < len(inputs):
        return inputs[stage]
    q = b and not a
    return q if stage == 3 else q and inputs[2]


def final_census(menus, private, g, pilot):
    if pilot:
        return None
    union = set().union(*menus) - private
    always = set.intersection(*(set(menu) for menu in menus)) - private
    labels = [tuple(int((mask >> (2*j)) & 3 != 3) for j in range(g)) for mask in range(len(menus))]
    missing_ref, hidden, common_reads = [], [], {}
    counts = Counter()
    for x, y in combinations(sorted(union), 2):
        bits = [int(read(menu, (x,y)) == "legal") for menu in menus]
        table = {}
        consistent = True
        for label, bit in zip(labels, bits):
            consistent &= table.setdefault(label, bit) == bit
        counts["pairs_in_union"] += 1
        if not consistent:
            counts["pairs_distinguishing_equal_level_one"] += 1
            if len(hidden) < 3:
                hidden.append([x,y])
        if len(set(bits)) == 2 and (x not in menus[0] or y not in menus[0]):
            counts["variable_pairs_omitted_by_reference_roster"] += 1
            if len(missing_ref) < 3:
                missing_ref.append([x,y])
        if {x,y} <= always and consistent and len(set(bits)) == 2:
            reading = "".join(str(table[t]) for t in sorted(table))
            hit = common_reads.setdefault(reading, {"count":0, "first_pair":[x,y]})
            hit["count"] += 1
    first, other = menus[:2]  # mask 0 versus mask 1, both give all G values 1
    witness = None
    for pair in combinations(sorted(first.keys() & other.keys()), 2):
        if private.intersection(pair) and read(first,pair) != read(other,pair):
            witness = {"pair":pair, "raw_masks":[0,1],
                       "statuses":[read(first,pair),read(other,pair)]}
            break
    return {"counts": counts, "physical_names_in_union": len(union),
            "names_always_live":len(always), "omission_examples":missing_ref,
            "examples_distinguishing_equal_level_one":hidden,
            "variable_readings_on_always_live_pairs":common_reads,
            "control_pair_including_private_names":witness,
            "table_order":"lexicographic (G1,G2[,G3]), 0 before 1"}


def fixed(g, states, private, pilot):
    gates = gate_steps(g)
    stages = [dict() for gate in gates]
    checks = {}
    menus_final = []
    for mask, original in states.items():
        pos = original.copy()
        inputs = [(mask >> (2*j)) & 3 != 3 for j in range(g)]
        a, b = inputs[:2]
        q = b and not a
        for j, gate in enumerate(gates):
            menu = read_menus(pos.knots)
            pair, rival = gate["probe"], gate["rival"]
            status = read(menu, pair)
            passed = status == "legal"
            assert passed == gate_value(j, inputs) == bool(gate["bits"][mask])
            issued = pos.pay(pair if passed else rival, (mask, j))
            assert gate["issued"] == issued[0]
            stages[j][mask] = status
            if g == 3 and j == 4:
                c = inputs[2]
                for other, value in [((328,36), c and q), ((339,36), q and not c),
                                     ((327,328), c and not q), ((327,339), not c and not q)]:
                    result = read(menu, other)
                    assert (result == "legal") == value
                    checks.setdefault(f"after Q {other}", {})[mask] = result
        menu = read_menus(pos.knots)
        menus_final.append(menu)
        if g == 2:
            pairs = [((20,219),q), ((26,219),not a)]
        else:
            r = inputs[2] and q
            pairs = [((36,37), b and not r), ((330,38), not a and not r)]
        for pair, value in pairs:
            status = read(menu, pair)
            assert (status == "legal") == value
            checks.setdefault(f"final {pair}", {})[mask] = status

    def status_row(results):
        chars = {"legal":"+", "live apart":"-", "spent":"."}
        return {"counts":Counter(results.values()),
                "outcomes":"".join(chars[results[mask]] for mask in states)}

    return {"ordered_history_masks":list(states),
            "stages":[dict(probe=gate["probe"], **status_row(row)) for gate, row in zip(gates, stages)],
            "reads":{name:status_row(row) for name, row in checks.items()},
            "final_census_outside_contributions":final_census(menus_final, private, g, pilot)}


def intervention(states, rival, mode):
    probes = [(7,13), (19,21)]
    rivals = [rival, (24,25)]
    output = {}
    for mask, original in states.items():
        pos = original.copy()
        g1, g2 = [((mask >> (2*i)) & 3) != 3 for i in range(2)]
        for j, (probe, other) in enumerate(zip(probes, rivals)):
            menu = read_menus(pos.knots)
            probe_legal = read(menu, probe) == "legal"
            assert probe_legal == (g1, g2)[j], (mode, rival, mask, j)
            assert read(menu, other) == "legal", (mode, rival, mask, j, other)
            follow = mode == "selective" or (j == 1 and mode == "always first rival")
            pos.pay(probe if follow and probe_legal else other, (mode, mask, j))
        menu = read_menus(pos.knots)
        outcomes = tuple(read(menu, pair) for pair in [(20,219),(26,219)])
        assert "spent" not in outcomes
        label = f"{int(g1)}{int(g2)}"
        assert output.setdefault(label,outcomes) == outcomes
    return {"mode":mode, "first_rival":rival, "reads_by_G1G2":output}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    started = perf_counter()
    report = {"status_symbols":"+ legal, - both live but cannot meet, . one or both already paid",
              "history_mask":"bit j of mask is 1 for B at contribution j (starting at j=0)",
              "pilot":args.pilot}
    for g in (2,3):
        states, private = base(g,args.pilot)
        report[f"g{g}"] = fixed(g,states,private,args.pilot)
        if g == 2:
            report["intervention_reads_in_order"] = [[20,219],[26,219]]
            report["interventions"] = [intervention(states, pair, mode) for pair,mode in [
                ((22,23),"selective"), ((124,125),"selective"),
                ((22,23),"always first rival"), ((22,23),"always both rivals")]]
    report["elapsed_seconds"] = round(perf_counter()-started,3)
    sources = [Path(__file__), EARLIER / "exact_replay.py",
               RESEARCH / "SELF-ORGANIZE-20261214-001/referee-R1/sample_engine.py",
               *(RESULTS / f"gadgets_base_{g}.json" for g in (2,3)),
               *(RESULTS / f"levels_ref_{key}_live0.json" for key in ("g2_g2_two_gates","g3_g3_four_levels"))]
    report["sources_sha256"] = {str(p.relative_to(RESEARCH)):sha256(p.read_bytes()).hexdigest() for p in sources}
    print(json.dumps(report,indent=2))


if __name__ == "__main__":
    main()
