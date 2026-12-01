"""Audit the freeze, pilot overlap, and comparable earlier majority records."""

import argparse
from collections import Counter
from datetime import datetime, timezone
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, islice, permutations, product
import json
from math import comb, factorial, prod
from pathlib import Path
import random
import re
import subprocess


ROOT = Path(__file__).resolve().parents[3]
EPIC = "OUTSIDE-TAKE-20261201-001"
STUDY = Path("research", EPIC)
HOLDER = Path("research/HOLDER-LAW-20261201-001/referee-R1")
STACK = Path("research/TWO-STACK-20261130-001/referee-R1")
CLOSED = Path("research/STRICT-CLOSED-20261130-001/referee-R1")
FREEZE, CLOSE, INDEX = "8a3277ce21", "35d3b59f3c", "cc00aaf444"
FORMS = ("MO", "MN", "MC", "M1", "N1")
PILOT_FORMS = ("MO", "MN", "M1")
G5 = ((1, 4, 7), (2, 5, 8), (0, 4, 8), (0, 5, 7), (0, 3, 6))


def command(*args):
    return subprocess.run(
        args, cwd=ROOT, check=True, capture_output=True, text=True, timeout=45
    ).stdout


def load(path):
    return json.loads((ROOT / path).read_text())


def rows(path, limit):
    with path.open() as data:
        return [json.loads(line) for line in islice(data, limit)]


def index_search():
    queries = (
        "strict block majorities bound not-all-equal growth",
        "G5 five-knot open stage 9 distinctions three holders",
        "outside-parent two parent-only pair births MET",
        "uniform addition co-knotted pair strict majority carrier",
        "first layer crossing bound blocks one layer ordinary growth",
    )
    results = {}
    for query in queries:
        result = json.loads(command(
            ".venv/bin/python", "-B", "scripts/track.py", "objects", query,
            "--until", "2026-12-01", "--exclude", EPIC, "--json", "--limit", "12",
        ))
        results[query] = [row["id"] for row in result["index"]]
    own = json.loads(command(
        ".venv/bin/python", "-B", "scripts/track.py", "objects", "--epic", EPIC,
        "--json",
    ))
    return {
        "queries through 2026-12-01, excluding this study": results,
        "registered object rows": [row["id"] for row in own["index"]],
    }


def commit_time(ref):
    stamp = int(command("git", "show", "-s", "--format=%ct", ref))
    return datetime.fromtimestamp(stamp, timezone.utc).isoformat()


def freeze_audit():
    names = (
        STUDY / "README.md", STUDY / "outside_take.py", STUDY / "controls.py",
        STUDY / "chain_probe.py", STUDY / "out/controls.json",
        STUDY / "out/chain_probe.json", HOLDER / "strict_recount.py",
        Path("experiments/PARTS-MEET-AGAIN-20261124-001A/"
             "PARTS-MEET-AGAIN-20261124-001A-E001_meet_again/pm.py"),
        *(STUDY / f"out/pilot/{form}.jsonl" for form in PILOT_FORMS),
    )
    blobs = {
        str(path): {ref: command("git", "rev-parse", f"{ref}:{path}").strip()
                    for ref in (FREEZE, CLOSE)}
        for path in names
    }
    assert all(len(set(refs.values())) == 1 for refs in blobs.values())
    first_committed = {}
    paths = {
        "Q referee and its MET witnesses": HOLDER / "rival_findings.md",
        "earlier first-layer weighting from a single founder": STACK / "growth_founder.json",
        "earlier five-law cover count": STACK / "three_argument.md",
        "earlier closed uniform weighting": CLOSED / "laws_uniform.json",
        "final results": STUDY / "out/summary.json",
        "decision": STUDY / "decision.md",
    }
    for label, path in paths.items():
        ref = command(
            "git", "-c", "core.packedGitWindowSize=1048576", "-c", "core.packedGitLimit=33554432",
            "log", "--diff-filter=A", "--max-count=1", "--format=%h", "--", str(path),
        ).strip()
        first_committed[label] = {"path": str(path), "commit": ref, "UTC": commit_time(ref)}

    journal = {form: {} for form in FORMS}
    try:
        lines = command(
            "journalctl", "--user", "--utc", "--no-pager", "-o", "short-iso-precise",
            "--since", "2026-12-01 05:55 UTC", "--until", "2026-12-01 07:20 UTC",
            *(f"--unit=ot-{form}.service" for form in FORMS),
        ).splitlines()
    except (OSError, subprocess.SubprocessError):
        lines = []
    for line in lines:
        match = re.search(r"ot-(MO|MN|MC|M1|N1)\.service", line)
        if not match:
            continue
        stamp = line.split(maxsplit=1)[0]
        event = journal[match[1]]
        if ": Started ot-" in line:
            event["launched UTC"] = stamp
        elif "Service reached runtime time limit" in line:
            event["runtime cutoff UTC"] = stamp
    if all("launched UTC" in event for event in journal.values()):
        assert all(event["launched UTC"] > commit_time(FREEZE) for event in journal.values())

    controls = load(STUDY / "out/controls.json")
    return {
        "freeze, close and indexing commits UTC": {ref: commit_time(ref) for ref in (FREEZE, CLOSE, INDEX)},
        "same frozen and closing Git blobs": blobs,
        "first committed source records": first_committed,
        "study unit journal when available": journal,
        "pre-freeze controls": {
            name: {
                "strict triples": row.get("strict bound triples"),
                "screen": row.get("two-layer screen"),
                "own-grouping hit": row.get("hit"),
                "every law needed": row.get("every law needed", row.get("with every law needed")),
            }
            for name, row in controls.items()
        },
        "comparison limits": [
            "The archived pilot precedes the freeze and uses a draft reader. Its outcomes are reported in the pre-freeze consultation along with an observed all-birth case. The final controls are already in the freeze commit.",
            "The stop condition, range table, and reader code are unchanged between freeze and closure. The journal supplies the launch order and the two runtime cutoffs.",
            "The control with 36 knots reports 16 detected candidates and an unfinished search. The control with 24 knots has a positive exact check of its supplied grouping and no completed screen.",
        ],
    }


def group_counts(records):
    count = Counter()
    carrier_fields_present = False
    for row in records:
        count["start records"] += 1
        stages = row["rounds"]
        carrier_fields_present |= any("carrier list" in x for x in stages)
        count["funded at round one"] += bool(stages and stages[0]["births"])
        count["strict triple"] += any(x.get("strict bound triples") for x in stages)
        count["birth needed"] += any(x.get("with a birth needed") for x in stages)
        count["carrier bound alone with a birth"] += any(
            x.get("carriers bound alone, a birth in N") for x in stages
        )
        count["carrier of births only"] += any(x.get("born carriers") for x in stages)
        count["every law needed"] += any(x.get("with every law needed") for x in stages)
        count["round-one stage with birth needed"] += bool(stages and stages[0].get("with a birth needed"))
        count["stages over reading limit"] += sum(bool(x.get("not read")) for x in stages)
        count["five-knot nine-distinction stages"] += sum(
            x["knots"] == 5 and x["distinctions"] == 9 for x in stages
        )
        count["five-knot nine-distinction stages over reading limit"] += sum(
            x["knots"] == 5 and x["distinctions"] == 9 and bool(x.get("not read")) for x in stages
        )
        count["whole five-knot nine-distinction stages with every law needed"] += sum(
            x["knots"] == 5 and x["distinctions"] == 9 and bool(x.get("with every law needed"))
            for x in stages
        )
    result = dict(count)
    if not carrier_fields_present:
        for field in ("carrier bound alone with a birth", "carrier of births only"):
            result[field] = None
    return result


def exposure(limit=None):
    sample = set(random.Random(20261202).sample(range(7075), 1000))
    sample_q = set(random.Random(20261201).sample(range(7075), 1000))
    pilots = {
        form: rows(ROOT / STUDY / "out/pilot" / f"{form}.jsonl", limit)
        for form in PILOT_FORMS
    }
    exposed = {row["start"] for records in pilots.values() for row in records}
    if limit is None:
        assert len(exposed) == 30
        assert all({row["start"] for row in r} == exposed for r in pilots.values())
    out = {}
    for form in FORMS:
        chunks = sorted((ROOT / STUDY / "out/run").glob(f"{form}_*.jsonl"))
        archive = [row for path in chunks for row in rows(path, limit)]
        actual = {row["start"] for row in archive}
        assert len(actual) == len(archive) and actual <= sample
        if limit is None:
            order = sorted(sample)
            for i, path in enumerate(chunks):
                observed = [r["start"] for r in rows(path, None)]
                assert observed == order[i::4][:len(observed)]
        out[form] = {
            "direct pilot exposure in this form": form in pilots,
            "pilot file counts for common fields": group_counts(pilots[form]) if form in pilots else None,
            "full archive counts": group_counts(archive),
            "pilot starts in the full archive": group_counts(r for r in archive if r["start"] in exposed),
            "other starts in the full archive": group_counts(r for r in archive if r["start"] not in exposed),
            "starts shared with rule Q sample": group_counts(r for r in archive if r["start"] in sample_q),
        }
    return {"pilot census entries": sorted(exposed), "form counts": out,
            "pilot census entries in the final 1,000-start sample": sorted(exposed & sample),
            "census entries common to both study samples": len(sample & sample_q)}


def incidence(stage, order):
    holdings = Counter()
    for i, knot in enumerate(order):
        for distinction in stage[knot]:
            holdings[distinction] |= 1 << i
    return Counter(holdings.values())


def five_knot_check(stage):
    if len(stage) != 5:
        return False
    order = range(5)
    target = incidence(G5, order)
    actual = incidence(stage, order)
    if sorted(mask.bit_count() for mask in actual.elements()) != sorted(
        mask.bit_count() for mask in target.elements()
    ):
        return False
    return any(incidence(stage, perm) == target for perm in permutations(order))


def strict_truth_table(stage):
    states = [word for word in product((0, 1), repeat=9)
              if all(len({word[i] for i in knot}) == 2 for knot in stage)]
    triples = []
    names = set(range(9))
    for a_tail in combinations(range(1, 9), 2):
        a = (0, *a_tail)
        rest = names - set(a)
        first, *others = sorted(rest)
        for b_tail in combinations(others, 2):
            b = (first, *b_tail)
            c = tuple(sorted(rest - set(b)))
            blocks = (a, b, c)
            if any(len(set(block).intersection(knot)) > 1 for block in blocks for knot in stage):
                continue
            values = [tuple(int(sum(word[i] for i in block) >= 2) for block in blocks)
                      for word in states]
            word_counts = Counter(values)
            if len(word_counts) != 6 or (0, 0, 0) in word_counts or (1, 1, 1) in word_counts:
                continue
            for knot in stage:
                seen = {}
                for word, read in zip(states, values):
                    key = tuple(word[i] for i in knot)
                    prev_or, prev_and = seen.get(key, (0, 7))
                    code = sum(bit << i for i, bit in enumerate(read))
                    seen[key] = (prev_or | code, prev_and & code)
                ambiguity = 0
                for any_one, all_one in seen.values():
                    ambiguity |= any_one ^ all_one
                if ambiguity != 7:
                    break
            else:
                triples.append({"blocks": blocks,
                                "word counts": [word_counts[w] for w in product((0, 1), repeat=3)]})
    return {"allowed states": len(states), "strict bound triples": triples}


def uniform_prefix(seed, draws, pool=9):
    rng = random.Random(seed)
    seen = set()
    sampled = []
    while len(sampled) < draws:
        knot = tuple(sorted(rng.sample(range(pool), 3)))
        if knot not in seen:
            seen.add(knot)
            sampled.append(knot)
    return sampled


def original_uniform_sample(limit):
    path = Path("artifacts/RANDOM-FATES-20261112-001A/"
                "RANDOM-FATES-20261112-001A-E001_fates_census/runs.jsonl")
    checked = Counter()
    hits = []
    for row in rows(ROOT / path, limit):
        if row["kind"] != "U":
            continue
        digest = sha256(f"{row['label']}:{row['run']}:grow".encode()).hexdigest()
        seed = int(digest[:12], 16)
        pool = row["param"]
        assert row["death_knot"] >= 5
        checked[pool] += 1
        if five_knot_check(uniform_prefix(seed, 5, pool)):
            hits.append({"pool": pool, "run": row["run"]})
    return {"source": str(path), "fifth accepted law checked by pool size": dict(checked),
            "exact five-knot control hits": hits}


def prior_met_census():
    records = {
        "oldest with short members waiting": "rival_met_prefix.json",
        "oldest with short members waiting and one fresh at every birth": "rival_floor1.json",
        "oldest with cancellation and offshoots as in MO": "rival_offshoot.json",
        "newest with cancellation and offshoots as in MN": "rival_newest.json",
        "oldest with no offshoots": "rival_no_offshoot.json",
    }
    sample = set(random.Random(20261202).sample(range(7075), 1000))
    result = {}
    for handle, filename in records.items():
        data = load(HOLDER / filename)
        counts = data["counts"]
        positive = {row["census index"] for row in data["hits"]
                    if any(t["a birth needed"] for t in row["reading"]["strict triples"])}
        result[handle] = {
            "source": str(HOLDER / filename), "settings": data["law"],
            "distinction cap": data["cap"], "funded": counts["funded"],
            "one-round stages read": counts["stages read"],
            "above cap": counts["not read, above cap"],
            "one-round stages with a strict triple": len(data["hits"]),
            "one-round stages with a strict triple needing a birth": len(positive),
            "earlier strict triples with every law needed": counts.get("strict triples with every law needed", 0),
            "earlier birth-needed census entries in the final sample": sorted(positive & sample),
        }
    return result


def prior_witnesses(seed_limit, archive_limit):
    record = load(HOLDER / "rival_contrasts.json")
    entry = next(x for x in record if x["census index"] == 2030)
    spec = {"take": "MET", "ration": "FLOOR0", "treatment": "CANCEL-WAIT", "no_offshoot": True}
    stage = next(x["supports"] for x in entry["rounds"] if x["law"] == spec)
    without = [knot for knot in stage if knot != [3, 4, 5]]
    assert len(stage) == 6 and len(without) == 5 and five_knot_check(without)
    g5_read, prior_full_read, prior_sub_read = map(strict_truth_table, (G5, stage, without))
    assert [r["allowed states"] for r in (g5_read, prior_full_read, prior_sub_read)] == [114, 100, 114]
    assert all(len(r["strict bound triples"]) == 2 for r in (g5_read, prior_full_read, prior_sub_read))
    for i in range(5):
        assert not strict_truth_table(G5[:i] + G5[i+1:])["strict bound triples"]

    target = incidence(G5, range(5))
    automorphisms = sum(incidence(G5, perm) == target for perm in permutations(range(5)))
    automorphisms *= prod(factorial(n) for n in target.values())
    labelled = factorial(9) // automorphisms
    probability = Fraction(labelled, comb(84, 5))
    fixed_blocks = Fraction(labelled * len(g5_read["strict bound triples"]), 280)
    earlier_five = load(STACK / "three_direct.json")["counts"]["5"]["minimal_profiles"]
    assert fixed_blocks == sum(earlier_five.values())
    uniform = None
    assert uniform_prefix(726, 6) == [(4, 5, 6), (1, 3, 6), (1, 2, 3), (0, 5, 8), (0, 4, 7), (2, 7, 8)]
    for seed in range(seed_limit):
        draws = uniform_prefix(seed, 5)
        if five_knot_check(draws):
            witness = strict_truth_table(draws)
            assert witness["allowed states"] == 114 and len(witness["strict bound triples"]) == 2
            uniform = {"first matching seed in this check": seed, "ordered births": draws, "reading": witness}
            break

    strict_q = load(HOLDER / "strict_counts.json")["forms"]
    growth_q = load(HOLDER / "growth_counts.json")["forms"]
    q = {}
    for form, counts in strict_q.items():
        records = list(counts["by_author_final_disposition"].values())
        q[form] = {
            "strict hits": sum(x["stages_with_a_hit"] for x in records),
            "formed stages": sum(x["checked"] for x in records),
            "funded at round one in the 1,000-start sample": growth_q[form]["sample"]["starts funded at round one"],
        }
    co_knotted_pair = Counter(frozenset(p) for knot in G5 for p in combinations(knot, 2))
    assert max(co_knotted_pair.values()) == 1
    return {
        "five-knot built control": {"laws": G5, "reading": g5_read},
        "earlier minimal five-law covers on a fixed three-block reading": {
            "earlier count": sum(earlier_five.values()),
            "same count by labeling the five-knot control and counting both readings": int(fixed_blocks),
        },
        "prior MET containment witness from the five-law census entry 2030": {
            "settings": spec, "whole stage": stage, "whole-stage reading": prior_full_read,
            "delete the dispensable founding law": [3, 4, 5], "remaining laws": without,
            "remaining reading": prior_sub_read, "is the five-knot control up to renaming": True,
        },
        "five-knot uniform exact-stage weighting, computed in this check": {
            "pool size": 9, "draws": 5, "symmetries": automorphisms, "labelled sets": labelled,
            "sets of five laws": comb(84, 5), "probability": str(probability),
            "decimal": float(probability), "seed search maximum": seed_limit,
            "seeds visited through first witness": seed + 1,
            "new exact-stage history under the earlier fixed-pool rule": uniform,
        },
        "earlier fixed-pool archive, checked for the exact five-knot stage only": original_uniform_sample(archive_limit),
        "each pair in the five-knot control occurs at most once": True,
        "earlier one-round MET census, one vote per funded entry with size censoring": prior_met_census(),
        "earlier uniform exact-six-law first-layer weighting": load(CLOSED / "laws_uniform.json")["chance of either class at six draws"],
        "earlier first-six-proposal first-layer weightings from one co-knotted-pair founder": load(STACK / "growth_founder.json")["actual_first_six_proposals"],
        "earlier rule Q exact replay, seed 20261201": q,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    answer = {
        "index": index_search(),
        "freeze": freeze_audit(),
        "exposure": exposure(8 if args.pilot else None),
        "prior witnesses and weightings": prior_witnesses(50, 8 if args.pilot else None),
    }
    if args.pilot:
        print("Pilot passed with eight records per file and up to fifty fixed-pool seeds.")
    else:
        print(json.dumps(answer, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
