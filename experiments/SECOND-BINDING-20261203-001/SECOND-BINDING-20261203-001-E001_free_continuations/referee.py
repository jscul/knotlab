"""Independent replay and exact gate certificates for saved continuations."""

import argparse
from base64 import b64decode
from collections import Counter
from functools import cache
from hashlib import sha256
from itertools import combinations, product
import json
from math import comb
import os
from pathlib import Path
import random
import subprocess
import sys
from time import perf_counter
from zlib import decompress

from pysat.solvers import Minisat22


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OLD_FAMILY = Path("REUSE-GROWN-20261203-001/REUSE-GROWN-20261203-001-E001_free_births")
ARTIFACTS = ROOT / "artifacts" / HERE.parent.name / HERE.name
PARENT_CASE = ROOT / "artifacts" / OLD_FAMILY / "candidates/h0078.json"
MATERIALIZED_PARENT = ROOT / "artifacts" / OLD_FAMILY / "witness_grown.json"
START_SOURCE = ROOT / "research/PAIR-GROW-20261203-001/out/h2_P6_r0_pair_s_k0_R20_11.json"
PARENT_BIRTH = 200
OUTPUT = 92
BRANCHES = 100
HORIZON = 400
SEED = 202612031930000
TRIPLE_WORDS = tuple(map("".join, product("01", repeat=3)))


def triples(rows):
    knots = []
    for row in rows:
        if len(row) != 3 or any(type(x) is not int or x < 0 for x in row) or len(set(row)) != 3:
            raise ValueError(f"Invalid raw knot: {row!r}")
        knots.append(tuple(sorted(row)))
    return tuple(knots)


def digest(value):
    return sha256(json.dumps(value, separators=(",", ":")).encode("ascii")).hexdigest()


def unpack(encoded, expected_hash):
    raw = decompress(b64decode(encoded, validate=True))
    if sha256(raw).hexdigest() != expected_hash:
        raise ValueError("Saved evidence SHA-256 disagrees")
    return json.loads(raw)


@cache
def archived_parent():
    original = START_SOURCE.read_bytes()
    provenance = json.loads((ROOT / "experiments" / OLD_FAMILY / "starts_check.json").read_text())["starts"]["grown"]
    if sha256(original).hexdigest() != provenance["source_sha256"]:
        raise ValueError("Archived start file has changed since the prior audit")
    row = json.loads(original)["rows"][provenance["source_row_index"]]
    base = triples(row["thinned list"])
    if row["run"] != provenance["source_run"] or digest(sorted(base)) != provenance["knots_sha256"]:
        raise ValueError("Archived start does not match its verified list")
    case = json.loads(PARENT_CASE.read_text())
    old = triples(unpack(case["births_zlib"], case["births_sha256"]))
    materialized = MATERIALIZED_PARENT.read_bytes()
    producer = json.loads(materialized)
    if tuple(map(tuple, producer["base"])) != base or tuple(map(tuple, producer["births"])) != old:
        raise ValueError("The producer's materialized parent differs from the archived history")
    births = old[:PARENT_BIRTH]
    stage = base + births
    prior_names = sorted({x for law in stage[:-1] for x in law})
    if (case["case"] != "h0078" or case["start"] != "grown" or len(base) != 33 or len(old) != 600
            or births[-1] != (37, 53, OUTPUT) or prior_names != list(range(OUTPUT))
            or len(set(stage)) != 233):
        raise ValueError("Unexpected archived h0078 parent")
    return {"start": base, "archive_births": old, "prefix_births": births, "stage": stage,
            "fixed_names": tuple(prior_names), "archive_births_sha256": case["births_sha256"],
            "materialized_archive_sha256": sha256(materialized).hexdigest(),
            "parent_sha256": digest(stage), "prefix_births_sha256": digest(births),
            "canonical_parent_sha256": digest(sorted(stage))}


def naes(knots):
    for knot in knots:
        yield tuple(x + 1 for x in knot)
        yield tuple(-x - 1 for x in knot)


def names_of(knots):
    return {x for knot in knots for x in knot}


def state_accepts(state, laws):
    values = {x for x in names_of(laws) if state & (1 << x)}
    return all(0 < sum(x in values for x in law) < 3 for law in laws)


def verify_twin(laws, fixed, output, endpoints):
    """Check both explicit raw models and the common input word."""
    first, second = (int(word, 16) if isinstance(word, str) else word for word in endpoints)
    changed = first ^ second
    if (min(first, second) < 0 or max(first, second).bit_length() > max(names_of(laws)) + 1
            or changed & sum(1 << x for x in fixed) or not changed & (1 << output)
            or not all(state_accepts(state, laws) for state in (first, second))):
        raise ValueError("Twin states fail the raw laws, fixed-word, or opposite-output check")
    return (hex(first), hex(second))


def exact_twin(laws, fixed, output):
    """Build two raw SAT copies sharing only the specified held names."""
    width = max((*names_of(laws), *fixed, output)) + 1
    shared = set(fixed)
    twin = {x: x if x in shared else width + x for x in range(width)}
    copy = tuple(tuple(twin[x] for x in law) for law in laws)
    with Minisat22(bootstrap_with=list(naes(laws + copy))) as solver:
        if not solver.solve(assumptions=(-output - 1, twin[output] + 1)):
            return None
        true = {x - 1 for x in solver.get_model() if x > 0}
    a = sum(1 << x for x in range(width) if x in true)
    b = sum(1 << x for x in range(width) if twin[x] in true)
    return verify_twin(laws, fixed, output, (a, b))


def first_determined(base, births, fixed, output):
    first_seen = 0 if output in names_of(base) else next(i for i, law in enumerate(births, 1) if output in law)
    if exact_twin(base + births, fixed, output) is not None:
        return None
    lo, hi = first_seen, len(births)
    while lo < hi:
        middle = (lo + hi) // 2
        if exact_twin(base + births[:middle], fixed, output) is not None:
            lo = middle + 1
        else:
            hi = middle
    return lo


def only_output_can_flip(laws, output):
    """Check whether the value can change with every other raw name fixed."""
    clauses = list(naes(laws))
    for law in laws:
        if output in law:
            pair = tuple(x for x in law if x != output)
            clauses.extend(naes((pair,)))
    with Minisat22(bootstrap_with=clauses) as solver:
        return solver.solve()


def offer_replay(base, births):
    present = set(base)
    known = names_of(base)
    pairs = {p for law in base for p in combinations(law, 2)}
    counts = Counter()
    failures = {}
    for index, law in enumerate(births, 1):
        fresh = set(law) - known
        if law in present:
            failures[index] = "duplicated a held knot"
        elif not any(p in pairs for p in combinations(law, 2)):
            failures[index] = "no pair was already held in one knot"
        elif fresh and fresh != {max(known) + 1}:
            failures[index] = "the new name is not the next unused name"
        counts["with_fresh_name" if fresh else "all_names_already_held"] += 1
        present.add(law)
        known.update(law)
        pairs.update(combinations(law, 2))
    return {"offers": len(births), "counts": dict(counts), "failures": failures, "terminal_names": len(known)}


def endpoint_gate(laws, initial_samples=128):
    """Exact gate via model certificates, with SAT for each uncovered word.

    Truth tables need only be checked up to global complementation. Each
    laid triple excludes 000 by its own law. Every other class must occur.
    Full allowed triple tables imply free pairs and single distinctions.
    """
    names = sorted(names_of(laws))
    mapping = {x: i for i, x in enumerate(names)}
    compact = tuple(tuple(mapping[x] for x in law) for law in laws)
    held = set(compact)
    n = len(names)
    cols = [0] * n
    full = 0
    count = 0
    queries = 0
    rng = random.Random(97421)

    with Minisat22(bootstrap_with=list(naes(compact))) as solver:
        if not solver.solve():
            return {"passes": False, "reason": "no allowed state"}

        def remember():
            nonlocal full, count
            bit = 1 << count
            for lit in solver.get_model():
                if lit > 0:
                    cols[lit - 1] |= bit
            full |= bit
            count += 1

        remember()
        for _ in range(initial_samples):
            preferences = rng.getrandbits(n)
            solver.set_phases([i + 1 if preferences & (1 << i) else -i - 1 for i in range(n)])
            if not solver.solve():
                raise ValueError("SAT phase preferences changed satisfiability")
            remember()
        for a, b, c in combinations(range(n), 3):
            cross_b = cols[a] ^ cols[b]
            cross_c = cols[a] ^ cols[c]
            same_b, same_c = full ^ cross_b, full ^ cross_c
            present = (bool(same_b & same_c) | (bool(same_b & cross_c) << 1)
                       | (bool(cross_b & same_c) << 2) | (bool(cross_b & cross_c) << 3))
            if present == 15:
                continue
            required = 14 if (a, b, c) in held else 15
            missing = required & ~present
            while missing:
                flag = missing & -missing
                word = flag.bit_length() - 1
                b_value, c_value = word >> 1, word & 1
                pins = (-a - 1, b + 1 if b_value else -b - 1, c + 1 if c_value else -c - 1)
                queries += 1
                if not solver.solve(assumptions=pins):
                    return {"passes": False, "reason": "unavailable required word",
                            "triple": (names[a], names[b], names[c]), "missing_word": (0, b_value, c_value),
                            "models": count, "uncovered_word_queries": queries}
                remember()
                missing ^= flag
    return {"passes": True, "triple_projections": comb(n, 3), "models": count,
            "uncovered_word_queries": queries}


def certified_prefixes(base, births, endpoint):
    """Check prefixes using the exact faithful endpoint as a certificate.

    An absent word persists as laws accumulate. Thus a prefix can fail
    only if an already-named future law already excludes its equal word.
    It suffices to test just before that law, the strongest such prefix.
    """
    if not endpoint["passes"]:
        raise ValueError("Prefix certificate requires a faithful endpoint")
    held = names_of(base)
    checked = 0
    failures = []
    with Minisat22(bootstrap_with=list(naes(base))) as solver:
        for i, law in enumerate(births, 1):
            if set(law) <= held:
                checked += 1
                if not solver.solve(assumptions=tuple(-x - 1 for x in law)):
                    failures.append({"prefix": i - 1, "still_unlaid": law})
            for clause in naes((law,)):
                solver.add_clause(clause)
            held.update(law)
    return {"prefixes_certified": len(births) if not failures else None,
            "future_laws_tested": checked, "failures": failures}


def _words(solver, ports):
    allowed = []
    for word in TRIPLE_WORDS:
        pins = [x + 1 if bit == "1" else -x - 1 for x, bit in zip(ports, word)]
        if solver.solve(assumptions=pins):
            allowed.append(word)
    return tuple(allowed)


def _canonical_check(allowed):
    labels = ("A", "B", "c")
    clauses = [" ".join(label if bit == "0" else f"-{label}" for label, bit in zip(labels, word))
               for word in TRIPLE_WORDS if word not in allowed]
    result = subprocess.run(
        [sys.executable, "-B", "-m", "knotlab", "check", "--cnf", "; ".join(clauses),
         "--loops", "A", "B", "--contact", "c", "--json"],
        cwd=ROOT, env={**os.environ, "PYTHONPATH": str(ROOT / "tools")},
        capture_output=True, text=True, check=True,
    )
    check = json.loads(result.stdout)
    if not check["is_knot"] or tuple(check["allowed"]) != allowed:
        raise ValueError("Canonical checker disagrees with the projected words")
    return check


def candidate_panel(parent, suffix, join_step):
    """Read an actual later use while an intact pre-join copy supplies the reading."""
    base = parent["stage"]
    position = join_step - PARENT_BIRTH - 1
    reference = base + suffix[:position]
    join = suffix[position]
    width = max(names_of(reference + (join,))) + 1
    fixed = set(parent["fixed_names"])
    clone_name = {x: x if x in fixed else width + x for x in range(width)}
    clone = tuple(tuple(clone_name[x] for x in law) for law in reference)
    ports = tuple(clone_name[x] if x == OUTPUT else x for x in join)
    guards = tuple(range(2 * width + 1, 2 * width + 1 + len(base)))
    clauses = list(naes(clone + suffix[:position]))
    for guard, law in zip(guards, base):
        clauses.extend((-guard, *clause) for clause in naes((law,)))
    # Use identical solver inputs across the lower deletions. The reference
    # copy stays intact, so the intervention keeps the realized input domain.
    def words(active, include_join):
        rules = clauses + [(guard,) for guard in active]
        if include_join:
            rules.extend(naes((join,)))
        with Minisat22(bootstrap_with=rules) as solver:
            return _words(solver, ports)

    before = words(guards, False)
    after = words(guards, True)
    without_200 = words(guards[:-1], True)
    needed = [i for i in range(len(base)) if words(guards[:i] + guards[i + 1:], True) == TRIPLE_WORDS]
    valid = before == TRIPLE_WORDS and after == TRIPLE_WORDS[1:-1] and without_200 == TRIPLE_WORDS
    return {"joining_birth": join_step, "joining_knot": join, "before": before, "after": after,
            "after_deleting_birth_200": without_200, "starting_law_indices_needed": [i for i in needed if i < 33],
            "prior_births_individually_needed": [i - 32 for i in needed if i >= 33],
            "new_binding_needing_birth_200": valid, "knotlab": _canonical_check(after) if valid else None,
            "controlled_witness_verified": False}


def audit_branch(row, index, parent):
    started = perf_counter()
    expected_case = f"case-{index:03d}"
    weight = 0.6 if index % 2 == 0 else 0.9
    suffix = triples(row["suffix"])
    if (type(row["index"]) is not int or row["index"] != index or row["case"] != expected_case
            or row["seed"] != SEED + index or row["weight_old"] != weight):
        raise ValueError(f"{expected_case} has inconsistent case identity, weight or seed")
    if (row["parent_sha256"] != parent["parent_sha256"] or len(suffix) != HORIZON
            or [list(knot) for knot in suffix] != row["suffix"] or digest(suffix) != row["suffix_sha256"]):
        raise ValueError(f"{expected_case} has the wrong parent, suffix length, ordering or digest")
    uses = [i for i, knot in enumerate(suffix, PARENT_BIRTH + 1) if OUTPUT in knot]
    if uses != row["uses_92"]:
        raise ValueError(f"{expected_case} misstates the reuse positions of name 92")
    base = parent["stage"]
    laws = base + suffix
    replay = offer_replay(base, suffix)
    if replay["failures"]:
        raise ValueError(f"{expected_case} has an illegal accepted offer: {replay['failures']}")
    growth = row["growth"]
    if (growth["accepted_births"] != HORIZON or growth["accepted_batches"] != HORIZON
            or growth["final_names"] != replay["terminal_names"] or growth["failed_intermediate_prefixes"]
            or growth["raw_offers"] - growth["repeat_offers"] != growth["batch_attempts"]
            or growth["batch_attempts"] - growth["accepted_batches"] != growth["rejected_batches"]
            or growth["rejected_batches"] != growth["rejected_offers"]):
        raise ValueError(f"{expected_case} has inconsistent aggregate proposal diagnostics")
    endpoint = endpoint_gate(laws)
    if not endpoint["passes"]:
        raise ValueError(f"{expected_case} has an unfaithful recorded endpoint: {endpoint}")
    prefixes = certified_prefixes(base, suffix, endpoint)
    if prefixes["failures"]:
        raise ValueError(f"{expected_case} has an unfaithful recorded prefix: {prefixes['failures']}")

    fixed_names = parent["fixed_names"]
    independent_pair = exact_twin(laws, fixed_names, OUTPUT)
    claim = row["determination"]
    terminal_fixed = independent_pair is None
    if type(claim["fixed"]) is not bool or claim["fixed"] != terminal_fixed:
        raise ValueError(f"{expected_case} terminal determination disagrees with independent SAT")
    report = {"case": expected_case, "index": index, "weight_old": weight, "seed": row["seed"],
              "parent_sha256": row["parent_sha256"], "suffix_sha256": row["suffix_sha256"],
              "offers": replay, "endpoint": endpoint, "prefixes": prefixes, "uses_92": uses,
              "terminal_fixed": terminal_fixed, "recorded_twins_verified": False}
    if not terminal_fixed:
        recorded = claim["certificate"]
        left, right = verify_twin(laws, fixed_names, OUTPUT, recorded["states_hex"])
        only_92 = (int(left, 16) ^ int(right, 16)) == 1 << OUTPUT
        if (recorded["only_92_differs"] != only_92 or only_output_can_flip(laws, OUTPUT) != only_92
                or claim["first_fixed"] is not None or claim["uses_after_fixed"]):
            raise ValueError(f"{expected_case} has inconsistent twin or first-determination diagnostics")
        report.update(recorded_twins_verified=True, only_92_differs=only_92,
                      independent_twin=independent_pair, earliest_fixed_birth=None)
    else:
        earliest = PARENT_BIRTH + first_determined(base, suffix, fixed_names, OUTPUT)
        after = [step for step in uses if step > earliest]
        original = exact_twin(laws, tuple(range(27)), OUTPUT) is None
        if (claim["certificate"] is not None or claim["first_fixed"] != earliest or claim["uses_after_fixed"] != after
                or claim["determined_from_original_27_at_end"] != original):
            raise ValueError(f"{expected_case} has inconsistent fixed-output chronology")
        report.update(earliest_fixed_birth=earliest, uses_after_fixed=after,
                      determined_from_original_27_at_end=original,
                      candidate_panels=[candidate_panel(parent, suffix, step) for step in after])
    return {**report, "seconds": round(perf_counter() - started, 6)}


def calibrate():
    # These three laws hold the complement of a majority. With either of
    # the first two laws alone or together, some input still permits both values.
    fixture = ((0, 1, 3), (0, 2, 3), (1, 2, 3))
    if first_determined((), fixture, (0, 1, 2), 3) != 3 or not endpoint_gate(fixture, 4)["passes"]:
        raise ValueError("Constructed transition did not pass the exact verifier")
    negative = ((0, 1, 2), (0, 1, 3), (2, 3, 4))
    if exact_twin(fixture[:2], (0, 1, 2), 3) is None or endpoint_gate(negative, 4)["passes"]:
        raise ValueError("Short transition calibration disagrees")
    parent = archived_parent()
    old = parent["archive_births"]
    t = perf_counter()
    terminal = endpoint_gate(parent["start"] + old)
    endpoint_seconds = perf_counter() - t
    t = perf_counter()
    prefixes = certified_prefixes(parent["start"], old, terminal)
    prefix_seconds = perf_counter() - t
    offers = offer_replay(parent["start"], old)
    twin = exact_twin(parent["start"] + old, parent["fixed_names"], OUTPUT)
    if not terminal["passes"] or prefixes["failures"] or offers["failures"] or twin is None:
        raise ValueError("Archived 600-birth calibration disagrees with the earlier audit")
    return {"transition_fixed_at": 3, "archived_parent_sha256": parent["parent_sha256"],
            "archive_births_sha256": parent["archive_births_sha256"], "parent_knots": len(parent["stage"]),
            "materialized_archive_sha256": parent["materialized_archive_sha256"],
            "fixed_names": len(parent["fixed_names"]), "archived_output_twin": twin,
            "archive_endpoint": terminal, "archive_prefixes": prefixes, "archive_offers": offers,
            "endpoint_seconds": endpoint_seconds, "prefix_seconds": prefix_seconds}


def _write(path, data):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=2) + "\n")
    tmp.replace(path)


def audit_saved_branches():
    began = perf_counter()
    parent = archived_parent()
    folder = ARTIFACTS / "continuations"
    output = ARTIFACTS / "independent"
    output.mkdir(parents=True, exist_ok=True)
    expected = {f"case-{i:03d}.json" for i in range(BRANCHES)}
    present = {path.name for path in folder.glob("case-*.json")}
    if present - expected:
        raise ValueError("Unexpected branch records outside the frozen roster")
    verifier_sha = sha256(Path(__file__).read_bytes()).hexdigest()
    parent_endpoint = endpoint_gate(parent["stage"])
    parent_prefixes = certified_prefixes(parent["start"], parent["prefix_births"], parent_endpoint)
    if parent_prefixes["failures"] or offer_replay(parent["start"], parent["prefix_births"])["failures"]:
        raise ValueError("Archived parent history does not pass the replay")
    receipts = []
    replayed = 0
    for index in range(BRANCHES):
        source = folder / f"case-{index:03d}.json"
        if not source.is_file():
            continue
        data = source.read_bytes()
        source_sha = sha256(data).hexdigest()
        target = output / source.name
        old = json.loads(target.read_text()) if target.is_file() else {}
        if (old.get("source_sha256"), old.get("verifier_sha256"), old.get("parent_sha256")) == (
                source_sha, verifier_sha, parent["parent_sha256"]):
            receipt = old
        else:
            receipt = audit_branch(json.loads(data), index, parent)
            receipt.update(source_sha256=source_sha, verifier_sha256=verifier_sha)
            _write(target, receipt)
            replayed += 1
            if replayed % 10 == 0:
                print(f"{len(receipts) + 1}/{BRANCHES} branches independently verified", file=sys.stderr, flush=True)
        receipts.append(receipt)

    by_weight = {}
    for weight in (0.6, 0.9):
        group = [r for r in receipts if r["weight_old"] == weight]
        reuse = [len(r["uses_92"]) for r in group]
        by_weight[str(weight)] = {
            "branches": len(group), "accepted_offers": sum(r["offers"]["offers"] for r in group),
            "offers_introducing_a_name": sum(r["offers"]["counts"].get("with_fresh_name", 0) for r in group),
            "prefixes_certified": sum(r["prefixes"]["prefixes_certified"] for r in group),
            "terminal_triple_projections": sum(r["endpoint"]["triple_projections"] for r in group),
            "unforced_future_law_probes": sum(r["prefixes"]["future_laws_tested"] for r in group),
            "branches_reusing_92": sum(n > 0 for n in reuse), "reuse_count": sum(reuse),
            "reuse_range": (min(reuse), max(reuse)) if reuse else None,
            "recorded_twins_verified": sum(r["recorded_twins_verified"] for r in group),
            "branches_where_only_92_can_flip": sum(r.get("only_92_differs", False) for r in group),
            "fixed_at_end": [r["case"] for r in group if r["terminal_fixed"]],
            "cases_with_qualifying_lower_deletion_projection": [r["case"] for r in group
                if any(p["new_binding_needing_birth_200"] for p in r.get("candidate_panels", ()))],
        }
    summary = {"parent_sha256": parent["parent_sha256"], "parent_knots": len(parent["stage"]),
               "parent_prefixes": parent_prefixes, "fixed_names_held_before_birth_200": parent["fixed_names"],
               "excluded_from_fixed_names": OUTPUT, "weights": by_weight,
               "branches_audited": len(receipts), "complete": len(receipts) == BRANCHES,
               "new_cases_checked_this_invocation": replayed, "verifier_sha256": verifier_sha,
               "scope_of_terminal_twins": "Their restrictions satisfy every prefix from birth 200 and give both values of 92 at a common word on every subset of the 92 earlier names.",
               "seconds": round(perf_counter() - began, 6)}
    _write(output / "summary.json", summary)
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    command = parser.add_mutually_exclusive_group(required=True)
    command.add_argument("--calibrate", action="store_true")
    command.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    print(json.dumps(calibrate() if args.calibrate else audit_saved_branches(), indent=2))


if __name__ == "__main__":
    main()
