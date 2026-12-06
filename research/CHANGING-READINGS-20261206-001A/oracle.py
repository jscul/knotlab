"""Independent literal Glucose4 cross-check of the one-slot bounded census."""

from argparse import ArgumentParser
from collections import Counter
import gzip
from hashlib import sha256
from itertools import combinations, product
import json
import os
from pathlib import Path
import resource
import sys
from time import perf_counter

from pysat.solvers import Glucose4


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TICKET = HERE.name
FAMILY = TICKET + "-E001_changed_kind"
sys.path.insert(0, str(ROOT / "experiments" / TICKET / FAMILY))
import origins

ARCHIVE = ROOT / "artifacts" / TICKET / FAMILY / "census.json.gz"
EXPECTED = "047838d826c1fdb9bfb9e33235698c050b34e357db97a7326be0a9d0f83b0a62"
SIGN_PAIRS = tuple(((0, *suffix), (1, *(1 - v for v in suffix))) for suffix in product((0, 1), repeat=3))


def clause(knot, sign=1):
    return tuple(sign * (i + 1) for i in knot)


def formula(stage):
    return [clause(knot, sign) for knot in stage for sign in (-1, 1)]


def literals(names, outcome):
    return [(x + 1) if v else (-x - 1) for x, v in zip(names, outcome, strict=True)]


def binary(states):
    return sum(1 << (8*a + 4*b + 2*c + d) for a, b, c, d in states)


def all_triples_full(states):
    return all(len({row[:position] + row[position + 1:] for row in states}) == 8 for position in range(4))


def type_change_options(stage, source, holders):
    """Try each payable close by activating its literal two CNF clauses."""
    hset = set(holders)
    width = max(x for law in stage for x in law) + 1
    all_present = set(stage)
    supported_pairs = {pair for law in stage for pair in combinations(law, 2)}
    all_laws = {tuple(sorted((*pair, third))) for pair in supported_pairs for third in range(width)
                if third not in pair and (third in hset or hset.intersection(pair))} - all_present
    results, stats = set(), Counter()
    stats["direct_candidate_laws"] = len(all_laws)
    stats["direct_candidate_spellings"] = sum(sum(pair in supported_pairs for pair in combinations(law, 2)) for law in all_laws)
    clauses = formula(stage)
    for h in sorted(hset):
        candidates = sorted(law for law in all_laws if h in law)
        guards = {law: width + i for i, law in enumerate(candidates, 1)}
        terms = [(-guards[law], *clause(law, sign)) for law in candidates for sign in (-1, 1)]
        with Glucose4(bootstrap_with=clauses + terms) as board:
            for slot in range(4):
                axes = (*source[:slot], h, *source[slot + 1:])
                cases = [(each, literals(axes, each[0])) for each in SIGN_PAIRS]
                open_pairs = [(pair, units) for pair, units in cases if board.solve(assumptions=units)]
                before = {v for pair, _ in open_pairs for v in pair}
                if not all_triples_full(before):
                    stats["skipped_monotone_nonfull_triples"] += 1
                    continue
                stats["possible_before_panels"] += 1
                for law in candidates:
                    guard = guards[law]
                    after = {v for pair, units in open_pairs if board.solve(assumptions=[guard, *units]) for v in pair}
                    stats["literal_signed_queries"] += len(open_pairs)
                    if len(after) >= min(len(before), 14) or not all_triples_full(after):
                        continue
                    # A positive change must be a strict cardinality drop. All 14-word
                    # complement-closed tables belong to the old source's signed class.
                    results.add((law, h, slot, binary(before), binary(after)))
    return results, stats


def check_refusal(stage, knot, gate):
    if gate["passes"]:
        raise ValueError("A physical positive entered the refusal audit")
    names, word = tuple(gate["missing_triple"]), gate["missing_word"]
    after = stage + (tuple(knot),)
    if names in after and word in ("000", "111"):
        raise ValueError("Forbidden words of a written knot are exempt from the native whole-stage gate")
    with Glucose4(bootstrap_with=formula(after)) as board:
        if board.solve(assumptions=literals(names, tuple(map(int, word)))):
            raise ValueError("A reported missing word is satisfiable in the literal stage")
        inverse = tuple(1-int(v) for v in word)
        if board.solve(assumptions=literals(names, inverse)):
            raise ValueError("The complementary refusal did not reproduce")
    return {"knot": knot, "missing_triple": names, "missing": word, "complement_missing": "".join(map(str, inverse))}


def reconcile(stage, reader, holders, row):
    actual, stats = type_change_options(stage, reader.axes, holders)
    reported = {(tuple(p["knot"]), p["holder"], p["slot"], p["before"], p["after"]) for p in row["different_kinds"]}
    if actual != reported:
        raise ValueError(f"Literal enumeration and structural screen disagree: {sorted(actual ^ reported)}")
    if stats["direct_candidate_laws"] != row["payable"]["old_distinct_laws"] or stats["direct_candidate_spellings"] != row["payable"]["old_spellings"]:
        raise ValueError("A direct close law or spelling went missing before the structural screen")
    refusals = [check_refusal(stage, p["knot"], p["physical_gate"]) for p in row["different_kinds"] if not p["physical_gate"]["passes"]]
    return stats, refusals


def run(pilot):
    blob = ARCHIVE.read_bytes()
    if sha256(blob).hexdigest() != EXPECTED:
        raise ValueError("The primary results have changed")
    saved = json.loads(gzip.decompress(blob))
    start = perf_counter()
    groups, totals = {}, Counter()
    for label in origins.LABELS[-1:] if pilot else origins.LABELS:
        root, _, _ = origins.load_reader(label)
        reached, _, _ = origins.load_reader(label, reached=True)
        s = saved["results"][label]
        findings = {"counts": Counter(), "physical_refusals": [], "preparation_refusals": []}
        cases = [(reached.stage, reached, tuple(reached.born), s["one_from_reached_prefix"])]
        if not pilot:
            older = tuple(h for h in range(27, max(map(max, root.stage)) + 1) if h not in root.axes)
            cases.append((root.stage, root, older, s["one_from_mark"]))
            for row in s["two_from_mark"]["rows"]:
                if "physical_preparation_gate" in row:
                    intro = row["fresh_preparation"]
                    witness = check_refusal(root.stage, intro["knot"], row["physical_preparation_gate"])
                    findings["preparation_refusals"].append(witness)
                    continue
                intro = row["scope"]["fresh_preparation"]
                stage = root.stage + (tuple(intro["knot"]),)
                cases.append((stage, root, (intro["third"],), row))
        for stage, reader, h, row in cases:
            counts, refuses = reconcile(stage, reader, h, row)
            findings["counts"].update(counts)
            findings["physical_refusals"].extend(refuses)
        findings["prefixes"] = len(cases)
        totals.update(findings["counts"])
        print(label, "verified", findings["prefixes"], "prefixes", flush=True)
        groups[label] = findings
    return {"scope": "one archived prefix timing pilot" if pilot else "every physically reached and legal fresh preparation frontier",
            "primary_sha256": EXPECTED, "new_draws": 0, "totals": totals, "by_origin": groups,
            "seconds": perf_counter() - start, "rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--pilot", action="store_true")
    cli.add_argument("--output", type=Path)
    args = cli.parse_args()
    os.sched_setaffinity(0, {min(os.sched_getaffinity(0))})
    soft, hard = resource.getrlimit(resource.RLIMIT_AS)
    resource.setrlimit(resource.RLIMIT_AS, (min(v for v in (soft, hard, 3 * 1024**3) if v >= 0), hard))
    body = json.dumps(run(args.pilot), separators=(",", ":"))
    if args.output:
        with args.output.open("x") as file:
            file.write(body + "\n")
    print(body, flush=True)
