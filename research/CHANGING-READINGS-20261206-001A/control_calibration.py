"""Rehearse the signed comparator on the actual repeated reading and price two reached near preparations."""

from argparse import ArgumentParser
from collections import Counter
from contextlib import ExitStack
import gzip
import json
from pathlib import Path
import sys
from time import perf_counter
from types import SimpleNamespace


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TICKET = HERE.name
FAMILY = TICKET + "-E001_changed_kind"
sys.path.insert(0, str(ROOT / "experiments" / TICKET / FAMILY))
import comparisons as cut
import origins
import readings as read


def ordinary():
    label = origins.LABELS[1]
    reader, history, verify = origins.load_reader(label)
    before = reader.stage[:-1]
    source = reader.routes["omit_54"]["axes"]
    signed_words = tuple(reader.alignment[sign]["omit_54"] for sign in reader.words)
    older_roles = ("omit_54", "omit_D", "omit_J")
    routes = {role: reader.routes[role] for role in older_roles}
    older = SimpleNamespace(routes=routes, axes=source, words=signed_words, base=reader.base, cuts=reader.cuts,
                            alignment={w: {role: w for role in older_roles} for w in signed_words}, neutral=reader.neutral)
    with ExitStack() as s:
        before_mask = read.table(read.solver(s, before), reader.axes)
        after_mask = read.table(read.solver(s, reader.stage), reader.axes)
    panel = {"axes": reader.axes, "slot": reader.axes.index(45), "knot": reader.stage[-1], "before": before_mask,
             "after": after_mask, "old_absent": read.word_set(read.FULL ^ before_mask),
             "newly_lost": read.word_set(before_mask ^ after_mask)}
    detail, cohorts = cut.read_signed(older, before, panel)
    if not detail["literal_siblings_and_restorations"] or not detail["sole_channel"]:
        raise ValueError("The actual archived transfer does not reproduce its same-original and signed deletion checks")
    keep = {"physical", "omit_54", "omit_D", "omit_J", "fresh_true_54", "fresh_null_54"}
    active = {role: arm for role, arm in reader.arms.items() if role in keep}
    paid = cut.paid_projection(older, verify, reader.stage, active, panel, cohorts)
    coverage = {role: {"words": result["words"],
                       "complete_examples_lifted": {word: len(states) for word, states in result["examples"].items()}}
                for role, result in paid.items()}
    return {"archive": history, "same_kind": True, "known_actual_sign_checks": detail, "paid_lift_coverage": coverage}


def near_paths():
    archive = ROOT / "artifacts" / TICKET / FAMILY / "census.json.gz"
    result = json.loads(gzip.decompress(archive.read_bytes()))["results"]
    rows = {}
    for label, group in result.items():
        prefix = next(row for row in group["two_from_mark"]["rows"] if row.get("different_kinds"))
        panel, = prefix["different_kinds"]
        prep = prefix["scope"]["fresh_preparation"]
        reader, _, _ = origins.load_reader(label)
        book = type(reader.book)()
        pre_stage = reader.stage
        _, steps = cut.paid_step(reader.arms, book, reader.age + 1, pre_stage, tuple(prep["knot"]), tuple(prep["payer"]))
        rows[label] = {"introduction": prep, "comparisons": steps, "closing": panel["knot"],
                       "closing_spelling_roster": panel["physical_spelling_roster"], "closing_physical_gate": panel["physical_gate"]}
    return rows


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args()
    t = perf_counter()
    result = {"archived_actual_positive": ordinary(), "two_static_near_misses": near_paths(), "new_draws": 0,
              "elapsed_seconds": perf_counter() - t}
    body = json.dumps(result, separators=(",", ":")) + "\n"
    if args.write:
        with (HERE / "control_calibration.json").open("x") as out:
            out.write(body)
    else:
        print(body, end="")
