"""Independently audit the three mixed zero-step whole-family refusals."""

from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from itertools import combinations
import gzip
import json
from pathlib import Path
from time import perf_counter

from pysat.solvers import Glucose3

from zero_step_job import OUT, PLAN, ROOT, clauses, enforce, input_certificate, load_case, write_output
from role_menu import laws, parent_menu


def read(path):
    raw = path.read_bytes()
    return json.loads(gzip.decompress(raw)), sha256(raw).hexdigest()


def literal(v, b):
    return v+1 if b else -(v+1)


def complete_semantic_replay(n, base, source):
    """Keep both complete NAE laws and their actual fresh name in the queries."""
    book = Counter()
    packet = []
    body = None
    board = None
    checked = set()
    template = clauses(base)
    try:
        for candidate in parent_menu(base, source, n):
            if candidate in checked:
                book["duplicate_raw_spellings"] += 1
                continue
            checked.add(candidate)
            physical = laws(candidate.moves)
            prefix = physical[:-2]
            if prefix != body:
                if board is not None:
                    board.delete()
                body = prefix
                board = Glucose3(bootstrap_with=template + clauses(body))
                flags = {}
                next_flag = max(candidate.axes)+2
                book["prior_subproblems"] += 1
            for move in physical[-2:]:
                if move not in flags:
                    for row in clauses((move,)):
                        board.add_clause([-next_flag, *row])
                    flags[move] = next_flag
                    next_flag += 1
            require_moves = [flags[k] for k in physical[-2:]]
            measured = [literal(v, int(bit)) for v, bit in zip(candidate.axes, candidate.losses[0], strict=True)]
            outcomes = []
            for sign in (1, -1):
                word = [sign*p for p in measured]
                pre = board.solve(assumptions=word + require_moves[:1])
                post = board.solve(assumptions=word + require_moves)
                outcomes.append((pre, post))
            enforce(outcomes[0] == outcomes[1], "The real literal sign computation lost complement symmetry")
            pre, post = outcomes[0]
            disposition = "isolated_signed_word_passes" if pre and not post else "prematurely_lost" if not pre else "survives_the_parent_close"
            book[disposition] += 1
            book["distinct_raw_spellings"] += 1
            if disposition == "isolated_signed_word_passes":
                packet.append(candidate.moves)
    finally:
        if board is not None:
            board.delete()
    return book, tuple(packet)


def check_chronology(base, candidate, refusal):
    prefix = list(base)
    active = {v for knot in prefix for v in knot}
    for age, raw in enumerate(candidate, 1):
        (x, y), third, fresh = raw
        actual = tuple(sorted((x, y, third)))
        if age == 11:
            break
        enforce(actual not in prefix and any({x, y} <= set(row) for row in prefix), "The intact prefix itself cannot pay an earlier knot")
        enforce((third == max(active)+1) if fresh else third in active, "An offered name changed its fresh status")
        prefix.append(actual)
        active.add(third)
    paid = [i for i, row in enumerate(prefix) if {x, y} <= set(row)]
    omitted = len(base)+9  # The tenth actual upper knot, the old A close.
    enforce(paid == [omitted] and fresh and third == max(active)+1, "Birth ten was not the actual unique payer")
    reduced = prefix[:omitted] + prefix[omitted+1:]
    for pair in combinations(actual, 2):
        enforce(not any(set(pair) <= set(row) for row in reduced), "A payer alias was missed after omission")
    saved = refusal["receipt"]
    first = saved["first_refusal"]
    enforce(saved["role"] == "birth_10" and first["birth"] == 11 and first["failure"] == "pair_unavailable"
            and first["payer"] == [x, y] and first["third"] == third and not first["alternative_pairs"], "The issued refusal does not match the independent prefix")
    return {"omitted_upper_knot": prefix[omitted], "new_knot_requiring_its_payer": actual, "sole_payer_pair": (x, y)}


def audit(folder):
    began = perf_counter()
    plan = json.loads(PLAN.read_bytes())
    arm, arm_sha = read(folder / "zero_step_ac_tail_enrollment.json.gz")
    outcomes = []
    for i in (1, 2, 3):
        row = plan["cases"][i-1]
        doc, _ = input_certificate(ROOT / row["path"], row["sha256"])
        base = tuple(map(tuple, doc["base"]))
        if i == 2:
            early, receipt_sha = read(folder / "zero_step_02.json.gz")
            refusal = early["baseline"]
            parents, _, _ = load_case(doc["passing_candidates"][0], doc["n"], base)
            older = tuple(v for v, _ in parents[refusal["parent_side"]].old_pins)
            certificate = refusal["evidence"]
            enforce(tuple(v for v in older if v != refusal["forgotten_old_original"]) == tuple(certificate["axes"]), "The missing word lies on a different proper projection")
            pins = [literal(v, b) for v, b in certificate["forbidden_pins"]]
            with Glucose3(bootstrap_with=clauses(base)) as independent:
                enforce(all(not independent.solve(assumptions=[sign*x for x in pins]) for sign in (1, -1)), "The older missing word has a realization")
            outcomes.append({"ordinal": i, "kind": "older_A_proper_projection", "both_signs_exact": True, "receipt_sha256": receipt_sha})
            continue
        earlier, receipt_sha = read(folder / f"zero_step_{i:02d}_ac_tail.json.gz")
        frozen = next(c for c in arm["cases"] if c["ordinal"] == i)
        parents, _, _ = load_case(doc["passing_candidates"][0], doc["n"], base)
        book, ordered = complete_semantic_replay(doc["n"], base, parents[frozen["A_side"]])
        issued = [x["chronological_tape"] for x in earlier["A"]["signed_candidates"]]
        enforce(json.loads(json.dumps(ordered)) == issued and book == Counter(frozen["complete_raw_sign_sweep"]["counts"]), "The full unfiltered independent menus disagree")
        examples = [check_chronology(base, moves, grade) for moves, grade in zip(issued, earlier["A"]["signed_candidates"], strict=True)]
        outcomes.append({"ordinal": i, "full_role_menu": book, "retained_payer_refusals": examples, "receipt_sha256": receipt_sha})
    return {"enrollment_sha256": arm_sha, "cases": outcomes, "literal_gate_backend": "Glucose3 with actual guarded NAE knots and both signs",
            "all_three_exact": True, "seconds": perf_counter()-began}


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    result = audit(OUT)
    print(write_output(args.output, result), result["seconds"])
