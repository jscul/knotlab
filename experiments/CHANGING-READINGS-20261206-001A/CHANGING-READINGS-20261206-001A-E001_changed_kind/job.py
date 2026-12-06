"""Exhaust the registered static single-replacement menus in accepted-length order."""

from argparse import ArgumentParser
from collections import Counter
from contextlib import ExitStack
import gzip
from hashlib import sha256
from itertools import combinations
import json
import os
from pathlib import Path
import resource
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import comparisons as cut
import origins
import readings as read


REVISION = "2b3de196a63dd1c9cf336858ba9b463a7a7e26d6"
ROOT = origins.ROOT
TICKET = HERE.parent.name
OUTPUT = ROOT / "artifacts" / TICKET / HERE.name
RESEARCH = ROOT / "research" / TICKET


def signature(value):
    return sha256(json.dumps(value, separators=(",", ":")).encode()).hexdigest()


def verify_registration():
    _, reference = origins.bound(REVISION, Path("research", TICKET, "preregistration.md"))
    data, contract = origins.bound(REVISION, HERE.relative_to(ROOT) / "contract.json")
    for path, expected in json.loads(data)["input_sha256"].items():
        origins.require(sha256((ROOT / path).read_bytes()).hexdigest() == expected, f"Frozen input changed: {path}")
    return (reference, contract)


def issue(path, result):
    body = json.dumps(result, separators=(",", ":"), allow_nan=False).encode() + b"\n"
    raw = gzip.compress(body, mtime=0) if path.suffix == ".gz" else body
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as file:
        file.write(raw)
    return sha256(raw).hexdigest()


def spells(law, held):
    return tuple({"payer": pair, "third": next(n for n in law if n not in pair)}
                 for pair in combinations(law, 2) if pair in held)


def closing_universe(stage, holders, held):
    """Count all payable existing-name closes, including those screened semantically."""
    holders = set(holders)
    known, finished = 1 + max(map(max, stage)), set(stage)
    all_laws = {tuple(sorted((*pair, third))) for pair in held for third in range(known)
                if third not in pair and (third in holders or holders.intersection(pair))}
    unwritten = all_laws - finished
    spellings = sum(len(spells(law, held)) for law in unwritten)
    fresh_triggers = sum(bool(holders.intersection(pair)) for pair in held)
    return {"old_distinct_laws": len(unwritten), "old_spellings": spellings,
            "fresh_spellings_preserving_the_target": fresh_triggers}


def measured_source(reader, stage):
    with ExitStack() as stack:
        mask = read.table(read.solver(stack, stage), reader.axes)
    return {"axes": reader.axes, "mask": mask, "allowed": read.word_set(mask),
            "absent": read.word_set(read.FULL ^ mask), "triples": read.marginals(mask)}


def frontier(reader, verify, stage, holders, prop, *, starting_arms=None):
    """Evaluate all changed kinds. Price every eligible spelling for each potential kind."""
    started = perf_counter()
    source = measured_source(reader, stage)
    marked = measured_source(reader, reader.base + reader.births[:reader.start])
    options = read.scan(stage, reader.axes, holders)
    held = options["held"]
    stats = Counter()
    for outcomes in options["options"].values():
        for index, loss in outcomes.items():
            before = options["before"][index]
            after = before ^ loss
            stats[f"{before.bit_count()}->{after.bit_count()}"] += 1
            stats["not_K2_at_close"] += not read.knot_test(after)
    withheld = [{"holder": h, "slot": slot, "axes": axes,
                 "before": read.word_set(options["before"][h, slot]),
                 "before_triples": read.marginals(options["before"][h, slot])}
                for (h, slot), axes in sorted(options["watch"].items())]
    out = {"age_before_close": len(stage) - len(reader.base), "stage_sha256": signature(stage),
           "watched_before": withheld, "source_at_mark": marked, "source_before_close": source,
           "scope": prop, "whole_stage_gated_distinct_changed_laws": 0,
           "payable": closing_universe(stage, holders, held),
           "reachable_old_laws_screened_in": len(options["options"]),
           "reachable_old_spellings_screened_in": sum(len(spells(law, held)) for law in options["options"]),
           "changed_word_projections": dict(stats), "different_kinds": [], "broad_positives": []}
    book = type(reader.book)()
    preparation = None
    candidate_arms = reader.arms if starting_arms is None else starting_arms
    checked = {}
    for panel in read.classifiers(options, marked["mask"]):
        law = panel["knot"]
        spelling = spells(law, held)
        if law not in checked:
            checked[law] = book.check(stage + (law,))
            out["whole_stage_gated_distinct_changed_laws"] += 1
        gate = checked[law]
        panel["before_triples"] = read.marginals(panel["before"])
        panel["after_triples"] = read.marginals(panel["after"])
        panel["source_after_close"] = measured_source(reader, stage + (law,))
        detail, cohorts = cut.read_signed(reader, stage, panel)
        detail.update(physical_gate=gate, physical_spelling_roster=spelling, matched_spelling_roster=[])
        if gate["passes"] and detail["literal_siblings_and_restorations"]:
            if prop.get("fresh_preparation"):
                if preparation is None:
                    prep = prop["fresh_preparation"]
                    candidate_arms, preparation = cut.paid_step(reader.arms, book, out["age_before_close"],
                                                                 stage[:-1], tuple(prep["knot"]), tuple(prep["payer"]))
                detail["preparation_payment"] = preparation
            if preparation is None or preparation["passes"]:
                for raw in spelling:
                    branches, paid = cut.paid_step(candidate_arms, book, out["age_before_close"] + 1, stage, law, raw["payer"])
                    enrolled = {**raw, "comparison_payments": paid}
                    if paid["passes"]:
                        enrolled["paid_projection"] = cut.paid_projection(reader, verify, stage + (law,), branches, panel, cohorts)
                        out["broad_positives"].append({"knot": law, "payer": raw["payer"], "holder": panel["holder"],
                                                       "slot": panel["slot"], "lost": panel["newly_lost"],
                                                       "sole_channel": detail["sole_channel"],
                                                       "fully_mediated_pairs": detail["fully_mediated_pair_representatives"]})
                    detail["matched_spelling_roster"].append(enrolled)
        detail["has_fully_paid_spelling"] = any(one["comparison_payments"]["passes"] for one in detail["matched_spelling_roster"])
        out["different_kinds"].append(detail)
    out["seconds"] = perf_counter() - started
    return out


def established(reader):
    return tuple(sorted(set(range(27, 1 + max(map(max, reader.stage)))) - set(reader.axes)))


def zero(reader, info):
    with ExitStack() as stack:
        board = read.solver(stack, reader.stage)
        tables = []
        for holder in established(reader):
            for slot in range(4):
                axes = reader.axes[:slot] + (holder,) + reader.axes[slot + 1:]
                mask = read.table(board, axes)
                tables.append({"holder": holder, "slot": slot, "axes": axes, "words": read.word_set(mask),
                               "triples": read.marginals(mask), "K1_to_K3": read.knot_test(mask)})
    return {"source": info, "stage_sha256": signature(reader.stage), "added_births": 0,
            "complete_note": "No later receiving birth occurs at length zero", "static_replacement_tables": tables}


def fresh_frontiers(reader, verify):
    current = reader.stage
    width, pairs = 1 + max(map(max, current)), tuple(sorted(read.held_pairs(current)))
    for payer in pairs:
        law = (*payer, width)
        info = {"knot": law, "payer": payer, "third": width, "native_probability": [1, 10 * len(pairs)]}
        physical = type(reader.book)().check(current + (law,))
        if not physical["passes"]:
            yield {"fresh_preparation": info, "physical_preparation_gate": physical, "closed_at_accepted_length": 1}
            continue
        row = frontier(reader, verify, current + (law,), (width,),
                       {"added_births": 2, "holder_born_after_mark": True,
                        "fresh_preparation": info, "introduction_gate": physical})
        yield row


def summarize(rows):
    out = Counter()
    for row in rows:
        if not row.get("payable"):
            out["preparation_physically_refused"] += 1
            continue
        out["prefixes"] += 1
        out["all_unwritten_direct_old_laws"] += row["payable"]["old_distinct_laws"]
        out["all_unwritten_direct_old_spellings"] += row["payable"]["old_spellings"]
        out["fresh_closings_screened_without_change"] += row["payable"]["fresh_spellings_preserving_the_target"]
        out["structural_laws"] += row["reachable_old_laws_screened_in"]
        out["structural_spellings"] += row["reachable_old_spellings_screened_in"]
        out["physically_gated_changed_laws"] += row["whole_stage_gated_distinct_changed_laws"]
        for panel in row["different_kinds"]:
            before, after = panel["before"].bit_count(), panel["after"].bit_count()
            out["changed_kind_panels"] += 1
            out[f"kind_change_{before}_to_{after}"] += 1
            out["whole_stage_legal_changed_panels"] += panel["physical_gate"]["passes"]
            out["literal_signed_siblings_and_restorations"] += panel["literal_siblings_and_restorations"]
            out["fully_paid_changed_panels"] += panel["has_fully_paid_spelling"]
        out["broad_positive_spellings_by_panel"] += len(row["broad_positives"])
        out["sole_channel_positive_spellings_by_panel"] += sum(x["sole_channel"] for x in row["broad_positives"])
    return dict(out)


def calibration():
    """Use the archived actual b58 transfer and an independent SAT engine on its tables."""
    from pysat.solvers import Glucose4
    label = origins.LABELS[1]
    reader, history, _ = origins.load_reader(label)
    stage = reader.stage[:-1]
    knot = reader.stage[-1]
    old = reader.routes["omit_54"]["axes"]
    axes = reader.axes
    holder = 45
    # The recorded source retires 29. Its receiving table permutes the retained names.
    staged = read.scan(stage, old, (holder,), slots=(old.index(29),))
    target_index = holder, old.index(29)
    word_reorder = tuple(staged["watch"][target_index].index(n) for n in axes)
    expected = read.word_set(staged["before"][target_index] ^ staged["options"][knot][target_index])
    expected = tuple(sorted("".join(word[i] for i in word_reorder) for word in expected))
    with Glucose4(bootstrap_with=read.clauses(stage)) as pre, Glucose4(bootstrap_with=read.clauses(reader.stage)) as post:
        a, b = read.table(pre, axes), read.table(post, axes)
        older = read.table(pre, old)
    origins.require(a == read.FULL and b.bit_count() == older.bit_count() == 14
                    and expected == read.word_set(b) and read.signed_type(older) == read.signed_type(b),
                    "The archived lawful ordinary transfer failed exact calibration")
    four_forbidden = read.FULL ^ sum(1 << int(w, 2) for w in ("0000", "0011", "1100", "1111"))
    origins.require(read.knot_test(four_forbidden) and read.signed_type(four_forbidden) != read.signed_type(b),
                    "The signed comparison accepted a 12-word kind as a 14-word copy")
    return {"source": history, "actual_closing": knot, "actual_payer": reader.events[-1]["held_pair"],
            "before": read.word_set(a), "after": read.word_set(b), "source_allowed": read.word_set(older),
            "same_kind": True, "separate_literal_solver": "Glucose4", "synthetic_changed_kind": read.word_set(four_forbidden)}


def restrict_worker():
    slow, hard = resource.getrlimit(resource.RLIMIT_AS)
    cap = min(x for x in (slow, hard, 3 * 1024**3) if x >= 0)
    resource.setrlimit(resource.RLIMIT_AS, (cap, hard))
    os.sched_setaffinity(0, {min(os.sched_getaffinity(0))})


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("calibrate", "search"))
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    restrict_worker()
    refs = verify_registration()
    if args.action == "calibrate":
        started = perf_counter()
        checked = calibration()
        checked["seconds"] = perf_counter() - started
        print(json.dumps(checked, separators=(",", ":")), flush=True)
        if args.output:
            issue(args.output, checked)
        return
    clock = perf_counter()
    output = args.output or OUTPUT
    implementation = {path.name: sha256(path.read_bytes()).hexdigest() for path in sorted(HERE.glob("*.py"))}
    results, tools = {}, {}
    for label in origins.LABELS:
        reader, info, verify = origins.load_reader(label)
        reached, reached_history, reached_verify = origins.load_reader(label, reached=True)
        results[label] = {"zero": zero(reader, info), "reached_source": reached_history}
        tools[label] = (reader, verify, reached, reached_verify)
    for label, (reader, verify, reached, reached_verify) in tools.items():
        results[label]["one_from_mark"] = frontier(reader, verify, reader.stage, established(reader),
                                                   {"added_births": 1, "holder_born_after_mark": False})
        results[label]["one_from_reached_prefix"] = frontier(reached, reached_verify, reached.stage, tuple(reached.born),
                                                            {"added_births": 1, "holder_born_after_mark": True})
        print(label, "complete zero and one-birth frontiers", flush=True)
    for label, (reader, verify, _, _) in tools.items():
        start = perf_counter()
        both = list(fresh_frontiers(reader, verify))
        results[label]["two_from_mark"] = {"rows": both, "summary": summarize(both), "seconds": perf_counter() - start}
        print(label, "complete two-birth frontier", summarize(both), flush=True)
    for label in results:
        for phase in ("one_from_mark", "one_from_reached_prefix"):
            results[label][phase]["summary"] = summarize((results[label][phase],))
    record = {"registration": refs, "implementation_sha256": implementation, "results": results,
              "wall_seconds": perf_counter() - clock, "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
              "raw_probability_not_estimated": True, "new_draws": 0,
              "remark": "Distinct payable laws were enumerated or ruled out by necessary prescreens. Every retained legal spelling is separate."}
    digest = issue(output / "census.json.gz", record)
    short = {label: {phase: results[label][phase]["summary"] for phase in
                    ("one_from_mark", "one_from_reached_prefix", "two_from_mark")} for label in results}
    print(json.dumps({"sha256": digest, "wall_seconds": record["wall_seconds"], "counts": short}, separators=(",", ":")), flush=True)


if __name__ == "__main__":
    main()
