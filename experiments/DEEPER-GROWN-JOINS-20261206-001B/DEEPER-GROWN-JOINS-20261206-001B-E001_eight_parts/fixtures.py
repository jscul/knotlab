"""Closed-source import and an independent local truth-table calibration."""

import gzip
from itertools import product
import json
from pathlib import Path
from time import perf_counter

from deep_menu import FLIP, event, load_parent, meld, overlaps
from deep_checks import certify_parent


ROOT = Path(__file__).resolve().parents[3]
J = ROOT / "artifacts/GROWN-RECURSION-20261205-001J/GROWN-RECURSION-20261205-001J-E001_unselected/donors/group-0.json"
A = ROOT / "artifacts/DEEPER-GROWN-JOINS-20261206-001A/DEEPER-GROWN-JOINS-20261206-001A-E001_grown_output/copy-reference.json.gz"
C = ROOT / "artifacts/DEEPER-GROWN-JOINS-20261206-001C/DEEPER-GROWN-JOINS-20261206-001C-E001_grown_before_close/source.json.gz"
BINARY = (0, 1)


def close_record(path):
    return json.loads(gzip.decompress(path.read_bytes()))


def original_lower():
    return tuple(map(tuple, json.loads(J.read_bytes())["base"]))


def historical_parents(base, a=A, c=C):
    certified = []
    prior = close_record(a)
    for row in prior["evidence"]["rows"]:
        winner = row["winner"]
        if not winner or winner["status"] != "qualified":
            continue
        source = winner["portable"]
        if tuple(map(tuple, source["original_lower"])) != base:
            continue
        physical = []
        for offer in source["chronological_offers"]:
            role = tuple(offer["role"]) if type(offer["role"]) is list else offer["role"]
            physical.append(event(physical, offer["held_pair"], offer["third"], offer["fresh"], role))
        causes = tuple({"index": i, "knot": law} for i, law in source["separate_original_causes"])
        public = sorted({v for axes in source["source_readouts"] for v in axes[:2]})
        certified.append(load_parent(base, {"label": row["parent"], "family": "A", "events": physical,
                                           "axes": source["axes"], "lost": (source["lost_word"], source["lost_word"].translate(FLIP)),
                                           "output": source["output"], "public": public, "causes": causes, "mark": len(physical),
                                           "earlier_marks": tuple(age for _, age, _ in source["source_and_enclosing_closings"]),
                                           "source_reference": str(a.relative_to(ROOT))}))
    for row in close_record(c)["cases"]:
        if not row["passes"]:
            continue
        if any(base[i] != tuple(law) for i, law in zip(row["lower_cuts"], row["lower_rows"], strict=True)):
            continue
        events = []
        for i, (pair, third, fresh) in enumerate(row["steps"], 1):
            role = ((i - 1) // 4, (i - 1) % 4) if i <= 8 else "introduced_C_output" if i == 9 else "hold_C_output"
            events.append(event(events, pair, third, fresh, role))
        causes = tuple({"index": i, "knot": law} for i, law in zip(row["lower_cuts"], row["lower_rows"], strict=True))
        certified.append(load_parent(base, {"label": "archived C on J", "family": "C", "events": events,
                                           "axes": row["axes"], "output": row["output"], "lost": row["relation"]["lost"],
                                           "public": row["axes"][:3], "causes": causes, "mark": 10, "earlier_marks": (4, 8),
                                           "source_reference": str(c.relative_to(ROOT))}))
    return tuple(certified)


def mixed(*bits):
    return len(set(bits)) > 1


def truth_table():
    # Treat each child's output set as an arbitrary nonempty binary set.
    # For the left child, the helper can always be chosen opposite the left output
    # at a fixed original, and must be opposite if that output is already forced.
    possibilities = ({0}, {1}, {0, 1})
    checks = 0
    for left, right in product(possibilities, repeat=2):
        optional = tuple(product(BINARY, sorted(left)))
        opposites = {(1 - o, o) for o in left}
        extra = [pair for pair in optional if pair not in opposites] if len(left) == 2 else []
        for bits in product(BINARY, repeat=len(extra)):
            joint = opposites | {row for flag, row in zip(bits, extra, strict=True) if flag}
            found_pre, found_after = set(), set()
            for (helper, output), second, z in product(joint, right, BINARY):
                if mixed(helper, output, z):
                    found_pre.add(z)
                    if mixed(output, second, z):
                        found_after.add(z)
            assert found_pre == {0, 1}
            assert found_after == {1 - value for value in left | right}
            checks += 1
    return checks


if __name__ == "__main__":
    started = perf_counter()
    base = original_lower()
    parents = historical_parents(base)
    output = {"local_fresh_transfer_rows": truth_table(), "archived_pair": overlaps(*parents), "archived_source_calibration": []}
    for order in ((0, 1), (1, 0)):
        relabeled, maps = meld(parents, order)
        fresh = tuple(e["third"] for e in relabeled if e["fresh"])
        assert fresh == tuple(range(27, 27 + len(fresh)))
        assert len({m["output"] for m in maps}) == 2
    output["verified_serial_label_transports"] = 2
    for parent in parents:
        result = certify_parent(base, parent)
        output["archived_source_calibration"].append({"family": parent.family, "passed": result["passes"],
                                                      "stage": result.get("stage"), "axes": parent.axes, "losses": parent.lost})
    output["seconds"] = perf_counter() - started
    print(json.dumps(output, indent=2))
