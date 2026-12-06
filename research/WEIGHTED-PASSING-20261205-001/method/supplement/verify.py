"""Rebuild each issued query, validate its lemmas, and check the signed certificate."""

from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from pathlib import Path
import gzip
import json

from pysat.solvers import Cadical195, Minisat22

from proof_check import check_proof, formula_sha256
from run import MAIN, check_authority, load_case
from solve import Encoding, PAIR_WORDS, REGIMES, cnf, conditional_join, connected, digest, isolated_replay, pins, require
from parts import FLIP, interface_names, word


def verify_positive(tape, pair, axes, missing, regime, result):
    parts = tuple(tuple(side) for side in result["parts"])
    require(all(connected(tape, side, port) and tape.born[port] in side for side, port in zip(parts, pair, strict=True)),
            "A proposed part does not reach its output")
    require(all(isolated_replay(tape, side)["passes"] for side in parts), "An isolated history fails its exact replay")
    participants = [{v for i in side for v in tape.knots[i]} for side in parts]
    grown = [names & tape.born.keys() for names in participants]
    require(set(parts[0]).isdisjoint(parts[1]) and grown[0].isdisjoint(grown[1])
            and all(not (grown[0].intersection(row) and grown[1].intersection(row)) for row in tape.before),
            "The two proposed parts have an earlier actual joint use")
    w = result["witness"]
    scope, product = REGIMES[regime]
    fixed = interface_names(tape, pair, axes, parts, scope)
    require(tuple(w["fixed_names"]) == fixed and w["scope"] == scope and w["product_of_measured_contributions"] == product,
            "Recorded common interface differs")
    witnesses = [w["before_witnesses_by_output"][v] for v in PAIR_WORDS] + list(w["withdrawal_witnesses_at_same_interface"])
    states = [int(row["full_state_hex"], 16) for row in witnesses]
    mask = (1 << tape.width) - 1
    snapshots = [tape.before] * 4 + [
        tape.base + tuple(tape.knots[i] for i in range(1, tape.a0 + 1) if i not in side) for side in parts]
    for state, row, laws in zip(states, witnesses, snapshots, strict=True):
        require(0 <= state <= mask and int(row["complement_hex"], 16) == state ^ mask
                and word(state, fixed) == w["fixed_word"] and word(state ^ mask, fixed) == w["complement_fixed_word"]
                and word(state, axes) == row["measured_word"] and word(state ^ mask, axes) == row["complement_measured_word"]
                and word(state, pair) == row["output_pair"] and all(word(state, law) not in ("000", "111") for law in laws),
                "A signed state fails the claimed literals or a retained law")
    require(tuple(word(s, pair) for s in states[:4]) == PAIR_WORDS, "Incomplete before product")
    other, = set(tape.closing) - set(pair)
    t = word(states[0], (other,))
    require(all(word(s, (other,)) == t for s in states) and w["third_value"] == t and missing[1] == missing[0].translate(FLIP),
            "Closing third or measured complementary pair changed")
    equal = int(t * 2, 2)
    require(all(word(states[i], axes) == missing[0] for i in (equal, 4, 5))
            and tuple(w["coupled_outputs_after"]) == tuple(p for p in PAIR_WORDS if p != t * 2),
            "The lost word or a returned word is on a different setting")
    for i, s in enumerate(states[:4]):
        require((word(s, tape.closing) not in ("000", "111")) == (i != equal), "The actual closing does not remove exactly one corner")
    with Minisat22(bootstrap_with=cnf(tape.stage)) as intact:
        require(not intact.solve(assumptions=pins(axes, missing[0])), "The observed word was never lost")
    if product:
        for side, (names, other_names) in enumerate((participants, participants[::-1])):
            local = (names - other_names - set(fixed)) & set(axes)
            corners = ((0, 1), (2, 3)) if side == 0 else ((0, 2), (1, 3))
            require(local and all(word(states[i], sorted(local)) == word(states[j], sorted(local)) for i, j in corners),
                    "A private measured contribution varies at fixed output")


def native_clause(e, lemma):
    names = tuple(lemma["missing_name_triple"])
    origin = lemma["original_birth"]
    last = lemma["at_birth"]
    core = lemma["equality_core"]
    visible = sorted(e.tape.born[v] for v in names if v in e.tape.born)
    require(len(names) == 3 and e.tape.knots[origin] == names and 0 < origin <= last < e.tape.a0
            and visible == lemma["visibility_introductions"] and all(0 < i <= last for i in core + visible)
            and origin not in core + visible, "Invalid isolated-prefix obstruction")
    laws = e.tape.base + tuple(e.tape.knots[i] for i in core)
    with Cadical195(bootstrap_with=cnf(laws)) as checker:
        require(not checker.solve(assumptions=pins(names, "000")), "The claimed native core admits its forbidden equality")
    selectors = e.select[lemma["color"]]
    result = tuple([-selectors[i - 1] for i in sorted(set(core + visible))] + [selectors[origin - 1]])
    require(result == tuple(lemma["clause"]), "Native learned clause does not match its certified core")
    return result


def verify_pair(tape, pair, axes, missing, regime, answer):
    if "early_prior_or_projection" in answer:
        early = conditional_join(tape, *pair)
        require(not early["passes"] and digest(early) == digest(answer["early_prior_or_projection"]), "Early gate disagrees")
        return "earlier_joint_or_missing_pair"
    if "initial_cnf_sha256" not in answer:
        require(answer["status"] == "unresolved", "An issued decision has no proof or witness")
        return "unresolved"
    enc = Encoding(tape, pair, axes, missing, regime)
    require(enc.variables == answer["variables"] and digest(enc.clauses) == answer["initial_cnf_sha256"], "Initial formula mismatch")
    learned = set()
    for lemma in answer["lemmas"]:
        if lemma["kind"] == "native":
            clauses = (native_clause(enc, lemma),)
        else:
            require(lemma["kind"] == "connectivity", "Unknown learned clause")
            side, selected = lemma["color"], lemma["selected"]
            require(not connected(tape, selected, pair[side]), "A rooted history was rejected")
            clauses = enc.graph.cut(selected, pair[side], enc.select[side])
            require(digest(clauses) == digest(lemma["clauses"]), "Connectivity cut changed")
        for clause in clauses:
            clause = tuple(clause)
            if clause not in learned:
                enc.clauses.append(clause)
                learned.add(clause)
    require(len(enc.clauses) == answer["final_clause_count"] and digest(enc.clauses) == answer["final_cnf_sha256"],
            "Final formula does not match the rebuilt lemmas")
    if answer["status"] == "verified_new":
        verify_positive(tape, pair, axes, missing, regime, answer)
        return "signed_positive"
    if answer["status"] == "unresolved":
        return "unresolved"
    proof = answer["negative"]
    require(answer["status"] == "exhausted" and proof["negative"] and formula_sha256(enc.clauses) == proof["formula_sha256"],
            "Negative result does not certify the issued formula")
    if proof["proof_verified"]:
        verification = check_proof(enc.clauses, proof["proof_lines"])
        require(verification["passes"] and verification["additions"] == proof["proof_additions"], "Unit proof failed")
        return "unit_proof"
    require(proof["status"] == "independent_unsat", "An unverified proof requires two agreeing complete solvers")
    with Minisat22(bootstrap_with=enc.clauses) as other:
        require(not other.solve(), "Second exact search disagrees on non-traced negative")
    return "independent_unsat"


def verify(index_file, evidence_file):
    bound = sha256(index_file.read_bytes()).hexdigest()
    with gzip.open(index_file) as f:
        index = json.load(f)["evidence"]
    with gzip.open(evidence_file) as f:
        issued = json.load(f)["evidence"]
    require(issued["science_seal"] == index["science_seal"] and issued["index_sha256"] == bound
            and issued["frozen_dependencies"] == check_authority() and issued["cases"].keys() == index["cases"].keys(),
            "Supplemental query universe differs from the index")
    count = Counter()
    links = {}
    for case_id, case in index["cases"].items():
        tape, requested = load_case(case, index["science_seal"])
        claim = issued["cases"][case_id]
        require(claim["stage_sha256"] == case["stage_sha256"] and claim["source_hits"] == case["source_hits"]
                and claim["regimes"].keys() == requested.keys(), "Aliases, raw history, or grade scope differ")
        for regime, pairs in requested.items():
            query = claim["regimes"][regime]
            outcomes = query["pair_results"]
            ordered = sorted(pairs)
            require(list(map(list, ordered)) == query["indexed_unresolved_pairs"] and 0 < len(outcomes) <= len(ordered),
                    "Unresolved pair coverage differs from the primary grade")
            statuses = []
            for pair, outcome in zip(ordered, outcomes, strict=False):
                require(tuple(outcome.get("pair", pair)) == pair and outcome.get("regime", regime) == regime, "Pair/order changed")
                count[verify_pair(tape, pair, case["axes"], case["missing"], regime, outcome)] += 1
                statuses.append(outcome["status"])
            if "verified_new" in statuses:
                require(statuses.index("verified_new") == len(statuses) - 1 and query["grade"] == "verified_new", "Positive stop changed")
            else:
                expected = "exhausted" if all(s == "exhausted" for s in statuses) else "unresolved"
                require(len(statuses) == len(ordered) and query["grade"] == expected, "A pair is missing or the grade is overstated")
        for hit in case["source_hits"]:
            key = hit["arm"], hit["family"], hit["phase"], hit["path"], hit["first_hit_event_sha256"]
            require(key not in links, "Weighted occurrence counted twice")
            updated = {}
            for old in hit["unresolved_by_regime"]:
                grade = claim["regimes"][MAIN if old == "structural_or" else old]["grade"]
                updated[old] = "verified_repetition" if grade == "exhausted" else grade
            links[key] = (case_id, case["stage_sha256"], hit["mass"], updated)
    for row in issued["occurrences"]:
        key = row["arm"], row["family"], row["phase"], row["weighted_path"], row["first_hit_event_sha256"]
        require(links.pop(key) == (row["case_id"], row["stage_sha256"], row["mass"], row["supplemental_grades"]),
                "Weighted occurrence or supplementary grade differs")
    require(not links, "Weighted occurrences missing")
    return {"index_sha256": bound, "supplement_sha256": sha256(evidence_file.read_bytes()).hexdigest(),
            "distinct_indexed_readings": len(index["cases"]), "weighted_occurrences": len(issued["occurrences"]),
            "operand_pair_regimes": dict(count), "new_draws": 0}


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("index", type=Path)
    parser.add_argument("evidence", type=Path)
    arguments = parser.parse_args()
    print(json.dumps(verify(arguments.index, arguments.evidence), sort_keys=True))
