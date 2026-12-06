"""Compare paid-event counts on different histories of the same physical receiver."""

from collections import Counter
from itertools import permutations
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "referee"))
from mark import transitions


def hashable(value):
    return tuple(value) if isinstance(value, list) else value


def pulse_counts(writes):
    """The broad registered event and its narrower paid-as-old-third control."""
    broad = strict = 0
    for fresh, old in zip(writes, writes[1:]):
        if fresh["kind"] != "fresh" or old["kind"] != "old":
            continue
        a = {hashable(v) for v in fresh["row"]}
        b = {hashable(v) for v in old["row"]}
        newborn = hashable(fresh["third_position"])
        if newborn in b and len(a & b) == 2:
            broad += 1
            strict += newborn == hashable(old["third_position"])
    return broad, strict


def realizations(sequence):
    present = ("ABC",)
    traces = [()]
    for row in sequence:
        choices = transitions(present, row)
        names = set("".join(present))
        steps = []
        for payer in choices:
            third, = set(row) - set(payer)
            steps.append(dict(row=row, kind="old" if third in names else "fresh", third_position=third, payer=payer))
        if not steps:
            return
        traces = [(*trace, step) for trace in traces for step in steps]
        present = tuple(sorted((*present, row)))
    yield from traces


def small(extra):
    results = Counter()
    examples = {}
    for order in permutations(extra):
        first_core = "ACD" if order.index("ACD") < order.index("BCE") else "BCE"
        for trace in realizations(order):
            counts = pulse_counts(trace)
            key = first_core, *counts
            results[key] += 1
            if key not in examples:
                examples[key] = [(step["payer"], step["row"]) for step in trace]
    return [{"first_core": k[0], "broad": k[1], "strict": k[2], "histories": v,
             "example": examples[k]} for k, v in sorted(results.items())]


def main():
    base = ("ACD", "ABF", "BFG", "BCE")
    small_counts = {str(1 + len(rows)): small(rows) for rows in (base, (*base, "BEH"), (*base, "BEH", "BGH"))}
    large_source = json.loads((HERE.parent / "referee" / "strips_complete.json").read_bytes())
    large_counts = []
    for trial in large_source["trials"]:
        assert trial["written"] == 312 and trial["stalled_on_prescribed_square"] is None
        broad, strict = pulse_counts(trial["transcript"])
        large_counts.append({"first_arm": trial["fork"], "reverse_second": trial["reverse_second"],
                             "broad": broad, "strict": strict})
    return {"small_exact_physical_rosters": small_counts, "four_large_orders_same_312": large_counts,
            "common_large_paid_write": large_source["meeting"]["same_extra_reference_write"],
            "scope": "Consecutive writes only; the receiver may see the full current pattern. Counts begin with the first included addition. Multiple funding pairs of one physical row are distinct audited actions."}


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
