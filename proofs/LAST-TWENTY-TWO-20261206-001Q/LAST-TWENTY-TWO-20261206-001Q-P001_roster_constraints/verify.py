"""Reconstruct the mathematical clauses and check the recorded refutations separately from the search."""

from argparse import ArgumentParser
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
from time import perf_counter, process_time
import json

from pysat.solvers import Cadical153, Minisat22

from selector import System, calibration_cases, digest, inputs, read, toys, write


def literal(v, bit):
    return v if bit else -v


def verified_basis(case):
    plain = [(i,) for i in case.protected]
    axes = frozenset(case.axes)
    exterior = {i: set(knot) - axes for i, knot in enumerate(case.raw, 1)}
    plain.extend((-i,) for i, outside in exterior.items() if not outside)
    one_hidden = [i for i, outside in exterior.items() if len(outside) == 1]
    for i, j in combinations(one_hidden, 2):
        a, b = (case.raw[k-1] for k in (i, j))
        if exterior[i] != exterior[j] or len(set(a) & set(b)) != 1:
            continue
        hidden, = exterior[i]
        # A signed measured assignment makes the two knots demand opposing values of their common hidden name.
        measured = {n: int(n in b) for n in (*a, *b) if n != hidden}
        for complement, h in product((0, 1), repeat=2):
            values = measured | {hidden: h}
            assert len({values[v] ^ complement for v in a}) == 1 or len({values[v] ^ complement for v in b}) == 1
        plain.append((-i, -j))
    plain.extend(tuple(i for i, knot in enumerate(case.raw, 1) if v in knot) for v in case.axes)
    pay = []
    for pair in sorted({tuple(p) for _, p in case.sources}):
        donors = tuple(i for i, knot in enumerate(case.raw, 1) if set(pair) <= set(knot))
        pay.append(donors)
        for absent in case.protected:
            if absent in donors:
                pay.append(tuple(d for d in donors if d != absent))
    return tuple(dict.fromkeys(plain)), tuple(pay)


def rebuilt_word(case, word, base):
    positives = [(v+base+1) for v in range(case.n)]
    clauses = [(-selector, *(sign*positives[v] for v in knot))
               for selector, knot in enumerate(case.raw, 1) for sign in (1, -1)]
    blocks = sorted({v for triple in case.upper for v in triple})
    maj = {a: base+case.n+a+1 for a in blocks}
    for coarse in blocks:
        child = positives[3*coarse:3*coarse+3]
        mark = maj[coarse]
        for j, k in ((0, 1), (0, 2), (1, 2)):
            for sign in (-1, 1):
                clauses.append((sign*child[j], sign*child[k], -sign*mark))
    clauses.extend(tuple(sign*maj[v] for v in row) for row in case.upper for sign in (1, -1))
    signed = []
    for pins, _ in case.sources:
        for phase in (0, 1):
            signed.append(tuple(literal(positives[v], phase == bit) for v, bit in pins))
    pinned = [(literal(positives[v], word & (1 << idx)),) for idx, v in enumerate(case.axes)]
    return clauses + signed + pinned, clauses + pinned


def actual_counterexample(case, evidence):
    data = int(evidence["state_hex"], 16)
    assert 0 <= data < 1 << case.n
    values = tuple((data >> n) & 1 for n in range(case.n))
    claim = evidence["violation"]
    kind = evidence["kind"]
    if kind == "source":
        requested = tuple(tuple(p) for p in claim)
        assert any(requested == pins for pins, _ in case.sources)
        assert all(values[n] == bit for n, bit in requested)
    else:
        assert kind == "coarse" and tuple(claim) in case.upper
        assert all(sum(values[3*v:3*v+3]) < 2 for v in claim)
    violated = tuple(i for i, row in enumerate(case.raw, 1) if len({values[n] for n in row}) == 1)
    assert tuple(evidence["retain_one"]) == violated
    pure = any(len({sum(values[3*v:3*v+3]) >= 2 for v in row}) == 1 for row in case.upper)
    return violated, pure


def formula(case, transcript):
    plain, pay = verified_basis(case)
    fixed = list(dict.fromkeys((*plain, *pay)))
    pure = list(plain)
    nwords = 0
    bad_coarse = bad_source = 0
    words = set()
    span = case.n + 1 + max((v for row in case.upper for v in row), default=-1)
    for step in transcript:
        assert len(step) == 1
        if "word" in step:
            w = step["word"]
            assert 0 <= w < (1 << len(case.axes)) and (w & 1) == 0 and w not in words
            pair = rebuilt_word(case, w, len(case.raw) + nwords * span)
            fixed.extend(pair[0])
            pure.extend(pair[1])
            words.add(w)
            nwords += 1
        else:
            evidence = step["counterexample"]
            clause, coarse = actual_counterexample(case, evidence)
            fixed.append(clause)
            if coarse:
                pure.append(clause)
            if evidence["kind"] == "coarse":
                bad_coarse += 1
            else:
                bad_source += 1
    return fixed, pure, {"verified_word_copies": nwords, "verified_coarse_counterexample_states": bad_coarse,
                         "verified_signed_source_counterexample_states": bad_source}


def rup(clauses, sequence):
    if not sequence or tuple(sequence[-1]):
        return False
    with Minisat22() as check:
        for clause in clauses:
            check.add_clause(tuple(clause))
        for lemma in sequence:
            if len(set(lemma)) != len(lemma) or 0 in lemma:
                raise ValueError("Malformed certificate clause")
            propagates, _ = check.propagate(assumptions=[-v for v in lemma])
            if propagates:
                return False
            if lemma:
                check.add_clause(lemma)
    return True


def witness_exists(clauses):
    if () in clauses:
        return False
    with Cadical153(bootstrap_with=clauses) as check:
        return check.solve()


def verify_optimistic(case, row):
    kept = tuple(row["last_retained_ids"])
    assert set(case.protected) <= set(kept)
    knots = tuple(case.raw[i-1] for i in kept)
    clauses = [tuple(sign*(v+1) for v in knot) for knot in knots for sign in (1, -1)]
    proof = row["literal_original_projection"]
    if proof["method"] == "complete_literal_tables":
        with Minisat22(bootstrap_with=clauses) as check:
            for digits in product((0, 1), repeat=len(case.axes)):
                assert check.solve(assumptions=[literal(v+1, b) for v, b in zip(case.axes, digits, strict=True)])
    else:
        assert proof["method"] == "independently_replayed_existential_resolution"
        working = {frozenset(clause) for clause in clauses}
        for n, length in zip(proof["elimination_order"], proof["clauses_after_each_elimination"], strict=True):
            assert n not in case.axes
            pos, neg, unused = set(), set(), set()
            for clause in working:
                part, reduced = ((pos, clause - {n+1}) if n+1 in clause else
                                 (neg, clause - {-n-1}) if -n-1 in clause else (unused, clause))
                part.add(reduced)
            for a, b in product(pos, neg):
                combined = a | b
                if not any(-v in combined for v in combined):
                    unused.add(combined)
            working = unused
            assert length == len(working)
        assert not working


def verify(path):
    started, cpu = perf_counter(), process_time()
    receipt = read(path)
    frame, upper, enrolled = inputs()
    if receipt["mode"] == "calibration":
        menu = [*toys(), *calibration_cases(frame, upper, enrolled)]
    else:
        case_lookup = {c.structural_rank: c for c in frame.residual}
        menu = [System.from_case(frame, upper, case_lookup[rank]) for rank in enrolled]
    assert receipt["full_population"] == [case.rank for case in menu]
    assert [row["rank"] for row in receipt["results"]] == receipt["full_population"][:len(receipt["results"])]
    evidence = []
    for system, row in zip(menu, receipt["results"]):
        assert row["axes"] == list(system.axes) and row["protected"] == list(system.protected)
        assert row["physical_rows_sha256"] == digest(system.raw)
        fixed, pure, individual_checks = formula(system, row["events"])
        assert len(fixed) == row["clause_count"] and digest(fixed) == row["clause_sha256"]
        item = {"rank": system.rank, "reconstructed_clause_sha256": digest(fixed), "reconstructed_clause_count": len(fixed),
                "status": row["status"], **individual_checks}
        if row["status"] == "selector_unsat":
            assert not witness_exists(fixed)
            checked = rup(fixed, row["RUP_additions"])
            assert checked, f"The fixed-source RUP proof did not replay for {system.rank}"
            loose_unsat = not witness_exists(pure)
            item.update(fixed_source_independent_unsat=True, RUP_steps=len(row["RUP_additions"]),
                        same_transcript_pure_coarse_only_unsat=loose_unsat,
                        same_transcript_pure_coarse_only_root_propagation=loose_unsat and rup(pure, [[]]))
        elif row["status"] == "optimistic_full_subset":
            assert witness_exists(fixed)
            verify_optimistic(system, row)
            item["independent_full_original_projection"] = True
        evidence.append(item)
    return {"receipt_sha256": sha256(path.read_bytes()).hexdigest(), "case_checks": evidence,
            "fixed_source_exclusions": sum(x.get("fixed_source_independent_unsat", 0) for x in evidence),
            "independently_verified_RUP_proofs": sum("RUP_steps" in x for x in evidence),
            "coarse_only_exclusions_on_same_transcript": [x["rank"] for x in evidence if x.get("same_transcript_pure_coarse_only_unsat")],
            "all_frozen_cases_covered": len(evidence) == len(menu),
            "seconds": perf_counter()-started, "CPU_seconds": process_time()-cpu}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("receipt", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = verify(args.receipt)
    print(json.dumps({"sha256": write(args.output, result), "cases": len(result["case_checks"]),
                      "exclusions": result["fixed_source_exclusions"], "RUP_proofs": result["independently_verified_RUP_proofs"],
                      "coarse_only": result["coarse_only_exclusions_on_same_transcript"],
                      "seconds": result["seconds"]}), flush=True)


if __name__ == "__main__":
    main()
