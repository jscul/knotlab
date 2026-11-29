"""Recount the closed study from its final knots and recorded proposals.

All distance denominators, closure counts and curvature sums are computed from
knots. Shortcut numerators here are a tally of archived pair lists. The
separate shortcut replay checks them from the allowed states.
"""
from collections import Counter, defaultdict, deque
from itertools import combinations
from pathlib import Path
import gzip
import json
import re
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
ROOT = STUDY.parents[1]
ARMS = ("kept ruler", "free growth")
FREEZE = "a152001e2"
CLOSE = "6133a07c4e"


def links(knots):
    adj = defaultdict(set)
    for a, b in knots:
        adj[a].add(b)
        adj[b].add(a)
    return adj


def distances(adj, start):
    found = {start: 0}
    todo = deque([start])
    while todo:
        x = todo.popleft()
        for y in adj[x] - found.keys():
            found[y] = found[x] + 1
            todo.append(y)
    return found


def describe(knots):
    at = defaultdict(list)
    pairs = Counter()
    for knot in knots:
        pairs.update(combinations(sorted(knot), 2))
        for x in knot:
            at[x].append(tuple(y for y in knot if x != y))
    co = links(pairs)
    closed = {}
    for x, pieces in at.items():
        adj = links(pieces)
        degrees = sorted(len(ns) for ns in adj.values())
        assert len(distances(adj, next(iter(adj)))) == len(adj)
        if degrees == [2] * len(adj):
            closed[x] = len(pieces)
        else:
            assert degrees == [1, 1] + [2] * (len(adj) - 2)
    assert set(pairs.values()) <= {1, 2}
    selvage = set(at) - set(closed)
    short = [x for x, k in closed.items() if k < 6]
    steps = Counter(d for x in at for y, d in distances(co, x).items() if y > x)
    euler = len(at) - len(pairs) + len(knots)
    curvature = sum(6 - k for k in closed.values()) + sum(3 - len(at[x]) for x in selvage)
    assert curvature == 6 * euler
    return {
        "knots": len(knots), "distinctions": len(at), "pairs": len(pairs),
        "closed": dict(sorted(Counter(closed.values()).items())),
        "selvage": dict(sorted(Counter(len(at[x]) for x in selvage).items())),
        "short, all neighbours closed": sum(not co[x] & selvage for x in short),
        "short-neighbour incidences": sum(len(co[x]) for x in short),
        "short-selvage incidences": sum(len(co[x] & selvage) for x in short),
        "Euler count": euler, "curvature in sixths": curvature,
        "three-step pairs": steps[3], "four-step pairs": steps[4],
        "maximum steps apart": max(steps),
    }


def pooled(rows):
    closed = Counter()
    for r in rows:
        closed.update(r["closed"])
    return {
        "bases": len(rows), "closed distinctions": sum(closed.values()),
        "by knot count": dict(sorted(closed.items())), "at six": closed[6],
        "below six": sum(n for k, n in closed.items() if k < 6),
        "bases without closed distinctions": sum(not r["closed"] for r in rows),
        "bases strictly below 80 knots": sum(r["knots"] < 80 for r in rows),
        **{k: sum(r[k] for r in rows) for k in (
            "three-step pairs", "four-step pairs", "three-step shortcuts", "four-step shortcuts",
            "short, all neighbours closed", "short-neighbour incidences", "short-selvage incidences")},
    }


def population(records):
    by_arm = {arm: [] for arm in ARMS}
    labelled_patterns = set()
    candidate_and_proposal = set()
    within_run = 0
    gate_samples = Counter()
    comparisons = Counter()
    by_bias = defaultdict(Counter)
    by_core_class = {arm: Counter() for arm in ARMS}
    fresh = Counter()
    for r in records:
        bias, seed = r["bias"], r["seed"]
        for arm in ARMS:
            base = r[arm]
            row = describe(base["T"])
            row.update({"bias": bias, "seed": seed})
            read = r[arm + " read"]
            for d, word in ((3, "three"), (4, "four")):
                pairs = [] if not read else read["by steps"][str(d)]["shortcuts"]
                distinct = {(q["x"], q["y"]) for q in pairs}
                assert len(pairs) == len(distinct)
                assert row[word + "-step pairs"] == (read["by steps"][str(d)]["pairs"] if read else 0)
                row[word + "-step shortcuts"] = len(distinct)
            by_arm[arm].append(row)
            for c in r[arm + " four-step cores"]:
                ks = c["counts of the cycles other than six it uses"]
                tags = [name for name, ok in (
                    ("short", any(k < 6 for k in ks)),
                    ("odd above six", any(k > 6 and k % 2 for k in ks)),
                    ("even above six", any(k > 6 and k % 2 == 0 for k in ks))) if ok]
                by_core_class[arm][" + ".join(tags)] += 1
                if seed >= 10:
                    fresh[arm + " four-step cores"] += 1
                    fresh["four-step cores meeting P2"] += bool(set(tags) & {"short", "odd above six"})
        seen = set()
        for proposal in r["kept ruler"]["ruler refusals"]:
            candidate = tuple(map(tuple, proposal["candidate"]))
            t = tuple(proposal["knot"])
            # Determine the closing directly by which distinctions leave the selvage.
            before = [u for u in candidate if u != t]
            before_counts = Counter(describe(before)["closed"])
            after_counts = Counter(describe(candidate)["closed"])
            changes = sorted((after_counts - before_counts).elements())
            assert not before_counts - after_counts and changes == sorted(proposal["would close"])
            seen.add(candidate)
            labelled_patterns.add(candidate)
            candidate_and_proposal.add((candidate, t))
            by_bias[bias]["refusals"] += 1
            by_bias[bias]["would close" if changes else "would not close"] += 1
            if changes:
                by_bias[bias]["would close at " + str(changes[0])] += 1
        if seed >= 10:
            fresh["refusal occurrences"] += len(r["refusal cores"])
            fresh["refusal cores meeting P1"] += sum(
                min(c["counts of the cycles other than six it uses"], default=6) < 6 for c in r["refusal cores"])
        within_run += len(seen)
        for key, value in r["gates"].items():
            comparisons[key.split(":")[-1].split(" on ")[0]] += int(value)
            m = re.search(r"on (\d+) pairs", key)
            if m:
                gate_samples[int(m[1])] += 1
    return {
        "population": {arm: {"all": pooled(rows), "past four": pooled([v for v in rows if v["knots"] > 4]),
                             "past four by bias": {bias: pooled([v for v in rows if v["bias"] == bias and v["knots"] > 4])
                                                   for bias in (0.6, 0.9)}, "rows": rows} for arm, rows in by_arm.items()},
        "refusal proposals by bias": by_bias, "distinct labelled candidates pooled": len(labelled_patterns),
        "distinct candidate and new knot pooled": len(candidate_and_proposal),
        "distinct labelled candidates within run, summed": within_run,
        "four-step core occurrences from stored labels": by_core_class,
        "seeds 10 through 19 only, both biases": fresh,
        "bases past four with every closed count even and at least six": {
            arm: [{key: row[key] for key in ("bias", "seed", "closed", "four-step pairs", "four-step shortcuts")}
                  for row in rows if row["knots"] > 4 and all(k >= 6 and k % 2 == 0 for k in row["closed"])]
            for arm, rows in by_arm.items()},
        "stored gate agreements": comparisons,
        "stored four-step sample sizes by number of bases": gate_samples,
        "stored four-step verdicts sampled": sum(n * freq for n, freq in gate_samples.items()),
    }


def cmd(*args):
    if args[0] == "git":
        args = ("git", "-c", "core.packedGitWindowSize=8m", "-c", "core.packedGitLimit=40m", *args[1:])
    p = subprocess.run(args, cwd=ROOT, capture_output=True, text=True, check=False)
    return p.returncode, p.stdout.strip(), p.stderr.strip()


def records_audit():
    rel = STUDY.relative_to(ROOT)
    readme = str(rel / "README.md")
    code = str(rel / "keptruler.py")
    paths = [str(rel / name) for name in ("README.md", "decision.md", "keptruler.py", "summary.json",
                                           "gates.json", "results.json.gz")]
    inputs = [code, "research/SHORT-CAUSE-20261128-001/shortcause.py",
              next(ROOT.glob("experiments/GROW-COUNT-20261111-001A/*/census.py")).relative_to(ROOT),
              next(ROOT.glob("experiments/KNOTS-ALONE-20261111-001A/*/knots_alone.py")).relative_to(ROOT)]
    frozen = cmd("git", "show", FREEZE + ":" + readme)[1]
    closed = cmd("git", "show", CLOSE + ":" + readme)[1]
    queries = [
        "growth that rejects knots creating shortcuts; growth keeping bond distance equal to steps plus one",
        "faithful growth with a further acceptance test on the grown pattern",
        "grown weave degrees closed distinctions selected by the law",
        "flat weave grown from a law cycles of six selected",
        "growth rejecting moves that break a reading three steps",
        "grown roster not-all-equal four-step bond distance short cycles free growth fidelity",
    ]
    tracker = (sys.executable, "-B", "scripts/track.py")
    response = {}
    for q in queries:
        rc, stdout, stderr = cmd(*tracker, "objects", q, "--until", "2026-11-29", "--exclude", STUDY.name,
                                 "--limit", "5", "--json")
        assert rc == 0, stderr
        response[q] = [x["epic"] for x in json.loads(stdout)["index"]]
    gate = cmd(*tracker, "objects-gate", readme)
    expr = "three.step shortcut|four.step shortcut|ruler test|separated not-all-equal|grown faithful weaves"
    full_text = cmd("git", "grep", "--threads=1", "-ilE", expr, FREEZE, "--", "research/*/*.md")
    assert full_text[0] == 0, full_text[2]
    rendered = ["## Prior work in the program", ""]
    for q in queries[:5]:
        rendered.append(f'`python3 -B scripts/track.py objects "{q}" --until 2026-11-29 --exclude {STUDY.name}`')
    named = sorted(set(x for q in queries[:5] for x in response[q][:3]))
    rendered.extend(f"- `{x}`" for x in named)
    with tempfile.NamedTemporaryFile(mode="w", dir=HERE, suffix=".md") as proposal:
        proposal.write("\n".join(rendered) + "\n")
        proposal.flush()
        repair = cmd(*tracker, "objects-gate", proposal.name)
    return {
        "freeze": FREEZE, "close": CLOSE, "closed README starts with frozen README": closed.startswith(frozen + "\n"),
        "README lines added": len(closed.splitlines()) - len(frozen.splitlines()),
        "growth and both reader sources identical across commits":
            cmd("git", "diff", "--quiet", FREEZE, CLOSE, "--", *inputs)[0] == 0,
        "inputs equal closing-commit blobs": all(cmd("git", "hash-object", p)[1]
                                                  == cmd("git", "rev-parse", CLOSE + ":" + p)[1] for p in paths),
        "frozen reader blob": cmd("git", "rev-parse", FREEZE + ":" + code)[1],
        "original objects gate exit and message": [gate[0], gate[1] or gate[2]],
        "objects searches, first five indexed results, excluding this study": response,
        "names needed by single-line replay of original five searches": named,
        "tested gate amendment exit and message": [repair[0], repair[1] or repair[2]],
        "full-text expression": expr, "full-text hits at freeze": full_text[1].splitlines(),
    }


if __name__ == "__main__":
    with gzip.open(STUDY / "results.json.gz", "rt") as fh:
        data = json.load(fh)
    result = population(data)
    result["record audit"] = records_audit()
    (HERE / "record_counts.json").write_text(json.dumps(result, indent=2) + "\n")
