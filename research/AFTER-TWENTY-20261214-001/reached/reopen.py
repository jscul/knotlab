"""Continue actual width-20 issuers and compute whole-family fresh-copy means."""

import argparse
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
SPEC = spec_from_file_location("reached_discovery_for_reopen", HERE/"discover.py")
D = module_from_spec(SPEC)
SPEC.loader.exec_module(D)
C, FRESH = D.C, D.FRESH


def named(rows, offset):
    return tuple(C.R.step(f"family {i}", entry["paid"], entry["issued"][0])
                 for i, entry in enumerate(rows, offset+1))


def control(base, anchor, source, event):
    # Test the selected transition and one more payment on the named receipt.
    continuation = named(event["family_tape"], len(source.tail))
    target = source.tail+continuation
    _, child_parts, _, parts = D.full_comparison(anchor, target)
    recorded = event["restorations"]
    assert recorded
    following = C.R.step(f"family {len(target)+1}", continuation[-1].output[:2], continuation[-1].output[-1]+1)
    whole = base+target
    actual = C.CHECK.raw_tape(whole+(following,))
    assert actual[1] is None
    improvements = []
    for origin, restored, watch in recorded:
        remove = source.paid.role if origin == 0 else continuation[origin-1].role
        omitted = C.CHECK.raw_tape(whole, (remove,))
        assert omitted[1] is None
        actual_read = C.CHECK.raw_comparison(actual, len(whole), watch)["watch_before_after"]
        omit_read = C.CHECK.raw_comparison(omitted, len(whole), watch)["watch_before_after"]
        assert actual_read == ["written", "refused"] and omit_read == ["written", "written"]
        extended = C.CHECK.raw_tape(whole+(following,), (remove,))
        blocked = extended[1]
        improvements.append({"withheld_role": remove, "watch": watch, "restored": restored,
                             "actual": actual_read, "withheld": omit_read,
                             "following_omission": blocked if blocked else {
                                 "status": "written", "same_watch_after": C.CHECK.MissingQuery(extended[0][-1]).offered(watch)}})
    actor, children, _, _ = D.full_comparison(anchor, target+(following,))
    new_receipt = set(continuation[-1].output)
    earlier_receipt = set(source.paid.output)
    return {"named_following_payment": C.serial(following),
            "observed_children": [sorted(part.names) for part in child_parts],
            "old_six_at_target": next((sorted(part.names) for part in parts if earlier_receipt <= part.names), None),
            "new_six_at_target": next(sorted(part.names) for part in parts if new_receipt <= part.names),
            "following_acting_names": sorted(actor.names), "following_children": [sorted(part.names) for part in children],
            "following_lost_survivor_meetings": len(C.birth_loss(actor, following, children)), "comparisons": improvements}


def mean(base, source, rank, raw):
    price = FRESH.FixedRank(source,rank,source.paid.output[-1]+1)
    result = price.run()
    if raw:
        result["first_return_witness"] = FRESH.raw_return(base,source,price.first_hit)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=HERE/"service-five.json")
    parser.add_argument("--types", nargs="+", type=int)
    parser.add_argument("--follow", type=int, default=2)
    parser.add_argument("--fresh", type=int, default=2)
    parser.add_argument("--fresh-discovered", action="store_true")
    parser.add_argument("--raw", action="store_true")
    parser.add_argument("--progress", action="store_true")
    options = parser.parse_args()
    ledger = json.loads(options.input.read_text())
    base, book = FRESH.reload_candidates(ledger)
    limit_before = len(book.entries)
    ids = options.types if options.types is not None else [
        entry.number for entry in book.entries[112:] if len(entry.acting.names) == 20
    ]
    continuations, means, controls = {}, {}, {}
    for number in ids:
        source = book.entries[number]
        begin = source.paid.output[-1]+1
        if options.follow:
            search = D.Search(book, options.follow, begin, rank_start=1)
            continuations[number] = data = search.run(source, source.tail)
            if options.raw:
                checked_widths = set()
                for entry in data["reached_occurrences"].values():
                    width = entry["acting_width"]
                    if width in (22,24) and width not in checked_widths:
                        controls.setdefault(number, {})[width] = control(base,book.entries[0],source,entry)
                        checked_widths.add(width)
        if options.fresh:
            means[number] = mean(base,source,options.fresh,options.raw)
        if options.progress:
            print(f"Completed type {number}", file=sys.stderr, flush=True)
    if options.fresh_discovered:
        for source in book.entries[limit_before:]:
            means[source.number] = mean(base,source,options.fresh,options.raw)
    report = D.encode(base,book,limit_before,continuations,controls)
    report["fixed_family_restarts"] = means
    if options.raw:
        report["raw_new_type_witnesses"] = D.check_representatives(base, book, limit_before)
    print(json.dumps(report,indent=2,default=str))


if __name__ == "__main__":
    main()
