"""Independent comparison of the earlier seed-11 holder at its true onset."""

from base64 import b64decode
from hashlib import sha256
from itertools import combinations, product
import json
from time import perf_counter
from zlib import decompress

from pysat.solvers import Cadical195, Glucose3

from replay import HERE, ROOT, INPUTS, MIXED, WORDS, clauses, digest, forbidding, inverted, output_mask, valid, word_at
from timing import registered


SOURCE = ROOT / "artifacts/REUSE-GROWN-20261203-001/REUSE-GROWN-20261203-001-E001_free_births"
EXPECTED_SOURCE = "21a8c7d8882aa33205f4cfe5c750def5518efbac52a4e6cc010717aef84e7751"
HOLDER = 37
LOCK = "82e315058e"


def raw_history():
    exact = (SOURCE / "witness_grown.json").read_bytes()
    case = json.loads((SOURCE / "candidates/h0078.json").read_bytes())
    doc = json.loads(exact)
    zipped = decompress(b64decode(case["births_zlib"], validate=True))
    if (sha256(exact).hexdigest() != EXPECTED_SOURCE or sha256(zipped).hexdigest() != doc["births_sha256"]
            or case["births_sha256"] != doc["births_sha256"] or json.loads(zipped) != doc["births"]
            or case["case"] != "h0078" or (doc["old_probability"], doc["cadence"], doc["weighting"]) != (0.9, 2, "pair")
            or len(doc["base"]) != 33 or len(doc["births"]) != 600):
        raise ValueError("The comparison source or archived paired cadence changed")
    return tuple(map(tuple, doc["base"])), tuple(map(tuple, doc["births"]))


def oriented_cases(stage, join=None, forbid=(), agree=()):
    n = max(x for k in stage for x in k) + 1
    copy = lambda x: x + 1 if x in INPUTS else n + x + 1
    cnf = list(clauses(stage)) + list(clauses(stage, copy))
    for mixed in forbid:
        cnf.append(forbidding(mixed, tuple(x + 1 for x in join)))
        cnf.append(forbidding(mixed, tuple(copy(x) for x in join)))
    cnf.extend(((-HOLDER - 1,), (copy(HOLDER),)))
    for x in agree:
        cnf.extend(((x + 1, -copy(x)), (-x - 1, copy(x))))
    tested = product(WORDS, repeat=2) if join is not None and not forbid else [(None, None)]
    out = {}
    with Cadical195(bootstrap_with=cnf) as solver:
        for left, right in tested:
            pins = () if left is None else tuple((2 * int(b) - 1) * x for b, x in zip(left + right,
                     tuple(x + 1 for x in join) + tuple(copy(x) for x in join), strict=True))
            if not solver.solve(assumptions=pins):
                continue
            true = {p for p in solver.get_model() if p > 0}
            u = sum(1 << x for x in range(n) if x + 1 in true)
            v = sum(1 << x for x in range(n) if copy(x) in true)
            if (not valid(u, stage) or not valid(v, stage) or word_at(u, INPUTS) != word_at(v, INPUTS)
                    or word_at(u, (HOLDER,)) != "0" or word_at(v, (HOLDER,)) != "1"):
                raise ValueError("A comparison pair violates the saved scope or orientation")
            if join and ((left is not None and (word_at(u, join), word_at(v, join)) != (left, right))
                         or any(word_at(s, join) in forbid for s in (u, v))):
                raise ValueError("A reported comparison word pair violates its local arm pins")
            out[(left, right)] = {"states": [hex(u), hex(v)], "input": word_at(u, INPUTS),
                                  "joined_words": [word_at(s, join) for s in (u, v)] if join else None,
                                  "changed_grown_names": [x for x in range(len(INPUTS), n) if (u ^ v) & (1 << x)]}
    return out


def projection(stage, join):
    cols = (*INPUTS, HOLDER, *join)
    n = max(x for k in stage for x in k) + 1
    values = {}
    with Glucose3(bootstrap_with=list(clauses(stage))) as solver:
        while solver.solve():
            state = sum(1 << (lit - 1) for lit in solver.get_model() if 0 < lit <= n)
            old = state & ((1 << len(INPUTS)) - 1)
            holder = (state >> HOLDER) & 1
            triple = 1 << int(word_at(state, join), 2)
            record = values.setdefault(old, [0, 0])
            if record[holder] & triple or not valid(state, stage):
                raise ValueError("A projected comparison witness duplicates a sealed projection or violates a law")
            record[holder] |= triple
            solver.add_clause(forbidding(word_at(state, cols), tuple(x + 1 for x in cols)))
    return values


def minima(pre, join, opposed):
    n = max(x for knot in pre for x in knot) + 1
    names = set(range(len(INPUTS), n))
    any_pairs = oriented_cases(pre, join, agree=sorted(names - {HOLDER}))
    if not any_pairs:
        raise ValueError("The comparison lacks a claimed one-name change")
    any_proof = next(iter(any_pairs.values()))
    separated = [p for p in opposed if sum(word in MIXED for word in p) == 1]
    differences = [{x for x, a, b in zip(join, left, right, strict=True) if a != b} for left, right in separated]
    other, = set.intersection(*differences)
    pinned = oriented_cases(pre, join, agree=sorted(names - {HOLDER, other}))
    fixed = next((p for pair, p in pinned.items() if pair in separated), None)
    if fixed is None or fixed["changed_grown_names"] != sorted((HOLDER, other)) or any_proof["changed_grown_names"] != [HOLDER]:
        raise ValueError("The comparison two-name bound lacks an attaining pair")
    return {"any_pair": {"minimum": 1, "example": any_proof, "lower_bound": "The opposed holder itself must change."},
            "exactly_one_passing_arm": {"minimum": 2, "example": fixed,
                                         "lower_bound": "The phased holder and the differing joined name must both change."}}


def main():
    start = perf_counter()
    base, births = raw_history()
    appears = next(i for i, knot in enumerate(births, 1) if HOLDER in knot)
    low, high = appears, 193
    while low < high:
        mid = (low + high) // 2
        if oriented_cases(base + births[:mid]):
            low = mid + 1
        else:
            high = mid
    onset = low
    join = births[onset - 1]
    if onset != 193 or join != (43, 51, 64) or HOLDER in join:
        raise ValueError("The independent onset search found a different event")
    pre = base + births[:onset - 1]
    post = base + births[:onset]
    pair_end = base + births[:onset + 1]
    support = tuple(p for p in combinations(join, 2) if any(set(p) <= set(law) for law in pre))
    second_support = tuple(p for p in combinations(births[onset], 2) if any(set(p) <= set(law) for law in post))
    gates = {t: registered(stage) for t, stage in ((192, pre), (193, post), (194, pair_end))}
    if not support or not second_support or not all(gate["passes"] for gate in gates.values()):
        raise ValueError("The archived pair did not retain an individually legal intermediate birth")
    opposed = oriented_cases(pre, join)
    if not opposed or oriented_cases(post) or oriented_cases(pair_end) or set(opposed) != {(inverted(v), inverted(u)) for u, v in opposed}:
        raise ValueError("The exact odd or paired check disagrees with the onset or the complete polarity law")
    pre_map, post_map, batched = (projection(stage, join) for stage in (pre, post, pair_end))
    survived = {}
    for original, (a, b) in pre_map.items():
        row = [a & 126, b & 126]
        if any(row):
            survived[original] = row
    if survived != post_map or set(post_map) != set(pre_map) or not batched.keys() <= post_map.keys():
        raise ValueError("The literal born knot disagrees with the full independently projected original-input tables")
    observed = [[0] * 4 for _ in range(4)]
    joint = set()
    for x, local in pre_map.items():
        observed[output_mask(local)][output_mask(post_map[x])] += 1
        a, b = local
        joint.update((format(u, "03b"), format(v, "03b")) for u, v in product(range(8), repeat=2) if a & (1 << u) and b & (1 << v))
    if observed[3] != [0, 13, 13, 0] or observed[1][0] or observed[2][0] or len(pre_map) != 884 or joint != set(opposed):
        raise ValueError("A reported preservation, resolution, or opposed cell differs from independent projections")
    rows = [{**proof, "passing_holder_values": [y for y, word in enumerate(words) if word in MIXED]} for words, proof in opposed.items()]
    real = [[p for p in row["joined_words"]] for row in rows if len(row["passing_holder_values"]) == 1]
    if not real:
        raise ValueError("The comparison lacks an explicit accepted arm on a resolving input")
    result = {"freeze": LOCK, "source_sha256": EXPECTED_SOURCE, "case": "h0078", "holder": HOLDER,
              "introduced": appears, "first_determined": onset, "first_registered_pair_end": onset + 1,
              "new_knot": join, "actual_following_knot": births[onset], "held_pairs_before_each": [support, second_support],
              "gate_receipts": gates, "pre_use_sha256": digest(pre), "immediately_after_sha256": digest(post),
              "ordered_word_cells": rows, "unsatisfiable_word_cells": 64 - len(rows),
              "minimum_changes": minima(pre, join, opposed),
              "one_clause_opposition_remains": {w: bool(oriented_cases(pre, join, (w,))) for w in ("000", "111")},
              "start_inputs_before": len(pre_map), "start_inputs_after_193": len(post_map), "start_inputs_after_194": len(batched),
              "ambiguous_before": sum(observed[3]), "resolved_to_0": observed[3][1], "resolved_to_1": observed[3][2],
              "removed_previously_ambiguous": observed[3][0], "removed_previously_unique": observed[1][0] + observed[2][0],
              "transition_counts": observed, "pre_and_post_map_sha256": digest([sorted(pre_map.items()), sorted(post_map.items())]),
              "elapsed_seconds": round(perf_counter() - start, 6)}
    target = HERE / "compare.json"
    temp = target.with_suffix(".tmp")
    temp.write_text(json.dumps(result, indent=2) + "\n")
    temp.replace(target)
    print(json.dumps({k: v for k, v in result.items() if k not in ("gate_receipts", "pre_and_post_map_sha256")}, indent=2))


if __name__ == "__main__":
    main()
