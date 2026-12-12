"""Count the early physical records and check their projected word sets."""

import argparse
import hashlib
import json
import os
import pathlib
import subprocess
import sys
from collections import Counter, defaultdict
from functools import cache
from itertools import combinations, combinations_with_replacement, permutations, product
from math import comb

from pysat.solvers import Solver

ROOT = pathlib.Path(__file__).resolve().parents[3]
SIX = frozenset((2, 4))


@cache
def full(width):
    return (1 << (1 << width)) - 1


@cache
def true_rows(width, i):
    half = 1 << i
    mask = ((1 << half) - 1) << half
    span = 2 * half
    while span < (1 << width):
        mask |= mask << span
        span *= 2
    return mask


@cache
def weight_masks(width, positions):
    counts = [full(width)]
    for i in positions:
        yes = true_rows(width, i)
        no = full(width) ^ yes
        counts = [((counts[k] & no) if k < len(counts) else 0)
                  | ((counts[k - 1] & yes) if k > 0 else 0) for k in range(len(counts) + 1)]
    return tuple(counts)


def available(rows):
    occurrences = Counter(v for row in rows for v in row)
    assert max(occurrences.values()) <= 2
    return tuple(sorted(v for v, count in occurrences.items() if count == 1))


def physical(rows, visible, forbidden):
    """Enumerate assignments of the literal names that are being forgotten."""
    observed = {v: i for i, v in enumerate(visible)}
    hidden = {v: i for i, v in enumerate(sorted({v for row in rows for v in row} - observed.keys()))}
    width = len(visible)
    clauses = []
    for row in rows:
        positions = tuple(sorted(observed[v] for v in row if v in observed))
        hidden_mask = sum(1 << hidden[v] for v in row if v in hidden)
        weights = weight_masks(width, positions)
        tables = tuple(sum(mask for weight, mask in enumerate(weights) if weight + h not in forbidden)
                       for h in range(hidden_mask.bit_count() + 1))
        clauses.append((hidden_mask, tables))

    relation = 0
    for assignment in range(1 << len(hidden)):
        states = full(width)
        for h, tables in clauses:
            states &= tables[(h & assignment).bit_count()]
            if not states:
                break
        relation |= states
        if relation == full(width):
            break
    return relation


def via_previous(old, old_names, pair, new_count, forbidden):
    """Recompute using only the old allowed words and the primitive."""
    removed = [old_names.index(v) for v in pair]
    remaining = [i for i, v in enumerate(old_names) if v not in pair]
    by_input = [0, 0, 0]
    while old:
        lowest = old & -old
        old -= lowest
        index = lowest.bit_length() - 1
        weight = sum((index >> i) & 1 for i in removed)
        kept = sum(((index >> i) & 1) << j for j, i in enumerate(remaining))
        by_input[weight] |= 1 << kept
    out = 0
    for fresh in range(1 << new_count):
        group = 0
        for weight, mask in enumerate(by_input):
            if fresh.bit_count() + weight not in forbidden:
                group |= mask
        out |= group << (fresh << len(remaining))
    return out


def word(index, width):
    return "".join(str((index >> i) & 1) for i in range(width))


def first(mask):
    return (mask & -mask).bit_length() - 1


def verdict(relation, names):
    width = len(names)
    missing = full(width) ^ relation
    witness = None
    for i, v in enumerate(names):
        shift = 1 << i
        escapes = missing & (full(width) ^ true_rows(width, i)) & (missing >> shift)
        if escapes:
            start = first(escapes)
            witness = {"forgotten": v, "two_missing_words": [word(start, width), word(start + shift, width)]}
            break
    return {"K1": bool(missing), "K2": witness is None, "K3": bool(relation),
            "offer": bool(missing and relation and witness is None), "proper_projection_witness": witness}


def truth_table(relation, names, keep_mask=True):
    n = len(names)
    complement = (1 << n) - 1
    encoded = relation.to_bytes(((1 << n) + 7) // 8, "little")
    included = lambda i: (encoded[i // 8] >> (i % 8)) & 1
    assert all(included(i) == included(i ^ complement) for i in range(1 << (n - 1))) if n else True
    allowed = relation.bit_count()
    result = {"names_low_bit_first": names, "allowed": allowed, "missing": (1 << n) - allowed,
              "sha256": hashlib.sha256(encoded).hexdigest()}
    if keep_mask:
        result["allowed_hex"] = format(relation, "x")
    return result


def create(rows, pair, arity):
    assert set(pair) <= set(available(rows)) and len(set(pair)) == 2
    first_fresh = max(max(row) for row in rows) + 1
    return (*rows, tuple((*pair, *range(first_fresh, first_fresh + arity - 2))))


def clauses(rows, forbidden):
    return [tuple((-v - 1) if bit else (v + 1) for v, bit in zip(row, bits, strict=True))
            for row in rows for bits in product((0, 1), repeat=len(row)) if sum(bits) in forbidden]


def sat_table(rows, names, forbidden):
    relation = 0
    with Solver(name="minisat22", bootstrap_with=clauses(rows, forbidden)) as solver:
        for index in range(1 << len(names)):
            state = [v + 1 if (index >> i) & 1 else -v - 1 for i, v in enumerate(names)]
            if solver.solve(assumptions=state):
                relation |= 1 << index
    return relation


def canonical_check(rows, names, forbidden, relation):
    if len(names) < 3:
        return None
    variables = {v: f"v{v}" for v in {u for row in rows for u in row} | set(names)}
    cnf = ";".join(" ".join(variables[v - 1] if v > 0 else "~" + variables[-v - 1] for v in clause)
                   for clause in clauses(rows, forbidden))
    hidden = sorted(variables.keys() - set(names))
    env = dict(os.environ, PYTHONPATH=str(ROOT / "tools"))
    command = [sys.executable, "-B", "-m", "knotlab", "check", "--cnf", cnf,
               "--loops", *(variables[v] for v in names[:-1]), "--contact", variables[names[-1]], "--json"]
    if hidden:
        command.extend(("--witnesses", *(variables[v] for v in hidden)))
    answer = json.loads(subprocess.check_output(command, cwd=ROOT, env=env))
    actual = {word(i, len(names)) for i in range(1 << len(names)) if relation & (1 << i)}
    assert set(answer["allowed"]) == actual
    score = verdict(relation, names)
    assert [answer[key] for key in ("binding", "loss_on_erasure", "coexistence")] == [score[key] for key in ("K1", "K2", "K3")]
    return {key: answer[key] for key in ("binding", "loss_on_erasure", "coexistence", "minimum_width", "is_knot")}


def primitive_census(canonical):
    entries = {}
    for r in range(1, 7):
        strata = [frozenset((i, r - i)) for i in range(r // 2 + 1)]
        candidates = []
        for bits in product((0, 1), repeat=len(strata)):
            absent = frozenset().union(*(part for part, take in zip(strata, bits, strict=True) if take))
            rows = (tuple(range(r)),)
            names = rows[0]
            relation = physical(rows, names, absent)
            score = verdict(relation, names)
            assert score["offer"] == (0 < len(absent) < r + 1 and all(i + 1 not in absent for i in absent))
            if not score["offer"]:
                continue
            candidate = {"forbidden_weights": sorted(absent), "arity_gain": r - 4, "primitive": truth_table(relation, names)}
            assert r >= 2
            next_rows = create(rows, (0, 1), r)
            next_names = available(next_rows)
            projection = physical(next_rows, next_names, absent)
            assert projection == via_previous(relation, names, (0, 1), r - 2, absent)
            assert projection == sat_table(next_rows, next_names, absent)
            candidate["first_meeting"] = {**truth_table(projection, next_names), **verdict(projection, next_names)}
            if canonical:
                candidate["canonical_primitive"] = canonical_check(rows, names, absent, relation)
                candidate["canonical_first_meeting"] = canonical_check(next_rows, next_names, absent, projection)
            if absent in (frozenset(range(0, r + 1, 2)), frozenset(range(1, r + 1, 2))):
                candidate["parity_primitive"] = True
            candidates.append(candidate)
        entries[r] = {"symmetric_tables_tested": 1 << len(strata), "candidates": candidates}
    return entries


@cache
def pair_points(n):
    return tuple(combinations(range(n), 2))


@cache
def rename_positions(n):
    points = pair_points(n)
    index = {frozenset(pair): i for i, pair in enumerate(points)}
    return tuple(tuple(index[frozenset((order[i], order[j]))] for i, j in points) for order in permutations(range(n)))


def key(rows):
    owners = defaultdict(list)
    for i, row in enumerate(rows):
        for v in row:
            owners[v].append(i)
    values = Counter(tuple(places) for places in owners.values() if len(places) == 2)
    counts = tuple(values[pair] for pair in pair_points(len(rows)))
    return min(tuple(counts[i] for i in perm) for perm in rename_positions(len(rows)))


def pair_classes(rows):
    alive = set(available(rows))
    by_maker = [sorted(alive & set(row)) for row in rows]
    entries = []
    for i, j in combinations_with_replacement(range(len(rows)), 2):
        if i == j:
            count = comb(len(by_maker[i]), 2)
            if count:
                entries.append((tuple(by_maker[i][:2]), count, (i, j)))
        else:
            count = len(by_maker[i]) * len(by_maker[j])
            if count:
                entries.append(((by_maker[i][0], by_maker[j][0]), count, (i, j)))
    assert sum(count for _, count, _ in entries) == comb(len(alive), 2)
    return entries


def omissions(rows, names, original, sat=False, keep_tables=False):
    result = []
    for i, row in enumerate(rows):
        remaining = (*rows[:i], *rows[i + 1:])
        response = physical(remaining, names, SIX)
        assert original & response == original
        if sat:
            assert sat_table(remaining, names, SIX) == response
        added = response ^ original
        report = {"omitted_knot_index": i, "allowed": response.bit_count(), "released": added.bit_count(),
                  "released_witness": word(first(added), len(names)) if added else None}
        if keep_tables:
            report["omitted"] = row
            report["table"] = truth_table(response, names)
        result.append(report)
    return result


def measure(rows, old_names, old, pair, *, sat=False, keep_omissions=False):
    new = create(rows, pair, 6)
    names = available(new)
    relation = physical(new, names, SIX)
    assert names == tuple(v for v in old_names if v not in pair) + tuple(new[-1][2:])
    assert relation == via_previous(old, old_names, pair, 4, SIX)
    if sat:
        assert relation == sat_table(new, names, SIX)
    result = {"pair": pair, "new_knot": new[-1], **truth_table(relation, names, keep_mask=sat),
              **verdict(relation, names),
              "individual_omissions": omissions(new, names, relation, sat=sat, keep_tables=keep_omissions)}
    return result, new, relation


def census(max_stage, extra):
    reachable = {(): (tuple(range(6)),)}
    summary = []
    earliest = None
    for stage in range(1, max_stage + 1):
        next_records = {}
        kept = []
        refused = 0
        accepted = 0
        classes = 0
        for signature, rows in sorted(reachable.items()):
            names = available(rows)
            current = physical(rows, names, SIX)
            assert verdict(current, names)["offer"]
            representatives = []
            for pair, count, makers in pair_classes(rows):
                result, new, _ = measure(rows, names, current, pair)
                classes += 1
                result.update({"multiplicity": count, "makers": makers})
                if result["offer"]:
                    signature_next = key(new)
                    result["next_key"] = signature_next
                    next_records.setdefault(signature_next, new)
                    accepted += count
                else:
                    refused += count
                representatives.append(result)
            kept.append({"signature": signature, "knots": rows, "table": truth_table(current, names, keep_mask=False),
                         "pair_class_results": representatives})
        summary.append({"knots": stage, "record_count": len(reachable), "accepted_pairs": accepted,
                        "refused_pairs": refused, "pair_classes": classes, "records": kept,
                        "accepted_next_records": len(next_records)})
        if refused and earliest is None:
            earliest = stage
        if earliest is not None and stage >= earliest + extra:
            break
        reachable = next_records
    return {"earliest_refusal_knots": earliest, "stages": summary}


def split_input(rows, name, fresh):
    new_row = tuple(fresh if v == name else v for v in rows[-1])
    assert fresh not in {v for r in rows for v in r}
    return (*rows[:-1], new_row)


def split_trials(rows, pair, names):
    out = []
    for selected_names in ((pair[0],), (pair[1],), pair):
        new = rows
        fresh = max(max(row) for row in rows) + 1
        for v in selected_names:
            new = split_input(new, v, fresh)
            fresh += 1
        read = physical(new, names, SIX)
        assert read == sat_table(new, names, SIX)
        out.append({"split": selected_names, "table_with_same_observed_names": truth_table(read, names),
                    **verdict(read, names)})
    return out


def designated(canonical, pilot):
    rows = (tuple(range(6)),)
    results = []
    for pair, predicted in (((0, 1), 96), ((2, 6), 252), ((3, 7), 384)):
        names = available(rows)
        result, new, read = measure(rows, names, physical(rows, names, SIX), pair, sat=True, keep_omissions=True)
        assert result["offer"] and result["missing"] == predicted
        if predicted == 96 and canonical:
            result["canonical"] = canonical_check(new, available(new), SIX, read)
        result["split_checks"] = split_trials(new, pair, available(new))
        first_name = available(new)[0]
        projected_names = available(new)[1:]
        smaller = physical(new, projected_names, SIX)
        assert smaller == sat_table(new, projected_names, SIX) == full(len(projected_names))
        result["proper_part_control"] = {"forgot": first_name, "allowed": smaller.bit_count()}
        results.append(result)
        rows = new
        if pilot:
            break
    final = []
    for pair, count, makers in pair_classes(rows):
        names = available(rows)
        result, _, _ = measure(rows, names, physical(rows, names, SIX), pair, sat=True)
        result.update({"multiplicity": count, "makers": makers})
        final.append(result)
    return {"successive_transitions": results, "final_knots": rows, "final_pair_classes": final}


def earliest_sat(report):
    found = report["earliest_refusal_knots"]
    if found is None:
        return None
    stage = next(row for row in report["stages"] if row["knots"] == found)
    record = next(row for row in stage["records"] if any(not t["offer"] for t in row["pair_class_results"]))
    selected = next(t for t in record["pair_class_results"] if not t["offer"])
    rows = record["knots"]
    names = available(rows)
    result, altered, _ = measure(rows, names, physical(rows, names, SIX), selected["pair"], sat=True, keep_omissions=True)
    assert result["sha256"] == selected["sha256"]
    result["split_checks"] = split_trials(altered, selected["pair"], available(altered))
    return {"original_knots": rows, "rejected": result}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pilot", action="store_true")
    p.add_argument("--skip-canonical", action="store_true")
    args = p.parse_args()
    early = census(max_stage=3 if args.pilot else 6, extra=0 if args.pilot else 1)
    record = {"primitives": primitive_census(not args.skip_canonical and not args.pilot), "six": early,
              "designated": designated(not args.skip_canonical and not args.pilot, args.pilot),
              "earliest_refusal_literal_SAT": earliest_sat(early)}
    print(json.dumps(record, sort_keys=True, separators=(",", ":")))
