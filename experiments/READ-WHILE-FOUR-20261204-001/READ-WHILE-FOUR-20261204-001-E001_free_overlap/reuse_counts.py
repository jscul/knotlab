"""Count actual repeat-use opportunities independently of whether a name is readable."""

from collections import Counter
import json
from pathlib import Path

from grow_cases import OUT, ROOT, origin


def main():
    ledger_path = OUT / "eligibility.json"
    ledger = json.loads(ledger_path.read_bytes())
    total = Counter()
    by_case = {}
    for history_path, expected in sorted(ledger["histories"].items()):
        path = ROOT / history_path
        if origin.file_digest(path) != expected:
            raise ValueError("a history differs from the frozen eligibility census")
        case = json.loads(path.read_bytes())
        births = origin.unpack(case["births_zlib"], case["births_sha256"])
        twins = origin.unpack(case["twins_zlib"], case["twins_sha256"])
        initial = set(ledger["fixed_inputs"])
        made = set()
        reused = set()
        repeats = Counter()
        first_fresh = None
        for law in births:
            previously_made = made.intersection(law)
            new = set(law) - initial - made
            if first_fresh is None and new:
                first_fresh, = new
            repeats["births_reusing_at_least_one_grown_name"] += int(bool(previously_made))
            repeats["later_use_occurrences_of_grown_names"] += len(previously_made)
            repeats["later_uses_of_first_grown_name"] += int(first_fresh in previously_made)
            reused.update(previously_made)
            made.update(new)
        repeats.update({"distinct_grown_names": len(made), "distinct_later_reused_grown_names": len(reused),
                        "full_twin_pairs": len(twins), "histories": 1,
                        "histories_with_reuse": int(bool(reused)), "histories_reusing_first_grown_name": int(first_fresh in reused)})
        if len(made) != case["determination"]["examined"]:
            raise ValueError("birth order and terminal named inventory disagree")
        by_case[case["case"]] = dict(repeats)
        total.update(repeats)
    identities = [(r["index"], r["use"], r["holder"]) for r in ledger["eligible"]]
    if len(identities) != len(set(identities)) or total["distinct_grown_names"] != ledger["counts"]["fresh_names"]:
        raise ValueError("the reuse inventory and eligibility census disagree")
    result = {"eligibility_sha256": origin.file_digest(ledger_path), "source_sha256": origin.file_digest(Path(__file__)),
              "actual_growth_opportunities": dict(total), "by_history": by_case,
              "eligible_distinct_histories": len({i for i, _, _ in identities}),
              "eligible_distinct_births_within_histories": len({(i, use) for i, use, _ in identities}),
              "eligible_distinct_holders_within_histories": len({(i, holder) for i, _, holder in identities}),
              "eligible_history_use_holder_triples": len(identities)}
    origin.immutable(OUT / "reuse_counts.json", result)
    print(json.dumps(dict(total), indent=2))

if __name__ == "__main__":
    main()
