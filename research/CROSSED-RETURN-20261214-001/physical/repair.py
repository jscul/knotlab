"""Literal strengthening tests with the rest of C and W spent before the late watch."""

import argparse
import gc
import json
from pathlib import Path
from time import perf_counter

from check import NEEDED, PREPARATION, WATCH, change_pair, make_rows, outcome, retire, rival_census, run


BEGIN = [("s1", (81, 82)), ("s2", (83, 87)), ("s3", (84, 88)), ("redeem_Q_tail", (85, 86))]
END = [*retire("J", 153), ("s6", (91, 92)),
       ("next1", (177, 178)), ("next2", (179, 183)), ("next3", (180, 184))]
FULL = make_rows(PREPARATION + BEGIN + [*retire("C", 93), *retire("W", 99),
                                       ("s4", (89, 90)), ("s5", (147, 129))] + END)
PROBE = make_rows(PREPARATION + BEGIN + [("retire_C_1", (93, 94)), ("retire_C_2", (95, 96)),
                                       ("probe", (111, 117)), *retire("W", 99),
                                       ("s4", (89, 90)), ("s5", (147, 123))] + END)
FULL_WATCH = {**WATCH, "s5": (91, 111), "next3": (181, 193)}
PROBE_WATCH = {**WATCH, "s3": (85, 91), "s3_against_C": (85, 97), "s5": (91, 124), "next3": (181, 193)}
FULL_NEEDED = {**NEEDED, "redeem_Q_tail": ("s3", "s3_against_U")}
PROBE_NEEDED = {**NEEDED, "s3": ("s3", "s3_against_C"), "retire_W_3": ("s3", "s3_against_C", "s5"),
                "redeem_Q_tail": ("s3", "s3_against_C"), "probe": ("s5",)}
FULL_CHANGES = {"actual": None, "incoming_rival": ("incoming_cross", (45, 46)),
                "no_split_third_rival": ("s3", (88, 92)), "older_third_bypass": ("s3", (88, 93)),
                "late_rival": ("s5", (117, 118))}
PROBE_CHANGES = {"actual": None, "incoming_rival": ("incoming_cross", (45, 46)),
                 "third_rival": ("s3", (97, 98)), "U2_C5": ("s3", (88, 97)),
                 "U2_C6": ("s3", (88, 98)), "U6_C5": ("s3", (92, 97)), "U6_C6": ("s3", (92, 98)),
                 "late_rival": ("s5", (135, 136))}


def panel(label, tape, watch, needed, changes, pilot):
    named = {}
    for name, change in changes.items():
        trace, _ = run(change_pair(tape, change), priced=True, watch=watch, needed=needed,
                       extra_output=("redeem_Q_tail",))
        trace["outcomes"] = {tag: outcome(trace, tag) for tag in ("s3", "s5", "next3")}
        named[name] = trace
        gc.collect()
    assert named["actual"]["all_paid"] and all(v == "watch_lost" for v in named["actual"]["outcomes"].values())
    assert named["late_rival"]["all_paid"] and named["late_rival"]["outputs"]["s6"]["parities"] == (0, 1)
    assert named["late_rival"]["outcomes"]["next3"] == "watch_kept"
    print(label, "named cases checked", flush=True)
    counts = []
    for earlier, later in (("s3", "s5"), ("s5", "next3")):
        start = perf_counter()
        detail = rival_census(tape, earlier, later, pilot, watch=watch, needed=needed,
                             supplementary=("s3_against_U",) if earlier == "s3" and label == "full" else None)
        counts.append(detail)
        print(label, earlier, detail["checked"], dict(detail["shortcut_counts"]),
              f"{perf_counter() - start:.3f}s", flush=True)
    return {"named": named, "census": counts, "watches": watch}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", type=int, default=0)
    parser.add_argument("--panel", choices=("full", "probe"))
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    output = {}
    for label, rows, watch, needed, changes in (("full", FULL, FULL_WATCH, FULL_NEEDED, FULL_CHANGES),
                                                ("probe", PROBE, PROBE_WATCH, PROBE_NEEDED, PROBE_CHANGES)):
        if args.panel is None or label == args.panel:
            output[label] = panel(label, rows, watch, needed, changes, args.pilot)
    if args.output:
        args.output.write_text(json.dumps(output, default=str, separators=(",", ":")) + "\n")
