"""Count the finite fixed-start choices of the old 24-birth parent."""

from collections import defaultdict
import json
from math import prod
import sys

from pysat.solvers import Minisat22

from survival import HERE, INITIAL, OLD_DESIGN, ORIGINAL_MASK, PREVIOUS, STARTING, fixed_parent_obstruction, old_archive

sys.path.insert(0, str(PREVIOUS))
from gate_census import clauses, held, mask, obeys, require, solver_state, word
from paid import PaidAudit
from readings import OLD_LOST, Q, axes_catalogue
sys.path.pop(0)


def input_products(stage, funded):
    grown = (27, 28, 29, 30)
    untouched = []
    ports = defaultdict(list)
    for law in stage:
        grown_in_knot = set(law) - STARTING
        require(len(grown_in_knot) <= 1, "A parent law relates two grown distinctions at fixed starting values")
        if not grown_in_knot:
            untouched.append(law)
        else:
            g, = grown_in_knot
            ports[g].append(tuple(v for v in law if v != g))
    parent = tuple(map(mask, stage))
    old_checks = tuple(map(mask, untouched))
    stages = []
    controls = {name: tuple(map(mask, funded.controls[name])) for name in ("intact_on", "cut13_on")}
    with Minisat22(bootstrap_with=clauses(stage)) as sat:
        while sat.solve():
            full = solver_state(sat)
            require(obeys(full, parent), "A projected input claims a bad full parent state")
            initial = full & ORIGINAL_MASK
            require(obeys(initial, old_checks), "A projected input violates a wholly original knot")
            bounds = {}
            for h in grown:
                options = {0, 1}
                for a, b in ports[h]:
                    values = ((initial >> a) & 1, (initial >> b) & 1)
                    if values[0] == values[1]:
                        options.intersection_update((1 - values[0],))
                require(options and (full >> h & 1) in options, "A realized start disagrees with its independently derived holder product")
                bounds[h] = options
            stages.append((initial, bounds))
            sat.add_clause([-lit for lit in held(INITIAL, word(initial, INITIAL))])
    require(len({i for i, _ in stages}) == len(stages), "The original-input enumeration repeats a complete starting word")

    outcome = []
    for i, axes in enumerate(axes_catalogue()):
        slot = i % 4
        holder = axes[slot]
        retained = tuple(v for q, v in enumerate(axes) if q != slot)
        rows = {}
        for old_missing in OLD_LOST:
            retained_word = old_missing[:slot] + old_missing[slot + 1:]
            count = 0
            both = 0
            rejected = {"intact_on": 0, "cut13_on": 0}
            witnesses = {}
            for initial, options in stages:
                fixed = dict(zip(retained, map(int, retained_word), strict=True))
                if not all((initial >> v & 1) == bit if v in STARTING else bit in options[v] for v, bit in fixed.items()):
                    continue
                count += 1
                both += options[holder] == {0, 1}
                sample = initial | sum(1 << h for h, values in options.items() if fixed.get(h, min(values)))
                require(obeys(sample, parent) and word(sample, retained) == retained_word,
                        "A constructed member of the initial product falls outside the retained population")
                signs = {old[-1]: st for old, st in funded.holder_profile.items() if old[:-1] == word(sample, (3, 6, 22))}
                named_ports = word(sample, (5, 24))
                allowed = {bit: st for bit, st in signs.items() if len(set(named_ports + bit)) > 1}
                if allowed:
                    body = funded.full_extension(sample, funded.controls["intact_on"], True)
                    require(body["extends"] and obeys(int(body["complete_without_reference_hex"], 16), controls["cut13_on"]),
                            "The literal extension does not transfer to both earlier ON contexts")
                else:
                    for k in rejected:
                        rejected[k] += 1
                        witnesses.setdefault(k, funded.full_extension(sample, funded.controls[k], True))
            rows[old_missing] = {"retained_word": retained_word, "possible_start_count": count, "both_holder_values_start_count": both,
                                 "unextendible_initial_inputs_in_paid_on": rejected, "first_unextendible_complete_models": witnesses}
        require(len({n["possible_start_count"] for n in rows.values()}) == len({n["both_holder_values_start_count"] for n in rows.values()}) == 1
                and rows[OLD_LOST[0]]["unextendible_initial_inputs_in_paid_on"] == rows[OLD_LOST[1]]["unextendible_initial_inputs_in_paid_on"],
                "The finite initial products or paid scope do not complement")
        outcome.append({"axes": axes, "slot": slot, "holder": holder, "retained": retained, "by_old_excluded_word": rows,
                        "passes_both_necessary_conditions": all(r["both_holder_values_start_count"]
                                                                and not any(r["unextendible_initial_inputs_in_paid_on"].values())
                                                                for r in rows.values())})
    return {"complete_initial_inputs": len(stages), "product_count_of_complete_parent_states": sum(
                prod(len(possible) for possible in options.values()) for _, options in stages),
            "all_parent_laws_share_at_most_one_grown_distinction": True, "rows": outcome}


def replay_parent():
    base, births, actual, _, _ = old_archive(OLD_DESIGN)
    stage = actual["A"]
    funded = PaidAudit(base, births)
    data = input_products(stage, funded)
    twins = fixed_parent_obstruction(stage)
    for product_row, twin in zip(data["rows"], twins, strict=True):
        require(product_row["axes"] == twin["axes"] and twin["can_vary_holder_at_fixed_original_input"]
                == bool(product_row["by_old_excluded_word"]["0001"]["both_holder_values_start_count"]),
                "Projected original counts and exact paired queries disagree")
    return {"scope": "The original 24-birth parent, with no added offer", "independent_product_census": data,
            "restricted_parent_twin_certificates": twins}


if __name__ == "__main__":
    result = replay_parent()
    (HERE/"fixed_parent.json").write_text(json.dumps(result, indent=2) + "\n")
    product = result["independent_product_census"]
    print(json.dumps({"complete_initial_inputs": product["complete_initial_inputs"],
                      "complete_parent_states": product["product_count_of_complete_parent_states"],
                      "axes_summary": [dict(axes=x["axes"], **{k: v for k, v in x["by_old_excluded_word"]["0001"].items()
                                                              if not k.startswith("first_")}) for x in product["rows"]]}, indent=2))
