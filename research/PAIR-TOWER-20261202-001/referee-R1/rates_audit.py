"""Recount archived rate rows and reproduce both proposal implementations with an independent NAE gate."""

import argparse
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import combinations
from math import comb, log10
import json
from pathlib import Path
import random
import resource
from statistics import median
from time import perf_counter

import numpy as np
from pysat.solvers import Minisat22


HERE = Path(__file__).resolve().parent
STUDY = HERE.parent / "out"
CENSUS = HERE.parents[2] / "artifacts/GROW-COUNT-20261111-001A"
CENSUS = CENSUS / "GROW-COUNT-20261111-001A-E001_count_from_growth/census.json"
BIASES = (0.3, 0.6, 0.9)
FULL = np.uint64((1 << 64) - 1)


def load(path):
    return json.loads(path.read_text())


def archived_rates():
    result = {}
    for bias in BIASES:
        records = [r for start in (0, 100, 200)
                   for r in load(STUDY / f"rates_b{bias}_{start}.json")]
        assert [(r["b"], r["run"]) for r in records] == [(bias, i) for i in range(300)]
        result[bias] = records
    return result


def stage_checkpoints(final):
    return sorted(set(range(7, len(final) + 1, 7)) | {len(final)})


def schedule_counts(points):
    return dict(sorted(Counter(row["knots"] for _, row in points).items()))


def point_counts(points):
    signed = [(run, row) for run, row in points if row["sign pairs"]]
    four = [(run, row) for run, row in signed if row["most compatible"] >= 4]
    return {
        "checkpoints": len(points),
        "distinct runs": len({run for run, _ in points}),
        "checkpoint counts by number of knots": schedule_counts(points),
        "checkpoints with a strict bound triple": sum(row["strict bound triples"] > 0 for _, row in points),
        "checkpoints with a sign pair": len(signed),
        "distinct runs with a sign pair": len({run for run, _ in signed}),
        "checkpoints with a sign pair by number of knots": schedule_counts(signed),
        "checkpoints with at least four compatible triples through a sign": len(four),
        "distinct runs with at least four compatible triples through a sign": len({run for run, _ in four}),
        "checkpoints with at least five compatible triples through a sign": sum(
            row["most compatible"] >= 5 for _, row in signed
        ),
        "checkpoints with at least six compatible triples through a sign": sum(
            row["most compatible"] >= 6 for _, row in signed
        ),
        "unfinished screens": [(run, row) for run, row in signed if not row["screen finished"]],
        "binding sets found": [(run, row) for run, row in signed if row["binding sets"] > 0],
    }


def check_record(record):
    history = [tuple(knot) for knot in record["final stage"]]
    assert history[0] == (0, 1, 2)
    assert record["knots"] == len(history) <= 49
    assert record["stalled"] == (len(history) < 49)
    assert len(set(history)) == len(history)
    held_pairs = set()
    next_fresh = 0
    distinctions = {}
    for index, knot in enumerate(history, 1):
        assert len(knot) == len(set(knot)) == 3 and tuple(sorted(knot)) == knot
        knot_pairs = set(combinations(knot, 2))
        if index > 1:
            assert knot_pairs & held_pairs
            assert knot[-1] <= next_fresh
        held_pairs |= knot_pairs
        next_fresh = max(next_fresh, knot[-1] + 1)
        distinctions[index] = next_fresh
    assert [row["knots"] for row in record["rows"]] == stage_checkpoints(history)
    for row in record["rows"]:
        assert row["distinctions"] == distinctions[row["knots"]]
        assert row["sign pairs"] <= comb(row["strict bound triples"], 2)
        assert ("screen finished" in row) == bool(row["sign pairs"])
        assert ("binding sets" in row) == bool(row["sign pairs"])
        assert ("most compatible" in row) == bool(row["sign pairs"])
        if row["sign pairs"]:
            assert row["distinctions"] >= 15
            assert 2 <= row["most compatible"] <= row["strict bound triples"]
            assert row["most compatible"] >= 4 or not row["binding sets"]
        if row["strict bound triples"]:
            assert row["distinctions"] >= 9
    assert record["one layer"] == any(row["strict bound triples"] for row in record["rows"])
    assert record["two layers"] == any(row.get("binding sets", 0) for row in record["rows"])
    return distinctions


def proposal_bounds():
    result = {}
    for height in (1, 2):
        order = [tuple(knot) for knot in load(STUDY / f"tower_h{height}.json")["birth order (relabelled)"]]
        p = {b: Fraction(1) for b in (Fraction(3, 10), Fraction(3, 5), Fraction(9, 10))}
        held = set(order[0])
        pairs = set(combinations(order[0], 2))
        for target in order[1:]:
            for bias in p:
                raw = Fraction(0)
                for pair in pairs.intersection(combinations(target, 2)):
                    singleton = next(iter(set(target) - set(pair)))
                    if singleton not in held:
                        assert singleton == len(held)
                        raw += 1 if len(held) == 3 else 1 - bias
                    elif len(held) > 3:
                        raw += bias / len(held)
                p[bias] *= raw / len(pairs)
            held.update(target)
            pairs.update(combinations(target, 2))
        logs = {str(float(bias)): round(log10(weight.numerator) - log10(weight.denominator), 2)
                for bias, weight in p.items()}
        archived = load(STUDY / f"order_weight_h{height}.json")
        assert archived == logs
        result[height] = {"base-ten lower bounds": logs, "exact product of proposal chances": {
            str(float(b)): str(weight) for b, weight in p.items()
        }}
    return result


def recount():
    output = {"summary compared field by field": {}, "checkpoint denominators": {}}
    encountered = load(STUDY / "rates_summary.json")
    for bias, records in archived_rates().items():
        first = Counter()
        points = []
        final_sizes = []
        eligible_unread = 0
        runs_with_eligible_unread = 0
        for record in records:
            distinctions = check_record(record)
            final_sizes.append(distinctions[len(distinctions)])
            points.extend((record["run"], row) for row in record["rows"])
            first[str(next((row["knots"] for row in record["rows"] if row["strict bound triples"]), None))] += 1
            read_sizes = {row["knots"] for row in record["rows"]}
            unread = sum(v >= 27 and n not in read_sizes for n, v in distinctions.items())
            eligible_unread += unread
            runs_with_eligible_unread += unread > 0
        eligible = [(run, row) for run, row in points if row["distinctions"] >= 27]
        summaries = {
            "runs": len(records),
            "stalled before 49 knots": sum(record["stalled"] for record in records),
            "one layer by 49 knots (a strict bound triple)": len(records) - first["None"],
            "first seen at knots": dict(first),
            "free-reading binding sets by 49 knots": sum(record["two layers"] for record in records),
            "two-layer reading possible (27 or more distinctions) with a binding set": len(
                {run for run, row in eligible if row.get("binding sets", 0)}
            ),
            "final distinctions (min, median, max)": [min(final_sizes), median(final_sizes), max(final_sizes)],
            "runs reaching 27 distinctions": len({run for run, _ in eligible}),
        }
        assert encountered[str(bias)] == summaries
        output["summary compared field by field"][bias] = summaries
        output["checkpoint denominators"][bias] = {
            "all": point_counts(points), "at least 27 distinctions": point_counts(eligible),
            "49 knots": point_counts([(run, row) for run, row in points if row["knots"] == 49]),
            "49 knots and at least 27 distinctions": point_counts(
                [(run, row) for run, row in eligible if row["knots"] == 49]
            ),
            "unread accepted prefixes with at least 27 distinctions": eligible_unread,
            "runs with an unread accepted prefix with at least 27 distinctions": runs_with_eligible_unread,
            "stored seconds sum": round(sum(r["seconds"] for r in records), 1),
        }
    output["one-order proposal lower bounds"] = proposal_bounds()
    return output


def nae_clauses(laws):
    return [tuple(sign * (x + 1) for x in knot) for knot in laws for sign in (1, -1)]


@lru_cache(maxsize=60)
def query_roster(size):
    pairs = list(combinations(range(size), 2))
    triples = list(combinations(range(size), 3))
    return pairs, triples, np.array(pairs).T, np.array(triples).T


def model_signatures(sat, size):
    rng = random.Random(0)
    packed = [0] * size
    for sample in range(64):
        phases = rng.getrandbits(size)
        sat.set_phases([(i + 1) if (phases >> i) & 1 else -(i + 1) for i in range(size)])
        assert sat.solve()
        for i, value in enumerate(sat.get_model()[:size]):
            if value > 0:
                packed[i] |= 1 << sample
    return np.array(packed, dtype=np.uint64)


def faithful(laws):
    """The registered predicate, with an exact projected-word test up to complementation.

    Phase witnesses can skip a query but never stand in for a negative verdict.
    Unused names are unconstrained. Testing the held names therefore also
    suffices when the earlier census has incremented the name pool.
    """
    rename = {x: i for i, x in enumerate(sorted({x for knot in laws for x in knot}))}
    knots = {tuple(rename[x] for x in knot) for knot in laws}
    size = len(rename)
    pairs, triples, pair_ix, triple_ix = query_roster(size)
    with Minisat22(bootstrap_with=nae_clauses(knots)) as sat:
        if not sat.solve():
            return False
        packed = model_signatures(sat, size)
        difference = packed[pair_ix[0]] ^ packed[pair_ix[1]]
        for index in np.flatnonzero((difference == 0) | (difference == FULL)):
            x, y = pairs[index]
            y_literal = y + 1 if difference[index] == 0 else -(y + 1)
            if not sat.solve(assumptions=[-(x + 1), y_literal]):
                return False
        left = packed[triple_ix[0]] ^ packed[triple_ix[1]]
        right = packed[triple_ix[0]] ^ packed[triple_ix[2]]
        for bits, have in enumerate((~left & ~right, ~left & right, left & ~right, left & right)):
            for index in np.flatnonzero(have == 0):
                knot = triples[index]
                if knot not in knots:
                    x, y, z = knot
                    literals = [-(x + 1), (y + 1) if bits & 2 else -(y + 1), (z + 1) if bits & 1 else -(z + 1)]
                    if not sat.solve(assumptions=literals):
                        return False
    return True


def fresh_faithful(knots, x, y):
    """For a faithful stage, find an old pair whose two knots block the fresh addition.

    Old projections survive forgetting the new distinction. A new triple on
    some other pair loses a word only when that pair forces x and y equal to
    the proposed value of the fresh distinction. For a faithful stage, this
    happens precisely when the pair is disjoint from x,y and has each of
    them as a third distinction in a held knot. For unequal old-pair values
    either mate can be set freely. For an equal word either mate can be set
    freely unless the corresponding held knot forces the opposite value.
    """
    x_pairs = {tuple(v for v in knot if v != x) for knot in knots if x in knot and y not in knot}
    y_pairs = {tuple(v for v in knot if v != y) for knot in knots if y in knot and x not in knot}
    return x_pairs.isdisjoint(y_pairs)


def replay(bias, seed, cap, census=False, verify_fresh=False, max_attempts=None):
    rng = random.Random(seed)
    history = [(0, 1, 2)]
    knots = set(history)
    pairs = sorted(combinations(history[0], 2))
    held = set(history[0])
    width = 3
    rejection_count = 0
    attempts = 0
    cached = {}
    has_rejected_fresh = False
    first_fresh_refusal = None
    proposal_trace = []
    while len(knots) < cap and rejection_count < 400:
        if max_attempts is not None and attempts >= max_attempts:
            break
        attempts += 1
        rejection_count += 1
        x, y = rng.choice(pairs)
        previous_width = width
        z = rng.randrange(width) if rng.random() < bias and width > 3 else width
        candidate = tuple(sorted((x, y, z)))
        legal = len(set(candidate)) == 3 and candidate not in knots
        admissible = False
        if legal:
            if census:
                width = max(width, z + 1)
            if candidate not in cached:
                if z in held:
                    cached[candidate] = faithful(history + [candidate])
                else:
                    cached[candidate] = fresh_faithful(knots, x, y)
                    if verify_fresh:
                        assert cached[candidate] == faithful(history + [candidate])
            admissible = cached[candidate]
            if admissible:
                history.append(candidate)
                knots.add(candidate)
                held.update(candidate)
                pairs = sorted(set(pairs).union(combinations(candidate, 2)))
                width = max(width, z + 1)
                rejection_count = 0
                cached.clear()
            elif z not in held:
                has_rejected_fresh = True
                if first_fresh_refusal is None:
                    first_fresh_refusal = {"attempt": attempts, "held knots": len(knots), "proposal": candidate}
        if max_attempts is not None:
            proposal_trace.append({"attempt": attempts, "pool width before proposal": previous_width,
                                   "proposal": candidate, "accepted": admissible, "pool width after proposal": width})
    return {"history": history, "width": width, "attempts": attempts, "stalled": len(knots) < cap,
            "any fresh refusal": has_rejected_fresh, "first fresh refusal": first_fresh_refusal,
            "proposal trace": proposal_trace}


def rates_seed(bias, run):
    return 20261202 + 1000 * int(10 * bias) + run


def rates_replay(runs, verify_fresh=False, cap=49):
    output = {}
    for bias, rows in archived_rates().items():
        matches = Counter()
        refusals = []
        started = perf_counter()
        for record in rows[:runs]:
            run = record["run"]
            result = replay(bias, rates_seed(bias, run), cap, verify_fresh=verify_fresh)
            archived = [tuple(knot) for knot in record["final stage"]]
            assert result["history"] == archived[:cap], (bias, run, result["history"], archived)
            if cap == 49:
                assert result["stalled"] == record["stalled"]
            matches["runs whose ordered history matched"] += 1
            matches["matched accepted stages including founder"] += len(result["history"])
            matches["replayed proposal attempts"] += result["attempts"]
            matches["matched checkpoint starts"] += len(stage_checkpoints(result["history"]))
            if result["any fresh refusal"]:
                refusals.append((run, result["first fresh refusal"]))
        output[bias] = dict(matches, **{"knot cap": cap, "runs with fresh refusal": len(refusals),
                                       "first fresh refusals": refusals, "seconds": perf_counter() - started})
    return output


def common_prefix_length(left, right):
    return next((i for i, (a, b) in enumerate(zip(left, right)) if a != b), min(len(left), len(right)))


def census_replay(runs, cap=80):
    """Replay a prefix of each original free NAE seed list against its own archive."""
    records = [r for r in load(CENSUS)["runs"] if r["rule"] == "free" and r["law"] == "NAE"]
    output = {}
    for bias in BIASES:
        by_bias = sorted((r for r in records if r["bias"] == bias), key=lambda r: r["seed"])
        matches = Counter()
        nonmatching_held = []
        started = perf_counter()
        for record in by_bias[:runs]:
            run = record["seed"]
            seed = 20261115 + 100 * BIASES.index(bias) + run
            actual = replay(bias, seed, cap, census=True)
            declared = replay(bias, seed, cap)
            if cap == 80:
                assert sorted(actual["history"]) == [tuple(knot) for knot in record["T"]]
                assert actual["width"] == record["V"]
                assert actual["attempts"] == record["accepted"] + record["rejected by faithfulness"] + record["rejected by rule"]
                matches["archived census runs matched"] += 1
            matches["compared runs"] += 1
            matches["different ordered histories"] += actual["history"] != declared["history"]
            matches["different held distinction counts"] += (
                len({x for knot in actual["history"] for x in knot}) !=
                len({x for knot in declared["history"] for x in knot})
            )
            matches["different final numbers of knots"] += len(actual["history"]) != len(declared["history"])
            if actual["history"] != declared["history"]:
                first = common_prefix_length(actual["history"], declared["history"])
                nonmatching_held.append({"seed": run, "first different knot number": first + 1,
                                         "census next knot": next(iter(actual["history"][first:first + 1]), None),
                                         "declared rule next knot": next(iter(declared["history"][first:first + 1]), None),
                                         "census number of knots": len(actual["history"]),
                                         "declared rule number of knots": len(declared["history"]),
                                         "census width": actual["width"],
                                         "census held distinctions": len({x for knot in actual["history"] for x in knot}),
                                         "first discarded fresh proposal": actual["first fresh refusal"]})
        output[bias] = dict(matches, **{"knot cap": cap, "different histories": nonmatching_held,
                                       "seconds": perf_counter() - started})
    return output


def seeded_counterexample():
    """Check the fourth-knot divergence at the first seed at bias 0.9."""
    bias, run, seed = 0.9, 0, 20261315
    actual = replay(bias, seed, 4, census=True, verify_fresh=True, max_attempts=60)
    declared = replay(bias, seed, 4, verify_fresh=True, max_attempts=60)
    assert len(actual["history"]) == len(declared["history"]) == 4
    assert common_prefix_length(actual["history"], declared["history"]) == 3
    return {"closing bias": bias, "registered census seed": run, "random seed": seed,
            "first differing knot number including founder": 4, "census": actual, "declared rule": declared}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("archive", "growth", "census"))
    parser.add_argument("--runs", type=int, default=1, help="take this prefix of the seed order at each bias")
    parser.add_argument("--cap", type=int, help="use this knot cap instead of the archived one")
    parser.add_argument("--check-fresh", action="store_true", help="also check new-distinction decisions directly")
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    assert args.output.parent.resolve() == HERE
    started = perf_counter()
    if args.action == "archive":
        result = recount()
    elif args.action == "growth":
        result = rates_replay(args.runs, args.check_fresh, args.cap or 49)
    else:
        result = {"census comparison": census_replay(args.runs, args.cap or 80),
                  "seeded counterexample": seeded_counterexample()}
    args.output.write_text(json.dumps({"result": result, "wall seconds": perf_counter() - started,
                                      "peak resident kibibytes": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss},
                                     indent=2) + "\n")
    print(args.output, round(perf_counter() - started, 3), flush=True)


if __name__ == "__main__":
    main()
