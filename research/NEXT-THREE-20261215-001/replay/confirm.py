"""Remove both rival and watch symmetry on selected first-loss tapes."""

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
import json
from math import prod
from pathlib import Path

from firsts import A, B, T, ROOTS, WATCHES, Diagram, checked, native_lost, opening, row, watch_status
from last import pay


def selections(source):
    j = source["J"]["actual_first_loss_representatives"]
    p = source["P"]["actual_first_loss_representatives"]
    chosen = {"J positive": ("J", j[0])}
    for record in p:
        if record["links"]["weak_count"]:
            first = set(record["tape"][0])
            label = "P positive even six" if first <= set(B) else "P positive twelve"
        else:
            label = f"P negative {record['first_loss_count']} losses"
        chosen.setdefault(label, ("P", record))
    return chosen


def literal_check(name, record):
    d = Diagram()
    prefix = opening(d)
    actual = checked(d, prefix, row(9, ROOTS[name]), reverse=True)
    tape = [row(10 + i, pair) for i, pair in enumerate(record["tape"])]
    loss = None
    for r in tape:
        before = actual
        actual = checked(d, before, r, reverse=True)
        loss = native_lost(before[1], actual[1], r)
    assert len(loss) == record["first_loss_count"]
    saved, outcome = [], Counter()
    for rival in combinations(sorted((*T, *A, *B)), 2):
        if rival == ROOTS[name]:
            continue
        alternate = checked(d, prefix, row(9, rival), reverse=True)
        earlier = watch_status(d, alternate, WATCHES[name])
        for payment in tape:
            previous = alternate
            alternate, failure = pay(d, previous, payment, reverse=True)
            if failure:
                outcome[failure] += 1
                break
        else:
            watches = [target for target in loss
                       if watch_status(d, previous, target) == watch_status(d, alternate, target) == "offered"]
            if watches:
                saved.append({"rival": rival, "source_watch": earlier, "saved_watches": watches})
                outcome["saved"] += 1
            else:
                outcome["legal but fails to save"] += 1
    weak = len(saved)
    strong = sum(r["source_watch"] == "offered" for r in saved)
    assert (weak, strong) == (record["links"]["weak_count"], record["links"]["strong_count"])
    assert sum(outcome.values()) == 90
    return {"tape": record["tape"], "actual_lost_watches": loss, "outcomes": outcome,
            "weak_saving_rivals": weak, "strong_saving_rivals": strong, "saved": saved}


def component_prices(source):
    initial = {"J": ((2, set(T)), (16, set((*A[1:], *B[1:], *range(57, 63))))),
               "P": ((6, set(B)), (12, {T[1], *A[1:], *range(57, 63)}))}
    prices = {}
    for name in ROOTS:
        local = defaultdict(Fraction)
        for record in source[name]["actual_first_loss_representatives"]:
            roots = [set(names) for size, names in initial[name]]
            for i, pair in enumerate(record["tape"]):
                which = tuple(j for j, names in enumerate(roots) if set(pair) <= names)
                assert len(which) == 1
                if i == 0:
                    first = which
                assert which == first
                j, = which
                roots[j] = roots[j].difference(pair).union(row(10 + i, pair).fresh)
            local[initial[name][j][0]] += Fraction(record["price_with_multiplicity"])
        for size, _ in initial[name]:
            allocation = prod(Fraction(size + 4 * i, 18 + 4 * i) for i in range(3))
            prices[size] = {"first_loss_local": local[size] / allocation,
                            "exact_contribution_to_whole_18": local[size], "three_service_allocation": allocation}
    assert prices[6]["first_loss_local"] == Fraction(128, 455)
    return prices


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    source = json.loads(Path(__file__).with_name("links.json").read_text())
    choices = list(selections(source).items())
    if args.pilot:
        choices = choices[:1]
    result = {"unquotiented": {kind: literal_check(*choice) for kind, choice in choices},
              "component_prices": component_prices(source)}
    rendered = json.dumps(result, default=str, indent=2) + "\n"
    if args.output:
        args.output.write_text(rendered)
    else:
        print(rendered, end="")


if __name__ == "__main__":
    main()
