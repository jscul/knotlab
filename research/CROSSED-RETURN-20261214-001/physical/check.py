"""Literal B461 replays and same-part replacements at the two tests."""

import argparse
from collections import Counter
from fractions import Fraction
import gc
from itertools import combinations
import json
from pathlib import Path
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
sys.path.insert(0, str(RESEARCH / "AFTER-USE-20261214-001/rivals"))
from compare import Row, lost_meetings, menu, status
from replay import Decisions, OPENING, apply, reading, seed, six, truth


def make_rows(specification):
    return [Row(tag, pair, six(9 + 6 * i)) for i, (tag, pair) in enumerate(specification)]


def retire(tag, start):
    return [(f"retire_{tag}_{i + 1}", (start + 2 * i, start + 2 * i + 1)) for i in range(3)]


PREPARATION = [(f"seed_{i}", pair) for i, pair in enumerate(OPENING, 1)] + [
    ("incoming_double_1", (39, 40)), ("incoming_double_2", (41, 42)), ("incoming_cross", (45, 51)),
    *retire("incoming", 57), ("incoming_redemption", (43, 44))]
BASE = make_rows(PREPARATION + [
    ("s1", (81, 82)), ("s2", (83, 87)), ("s3", (84, 88)), *retire("W", 99),
    ("s4", (89, 90)), ("s5", (123, 95)), *retire("J", 129), ("s6", (91, 92)),
    ("next1", (153, 154)), ("next2", (155, 159)), ("next3", (156, 160))])
WATCH = {"incoming_cross": (43, 47), "s3": (85, 97), "s3_against_U": (85, 91),
         "s5": (91, 124), "next3": (157, 169)}
NEEDED = {"s3": ("s3", "s3_against_U"), "s5": ("s5",), "next3": ("next3",),
          "incoming_cross": ("incoming_cross",), "retire_incoming_3": ("incoming_cross",),
          "retire_W_3": ("s3", "s3_against_U"), "retire_J_3": ("s5",)}
OUTPUT_CHECKS = {"seed_6", "incoming_redemption", "s6"}
CHANGES = {"actual": None, "incoming_rival": ("incoming_cross", (45, 46)),
           "third_rival": ("s3", (93, 94)), "fifth_rival": ("s5", (95, 96)),
           "third_cross_keeps_Q4_payment": ("s3", (84, 93)),
           "third_cross_keeps_U2_payment": ("s3", (88, 93))}


def sequence(treatment, change=None, omit=None):
    chosen = [row for row in BASE if row.tag != omit and (treatment or not row.tag.startswith(("retire_W_", "retire_J_")))]
    return change_pair(chosen, change)


def change_pair(rows, change):
    if not change:
        return rows
    tag, pair = change
    return [Row(row.tag, pair, row.output) if row.tag == tag else row for row in rows]


def watch_verdict(times):
    if "missing" in times:
        return "watch_missing"
    before, after = times
    if before != "offered":
        return "already_refused"
    return "watch_lost" if after == "refused" else "watch_kept"


def window_price(ledgers, first, last):
    tags = [x["tag"] for x in ledgers]
    if first not in tags or last not in tags or ledgers[tags.index(last)]["status"] != "paid":
        return Fraction(0)
    price = Fraction(1)
    for row in ledgers[tags.index(first):tags.index(last) + 1]:
        price *= row["weight"]
    return price


def run(rows, *, priced=False, counted=None, prefix=None, watch=WATCH, needed=NEEDED, extra_output=()):
    if prefix is None:
        diagram = Decisions()
        stage, parts = seed(diagram), None
    else:
        diagram, stage, parts = prefix
    ledgers, watched, outputs = [], {}, {}
    weight = Fraction(1)
    for row in rows:
        verdict = status(diagram, stage, row.pair)
        if verdict != "offered":
            ledgers.append({"tag": row.tag, "pair": row.pair, "status": verdict,
                            "missing": sorted(set(row.pair) - set(stage.live))})
            break
        after = apply(diagram, stage, row.pair, row.output)
        assert after.allowed not in (0, 1), row
        step = {"tag": row.tag, "pair": row.pair, "issue": row.output, "status": "paid"}
        if row.tag in needed:
            current = {k: (status(diagram, stage, watch[k]), status(diagram, after, watch[k]))
                       for k in needed[row.tag]}
            watched[row.tag] = current
            step["watches"] = current
        if priced or row.tag == counted:
            prior = parts if parts is not None else menu(diagram, stage)
            following = menu(diagram, after)
            n, s = len(stage.live), len(prior[row.pair[0]])
            assert prior[row.pair[0]] == prior[row.pair[1]]
            step["old_losses"] = lost_meetings(prior, following, row.pair)
            if priced:
                price = Fraction(2, n * (s - 1))
                weight *= price
                step.update(eligible=n, serving=s, weight=price,
                            parts_after=sorted(map(len, set(following.values()))))
                parts = following
            else:
                parts = None
        else:
            parts = None
        if row.tag == "s6" or priced and (row.tag in OUTPUT_CHECKS or row.tag in extra_output):
            if priced:
                outputs[row.tag] = reading(diagram, after, row.output)
            else:
                odd = diagram.conjoin(diagram.negate(after.allowed), truth(diagram, row.output, (1, 3, 5)))
                outputs[row.tag] = {"odd": bool(odd)}
        stage = after
        ledgers.append(step)
    paid_all = ledgers[-1]["status"] == "paid"
    result = {"steps": ledgers, "watched": watched, "outputs": outputs, "all_paid": paid_all}
    if priced:
        result["paid_prefix_price"] = weight
        result["named_price"] = weight if paid_all else Fraction(0)
        result["Q_through_s6_price"] = window_price(ledgers, "s1", "s6")
        result["Q_through_next_watch_price"] = window_price(ledgers, "s1", "next3")
    return result, (diagram, stage, parts)


def outcome(trace, tag, watch_name=None):
    if tag in trace["watched"]:
        return watch_verdict(trace["watched"][tag][watch_name or tag])
    last = trace["steps"][-1]
    return f"{last['status']}_payment_at_{last['tag']}"


def realized(trace, tag):
    return next(step for step in trace["steps"] if step["tag"] == tag)


def named_tests(treatment):
    results = {}
    for title, change in CHANGES.items():
        results[title] = run(sequence(treatment, change), priced=True)[0]
        gc.collect()
    actual = results["actual"]
    assert actual["all_paid"]
    assert all(outcome(actual, tag) == "watch_lost" for tag in ("incoming_cross", "s3", "s5", "next3"))
    assert actual["outputs"]["seed_6"] == {"parities": (0,), "words": 30, "product_with_exterior": True}
    assert actual["outputs"]["incoming_redemption"] == actual["outputs"]["seed_6"]
    assert actual["outputs"]["s6"] == actual["outputs"]["seed_6"]
    omitted = {tag: run(sequence(treatment, omit=tag), priced=True)[0]
               for tag in ("incoming_cross", "s3", "s5")}
    return results, omitted


def old_pair_test(treatment):
    """Pay Q's released pair at two cuts, with a matched third rival."""
    out = {}
    for timing in ("s3", "s6"):
        alternatives = {}
        for name in ("actual", "third_rival"):
            rows = sequence(treatment, CHANGES[name])
            cut = "retire_W_3" if treatment and timing == "s3" else timing
            end = next(i for i, row in enumerate(rows) if row.tag == cut)
            test = Row("redeem_Q_pair", (85, 86), six(177))
            trace, _ = run(rows[:end + 1] + [test], priced=True, extra_output=(test.tag,))
            alternatives[name] = {"result": trace["steps"][-1], "reading": trace["outputs"].get(test.tag),
                                  "named_price": trace["named_price"]}
        out[timing] = alternatives
    return out


def fork(diagram):
    copy = Decisions()
    copy.nodes = diagram.nodes.copy()
    copy.unique = diagram.unique.copy()
    copy.negations = diagram.negations.copy()
    copy.conjunctions = diagram.conjunctions.copy()
    return copy


def rival_census(rows, earlier, later, pilot, *, watch=WATCH, needed=NEEDED, supplementary=None):
    start = next(i for i, row in enumerate(rows) if row.tag == earlier)
    actual, *suffix = rows[start:]
    _, (diagram, stage, _) = run(rows[:start], watch=watch, needed=needed)
    before_parts = menu(diagram, stage)
    part = before_parts[actual.pair[0]]
    assert part == before_parts[actual.pair[1]]
    pairs = [p for p in combinations(sorted(part), 2) if set(p) != set(actual.pair)]
    if pilot:
        pairs = pairs[:pilot]
    counts, examples, shortcuts = Counter(), {}, Counter()
    for i, pair in enumerate(pairs):
        rival = Row(earlier, pair, actual.output)
        replay, _ = run([rival, *suffix], counted=earlier, watch=watch, needed=needed,
                        prefix=(fork(diagram), stage, before_parts))
        shared = "shared" if set(pair) & set(actual.pair) else "disjoint"
        first_out = outcome(replay, earlier)
        final_out = outcome(replay, later)
        values = tuple(outcome(replay, earlier, extra) for extra in supplementary or ())
        split = "some_split" if replay["steps"][0]["old_losses"] else "no_split"
        odd = replay["outputs"].get("s6", {}).get("odd")
        full = "whole_tape_paid" if replay["all_paid"] else "incomplete"
        key = (shared, first_out, values, split, final_out, str(odd), full)
        counts[key] += 1
        examples.setdefault(key, pair)
        if final_out == "watch_lost" and first_out == "watch_kept" and all(v == "watch_kept" for v in values):
            shortcuts["all_earlier_watches_kept_at_later_loss"] += 1
            if split == "no_split":
                shortcuts["no_earlier_split_at_later_loss"] += 1
                if replay["all_paid"]:
                    shortcuts["no_earlier_split_with_whole_tape_paid"] += 1
        if final_out == "watch_kept" and first_out == "watch_lost":
            shortcuts["earlier_loss_not_sufficient"] += 1
        if i % 16 == 0:
            gc.collect()
    saved = []
    for key, count in sorted(counts.items()):
        pair = examples[key]
        entry = {"kind": key, "count": count, "example": pair}
        _, first_out, _, _, final_out, _, _ = key
        interesting = ((final_out == "watch_lost" and first_out == "watch_kept") or
                       (final_out == "watch_kept" and first_out == "watch_lost"))
        if interesting:
            branch, _ = run(change_pair(rows, (earlier, pair)), priced=True, watch=watch, needed=needed)
            entry["example_price"] = branch["named_price"]
            entry["example_paid_prefix_price"] = branch["paid_prefix_price"]
            entry["example_Q_through_s6_price"] = branch["Q_through_s6_price"]
            entry["example_watched"] = branch["watched"]
        saved.append(entry)
    return {"altered_service": earlier, "later_watch": later, "acting_size": len(part),
            "eligible": len(stage.live), "all_other_pairs": len(part) * (len(part) - 1) // 2 - 1,
            "checked": len(pairs), "columns": ("shared_payer", "earlier_watch", "supplementary_watches",
                                                "earlier_split", "later_watch", "odd_D", "whole_tape"),
            "joint_counts": saved, "shortcut_counts": shortcuts}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", type=int, default=0)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    output = {}
    for treatment in (True, False):
        started = perf_counter()
        named, omitted = named_tests(treatment)
        print("retired" if treatment else "unspent W and J", "named", f"{perf_counter() - started:.3f}s",
              flush=True)
        checks = []
        for service, later in (("s3", "s5"), ("s5", "next3")):
            started = perf_counter()
            census = rival_census(sequence(treatment), service, later, args.pilot,
                                  supplementary=("s3_against_U",) if service == "s3" else None)
            checks.append(census)
            print(service, census["checked"], dict(census["shortcut_counts"]), f"{perf_counter() - started:.3f}s",
                  flush=True)
        output["retired" if treatment else "unspent_W_J"] = {
            "named": named, "omissions": omitted, "retire_old_Q_pair": old_pair_test(treatment), "census": checks}
    if args.output:
        data = {"pilot": args.pilot, "watches": WATCH, "modes": output}
        args.output.write_text(json.dumps(data, default=str, separators=(",", ":")) + "\n")
