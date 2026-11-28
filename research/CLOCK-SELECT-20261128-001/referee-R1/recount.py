"""Rebuild the closing knot's pairs from archived growth, then compare the records.

The shared code supplies only starting data, sampling, and growth. Eligibility
is checked using the holders present in the actual decision round, commutation
uses products of the actual knot supports, and signs use cancellation in the
ordered word. Whole choices are counted independently, including the empty
selection distinction and the earlier referee's census classification.
"""

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import reduce
import gzip
from hashlib import sha256
from itertools import combinations, product
import json
from operator import xor
from pathlib import Path
import resource
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
RESEARCH = STUDY.parent
ENGINE_PATH = RESEARCH / "FORBID-EDITS-20261126-001"
PRIOR_ROWS = RESEARCH / "NATIVE-CARRY-20261128-001/referee-R1/population_rows.jsonl.gz"
POPULATIONS = ("census starts", "extension", "second sample")
SAMPLE_SIZES = (6, 7, 8)

sys.path.insert(0, str(ENGINE_PATH))
import forbid


def rosters(prefix):
    census = json.loads((ENGINE_PATH / "starts.json").read_text())
    yield "census starts", enumerate(census[:prefix]), 4, 40
    for name, seed, size in (("extension", 20261126, 1000), ("second sample", 20261200, 10000)):
        count = size if prefix is None else min(prefix, size)
        rows = []
        for offset, n in enumerate(SAMPLE_SIZES):
            sample = forbid.sampled(n, count, seed + n)
            rows.extend(enumerate(sample, offset * size))
        yield name, rows, 10, 3000


def holders(stage):
    out = defaultdict(list)
    for knot, places in enumerate(stage):
        for distinction in places:
            out[distinction].append(knot)
    return out


def grow(start, rounds, cap):
    stages = [forbid.supports_of(start)]
    births = []
    while any(len(owners) == 1 for owners in holders(stages[-1]).values()):
        if len(births) == rounds:
            return "round limit", stages, births
        after, status, made = forbid.grown(stages[-1], "parity", "ordinary")
        if status == "stalled":
            return status, stages, births
        if len(after) > cap:
            return "knot limit", stages, births
        assert status == "funded" and tuple(after[:len(stages[-1])]) == stages[-1]
        stages.append(tuple(after))
        births.append(made)
    return ("closed" if births else "initially closed"), stages, births


def ordered_pair(a, b):
    return (a, b) if a < b else (b, a)


def decision_rounds(stages):
    appeared, completed = {}, {}
    decision = defaultdict(set)
    for round_no, stage in enumerate(stages):
        current = holders(stage)
        new = current.keys() - appeared.keys()
        appeared.update(dict.fromkeys(new, round_no))
        for d, owners in current.items():
            assert len(owners) <= 2
            if len(owners) == 2:
                completed.setdefault(d, round_no)
        for left in new:
            for right, right_owners in current.items():
                if right == left or (right in new and right < left):
                    continue
                if (left in completed or right in completed) and set(current[left]).isdisjoint(right_owners):
                    decision[round_no].add(ordered_pair(left, right))
    return appeared, completed, decision


def mates_of(selection):
    mates = defaultdict(int)
    for left, right in selection:
        mates[left] |= 1 << right
        mates[right] |= 1 << left
    return mates


def word_sign(stage, mates, order):
    """Cancel the second occurrence against its first, moving past open values."""
    unmatched = []
    open_values = set()
    sign = 0
    for knot in order:
        for d in stage[knot]:
            if d in open_values:
                past = unmatched.index(d)
                for other in unmatched[past + 1:]:
                    sign ^= (mates[d] >> other) & 1
                unmatched.pop(past)
                open_values.remove(d)
            else:
                unmatched.append(d)
                open_values.add(d)
    assert not unmatched
    return sign


@dataclass
class Measurement:
    count: int
    cross_counts: Counter
    raw_sign: int

    @property
    def odd_cross_pairs(self):
        return [pair for pair, count in self.cross_counts.items() if count % 2]

    @property
    def commutes(self):
        return not self.odd_cross_pairs

    @property
    def sign(self):
        return self.raw_sign if self.commutes else None


def measure(stage, selection):
    mates = mates_of(selection)
    supports = [sum(1 << d for d in places) for places in stage]
    cross = Counter()
    for u, v in combinations(range(len(stage)), 2):
        multiplicity = sum((mates[d] & supports[v]).bit_count() for d in stage[u])
        if multiplicity:
            cross[u, v] = multiplicity
    return Measurement(len(selection), cross, word_sign(stage, mates, range(len(stage))))


def record_selection(measurement):
    return {"commutes": measurement.commutes, "sign": measurement.sign}


def rank_and_odd(columns):
    """Eliminate commutation bits and retain the sign as an extra bit."""
    pivots = {}
    odd = False
    for column in columns:
        while (level := column.bit_length()) > 1:
            if level not in pivots:
                pivots[level] = column
                break
            column ^= pivots[level]
        odd |= column == 1
    return len(pivots), odd


def encode_pairs(n_knots, owner, unheld):
    commutation_bit = {p: 1 << (i + 1) for i, p in enumerate(combinations(range(n_knots), 2))}
    encoded = {}
    for pair in unheld:
        left, right = map(owner.__getitem__, pair)
        involved = sum(1 << k for k in left + right)
        crosses = list(product(left, right))
        inversions = sum(a > b for a, b in crosses) % 2
        encoded[pair] = involved, inversions | sum(commutation_bit[ordered_pair(a, b)] for a, b in crosses)
    return encoded


def whole_choices(n_knots, encoded, eligible):
    """Accumulate each four-holder contribution over all its supersets."""
    n_subsets = 1 << n_knots
    all_knots = n_subsets - 1
    by_holders = defaultdict(int)
    for involved, column in encoded.values():
        by_holders[involved] ^= column
    signatures = [0] * n_subsets
    nonempty = bytearray(n_subsets)
    for involved, column in by_holders.items():
        free = all_knots ^ involved
        extra = free
        while True:
            subset = extra | involved
            nonempty[subset] = 1
            signatures[subset] ^= column
            if not extra:
                break
            extra = (extra - 1) & free

    sizes = {"odd": Counter(), "even": Counter()}
    minimal = []
    odd_with_forbidden = 0
    forbidden_masks = {involved for pair, (involved, _) in encoded.items() if pair not in eligible}
    for subset, signature in enumerate(signatures):
        if not nonempty[subset] or signature >= 2:
            continue
        sizes["odd" if signature else "even"][str(subset.bit_count())] += 1
        if not any(smaller & subset == smaller for smaller in minimal):
            minimal.append(subset)
        if signature and any(mask & subset == mask for mask in forbidden_masks):
            odd_with_forbidden += 1
    birth_rank, birth_odd = rank_and_odd(encoded[pair][1] for pair in eligible)
    whole_rank, whole_odd = rank_and_odd(column for _, column in encoded.values())
    natural = reduce(xor, (encoded[pair][1] for pair in eligible), 0)
    odd_minimal = sum(signatures[subset] for subset in minimal)
    return {
        "subsets checked": n_subsets,
        "whole-choice sets by sign and size": sizes,
        "whole closure sign": signatures[-1] if nonempty[-1] and signatures[-1] < 2 else None,
        "minimal sets": sorted((tuple(k for k in range(n_knots) if subset & (1 << k)), signatures[subset])
                               for subset in minimal),
        "odd nonminimal sets": sum(sizes["odd"].values()) - odd_minimal,
        "birth choices attain odd": birth_odd,
        "birth choices: free directions": len(eligible) - birth_rank,
        "whole choices attain odd": whole_odd,
        "whole choices: free directions": len(encoded) - whole_rank,
        "locally decidable pairs": len(eligible),
        "unheld pairs": len(encoded),
        "natural rule closing sign": natural if natural < 2 else None,
        "odd whole-choice sets including a birth-forbidden cell": odd_with_forbidden,
    }


def item3_counts(n, parents, start_meetings):
    meetings = Counter(ordered_pair(*ends) for ends in start_meetings)
    degree = Counter(k for ends in start_meetings for k in ends)
    to_newborn = Counter()
    to_start = Counter()
    for parent in parents:
        for u in range(n):
            if parent == u:
                continue
            pair = ordered_pair(parent, u)
            multiplicity = degree[u] - meetings[pair]
            if multiplicity:
                to_newborn[u, n] += multiplicity
                to_start[pair] += multiplicity
    return to_newborn + to_start, degree


def round_profiles(eligible, appeared, completed, encoded):
    """Test choices that depend only on both distinctions' birth/completion rounds."""
    classes = defaultdict(set)
    for left, right in eligible:
        key = tuple(sorted(((appeared[left], completed[left]), (appeared[right], completed[right]))))
        classes[key].add((left, right))
    classes = sorted(classes.items())
    vectors = [reduce(xor, (encoded[pair][1] for pair in group), 0) for _, group in classes]
    _, odd_possible = rank_and_odd(vectors)
    if odd_possible:
        for size in range(1, len(vectors) + 1):
            for picks in combinations(range(len(vectors)), size):
                if reduce(xor, (vectors[i] for i in picks), 0) == 1:
                    return [classes[i][0] for i in picks]
        raise AssertionError("the odd dependency has no witness")
    return None


def read_closure(stages, closing_inputs):
    final = stages[-1]
    end, n = len(stages) - 1, len(stages[0])
    owner = holders(final)
    assert all(len(ends) == 2 for ends in owner.values())
    appeared, completed, decisions = decision_rounds(stages)
    eligible = set().union(*decisions.values())
    unheld = {pair for pair in combinations(sorted(owner), 2)
              if set(owner[pair[0]]).isdisjoint(owner[pair[1]])}
    assert eligible <= unheld
    selected = {pair for pair in eligible if closing_inputs.intersection(pair)}
    by_completion = {d for d, r in completed.items() if r == end}
    assert closing_inputs == by_completion
    newest = decisions[end - 1]
    count = measure(final, selected)
    knot_count = len(final)
    orders = (
        tuple(range(1, knot_count, 2)) + tuple(range(0, knot_count, 2)),
        tuple(range(0, knot_count, 2)) + tuple(reversed(range(1, knot_count, 2))),
    )
    mates = mates_of(selected)
    same_sign = all(word_sign(final, mates, order) == count.raw_sign for order in orders)
    result = {
        "rounds": end, "knots": knot_count, "start knots": n, "closing births": knot_count - len(stages[-2]),
        "eligible": len(eligible), "nothing born in the closing round": max(appeared.values()) < end,
        "K": {"pairs": len(selected)},
    }
    if count.count:
        result["K"].update(record_selection(count), **{
            "order independent": same_sign if count.commutes else None,
            "pairs of knots at an odd count": len(count.odd_cross_pairs),
        })
    detail = {
        "latest birth round": max(appeared.values()),
        "next round completes every loose distinction": all(completed[d] in (b, b + 1)
                                                           for d, b in appeared.items()),
        "decision round counts": {i: len(group) for i, group in decisions.items()},
        "odd cross pairs": count.odd_cross_pairs,
    }
    if end > 1:
        result["K equals the decision-round pairs"] = selected == newest
    else:
        start_meetings = [ends for d, ends in owner.items() if completed[d] == 0]
        from_start = {pair for pair in unheld if not closing_inputs.intersection(pair)}
        result["decision-round pairs are all unheld pairs, K plus the start knots' whole choice"] = (
            unheld == newest == selected | from_start and not selected & from_start
        )
        initial = measure(final, from_start)
        natural = measure(final, eligible)
        result["natural rule"] = record_selection(natural) if eligible else {"commutes": None, "sign": None}
        result["start knots' whole choice"] = {"pairs": len(from_start), **record_selection(initial)}
        detail["start choice empty"] = not from_start
        active_knots = {k for pair in selected for d in pair for k in owner[d]}
        whole_on_active = {pair for pair in unheld if all(k in active_knots for d in pair for k in owner[d])}
        detail["item 2 whole choice equivalence"] = (whole_on_active == selected) == (not from_start)
        detail["additivity eligible"] = natural.commutes and initial.commutes
        detail["additivity cross counts and raw sign"] = (
            natural.cross_counts == count.cross_counts + initial.cross_counts
            and natural.raw_sign == count.raw_sign ^ initial.raw_sign)
        detail["all three commute"] = natural.commutes and initial.commutes and count.commutes
        if len(final) == n + 1 and count.count:
            parent_list = [owner[d][0] for d in closing_inputs]
            parents = set(parent_list)
            assert len(parent_list) == len(parents)
            detail["closing parents"] = parent_list
            if not detail["item 2 whole choice equivalence"]:
                detail["item 2 whole choice witness"] = {
                    "start supports": stages[0], "closing inputs": sorted(closing_inputs), "K": sorted(selected),
                    "start choice": sorted(from_start), "active knots": sorted(active_knots),
                    "whole choice on active knots": sorted(whole_on_active),
                }
            expected, degree = item3_counts(n, parents, start_meetings)
            result["item 3 agrees"] = count.cross_counts == expected
            result["newborn meets every start knot"] = len(parents) == n
            if len(parents) == n:
                standard_counts = {(u, n): (n - 2) * degree[u] for u in range(n)}
                meeting_counts = Counter(ordered_pair(*pair) for pair in start_meetings)
                standard_counts.update({(u, v): degree[u] + degree[v] - 2 * meeting_counts[u, v]
                                        for u, v in combinations(range(n), 2)})
                detail["item 4 reduced counts agree"] = count.cross_counts == +Counter(standard_counts)
                parities = {degree[u] % 2 for u in range(n)}
                condition = parities == {0} or (parities == {1} and n % 2 == 0)
                result["item 4 commuting condition agrees"] = condition == count.commutes
                detail["start meetings"] = len(start_meetings)
                detail["start meeting counts"] = [degree[u] for u in range(n)]
                if count.commutes:
                    start_meeting_parity = len(start_meetings) % 2
                    correction = (n * (n - 1) // 2) % 2 if parities == {1} else 0
                    result["item 4 sign agrees"] = count.sign == (start_meeting_parity ^ correction)
                    detail["item 4 odd-count correction changes sign"] = bool(correction)
            if natural.commutes and initial.commutes:
                result["item 2 additivity agrees"] = count.commutes and count.sign == (natural.sign ^ initial.sign)
    encoded = encode_pairs(knot_count, owner, unheld)
    prior = whole_choices(knot_count, encoded, eligible)
    if end > 1:
        detail["odd witness by an unordered pair of birth/completion rounds"] = round_profiles(
            eligible, appeared, completed, encoded)
    return result, detail, selected, prior


def hand_closure(n, meetings):
    start = [[] for _ in range(n)]
    for d, (u, v) in enumerate(meetings):
        start[u].append(d)
        start[v].append(d)
    last = tuple(len(meetings) + u for u in range(n))
    for u, d in enumerate(last):
        start[u].append(d)
    start = tuple(map(tuple, start))
    return [start, start + (last,)], set(last)


def read_grown(stages, births):
    return read_closure(stages, {d for newborn in births[-1] for d in newborn["inputs"]})


def fixture_checks(census):
    fixtures = {}
    for i in (17, 5088):
        status, stages, births = grow(census[i], 4, 40)
        assert status == "closed"
        row, detail, selection, whole = read_grown(stages, births)
        fixtures[f"census start {i}"] = {
            "start supports": stages[0], "last knot": stages[-1][-1],
            "K": row["K"], "K distinction pairs": sorted(selection), "odd cross pairs": detail["odd cross pairs"],
            "whole-choice sets by sign and size": whole["whole-choice sets by sign and size"],
        }
    for n in (3, 4, 5, 6, 7):
        stages, last = hand_closure(n, [(u, (u + 1) % n) for u in range(n)])
        row, detail, selection, whole = read_closure(stages, last)
        fixtures[f"ring of {n} closed by a knot meeting all"] = {
            "K": row["K"], "item 4 reduced counts agree": detail["item 4 reduced counts agree"],
            "whole-choice sets by sign and size": whole["whole-choice sets by sign and size"],
        }
    stages, last = hand_closure(6, list(combinations(range(6), 2)))
    row, detail, selection, whole = read_closure(stages, last)
    fixtures["six start knots each meeting every other once, closed by one knot meeting all"] = {
        "K": row["K"], "start meetings": detail["start meetings"], "start meeting counts": detail["start meeting counts"],
        "item 4 sign agrees": row["item 4 sign agrees"],
        "item 4 odd-count correction changes sign": detail["item 4 odd-count correction changes sign"],
    }
    status, stages, births = grow(census[2408], 4, 40)
    model = forbid.ENGINE.J.S.from_junctions(stages[0])
    live = [k for k in model.live if model.loose(k)]
    groups = sorted(tuple(sorted(group)) for group in model.groups_among(live))
    demand = Counter(k for group in groups for k in group)
    fixtures["census start 2408, a ring of five with one loose distinction at each knot"] = {
        "status": status, "funded rounds": len(births), "start supports": stages[0],
        "groups": groups,
        "pairs excluded for lack of a common knot": [(u, v) for u, v in combinations(live, 2)
                                                    if not model.nbr[u] & model.nbr[v]],
        "loose distinctions": {k: len(model.loose(k)) for k in live},
        "shortages": {k: demand[k] - len(model.loose(k)) for k in live},
    }
    return fixtures


def key_rows(path, prior=False):
    by_key = {}
    with gzip.open(path, "rt") as source:
        for line in source:
            row = json.loads(line)
            if row["population"] not in POPULATIONS:
                assert prior and row["population"] == "census types"
                continue
            key = row["population"], row["start index" if prior else "index"]
            if key in by_key:
                raise ValueError(f"Duplicate closure key {key} in {path}")
            by_key[key] = row
    return by_key


def check_fields(actual, expected):
    return {k: {"rebuilt": actual.get(k), "archived": expected.get(k)}
            for k in actual.keys() | expected.keys()
            if k not in actual or k not in expected or actual[k] != expected[k]}


def compare_previous(row, prior, old):
    expected = dict((key, old[key]) for key in prior)
    if isinstance(expected["minimal sets"], str):
        expected["minimal sets"] = json.loads(expected["minimal sets"])
    expected["minimal sets"] = sorted((tuple(sorted(m["set"])), m["sign"]) for m in expected["minimal sets"])
    for key in ("rounds", "knots", "start knots"):
        prior[key] = row[key]
        expected[key] = old[key]
    return check_fields(prior, expected)


def population_count(rows):
    meets_all = [r for r in rows if r.get("newborn meets every start knot")]
    return {
        "closures": len(rows),
        "K nonempty": sum(r["K"]["pairs"] > 0 for r in rows),
        "K commutes": sum(r["K"].get("commutes") is True for r in rows),
        "K commutes, odd": sum(r["K"].get("sign") == 1 for r in rows),
        "newborn meets every start knot": len(meets_all),
        "of those, K commutes and closes odd": sum(r["K"].get("sign") == 1 for r in meets_all),
    }


def tabulate(populations):
    tables, further = {}, {}
    for name, rows in populations.items():
        r1 = [r for r in rows if r["rounds"] == 1]
        later = [r for r in rows if r["rounds"] > 1]
        groups = {"all": rows, "round 1": r1, "later rounds": later}
        extra = {}
        if name == "census starts":
            for kind in ("odd minimal", "odd nonminimal only", "none"):
                for label, part in (("round 1", r1), ("later", later)):
                    groups[f"attaining odd, {kind}, {label}"] = [r for r in part
                                                                if r["attains odd"] and r["kind"] == kind]
            groups["not attaining odd"] = [r for r in rows if not r["attains odd"]]
            for label, part in (("round 1", r1), ("later", later)):
                extra[f"not attaining odd, {label}"] = [r for r in part if not r["attains odd"]]
        for label, records in (groups | extra).items():
            extra[f"newborn meets every start knot, {label}"] = [
                r for r in records if r.get("newborn meets every start knot")]
        tables[name] = {group: population_count(part) for group, part in groups.items()}
        further[name] = {group: population_count(part) for group, part in extra.items()}
    return tables, further


def gate_counts(records):
    counters = Counter()
    bad = defaultdict(list)
    for row, detail in records:
        def tested(name, holds):
            counters[name] += 1
            if not holds:
                bad[name].append((row["population"], row["index"]))

        counters["closures"] += 1
        tested("nothing born in the closing round", row["nothing born in the closing round"])
        tested("every loose distinction completed in the next funded round",
               detail["next round completes every loose distinction"])
        tested("last round of births of distinctions", detail["latest birth round"] == row["rounds"] - 1)
        tested("one closing birth", row["closing births"] == 1)
        if row["K"].get("commutes"):
            tested("K sign agrees under three orders", row["K"]["order independent"])
        if row["rounds"] > 1:
            tested("later K equals the last decision round", row["K equals the decision-round pairs"])
            continue
        tested("round 1 decision pairs partition into K and start whole choice",
               row["decision-round pairs are all unheld pairs, K plus the start knots' whole choice"])
        tested("round 1 K is the entire choice on some set exactly when start choice empty",
               detail["item 2 whole choice equivalence"])
        if len(detail.get("closing parents", ())) == 1:
            counters["round 1 with a single closing parent"] += 1
        tested("round 1 exact addition of cross counts and raw signs", detail["additivity cross counts and raw sign"])
        if detail["start choice empty"]:
            counters["round 1 empty start choice"] += 1
        if detail["additivity eligible"]:
            tested("round 1 sign additivity when both choices commute", detail["all three commute"]
                   and row.get("item 2 additivity agrees", True))
            if detail["start choice empty"]:
                counters["round 1 sign additivity with empty start choice"] += 1
        if row["K"]["pairs"]:
            tested("round 1 item 3 exact formula", row.get("item 3 agrees", False))
        if row.get("newborn meets every start knot"):
            tested("round 1 item 4 reduced counts", detail["item 4 reduced counts agree"])
            tested("round 1 item 4 commuting condition", row["item 4 commuting condition agrees"])
            if row["K"]["commutes"]:
                tested("round 1 item 4 sign", row["item 4 sign agrees"])
                if detail["item 4 odd-count correction changes sign"]:
                    counters["round 1 item 4 case where correction changes sign"] += 1
    return {"counts": counters, "violations": dict(bad)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prefix", type=int, help="Benchmark this many starts per census or per sample size")
    parser.add_argument("--output", type=Path, default=HERE / "recount_counts.json")
    args = parser.parse_args()
    if args.prefix is not None and args.prefix < 1:
        parser.error("--prefix must be positive")
    started = perf_counter()
    archived = key_rows(STUDY / "rows.jsonl.gz")
    earlier = key_rows(PRIOR_ROWS, prior=True)
    seen = set()
    differences = defaultdict(list)
    populations = {}
    records = []
    metrics = {}
    digests = {}
    for name, starts, rounds, cap in rosters(args.prefix):
        before = perf_counter()
        outcomes = Counter()
        rows = []
        digest = sha256()
        for i, start in starts:
            status, stages, births = grow(start, rounds, cap)
            outcomes[status] += 1
            if status != "closed":
                continue
            key = name, i
            seen.add(key)
            row, detail, selected, whole = read_grown(stages, births)
            row.update(population=name, index=i)
            odd_minimal = any(sign for _, sign in whole["minimal sets"])
            if name == "census starts":
                odd_any = bool(whole["whole-choice sets by sign and size"]["odd"])
                row["attains odd"] = whole["birth choices attain odd"]
                row["kind"] = "odd minimal" if odd_minimal else "odd nonminimal only" if odd_any else "none"
            if key in archived:
                fields = check_fields(row, archived[key])
                if fields:
                    differences["study row fields"].append({"key": key, "fields": fields})
            if key in earlier:
                fields = compare_previous(row, whole, earlier[key])
                if fields:
                    differences["earlier whole-choice row fields"].append({"key": key, "fields": fields})
            digest.update((json.dumps((key, sorted(selected))) + "\n").encode())
            rows.append(row)
            records.append((row, detail))
        populations[name] = rows
        metrics[name] = {"statuses": outcomes, "replay seconds": round(perf_counter() - before, 3)}
        digests[name] = digest.hexdigest()
        print(f"{name}: {len(rows)} closures from {sum(outcomes.values())} starts in "
              f"{metrics[name]['replay seconds']:.3f}s", flush=True)
    census = json.loads((ENGINE_PATH / "starts.json").read_text())
    fixtures = fixture_checks(census)
    if args.prefix is not None:
        print(f"Prefix total {perf_counter() - started:.3f}s, "
              f"peak {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024:.1f} MiB", flush=True)
        if differences:
            print(json.dumps(differences, indent=2))
        return

    for name, keys in (("study", archived.keys()), ("earlier whole-choice replay", earlier.keys())):
        differences[f"{name} missing rebuilt keys"] = sorted(seen - keys)
        differences[f"{name} missing archived keys"] = sorted(keys - seen)
    table, extra = tabulate(populations)
    summary = json.loads((STUDY / "summary.json").read_text())
    differences["study P2"] = check_fields(table, summary["P2"])
    census_r1 = [r for r in populations["census starts"] if r["rounds"] == 1]
    natural = {
        "closures": len(census_r1),
        "commutes": sum(r["natural rule"]["commutes"] is True for r in census_r1),
        "odd": sum(r["natural rule"]["sign"] == 1 for r in census_r1),
        "empty": sum(r["natural rule"]["commutes"] is None for r in census_r1),
    }
    target = [r for r in populations["census starts"] if r["attains odd"] and r["kind"] == "none"]
    odd_at_target = [r["index"] for r in target if r["K"].get("sign") == 1]
    holds = all(r["rounds"] == 1 and r.get("newborn meets every start knot")
                for r in target if r["K"].get("sign") == 1)
    if summary["P1"]["holds"] != holds or [
        r["index"] for r in summary["P1"]["closures of the 986 where K commutes and closes odd"]
    ] != odd_at_target:
        differences["study P1"].append({"holds": holds, "odd at target": odd_at_target})
    for name, expected in summary["fixtures"].items():
        actual = {k: fixtures[name]["K"][k] for k in ("pairs", "commutes", "sign")}
        if actual != expected:
            differences["study ring fixtures"].append({"name": name, "rebuilt": actual, "archived": expected})
    profile_witnesses = []
    for row, detail in records:
        if witness := detail.get("odd witness by an unordered pair of birth/completion rounds"):
            profile_witnesses.append({"population": row["population"], "index": row["index"],
                                      "rounds": row["rounds"], "kind": row.get("kind"), "profiles": witness})
    output = {
        "growth": metrics,
        "closure rows rebuilt": len(seen),
        "archived clock-selection rows": len(archived),
        "archived earlier referee rows in the three grown populations": len(earlier),
        "selection pair roster digests": digests,
        "differences": dict(differences),
        "natural rule at round 1 in the census": natural,
        "gate counts": gate_counts(records),
        "item 2 whole choice counterexamples": [
            {"population": row["population"], "index": row["index"], **detail["item 2 whole choice witness"]}
            for row, detail in records if "item 2 whole choice witness" in detail],
        "fixtures": fixtures,
        "P1": {"target": len(target), "odd at target": odd_at_target, "holds, with no case if odd at target is empty": holds},
        "P2": table,
        "P2 further breakdowns": extra,
        "census start indices with odd K": [r["index"] for r in populations["census starts"] if r["K"].get("sign") == 1],
        "target census start indices whose K commutes": [r["index"] for r in target if r["K"].get("commutes")],
        "second sample draw indices whose K commutes": [r["index"] for r in populations["second sample"]
                                                       if r["K"].get("commutes")],
        "empty K by population": {name: [r["index"] for r in rows if not r["K"]["pairs"]]
                                  for name, rows in populations.items()},
        "later closures with an odd commuting choice from unions of birth/completion-round profiles": profile_witnesses,
        "peak MiB": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1),
        "wall seconds": round(perf_counter() - started, 3),
    }
    args.output.write_text(json.dumps(output, indent=2, sort_keys=True) + "\n")
    print(f"Wrote {args.output}, {output['wall seconds']}s and {output['peak MiB']} MiB peak", flush=True)


if __name__ == "__main__":
    main()
