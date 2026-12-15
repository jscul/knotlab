"""Exact five-class control on all sibling pairs and on literal omissions."""

import argparse
import json
from pathlib import Path

from shortcut import tape_for, test
from last import Diagram, checked, pay, snapshot, watch_status
from replay import factor
from retired_guard import native_lost
from turns import ranks


CLASSES = (
    ("T2 and C", "cutoff", (44, 57), 6),
    ("T2 and A", "cutoff", (44, 46), 5),
    ("two A", "neutral", (46, 47), 10),
    ("A and C", "neutral", (46, 57), 30),
    ("two C", "neutral", (57, 58), 15),
)


def omissions(kind, sibling_pair=None):
    tape, watches, _, releases = tape_for(kind, sibling_pair)
    index = ranks(tape)
    d = Diagram()
    actual = [snapshot(d)]
    lost = {}
    for label, payment in tape:
        old = actual[-1]
        next_stage = checked(d, old, payment)
        if label in ("g1", "g2"):
            lost[label] = native_lost(old[1], next_stage[1], payment)
        actual.append(next_stage)

    answers = {}
    for source, target in (("g0", "g1"), ("g1", "g2"), ("g0", "g2")):
        before = actual[index[source] - 1]
        stage = before
        cut_even = False
        stopped = None
        for label, payment in tape[index[source]:index[target]]:
            old = stage
            stage, failure = pay(d, old, payment, reverse=True)
            if failure:
                stopped = (label, (payment.x, payment.y), failure)
                break
            if source == "g0" and kind == "cutoff" and label == "sibling":
                factor(d, stage[0], releases["g1"][0], {2, 4})
                cut_even = True
        restored = [] if stopped else [pair for pair in lost[target]
                                       if all(watch_status(d, s, pair) == "offered" for s in (old, stage))]
        answers[f"{source} omitted to {target}"] = {
            "stop": stopped, "old_losses": len(lost[target]), "restored": len(restored),
            "named_watch": watches[target], "named_watch_saved": tuple(sorted(watches[target])) in restored,
            "independent_even_release_after_sibling": cut_even,
        }
    return answers


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    results = {}
    for group, kind, pair, count in CLASSES[:2] if args.pilot else CLASSES:
        actual = test(kind, args.pilot, pair)
        results[group] = {"actual_pair": pair, "physical_multiplicity": count, "rivals": actual["counts"],
                          "exact_representative": actual, "literal_omissions": omissions(kind, pair)}
    payload = {"classes": results, "bare_omissions": omissions("bare")}
    if not args.pilot:
        wins = sum(row["physical_multiplicity"] for row in results.values() if row["rivals"]["rescues_any_g2_watch"])
        payload["sibling_pairs_leaving_any_older_shortcut"] = wins
        payload["sibling_pairs_ending_every_older_shortcut"] = 66 - wins
    rendered = json.dumps(payload, default=str, indent=2) + "\n"
    if args.output:
        args.output.write_text(rendered)
    else:
        print(rendered, end="")


if __name__ == "__main__":
    main()
