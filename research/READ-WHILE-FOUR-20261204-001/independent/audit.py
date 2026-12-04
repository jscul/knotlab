"""Independent accepted-history and bond coverage replay for B343."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PREVIOUS = ROOT / "research/FOUR-FROM-A-GROWN-LAYER-20261204-001/independent"
sys.path.insert(0, str(PREVIOUS))
import core as exact
import replay as earlier
import calibrate as archive
sys.path.pop(0)

FAMILY = ROOT / "artifacts/READ-WHILE-FOUR-20261204-001/READ-WHILE-FOUR-20261204-001-E001_free_overlap"
SEED = 202612040500000
COUNT = 100
HORIZON = 600
START_NAMES = tuple(range(27))


def file_sha(path):
    return sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def put_receipt(path, result):
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(result, indent=2) + "\n")
    temporary.replace(path)


def starting_knots():
    archive_data = archive.SOURCE.read_bytes()
    layer = exact.raw_knots(json.loads(archive_data)["rows"][0]["thinned list"])
    if (sha256(archive_data).hexdigest() != archive.EXPECTED or exact.stamp(sorted(layer)) != archive.BASE_SHA
            or len(layer) != 32 or exact.names(layer) != START_NAMES):
        raise ValueError("The new population does not inherit the agreed seed-one start")
    return layer


def later_uses(births, first_fixed):
    return [(i, x) for i, knot in enumerate(births, 1) for x in knot if x in first_fixed and first_fixed[x] < i]


def history(index, record, base, check_seed=True):
    label = f"h{index:04d}"
    got = (record["case"], record["index"], record["seed"], record["start_sha256"], record["weighting"],
           record["old_probability"], record["cadence"], record["accepted_births"])
    expected = (label, index, SEED + index, exact.stamp(base), "W_pair", 0.9, 1, HORIZON)
    if got != expected or not 0 <= index < COUNT:
        raise ValueError(f"Mismatched frozen census identity: {label}")
    return verify_record(record, base, check_seed)


def valid_signed_states(raw, prefix, holder, common_inputs):
    a, b = (int(s, 16) for s in raw)
    if (min(a, b) < 0 or max(a, b).bit_length() > max(exact.names(prefix)) + 1
            or not exact.valid(a, prefix) or not exact.valid(b, prefix)
            or exact.as_word(a, (holder,)) == exact.as_word(b, (holder,))
            or (common_inputs and exact.as_word(a, START_NAMES) != exact.as_word(b, START_NAMES))):
        raise ValueError("The two recorded states do not validate the claimed pre-use distinction")


def verify_record(record, base, check_seed=True):
    """Validate every recorded accepted prefix and reconstruct eligible (birth, holder) keys."""
    births = exact.raw_knots(earlier.evidence(record["births_zlib"], record["births_sha256"]))
    twins = earlier.evidence(record["twins_zlib"], record["twins_sha256"])
    if len(births) != record["accepted_births"]:
        raise ValueError("The raw birth count disagrees with the archive")
    gates = exact.gate_and_prefixes(base, births)
    endpoint = base + births
    n = max(exact.names(endpoint)) + 1
    starting_mask = (1 << len(START_NAMES)) - 1
    variable = 0
    for raw in twins:
        a, b = (int(s, 16) for s in raw)
        difference = a ^ b
        if (min(a, b) < 0 or max(a, b).bit_length() > n or not difference or difference & starting_mask
                or not exact.valid(a, endpoint) or not exact.valid(b, endpoint)):
            raise ValueError(f"Invalid terminal twin in {record['case']}")
        variable |= difference
    fixed = [x for x in range(len(START_NAMES), n) if not variable & (1 << x)]
    claims = record["determination"]
    if fixed != [d["output"] for d in claims["determined"]] or claims["examined"] != n - len(START_NAMES):
        raise ValueError("The terminal outputs lack either valid disagreement pairs or a determination claim")
    first_fixed = {}
    first_boundaries = []
    checked_onsets = record["first_determining_stages"]
    if fixed != [row["holder"] for row in checked_onsets]:
        raise ValueError("The first-determination roster changed its fixed holder order")
    preuses = []
    for d, onset in zip(claims["determined"], checked_onsets, strict=True):
        x, t = d["output"], d["determined_at"]
        seen = [i for i, knot in enumerate(births, 1) if x in knot]
        if (not seen or seen[0] != d["first_seen"] or not seen[0] <= t <= len(births)
                or [i for i in seen if i > t] != list(d["later_uses"])):
            raise ValueError("The reading age or subsequent holder occurrences disagree with the raw roster")
        prior = None if t == seen[0] else exact.reading_disagreement(base + births[:t - 1], START_NAMES, x)
        after = exact.reading_disagreement(base + births[:t], START_NAMES, x)
        if (t > seen[0] and prior is None) or after is not None:
            raise ValueError("The determined holder has the wrong exact onset")
        saved = onset["opposing_states_immediately_before_determination"]
        if (onset["introduced"] != seen[0] or onset["determined_at"] != t or (saved is None) != (prior is None)):
            raise ValueError("The signed first-determination record has a different onset")
        if saved is not None:
            valid_signed_states(saved, base + births[:t - 1], x, True)
        first_fixed[x] = t
        first_boundaries.append({"holder": x, "birth": t, "appears": seen[0], "prior_counterexample": prior})
        preuses.extend((j, x) for j in seen[1:])
    uses = later_uses(births, first_fixed)
    actual_preuses = record["preuse_checks"]
    if (sorted(preuses) != [(row["use"], row["holder"]) for row in actual_preuses]
            or uses != [(row["use"], row["holder"]) for row in actual_preuses if row["eligible"]]):
        raise ValueError("An eligible (birth, holder) is missing, duplicated or misordered")
    for check in actual_preuses:
        j, x = check["use"], check["holder"]
        before_use = base + births[:j - 1]
        determined = exact.reading_disagreement(before_use, START_NAMES, x) is None
        if (check["pre_use_stage_sha256"] != exact.stamp(before_use) or check["pre_use_knots"] != len(before_use)
                or check["pre_use_names"] != max(exact.names(before_use)) + 1 or check["determined_at"] != first_fixed[x]
                or tuple(check["joining"]) != births[j - 1] or check["eligible"] != determined):
            raise ValueError("A signed pre-use result does not match the independently decided actual stage")
        state_key = "states_with_holder_zero_and_one" if determined else "opposing_states_hex"
        valid_signed_states(check[state_key], before_use, x, not determined)
    trace = earlier.draw_stream(record["seed"], base, births, record["growth"]) if check_seed else None
    return births, {"case": record["case"], "n": n, "gates": gates, "terminal_twins": len(twins),
                    "terminal_undetermined": n - len(START_NAMES) - len(fixed), "determination_boundaries": first_boundaries,
                    "uses": uses, "preuses_checked": len(preuses), "draw_counts": trace, "births_sha256": record["births_sha256"]}


def shorter_candidates(stage, holder):
    """Propose small witnesses from held laws. Each proposed projection is checked separately."""
    via = defaultdict(list)
    for knot in stage:
        for x in knot:
            via[x].append(knot)
    laid = set(stage)
    candidates = {x: set() for x in START_NAMES}
    for law in via[holder]:
        for x in set(law) & set(START_NAMES):
            candidates[x].add(law)
        for hidden in set(law) - {holder}:
            for other in via[hidden]:
                if len(set(law) & set(other)) != 1:
                    continue
                quartet = tuple(sorted((set(law) | set(other)) - {hidden}))
                if any(triple in laid for triple in combinations(quartet, 3)):
                    continue
                for name in set(quartet) & set(START_NAMES):
                    candidates[name].add(quartet)
    return {x: sorted(values, key=lambda k: (len(k), k)) for x, values in candidates.items()}


def checked_short(reader, holder, member, candidates):
    for support in candidates:
        projected = reader.table(support)
        if projected["kind"] == "bond":
            return projected | {"holder": holder, "member": member, "distance_at_most": len(support) - 1}
    return None


def geometry(stage, base, holder, claimed_fives=None, exhaustive_five=False):
    """Decide whole lower knots; never read a drawing or assume monotonic distance."""
    candidates = shorter_candidates(stage, holder)
    pairs = {}
    row_decisions = []
    claimed_fives = {} if claimed_fives is None else claimed_fives
    with exact.Projection(stage) as reader:
        for i, original in enumerate(base):
            short = next((p for x in original if (p := checked_short(reader, holder, x, candidates[x])) is not None), None)
            if short is not None:
                row_decisions.append({"index": i, "members": original, "status": "no", "smaller_bond": short})
                continue
            verdicts = []
            for x in original:
                if x not in pairs:
                    named = claimed_fives.get(x)
                    pairs[x] = exact.shortest(reader, (holder, x), 5 if exhaustive_five and not named else 4, named)
                verdicts.append(pairs[x])
            if any(p.get("bond_distance", 4) < 4 for p in verdicts):
                state = "no"
            elif all(p.get("bond_distance") == 4 for p in verdicts):
                state = "yes"
            elif any(p.get("no_bond_through_arity", 0) >= 5 or p["kind"] == "screened pair" for p in verdicts):
                state = "no"
            else:
                state = "unresolved"
            row_decisions.append({"index": i, "members": original, "status": state, "member_certificates": verdicts})
        models, queries = len(reader.states), reader.queries
    return {"pre_use_sha256": exact.stamp(stage), "holder": holder, "knots": row_decisions,
            "cases": dict(Counter(row["status"] for row in row_decisions)), "checked_raw_models": models,
            "supplemental_exact_queries": queries}


def read_calibrations():
    choice, base, births, prefix, control = earlier.load_selection(earlier.GROWTH / "selection.json")
    support = earlier.reading_choice(prefix, choice["holder"], choice["order"])
    actual, table, releases = earlier.verify_actual(choice, base, births, support, prefix, control)
    private = earlier.verify_private(choice, base, births, support, prefix, table, releases, control)
    below = geometry(prefix, base, choice["holder"])
    positive = archive.chains()["five_place"]
    if below["cases"] != {"no": 32} or positive["bond_distance"] != 4 or len(actual["indispensable"]) != 4 or private["panel"]["indispensable"]:
        raise ValueError("The previously known matched control or five-place geometry calibration failed")
    if later_uses(((0, 1, 2), (1, 2, 3), (2, 3, 4)), {2: 1, 3: 2}) != [(2, 2), (3, 2), (3, 3)]:
        raise ValueError("One using triple with multiple eligible holders was collapsed")
    return {"predecessor_sha256": earlier.SEALED_SHA, "case": choice["case"], "birth": choice["use"],
            "old_actual_releases": actual["indispensable"], "old_private_releases": private["panel"]["indispensable"],
            "old_matched_full_release_assignments": len(private["all_real_deletions_retained_before_private_join"])
            + len(private["other_polarity_extensions"]), "geometric_anti_witnesses": below,
            "calibration_five_place": positive, "multi_holder_unit_test": "passed"}


def audit_history_directory(directory):
    start = perf_counter()
    base = starting_knots()
    roster = {f"h{i:04d}" for i in range(COUNT)}
    if {path.stem for path in directory.glob("*.json")} != roster:
        raise ValueError("The raw history directory does not contain exactly the 100 frozen keys")
    audited = []
    for index in range(COUNT):
        path = directory / f"h{index:04d}.json"
        _, result = history(index, read(path), base)
        audited.append(result | {"file_sha256": file_sha(path)})
        if len(audited) % 10 == 0:
            print(f"Verified {len(audited)} raw histories", flush=True)
    totals = {"histories": len(audited), "births": HORIZON * len(audited),
              "uses": sum(len(row["uses"]) for row in audited),
              "terminal_twins": sum(row["terminal_twins"] for row in audited),
              "terminal_determined": sum(len(row["determination_boundaries"]) for row in audited),
              "terminal_undetermined": sum(row["terminal_undetermined"] for row in audited),
              "histories_with_uses": sum(bool(row["uses"]) for row in audited)}
    print(json.dumps(totals, indent=2))
    return {"source_start_sha256": archive.EXPECTED, "ordered_start_sha256": exact.stamp(base),
            "totals": totals, "seconds": round(perf_counter() - start, 6), "rows": audited}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--calibrate", action="store_true")
    action.add_argument("--histories", type=Path)
    args = parser.parse_args()
    if args.calibrate:
        put_receipt(HERE / "calibration.json", read_calibrations())
        print("Prior exact-five, distance-negative, matched-private and multi-holder checks pass.")
    else:
        put_receipt(HERE / "histories.json", audit_history_directory(args.histories))


if __name__ == "__main__":
    main()
