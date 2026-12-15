"""Check selected trials of the reported seed streams from physical predicates."""

import argparse
from collections import Counter
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
import json
from pathlib import Path
from random import Random
from resource import RUSAGE_SELF, getrusage
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
for earlier in ("SINGLE-KEEPER", "UNAIDED-CONTROL", "THREE-INPUTS", "KEPT-CHANGES"):
    sys.path.insert(0, str(RESEARCH / f"{earlier}-20261214-001" / "referee-R1"))

from law import IllegalMove, State
from replay_literal import LiteralDiagram, SEED, fresh, truth_table_validation
from small_factored_literal import Factor, factor_after_payment


def record_recipe():
    path = RESEARCH / "OFFERED-RETURNS-20261214-001" / "positive" / "sections.py"
    spec = spec_from_file_location("record_sections", path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def prepared_rows(sections, n, order):
    rows, pay, d = sections.opening()
    b, _, c, f = sections.prepare(pay, d, "opening", False)
    sixes = [b, c, f]
    while len(sixes) < n:
        grown = sixes.pop(0 if order == "breadth" else -1)
        tag = str(len(sixes) + 1)
        b = pay(tag + " B", grown[:2])
        second = pay(tag + " S2", grown[2:4])
        third = pay(tag + " S3", grown[4:])
        i = pay(tag + " I", b[:2])
        j = pay(tag + " J", b[2:4])
        n_six = pay(tag + " N", (i[0], j[0]))
        pay(tag + " enforce", (b[4], n_six[1]))
        sixes.extend((second, third))
    return rows, sixes


def prepare(sections, n, order):
    rows, sixes = prepared_rows(sections, n, order)
    post = State.seed()
    for slot, row in enumerate(rows, 1):
        assert tuple(row.output) == fresh(slot)
        post.step(*row.pair, row.output)
    source = sixes[0][0], sixes[1][0]
    receipt = set(fresh(len(rows) + 1))
    whole = set(sorted(post.part_of(source[0]).names))
    assert whole == {name for six in sixes for name in six}
    post.step(*source, sorted(receipt))
    tags = {}
    for six in sixes[2:]:
        assert post.part_of(six[0]).names == set(six)
        tags.update(dict.fromkeys(six, "spectator"))
    part = post.part_of(min(receipt))
    assert len(part) == 16
    tags.update(dict.fromkeys(part.names, "sixteen"))
    return rows, sixes, source, receipt, post, whole, tags


def sampled_suffix(post, whole, source, receipt, tags, slots, rng, keep):
    guide = post.copy()
    family = (whole - set(source)) | receipt
    suffix = []
    labels = tags.copy() if keep else None
    for slot in slots:
        live = [name for name in family
                if (part := guide.part_of(name)) is not None and len(part) >= 2]
        if not live:
            break
        x = rng.choice(live)
        partners = sorted(guide.part_of(x).names)
        y = x
        while y == x:
            y = rng.choice(partners)
        emitted = fresh(slot)
        guide.step(x, y, emitted)
        family |= set(emitted)
        if keep:
            origin = labels[x]
            assert labels[y] == origin
            labels.update(dict.fromkeys(emitted, origin))
            suffix.append(((x, y), origin))
    return suffix


class LiteralReplay:
    """Use an earlier guide only to propose an ordering and exact factor splits."""

    def __init__(self):
        self.guide = State.seed()
        d = LiteralDiagram()
        self.owners = dict.fromkeys(SEED, Factor(dict(zip(SEED, SEED)), d, d.primitive(SEED)))
        self.splits = 0
        self.peak = 0
        self.one_flips = {}

    def fork(self):
        copy = object.__new__(LiteralReplay)
        copy.guide = self.guide.copy()
        copy.owners = self.owners.copy()
        copy.splits, copy.peak = self.splits, self.peak
        copy.one_flips = {}
        return copy

    def one_flip(self, name, factor):
        if name not in self.one_flips:
            self.one_flips[name] = factor.has_flips((name,))
        return self.one_flips[name]

    def offers(self, pair):
        x, y = pair
        left, right = self.owners.get(x), self.owners.get(y)
        if left is None or right is None:
            return False
        if left is right:
            return left.diagram.meet(left.allowed, (left.positions[x], left.positions[y]))
        return self.one_flip(x, left) and self.one_flip(y, right)

    def step(self, pair, emitted):
        x, y = pair
        assert self.offers(pair), pair
        old = self.owners[x]
        assert self.owners[y] is old
        suggestion = self.guide.step(x, y, emitted)
        factors, peak = factor_after_payment(old, pair, emitted, suggestion.parts)
        self.peak = max(peak, self.peak)
        self.splits += len(factors) > 1
        del self.owners[x], self.owners[y]
        for factor in factors:
            self.owners.update(dict.fromkeys(factor.positions, factor))
        self.one_flips.clear()
        return old


def watch_result(pair, actual, withheld):
    return dict(pair=pair, actual=actual, withheld=withheld)


def full_prefix(sections, rows, source, receipt, suffix, rank):
    make_row = sections.CHECK.R.step
    full = [*rows, make_row("source", source, min(receipt))]
    for offset, (pair, _) in enumerate(suffix[:rank], len(full) + 1):
        full.append(make_row("family", pair, fresh(offset)[0]))
    return full


def raw_watches(sections, rows, source, receipt, suffix, events, stop):
    """Check one archived positive, negative, and missed link when available."""
    def query(oracle, pair):
        present = set(pair) <= oracle.live
        return present, present and oracle.offered(pair)

    checks = {}
    for event in events:
        if not event["restored_pairs"]:
            key = "negative"
        elif event["archive_restores"]:
            key = "positive"
        else:
            key = "missed"
        if key in checks:
            continue
        rank = event["rank"]
        full = full_prefix(sections, rows, source, receipt, suffix, rank)
        omitted = full[:len(rows)] + full[len(rows) + 1:]
        watches = [event["example"]]
        if key == "missed":
            watches.extend(event["representative_checks"])
        checked = []
        for watch in watches:
            pair = tuple(watch["pair"])
            tests = [query(sections.CHECK.MissingQuery(tape), pair)
                     for tape in (full[:-1], full, omitted[:-1], omitted)]
            present, answers = map(list, zip(*tests))
            assert answers == [*watch["actual"], *watch["withheld"]], (rank, pair, answers)
            checked.append({"pair": pair, "present": present, "answers": answers})
        checks[key] = dict(rank=rank, watches=checked)
    if stop:
        rank, payers = stop["rank"], stop["payers"]
        full = full_prefix(sections, rows, source, receipt, suffix, rank)
        before = sections.CHECK.MissingQuery(full[:-1])
        withheld_before = sections.CHECK.MissingQuery(full[:len(rows)] + full[len(rows) + 1:-1])
        actual_status = query(before, payers)
        withheld_status = query(withheld_before, payers)
        assert actual_status == (True, True)
        assert withheld_status == (not stop["unavailable"], False)
        checks["stop"] = dict(rank=rank, payers=payers, actual=actual_status, withheld=withheld_status)
        pair = stop["example_actual_loss"]
        if pair:
            after = sections.CHECK.MissingQuery(full)
            assert query(before, pair) == (True, True) and query(after, pair) == (True, False)
            checks["stop"]["lost_pair"] = pair
    return checks


def literal_trial(sections, rows, sixes, source, receipt, seed_replay, suffix, raw):
    begun = perf_counter()
    preamble = len(rows)
    actual, withheld = seed_replay.fork(), seed_replay.fork()
    x_watch = sixes[0][1], sixes[2][1]
    assert actual.offers(x_watch)
    actual.step(source, tuple(sorted(receipt)))
    assert not actual.offers(x_watch)
    source_loss = watch_result(x_watch, (True, False), (True, True))
    first_use = next((rank for rank, (pair, _) in enumerate(suffix, 1)
                      if receipt.intersection(pair)), None)
    stop = None
    events = []
    no_loss = tested_actual_pairs = 0
    for rank, (pair, origin) in enumerate(suffix, 1):
        birth = preamble + 1 + rank
        emitted = fresh(birth)
        assert (actual.owners.keys() - withheld.owners.keys() == receipt
                and withheld.owners.keys() - actual.owners.keys() == set(source))
        missing = set(pair) - withheld.owners.keys()
        can_pay_without = withheld.offers(pair)

        # Query every surviving pair. Check before too for every failure after.
        survivors = set(sorted(actual.owners[pair[0]].positions)) - set(pair)
        actual_before = actual.step(pair, emitted)
        tested_actual_pairs += len(survivors) * (len(survivors) - 1) // 2
        lost = [watch for watch in combinations(sorted(survivors), 2)
                if not actual.offers(watch)
                and actual_before.diagram.meet(actual_before.allowed,
                                               tuple(actual_before.positions[n] for n in watch))]
        if missing or not can_pay_without:
            assert not missing or missing <= receipt
            assert not missing or rank == first_use
            try:
                withheld.guide.copy().step(*pair, emitted)
            except IllegalMove:
                pass
            else:
                raise AssertionError((birth, pair, "guide accepts stopped payment"))
            stop = {"rank": rank, "birth": birth, "payers": pair,
                    "unavailable": sorted(missing), "kind": "first_use" if missing else "refused",
                    "actual_loss_pairs": len(lost), "example_actual_loss": lost[0] if lost else None}
            break

        before = {watch: withheld.offers(watch) for watch in lost}
        withheld.step(pair, emitted)
        if not lost:
            no_loss += 1
            continue

        after = {watch: withheld.offers(watch) for watch in lost}
        restored = [watch for watch in lost if before[watch] and after[watch]]
        assert all(before[watch] for watch in lost if after[watch]), (rank, pair)
        leaders = {}
        for name in survivors:
            leaders.setdefault(id(actual.owners[name]), name)
        representatives = [tuple(sorted(watch)) for watch in combinations(leaders.values(), 2)]
        assert set(representatives) <= set(lost)
        archive_restores = any(after[watch] for watch in representatives)
        watch = (restored[0] if restored else
                 next((p for p in lost if set(p) <= withheld.owners.keys()), lost[0]))
        events.append({"rank": rank, "birth": birth, "payers": pair, "origin": origin,
                       "lost_pairs": len(lost), "restored_pairs": len(restored),
                       "archive_restores": archive_restores,
                       "example": watch_result(watch, (True, False), (before[watch], after[watch])),
                       "representative_checks": [] if archive_restores else [
                           watch_result(rep, (True, False), (before[rep], after[rep]))
                           for rep in representatives]})

    by_origin = Counter(event["origin"] for event in events if event["restored_pairs"])
    return {"source": source, "source_birth": preamble + 1, "source_loss": source_loss,
            "source_receipt": sorted(receipt), "suffix_payers": [pair for pair, _ in suffix],
            "first_receipt_use": first_use, "stop": stop, "direct": sum(by_origin.values()),
            "archive_direct": sum(event["archive_restores"] for event in events),
            "direct_by_origin": by_origin, "negative_events": sum(not e["restored_pairs"] for e in events),
            "no_loss_births": no_loss, "actual_suffix_births_checked": rank,
            "omitted_suffix_births_checked": rank - (stop is not None),
            "actual_surviving_pair_queries": tested_actual_pairs,
            "max_literal_nodes": max(actual.peak, withheld.peak),
            "raw_checker": raw_watches(sections, rows, source, receipt, suffix, events, stop) if raw else {},
            "events": events, "seconds": perf_counter() - begun}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--order", choices=("breadth", "depth"), required=True)
    parser.add_argument("--trials", action="append", metavar="N:ID[,ID...]", required=True)
    parser.add_argument("--raw", action="store_true", help="Also check representative watches with the record's SAT oracle.")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    requested = {}
    for item in args.trials:
        n, ids = item.split(":")
        requested[int(n)] = {int(trial) for trial in ids.split(",")}
    trials_requested = set.union(*requested.values())
    assert 1 <= min(trials_requested) <= max(trials_requested) <= 300
    assert requested.keys() <= {16, 32}
    seed = 12 if args.order == "breadth" else 13
    rng, start = Random(seed), perf_counter()
    sys.setrecursionlimit(12000)
    sections = record_recipe()
    control = truth_table_validation()
    output = {}
    for n in (16, 32):
        if n > max(requested):
            break
        begin = perf_counter()
        rows, sixes, source, receipt, post, whole, tags = prepare(sections, n, args.order)
        slots = range(len(rows) + 2, len(rows) + 2 + 10 * n)
        literal_start = None
        if n in requested:
            literal_start = LiteralReplay()
            for row in rows:
                literal_start.step(tuple(row.pair), tuple(row.output))
        prepared_seconds = perf_counter() - begin
        print(n, "prepared", len(rows), "births in", round(prepared_seconds, 3), "seconds", flush=True)
        trials = []
        limit = 300 if n < max(requested) else max(requested[n])
        generate_started = perf_counter()
        for trial in range(1, limit + 1):
            keep = trial in requested.get(n, ())
            suffix = sampled_suffix(post, whole, source, receipt, tags, slots, rng, keep)
            if keep:
                result = literal_trial(sections, rows, sixes, source, receipt, literal_start, suffix, args.raw)
                trials.append({"trial": trial, **result})
                print(n, trial, "direct", result["direct"], "archive", result["archive_direct"],
                      "negative", result["negative_events"], "stop", result["stop"],
                      "seconds", round(result["seconds"], 3), flush=True)
        if n in requested:
            output[n] = {"base_payers": [row.pair for row in rows], "terminal_sixes": sixes,
                         "prepare_seconds": prepared_seconds,
                         "generate_and_check_seconds": perf_counter() - generate_started,
                         "trials": trials}

    result = {"order": args.order, "seed": seed, "earlier_trials_per_size": 300, "samples": output,
              "control": control, "seconds": perf_counter() - start,
              "peak_rss_kib": getrusage(RUSAGE_SELF).ru_maxrss}
    assert args.output.resolve().parent == HERE and args.output.name.startswith("replay_")
    with args.output.open("x") as stream:
        json.dump(result, stream, indent=2)
        stream.write("\n")


if __name__ == "__main__":
    main()
