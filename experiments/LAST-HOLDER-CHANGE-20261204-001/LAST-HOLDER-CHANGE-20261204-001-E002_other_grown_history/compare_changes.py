"""Replay the first determining individual birth of holder 37 in archived history h0078."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys
from time import perf_counter

from pysat.card import CardEnc, EncType
from pysat.solvers import Cadical195, Glucose4, Minicard

HERE = Path(__file__).resolve().parent
TICKET = HERE.parent
ROOT = TICKET.parents[1]
EARLIER = TICKET / (TICKET.name + "-E001_determining_birth")
sys.path.insert(0, str(EARLIER))
import changes_minimum as counts
import changes_words as words

OUT = ROOT / "artifacts" / TICKET.name / HERE.name / "changes"
OLD = "REUSE-GROWN-20261203-001"
SOURCE = ROOT / "artifacts" / OLD / (OLD + "-E001_free_births") / "witness_grown.json"
SOURCE_SHA = "21a8c7d8882aa33205f4cfe5c750def5518efbac52a4e6cc010717aef84e7751"
ORIGINALS = 27
HOLDER = 37


def digest(data):
    return sha256(data).hexdigest()


def load_source():
    data = SOURCE.read_bytes()
    assert digest(data) == SOURCE_SHA
    archive = json.loads(data)
    base, births = tuple(map(tuple, archive["base"])), tuple(map(tuple, archive["births"]))
    assert archive["seed"] == 202612030078 and archive["cadence"] == 2 and archive["start"] == "grown"
    assert archive["weighting"] == "pair" and archive["old_probability"] == 0.9
    assert len(base) == 33 and {x for t in base for x in t} == set(range(ORIGINALS))
    assert digest(words.compact(births)) == archive["births_sha256"]
    return base, births, archive["cadence"]


def scan_threshold(base, births, cadence):
    """Add laws in order and solve after each birth where the holder exists."""
    # Interleaved identifiers have no dependence on the eventually reached roster.
    def first(v):
        return 2 * v + 1

    def second(v):
        return first(v) if v < ORIGINALS else first(v) + 1

    def add(solver, knot):
        for side in (first, second):
            row = [side(v) for v in knot]
            solver.add_clause(row)
            solver.add_clause([-x for x in row])

    rows = []
    seen = set(x for t in base for x in t)
    threshold = birth_of_holder = endpoint = None
    with Cadical195(bootstrap_with=[[-first(HOLDER)], [second(HOLDER)]]) as solver:
        for t in base:
            add(solver, t)
        for i, knot in enumerate(births, 1):
            add(solver, knot)
            seen.update(knot)
            if HOLDER not in seen:
                continue
            if birth_of_holder is None:
                birth_of_holder = i
            opposing = solver.solve()
            if threshold is None and not opposing:
                threshold = i
                endpoint = ((i + cadence - 1) // cadence) * cadence
            rows.append([i, opposing])
            if i == endpoint:
                break
    assert threshold is not None and rows[-1][0] == endpoint
    assert [i for i, sat in rows if sat] == list(range(birth_of_holder, threshold))
    assert all(not sat for i, sat in rows if i >= threshold)
    return {
        "holder_first_present_at_birth": birth_of_holder, "introducing_knot": list(births[birth_of_holder - 1]),
        "first_determining_birth": threshold, "last_ambiguous_prefix": threshold - 1,
        "determining_knot": list(births[threshold - 1]), "previous_registered_endpoint": endpoint - cadence,
        "first_registered_determining_endpoint": endpoint, "opposition_at_each_eligible_prefix": rows
    }


class ChangeModel:
    """Adapter from the earlier generic twin-word model to the native-cardinality checks."""

    def __init__(self, case):
        self.case = case
        self.twins = words.Twins(case, shared_variables=True)
        self.clauses = self.twins.cnf
        self.grown = tuple(self.twins.changed)
        self.deltas = list(self.twins.changed.values())
        self.top = self.twins.last
        self.one_survivor = []
        mixed = [self.top + 1, self.top + 2]
        for flag, side in zip(mixed, (self.twins.left, self.twins.right)):
            a, b, c = [side[v] for v in case.joining]
            self.one_survivor.extend([[-flag, a, b, c], [-flag, -a, -b, -c],
                                      [-a, b, flag], [a, -b, flag], [-b, c, flag], [b, -c, flag]])
        self.one_survivor.extend([mixed, [-v for v in mixed]])

    def left(self, v):
        return self.twins.left[v]

    def delta(self, v):
        return self.twins.changed[v]

    def witness(self, model):
        positives = set(model)
        states = [sum(1 << i for i, lit in enumerate(side) if lit in positives)
                  for side in (self.twins.left, self.twins.right)]
        pair = [words.word_at(s, self.case.joining) for s in states]
        checked = self.twins.witness(model, pair)
        return {"states_hex": [checked["left_hex"], checked["right_hex"]],
                "original_hex": checked["common_original_hex"], "joined_words": pair,
                "survives_determining_birth": [w not in words.EQUAL for w in pair],
                "changed": checked["changed_grown_names"]}

    def native(self, extra, limit=None):
        sat = Minicard(bootstrap_with=self.clauses + extra)
        if limit is not None:
            sat.add_atmost(self.deltas, limit)
        return sat

    def explicit_cnf(self, extra, limit):
        clauses = self.clauses + extra
        if limit is not None:
            count = CardEnc.atmost(self.deltas, bound=limit, top_id=self.top + (2 if extra else 0),
                                   encoding=EncType.seqcounter)
            clauses = clauses + count.clauses
        return clauses


def lower_proof(model, extra, bound, tag, saved=None):
    cnf = model.explicit_cnf(extra, bound)
    cfile, pfile = OUT / (tag + ".cnf"), OUT / (tag + ".drup")
    dn = counts.dimacs(cnf)
    if saved is None:
        with Glucose4(bootstrap_with=cnf, with_proof=True) as solver:
            assert not solver.solve()
            clauses = solver.get_proof()
        # An input already contradictory by unit propagation may produce an empty log.
        if "0" not in clauses:
            clauses.append("0")
        trace = "\n".join(clauses) + "\n"
        checked = counts.verify_rup(cnf, trace)
        cfile.write_bytes(dn)
        pfile.write_text(trace)
    else:
        trace = pfile.read_text()
        assert cfile.read_bytes() == dn
        checked = counts.verify_rup(cnf, trace)
    record = {"excluded_at_most": bound, "cnf": cfile.name, "cnf_sha256": digest(dn),
              "proof": pfile.name, "proof_sha256": digest(trace.encode()), "checked_rup_additions": checked}
    assert saved is None or record == saved
    return record


def input_support(case, additions, original):
    names = tuple(range(1, case.width + 1))
    pins = [names[v] if (original >> v) & 1 else -names[v] for v in range(case.originals)]
    with Cadical195(bootstrap_with=words.law_clauses(case.laws + additions, names)) as solver:
        return [h for h in (0, 1) if solver.solve(assumptions=pins + [names[case.holder] if h else -names[case.holder]])]


def archived_gate_evidence(base, births, threshold):
    """Verify the source receipts plus the exact omitted-law query for the inside-batch prefix."""
    root = SOURCE.parent
    paths = [root / "independent/all_600_witness_prefixes.json", root / "independent/off_h0078_final.json",
             root / "candidates/h0078.json"]
    end_to_end, off, candidate = (json.loads(p.read_bytes()) for p in paths)
    decoded_hash = digest(words.compact(births))
    full = end_to_end["h0078"]
    assert full["source_sha256"] == candidate["births_sha256"] == off["births_sha256"] == decoded_hash
    assert full["start_gate"] and full["individual_prefixes"] == len(births) and full["failed"] == []
    check = off["history_check"]
    after = threshold["first_determining_birth"]
    endpoint = threshold["first_registered_determining_endpoint"]
    assert check["base_gate"]["passes"] and check["endpoint_passes"] and check["single_prefix_refusals"] == {}
    assert check["single_prefixes_checked"] >= endpoint and check["admitted_cadence_checks"] * 2 >= endpoint
    assert check["admitted_cadence_refusals"] == {} and candidate["growth"]["failed_intermediate_prefixes"] == []
    assert endpoint == after + 1 and candidate["seed"] == 202612030078 and candidate["cadence"] == 2
    laws = base + births[:after]
    n = max(map(max, laws)) + 1
    next_knot = births[endpoint - 1]
    names = tuple(range(1, n + 1))
    with Cadical195(bootstrap_with=words.law_clauses(laws, names)) as sat:
        assert sat.solve(assumptions=[-names[v] for v in next_knot])
        values = set(sat.get_model())
    state = sum(1 << i for i, var in enumerate(names) if var in values)
    assert words.allowed(state, laws) and words.word_at(state, next_knot) == "000"
    return {"archived_file_hashes": {str(p.relative_to(ROOT)): digest(p.read_bytes()) for p in paths},
            "decoded_births_sha256": decoded_hash, "all_600_receipt": full,
            "independent_checked_through": check["single_prefixes_checked"],
            "independent_accepted_batch_endpoints": check["admitted_cadence_checks"],
            "independent_gate_method": "Check the full endpoint, bound missing words at shorter prefixes by that endpoint, and locate first absences by exact SAT.",
            "inside_batch_gate": {"individual_prefix": after, "subsequent_registered_endpoint": endpoint,
                                  "next_knot": list(next_knot), "word_at_individual_prefix": "000",
                                  "allowed_state_hex": hex(state),
                                  "reason": "Removing the last law from the accepted batch can leave only that unlaid triple restricted. This allowed equal-word state and its complement restore both of its equal words."}}


def source_record():
    return {str(p.relative_to(ROOT)): digest(p.read_bytes())
            for p in (SOURCE, HERE / "contract.json", Path(__file__).resolve(),
                      EARLIER / "changes_words.py", EARLIER / "changes_minimum.py")}


def produce():
    started = perf_counter()
    base, births, cadence = load_source()
    threshold = scan_threshold(base, births, cadence)
    threshold_seconds = perf_counter() - started
    first = threshold["first_determining_birth"]
    case = words.Case(base + births[:first - 1], ORIGINALS, HOLDER, births[first - 1])
    matrix = words.analyze(case)
    second_encoding = words.replay(case, matrix)
    model, bank = ChangeModel(case), counts.WitnessBank()
    groups = {}
    for tag, extra in (("all", []), ("exactly_one_survivor", model.one_survivor)):
        feasible = [r for r in matrix["ordered_word_types"] if r["before_satisfiable"] and
                    (not extra or sum(w not in words.EQUAL for w in (r["left_word"], r["right_word"])) == 1)]
        if not feasible:
            with model.native(extra) as sat:
                assert not sat.solve()
            groups[tag] = None
            continue
        k = min(r["minimum_changed_grown_names"] for r in feasible)
        names = counts.name_classes(model, extra, None, bank)
        groups[tag] = {
            "minimum": k, "all_pairs": names,
            "forced_change_signs": counts.forced_change_signs(model, extra, names["always_change"]),
            "optimal_pairs": counts.name_classes(model, extra, k, bank),
            "all_optimal_change_sets": counts.optimal_sets(model, extra, k, bank),
            "lower_bound": lower_proof(model, extra, k - 1, "lower_" + tag)
        }
    for row in matrix["ordered_word_types"]:
        if not row["before_satisfiable"]:
            continue
        original = int(row["witness"]["common_original_hex"], 16)
        row["example_states_survive_determining_birth"] = [w not in words.EQUAL for w in (row["left_word"], row["right_word"])]
        row["example_original_holder_values_before"] = input_support(case, (), original)
        row["example_original_holder_values_after"] = input_support(case, (case.joining,), original)
    return {"scope": "One fixed grown-layer history, h0078, seed 202612030078. Both cases share the 27 original input values within each pair.",
            "source_hashes": source_record(), "prefixes": threshold, "post_knot": list(case.joining),
            "pre_stage_sha256_compact_json": digest(words.compact(case.laws)), "before_knots": len(case.laws),
            "before_names": case.width, "grown_names": len(model.grown), "holder": HOLDER,
            "witness_reading": "Names index bits of each complete hexadecimal state, name 0 least significant. States and joined words are always ordered by holder 0 then 1. Each name_witnesses entry is [name, can-agree witness index, can-differ witness index]; null means impossible. Joined words read the determining knot in the stored order.",
            "matrix": matrix, "classes": groups, "witnesses": bank.data, "matrix_separate_encoding_replay": second_encoding,
            "archived_gate": archived_gate_evidence(base, births, threshold),
            "timing_seconds": {"individual_scan": round(threshold_seconds, 6), "complete": round(perf_counter() - started, 6)}}


def replay(saved):
    assert saved["source_hashes"] == source_record()
    base, births, cadence = load_source()
    threshold = scan_threshold(base, births, cadence)
    assert threshold == saved["prefixes"]
    first = threshold["first_determining_birth"]
    case = words.Case(base + births[:first - 1], ORIGINALS, HOLDER, births[first - 1])
    assert saved["archived_gate"] == archived_gate_evidence(base, births, threshold)
    assert digest(words.compact(case.laws)) == saved["pre_stage_sha256_compact_json"]
    assert case.width == saved["before_names"] and len(case.laws) == saved["before_knots"]
    assert words.replay(case, saved["matrix"]) == saved["matrix_separate_encoding_replay"]
    bank, model = saved["witnesses"], ChangeModel(case)
    for w in bank:
        zero, one = map(lambda h: int(h, 16), w["states_hex"])
        r = words.check_witness(case, w["joined_words"], zero, one)
        assert w["original_hex"] == r["common_original_hex"] and w["changed"] == r["changed_grown_names"]
        assert w["survives_determining_birth"] == [word not in words.EQUAL for word in w["joined_words"]]
    for row in saved["matrix"]["ordered_word_types"]:
        if row["before_satisfiable"]:
            original = int(row["witness"]["common_original_hex"], 16)
            assert row["example_original_holder_values_before"] == input_support(case, (), original)
            assert row["example_original_holder_values_after"] == input_support(case, (case.joining,), original)
            assert row["example_states_survive_determining_birth"] == [w not in words.EQUAL for w in (row["left_word"], row["right_word"])]
    for tag, extra in (("all", []), ("exactly_one_survivor", model.one_survivor)):
        group = saved["classes"][tag]
        if group is None:
            with Cadical195(bootstrap_with=model.explicit_cnf(extra, None)) as q:
                assert not q.solve()
            continue
        k = group["minimum"]
        lower_proof(model, extra, k - 1, "lower_" + tag, group["lower_bound"])
        assert group["forced_change_signs"] == counts.forced_change_signs(model, extra, group["all_pairs"]["always_change"])
        for name, bound in (("all_pairs", None), ("optimal_pairs", k)):
            expected = group[name]
            with Cadical195(bootstrap_with=model.explicit_cnf(extra, bound)) as q:
                for v, agree, differ in expected["name_witnesses"]:
                    for is_change, index in ((False, agree), (True, differ)):
                        if index is None:
                            assert not q.solve(assumptions=[model.delta(v) if is_change else -model.delta(v)])
                        else:
                            w = bank[index]
                            assert (v in w["changed"]) == is_change
                            assert bound is None or len(w["changed"]) <= bound
                            assert not extra or sum(w["survives_determining_birth"]) == 1
            rows = expected["name_witnesses"]
            assert [r[0] for r in rows] == list(model.grown)
            assert expected["always_change"] == [v for v, a, d in rows if a is None]
            assert expected["always_agree"] == [v for v, a, d in rows if d is None]
            assert expected["can_do_either"] == [v for v, a, d in rows if a is not None and d is not None]
        with Cadical195(bootstrap_with=model.explicit_cnf(extra, k)) as q:
            for r in group["all_optimal_change_sets"]:
                w = bank[r["witness"]]
                assert k == len(r["changed"]) and w["changed"] == r["changed"]
                assert not extra or sum(w["survives_determining_birth"]) == 1
                q.add_clause([-model.delta(i) for i in r["changed"]])
            assert not q.solve()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "comparison.json"
    if not args.verify:
        result = produce()
        path.write_text(json.dumps(result, indent=2) + "\n")
    result = json.loads(path.read_bytes())
    replay(result)
    print("Determining birth", result["prefixes"]["first_determining_birth"], result["post_knot"])
    print("Feasible word pairs", result["matrix"]["satisfiable_before"])
    for tag, group in result["classes"].items():
        print(tag, group["minimum"], group["all_pairs"]["always_change"], group["all_optimal_change_sets"])
