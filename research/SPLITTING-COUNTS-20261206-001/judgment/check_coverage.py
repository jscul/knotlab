"""Audit whole-history scores and ten-step eligibility outside the chosen roots."""
from collections import defaultdict, deque
from fractions import Fraction
from gzip import open as gzip_open
from itertools import combinations
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
EPIC = HERE.parent.name
bank = next((ROOT / "experiments" / (EPIC + "C")).glob("*-E001_*"))
sys.path.insert(0, str(bank))
import patterns


def read_child(letter, name):
    return next((ROOT / "artifacts" / (EPIC + letter)).glob("*/" + name))


def average(values):
    return sum(values) / len(values)


def refit():
    with gzip_open(read_child("B", "summary.json.gz"), "rt") as handle:
        archive = json.load(handle)
    rates = defaultdict(list)
    for key, frame in archive["observations"].items():
        if key.startswith("d3-"):
            rates[frame["history"]].append(Fraction(frame["positive"], frame["roles"]))
    brier, frame_error = [], []
    for held, actuals in rates.items():
        pred = average([average(values) for k, values in rates.items() if k != held])
        brier.append(average([p * (1 - pred)**2 + (1 - p) * pred**2 for p in actuals]))
        frame_error.append(average([(p - pred)**2 for p in actuals]))
    scores = dict(role_brier=str(average(brier)), open_fraction_squared_error=str(average(frame_error)))
    fitted = archive["original_word_fits"]["all_seven"]["fits"]
    for key, score in scores.items():
        assert score == fitted["history_mean"][key]["fraction"] == fitted["hidden_count"][key]["fraction"]
    return scores


def reachable(graph, root):
    steps = {root: 0}
    todo = deque([root])
    while todo:
        v = todo.popleft()
        for w in graph[v]:
            if w not in steps:
                steps[w] = steps[v] + 1
                todo.append(w)
    return steps


def check_manifest():
    with read_child("D", "observed/results.jsonl").open() as handle:
        roster = {row["case"]: row["result"] for row in map(json.loads, handle)}
    rows = []
    for p in patterns.load_patterns():
        registered = roster[p.key]
        assert registered["source_incidence_sha256"] == p.incidence_sha256
        graph = [set() for _ in range(p.n)]
        for knot in p.knots:
            for i,j in combinations(knot,2):
                graph[i].add(j)
                graph[j].add(i)
        remaining = set(range(p.n))
        result = []
        observed = {c["component"]: c for c in registered["observed"]["components"]}
        while remaining:
            root = min(remaining)
            distances = reachable(graph,root)
            remaining.difference_update(distances)
            rec = observed[root]
            assert rec["n"] == len(distances)
            if rec["enrolled_roots"]:
                witness = rec["enrolled_roots"][0]
                flag = max(reachable(graph,witness).values()) >= 10
                assert flag
                evidence = "enrolled center reaches ten"
            else:
                # Find a qualifying omitted center, or bound every center.
                witness = None
                max_radius = 0
                for v in distances:
                    e = max(reachable(graph,v).values())
                    max_radius = max(e,max_radius)
                    if e >= 10:
                        witness = v
                        break
                flag = witness is not None
                evidence = "eligible outside registered centers" if flag else f"diameter {max_radius}"
            result.append(dict(first_name=root,n=len(distances),enrolled=bool(rec["enrolled_roots"]),
                               eligible=flag,witness=witness,basis=evidence))
        rows.append(dict(view=p.key,components=result))
    return rows


if __name__ == "__main__":
    ledger = dict(scores_from_independent_history_arithmetic=refit(),component_coverage=check_manifest())
    (HERE / "coverage.json").write_text(json.dumps(ledger,indent=2) + "\n")
