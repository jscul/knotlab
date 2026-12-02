"""Check every saved height-three order outside the discarded directory."""

import argparse
import json
from resource import RUSAGE_SELF, getrusage
from time import perf_counter
from types import SimpleNamespace

from prefix_replay import OUT, load, replay, template_certificate


def ordered_rows(node, location=()):
    if isinstance(node, dict):
        if node.get("order"):
            yield location, node
        for key, child in node.items():
            if isinstance(child, (list, dict)) and key != "order":
                yield from ordered_rows(child, (*location, key))
    elif isinstance(node, list):
        for index, child in enumerate(node):
            if isinstance(child, (list, dict)):
                yield from ordered_rows(child, (*location, index))


def saved_orders():
    for path in sorted(OUT.glob("*.json")):
        if path.stem.startswith("relabel_h2_"):
            continue
        document = load(path)
        for location, row in ordered_rows(document):
            label = path.stem
            if location:
                context = document[location[0]]["pool"] if isinstance(document, list) else document.get("pool", "upper")
                label = f"{label}, {context} pool, {row['mode']} search, seed {row['seed']}"
            yield label, path, location, row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parsed = parser.parse_args()
    start = perf_counter()
    certificate = template_certificate()
    inventory = list(saved_orders())
    orders = [tuple(row["order"]) for _, _, _, row in inventory]
    endpoints = {frozenset(order) for order in orders}
    inventory_counts = {
        "saved histories": len(orders),
        "distinct orders": len(set(orders)),
        "distinct endpoints": len(endpoints),
        "prefixes across saved histories": sum(map(len, orders)),
    }
    assert (len(orders), len(endpoints), sum(map(len, orders))) == (75, 71, 15886)
    if parsed.pilot:
        inventory = [case for case in inventory if case[0] == "lean_35, upper pool, joint search, seed 0"]
        assert len(inventory) == 1
    exact_args = SimpleNamespace(pilot=False, registered=False, literal_all=False, literal_span=None)
    results = []
    for label, path, location, row in inventory:
        counts = replay(label, path, row, None, exact_args)
        results.append({**counts, "archive location": location})
    totals = {
        "founders checked": len(results),
        "prefixes checked": sum(r["prefixes checked"] for r in results),
        "prefixes passing the exact gate": sum(r["prefixes passing the exact gate"] for r in results),
        "births checked": sum(r["births after the founder"] for r in results),
        "illegal births": sum(len(r["illegal births by prefix and reason"]) for r in results),
        "exact SAT queries": sum(r["exact SAT queries"] for r in results),
    }
    print(json.dumps({
        "pilot": parsed.pilot,
        "inventory": inventory_counts,
        "replay": totals,
        "template projection certificate": certificate,
        "cases": results,
        "run seconds": round(perf_counter() - start, 4),
        "peak rss KiB": getrusage(RUSAGE_SELF).ru_maxrss,
    }, indent=2))


if __name__ == "__main__":
    main()
