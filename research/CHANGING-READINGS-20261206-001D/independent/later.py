"""Repeat the exact finite comparison on two separately identified later archived marks."""

from argparse import ArgumentParser
from collections import Counter
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
import json
import os
from pathlib import Path
import resource
from time import perf_counter

import review


HERE = Path(__file__).resolve().parent
A = "CHANGING-READINGS-20261206-001A"
PATH = review.ROOT / "experiments" / A / (A + "-E001_changed_kind") / "origins.py"


def replay():
    spec = spec_from_file_location("d_separate_later_anchors", PATH)
    origins = module_from_spec(spec)
    spec.loader.exec_module(origins)
    output = {}
    start = perf_counter()
    for label in origins.LABELS:
        began = perf_counter()
        reader, history, _ = origins.load_reader(label)
        mark = {"axes": reader.axes, "words": reader.words}
        result = review.audit_frontier(reader.stage, mark)
        result["first_gate_by_stage"] = review.annotate_raw(reader.stage, result)
        result["raw_after_word_counts"] = Counter(len(r["after_mask"]) for r in result["raw"])
        output[label] = {"history": history, "birth": reader.age, "physical_width": max(map(max, reader.stage)) + 1,
                         "held_pairs": len(review.actual_held(reader.stage)), "source": mark, "result": result,
                         "seconds": perf_counter() - began}
        print(label, result["counts"], round(output[label]["seconds"], 2), flush=True)
    return {"scope": "Separately reported later reached-prefix sensitivity; no pooling with the registered D sources",
            "origins": output, "new_physical_draws": 0, "seconds": perf_counter() - start,
            "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}


def signed_bounds():
    """Enumerate complement-closed masks directly against all proper triple projections."""
    universe = set(review.WORDS)
    all_pairs = tuple((w, tuple(1-x for x in w)) for w in review.WORDS if w[0] == 0)
    all_masks = tuple({w for j, pair in enumerate(all_pairs) if selector & (1 << j) for w in pair}
                      for selector in range(1 << len(all_pairs)))
    free_triples = tuple(mask for mask in all_masks if all(len({w[:i] + w[i+1:] for w in universe - mask}) == 8
                                                         for i in range(4)))
    result = {}
    for size in (2, 3):
        histogram = None
        choices = 0
        for source in all_pairs:
            for retained in combinations(range(4), size):
                sectors = {tuple(w[i] for i in retained) for w in source}
                count = Counter(len(mask)//2 for mask in free_triples
                                if all(tuple(w[i] for i in retained) in sectors for w in mask))
                if histogram is not None:
                    review.require(histogram == count, "A recoding changed the bound")
                histogram = count
                choices += 1
        result[str(size)] = {"source_sign_pairs_and_retained_choices": choices,
                             "admissible_masks_by_number_of_complement_pairs": histogram}
    review.require(result["3"]["admissible_masks_by_number_of_complement_pairs"] == {0:1, 1:2}
                   and result["2"]["admissible_masks_by_number_of_complement_pairs"] == {0:1, 1:4, 2:2},
                   "The finite signed ceilings differ from the claimed bounds")
    return {"all_signed_missing_masks": len(all_masks), "K2_compatible_masks": len(free_triples),
            "checked_bounds": result, "no_SAT_or_research_draws": True}


if __name__ == "__main__":
    app = ArgumentParser(description=__doc__)
    app.add_argument("action", choices=("later", "signed"))
    app.add_argument("--output", type=Path)
    args = app.parse_args()
    os.sched_setaffinity(0, {min(os.sched_getaffinity(0))})
    soft, hard = resource.getrlimit(resource.RLIMIT_AS)
    resource.setrlimit(resource.RLIMIT_AS, (min(v for v in (soft, hard, 3 * 1024**3) if v >= 0), hard))
    answer = signed_bounds() if args.action == "signed" else replay()
    encoded = json.dumps(answer, separators=(",", ":"), allow_nan=False)
    if args.output:
        with args.output.open("x") as file:
            file.write(encoded + "\n")
    print(encoded, flush=True)
