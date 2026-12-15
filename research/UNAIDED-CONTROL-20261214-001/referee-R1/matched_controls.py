"""Matched removals on the four independently reconstructed free-history prefixes.

The primary control is uniform over earlier birth numbers other than the
direct inside births of any keeper for this loss. Match the *total* number
withheld through the dividing birth to within 10% of this keeper's total.
Enumerate that distribution. Report the probability of observing a return
on a draw, plus its fraction among legal replays with both queried names
available. These differ whenever the comparison becomes undefined.

From the repository root:
timeout 20m taskset -c CPU prlimit --as=8589934592 .venv/bin/python -B \
  research/UNAIDED-CONTROL-20261214-001/referee-R1/matched_controls.py \
  INPUT --output OUTPUT [--pilot] [--matched-only]
"""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from resource import RUSAGE_SELF, getrusage
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
RESULTS = HERE.parent / "results"
PRIOR = HERE.parents[1] / "SELF-ORGANIZE-20261214-001" / "referee-R1"
sys.path.insert(0, str(PRIOR))
from sample_engine import read_menus


SEED = tuple(range(1, 9))
RESTORED = "meet"
SEPARATE = "separate"


def report_pair(menu, pair):
    a, b = pair
    missing = (a not in menu) + (b not in menu)
    if missing:
        return f"missing_{missing}"
    return RESTORED if menu[a] & (1 << b) else SEPARATE


class History:
    def __init__(self, pairs, losses):
        self.losses = losses
        self.births = [SEED]
        self.parents = [()]
        self.menus = [read_menus(self.births)]
        self.t = len(pairs)
        self.evaluations = {}
        self.calls = 1
        issuer = dict.fromkeys(SEED, 0)
        for i, (x, y) in enumerate(pairs, 1):
            assert x != y and report_pair(self.menus[-1], (x, y)) == RESTORED, (i, x, y)
            self.parents.append(tuple(sorted({issuer[x], issuer[y]} - {0})))
            start = 9 + 6 * (i - 1)
            fresh = tuple(range(start, start + 6))
            issuer.update(dict.fromkeys(fresh, i))
            self.births.append((x, y, *fresh))
            self.menus.append(read_menus(self.births))
            self.calls += 1
        for pair in losses:
            assert report_pair(self.menus[-2], pair) == RESTORED, pair
            assert report_pair(self.menus[-1], pair) == SEPARATE, pair
        # All births that use names issued by a dropped birth, transitively.
        self.users = [set([i]) for i in range(self.t + 1)]
        for i in range(self.t, 0, -1):
            for parent in self.parents[i]:
                self.users[parent].update(self.users[i])
        self.users = [frozenset(x) for x in self.users]
        # Independent forward construction checks the drop-size enumeration
        # even for control births that receive no replay in matched-only mode.
        for root in range(1, self.t + 1):
            skipped = {root}
            dead = set(self.births[root][2:])
            for i in range(root + 1, self.t + 1):
                x, y, *issued = self.births[i]
                if x in dead or y in dead:
                    skipped.add(i)
                    dead.update(issued)
            assert skipped == self.users[root], root

    def inside(self, root):
        family = set(self.births[root][2:])
        direct = set()
        for i in range(root + 1, self.t + 1):
            x, y, *issued = self.births[i]
            if x in family and y in family:
                direct.add(i)
                family.update(issued)
        return frozenset(direct)

    def counterfactual(self, skipped):
        """Replay each retained payment legally; keep original issued name IDs."""
        skipped = frozenset(skipped)
        if skipped in self.evaluations:
            return self.evaluations[skipped]
        first = min(skipped, default=self.t + 1)
        knots = self.births[:first]
        menu = self.menus[first - 1]
        before = self.menus[-2] if first > self.t else None
        illegal_at = None
        for i in range(first, self.t + 1):
            if i == self.t:
                before = menu
            if i in skipped:
                continue
            row = self.births[i]
            if report_pair(menu, row[:2]) != RESTORED:
                illegal_at = i
                break
            knots.append(row)
            menu = read_menus(knots)
            self.calls += 1
        if illegal_at is None:
            assert before is not None
            after_states = [report_pair(menu, p) for p in self.losses]
        else:
            after_states = ["illegal"] * len(self.losses)
        row = {
            "retained_payments_legal": illegal_at is None,
            "first_illegal_birth": illegal_at,
            "dividing_birth_withheld": self.t in skipped,
            "before": [report_pair(before, p) for p in self.losses] if before is not None else None,
            "after": after_states,
        }
        self.evaluations[skipped] = row
        return row


def archive_rows(draw, seed, target):
    start, end = (1, 51) if seed <= 50 else (51, 101)
    name = f"keeper_{draw}_{start}_{end}_1600_L3_W40.json"
    rows = json.loads((RESULTS / name).read_bytes())
    return [r for r in rows if (r["seed"], r["t"]) == (seed, target)], name


def controls_in(earlier, size, users, width):
    return [j for j in earlier if abs(len(users[j]) - size) <= width]


def counts(history, controls, query):
    statuses = Counter()
    by_division = {"withheld": Counter(), "retained": Counter()}
    for j in controls:
        row = history.counterfactual(history.users[j])
        state = row["after"][query]
        statuses[state] += 1
        by_division["withheld" if row["dividing_birth_withheld"] else "retained"][state] += 1
    assert sum(statuses.values()) == len(controls)
    return {
        "tried": len(controls), "legal_both_available": statuses[RESTORED] + statuses[SEPARATE],
        "return": statuses[RESTORED], "both_available_separate": statuses[SEPARATE],
        "missing_one": statuses["missing_1"], "missing_both": statuses["missing_2"],
        "illegal": statuses["illegal"], "by_dividing_birth": by_division,
    }


def describe(history, omitted):
    return {"omitted": sorted(omitted), **history.counterfactual(omitted)}


def contrast(history, earlier, records, root, query):
    keepers = {o: d for o, d in records.items() if d["result"]["after"][query] == RESTORED}
    direct = set().union(*(d["inside"] for d in keepers.values()))
    all_dropped = set().union(*(d["result"]["omitted"] for d in keepers.values()))
    exclusions = {
        "other_than_inside": [j for j in earlier if j not in direct],
        "all_earlier": earlier,
        "outside_all_keeper_omissions": [j for j in earlier if j not in all_dropped],
        "disjoint_from_all_keeper_omissions": [j for j in earlier if history.users[j].isdisjoint(all_dropped)],
    }
    keeper = records[root]
    size = len(keeper["result"]["omitted"])
    width = max(1, size // 10)
    extras = size - len(keeper["inside"])
    other = exclusions["other_than_inside"]
    bands = {
        "primary": controls_in(other, size, history.users, width),
        "exact": controls_in(other, size, history.users, 0),
        "twenty_percent": controls_in(other, size, history.users, max(1, size // 5)),
        # Study's column counts additional users only and excludes direct births.
        "matching_additional_users": controls_in(other, extras + 1, history.users, max(1, extras // 10)),
    }
    bands.update({
        name: controls_in(pool, size, history.users, width)
        for name, pool in exclusions.items() if name != "other_than_inside"
    })
    nearest_width = min(abs(len(history.users[j]) - size) for j in other)
    bands["nearest_total"] = controls_in(other, size, history.users, nearest_width)
    row = {
        "pair": list(history.losses[query]), "query_index": query, "closure_birth": root,
        "inside": keeper["inside"], "all_keepers": sorted(keepers), "size": size,
        "primary_width": width, "additional_users": extras, "nearest_width": nearest_width,
        "keeper_dividing_birth_withheld": keeper["result"]["dividing_birth_withheld"],
        "bands": {},
    }
    for label, pool in bands.items():
        row["bands"][label] = {"births": pool, **counts(history, pool, query)}
    return row


def analyze(event, pilot, matched_only):
    started = perf_counter()
    draw, seed, t = event["draw"], event["seed"], event["birth"]
    pairs = event["ordered_pairs"]
    assert len(pairs) == t
    rows, archive = archive_rows(draw, seed, t)
    assert rows
    losses = [tuple(r["pair"]) for r in rows]
    assert [tuple(pair) for pair in event["losses"]] == losses
    history = History(pairs, losses)
    roots = {k["closure"] for r in rows for k in r["keepers"]}
    candidates = {}
    for root in sorted(roots):
        inside = history.inside(root)
        omitted = frozenset.union(*(history.users[d] for d in inside))
        candidates[root] = {"inside": sorted(inside), "result": describe(history, omitted)}
    for q, row in enumerate(rows):
        for advertised in row["keepers"]:
            candidate = candidates[advertised["closure"]]
            outcome = candidate["result"]["after"][q]
            assert {"keeper": outcome == RESTORED, "not a keeper": outcome in (SEPARATE, "missing_1", "missing_2"),
                    "replay illegal": outcome == "illegal"}[advertised["outcome"]], (draw, seed, t, row)
            assert len(candidate["inside"]) == advertised["inside_births"]
            assert len(candidate["result"]["omitted"]) == advertised["dropped_users"] + len(candidate["inside"])
    for quoted in event["keepers"]:
        candidate = candidates[quoted["closure_birth"]]
        q = losses.index(tuple(quoted["loss"]))
        assert set(candidate["inside"]) == set(quoted["inside_births"])
        assert set(candidate["result"]["omitted"]) == set(quoted["omitted_births"])
        assert (candidate["result"]["after"][q] == RESTORED) == quoted["keeper"]
    earlier = range(1, t)
    if pilot:
        # Separate small and large removals for a conservative direct cost estimate.
        chosen = sorted({1, max(2, t // 6), max(2, t // 3), max(2, t // 2), t - 1})
        control_rows = {j: describe(history, history.users[j]) for j in chosen}
        comparisons = []
        shared = []
    else:
        comparisons = [
            contrast(history, earlier, candidates, k["closure"], q)
            for q, row in enumerate(rows) for k in row["keepers"] if k["outcome"] == "keeper"
        ]
        shared = []
        for root, other in combinations(sorted(roots), 2):
            common_queries = [q for q in range(len(rows)) if all(
                candidates[o]["result"]["after"][q] == RESTORED for o in (root, other))]
            if not common_queries:
                continue
            left, right = (set(candidates[o]["result"]["omitted"]) for o in (root, other))
            common = left & right
            # The intersection and union of user-closed sets are user-closed.
            assert all(history.users[i] <= common for i in common)
            minimal_common = sorted(j for j in common if not common.intersection(history.parents[j]))
            shared.append({
                "closure_births": [root, other], "query_indices_kept_by_both": common_queries,
                "shared_only": describe(history, common), "both": describe(history, left | right),
                "earliest_independent_shared_births": minimal_common,
                "each_shared_birth_without_a_shared_input": {
                    j: describe(history, history.users[j]) for j in minimal_common},
            })
        chosen = (sorted({j for c in comparisons for b in c["bands"].values() for j in b["births"]})
                  if matched_only else earlier)
        control_rows = {
            j: {"size": len(history.users[j]), "omitted": sorted(history.users[j]), **history.counterfactual(history.users[j])}
            for j in chosen
        }
    return {
        "draw": draw, "seed": seed, "birth": t, "losses_in_archive_order": losses,
        "archive": archive, "inside_and_omitted_match_reconstructed_tapes": True,
        "candidates": candidates, "original": describe(history, set()),
        "dividing_birth_only": describe(history, {t}), "keeper_comparisons": comparisons,
        "keepers_in_common": shared, "single_earlier_birth_controls": control_rows,
        "all_earlier_sizes": {j: len(history.users[j]) for j in earlier},
        "menu_calls": history.calls, "seconds": round(perf_counter() - started, 3),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("tapes", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--matched-only", action="store_true")
    parser.add_argument("--case", nargs=2, metavar=("DRAW", "SEED"))
    args = parser.parse_args()
    events = json.loads(args.tapes.read_bytes())["events"]
    if args.case:
        events = [e for e in events if (e["draw"], str(e["seed"])) == tuple(args.case)]
    assert events
    result = {"pilot": args.pilot, "matched_only": args.matched_only,
              "weighting": "uniform qualifying earlier births, conditional on this keeper and this sampled loss",
              "matching": "total dropped through division within floor(10 percent); minimum width 1 birth",
              "primary_exclusion": "all direct inside births of any keeper of this loss",
              "events": []}
    started = perf_counter()
    for event in events:
        row = analyze(event, args.pilot, args.matched_only)
        result["events"].append(row)
        print(f"{row['draw']}/{row['seed']}/{row['birth']} {row['seconds']} seconds "
              f"{row['menu_calls']} incidence readings", flush=True)
    paths = {Path(__file__), PRIOR / "sample_engine.py", args.tapes,
             *(RESULTS / row["archive"] for row in result["events"])}
    result["sha256"] = {p.name: sha256(p.read_bytes()).hexdigest() for p in sorted(paths)}
    result["seconds"] = round(perf_counter() - started, 3)
    result["peak_KiB"] = getrusage(RUSAGE_SELF).ru_maxrss
    args.output.write_text(json.dumps(result, indent=1) + "\n")


if __name__ == "__main__":
    main()
