"""Count every way one output name can actually pay an older partner next."""

import argparse
from collections import defaultdict
from fractions import Fraction
import json
from pathlib import Path

from transfer import Cut, HERE, apply_pairs, origin, seed_part, six


def watch(cut, paid, alternative):
    common = sorted(cut.available & paid.available & alternative.available)
    def where(state):
        return {x: i for i, part in enumerate(state.parts) for x in part.names}
    before, after, rival = map(where, (cut, paid, alternative))
    seen = {}
    for x in common:
        group = (before[x], rival[x])
        if group in seen and after[x] != after[seen[group]]:
            return (seen[group], x)
        seen[group] = x
    return None


def count(cut, earlier_reserve):
    receipt = six(cut.n)
    old = sorted(cut.available - set(receipt))
    bins = defaultdict(list)
    for z in old:
        bins[origin(z), z == earlier_reserve].append(z)
    totals = {"uses_new_with_older": Fraction(), "also_loses": Fraction(),
              "sibling_preserves_all": Fraction(), "older_slot_three_preserves_all": Fraction()}
    rows = []
    for names in bins.values():
        z = names[0]
        group = [v for v in old if origin(v) == origin(z) and v != z]
        pair = (receipt[0], z)
        price = cut.offer(pair)
        if not price:
            continue
        mass = 6 * len(names) * price
        totals["uses_new_with_older"] += mass
        child = cut.pay(pair)
        if not child.route[-1]["separates_old_meeting"]:
            continue
        totals["also_loses"] += mass
        row = {"actual": pair, "concrete_pairs": 6 * len(names), "full_mass": str(mass)}
        candidates = {"sibling_preserves_all": group[0] if group else None,
                      "older_slot_three_preserves_all": earlier_reserve}
        for kind, other in candidates.items():
            if other is None or other == z:
                row[kind] = {"reason": "no distinct payer"}
                continue
            alternative = cut.pay((other, z))
            if alternative is None:
                row[kind] = {"reason": "refused", "substitute": other}
            elif alternative.route[-1]["separates_old_meeting"]:
                row[kind] = {"reason": "also separates", "substitute": other}
            else:
                totals[kind] += mass
                example = watch(cut, child, alternative)
                assert example
                row[kind] = {"reason": "preserves every old offer on surviving names",
                             "substitute": other, "watched": example}
        rows.append(row)
    return {"probabilities_from_this_cut": {e: str(q) for e, q in totals.items()},
            "rows_separating_an_old_meeting": rows, "this_cut_from_seed": str(cut.chance)}


def linked(cut):
    result = []
    for z, w in ((321, (316, 327)), (327, (316, 321))):
        before = bool(cut.offer(w))
        row = {"partner": z, "watch": w, "watch_before": before}
        for payer in (339, z + 1, 335):
            child = cut.pay((payer, z))
            row[str(payer)] = None if child is None else {
                "watch_after": bool(child.offer(w)),
                "old_loss": child.route[-1]["separates_old_meeting"],
                "price": child.route[-1]["pair_price"]}
        result.append(row)
    return result


def change_first(through_gate):
    ready = apply_pairs(Cut((seed_part(),), 0, (), Fraction(1)), through_gate[:-1])
    watched = (316, 327)
    cases = []
    for pair in ((321, 322), (325, 326)):
        prefix = ready.pay(pair)
        middle = prefix.pay((333, 315))
        assert middle
        row = {"first_rival": pair, "first_price": str(prefix.chance / ready.chance),
               "middle_price": str(middle.chance / prefix.chance),
               "watch_before_last": bool(middle.offer(watched))}
        if {339, 321} <= middle.available:
            after = middle.pay((339, 321))
            row["last"] = None if after is None else {
                "watch_after": bool(after.offer(watched)),
                "price": str(after.chance / middle.chance)}
        else:
            row["last"] = {"missing_input": 321}
        cases.append(row)
    return cases


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    base = json.loads((HERE / "results.json").read_text())
    results = {}
    for mode in (("original",) if args.pilot else base):
        results[mode] = {}
        for row in base[mode][:1] if args.pilot else base[mode]:
            histories = [tuple(r["pair"]) for r in row["all_payments_through_gate"]]
            gate = apply_pairs(Cut((seed_part(),), 0, (), Fraction(1)), histories)
            reserve = six(gate.n)[2]
            cases = {}
            for kind in ("actual_use", "same_payer_rival"):
                child = gate.pay(tuple(row[kind]["pair"]))
                cases[kind] = count(child, reserve) if child else {"refused": True}
                if mode == "whole" and child:
                    cases[kind]["matched_third_payments"] = linked(child)
            if mode == "whole":
                cases["changed_first_payment"] = change_first(histories)
            results[mode][row["setting"]] = cases
    data = json.dumps(results, indent=2) + "\n"
    if args.output:
        args.output.write_text(data)
    else:
        print(data, end="")


if __name__ == "__main__":
    main()
