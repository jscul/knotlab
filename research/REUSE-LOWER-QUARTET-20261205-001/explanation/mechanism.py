"""Check the selected stopped offer by exact projection and a two-law reduction."""
from hashlib import sha256
from itertools import combinations, product
import gzip
import json
from pathlib import Path
import subprocess

from pysat.solvers import Glucose4, Minisat22

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = "REUSE-LOWER-QUARTET-20261205-001"
ARTIFACTS = Path("artifacts") / TICKET / f"{TICKET}-E001_next_use"
SEAL = "8f568f215f42f27f21cfda89fc700beea1f885d2"
RESULT_SHA = "69fba7e4be77691ca6d4f00488e20b9ffa95913c887372e6e161f476481305a0"
Q, TARGET, R = (5, 10, 15, 19), (5, 10, 28, 19), (5, 10, 28, 2)
OLD_MISSING = ("0111", "1000")
NEW_MISSING = ("0101", "1010")
N, EARLIER, START = (2, 15, 28), (5, 22, 28), (2, 10, 22)
ORIGINALS = tuple(range(27))
REAL = tuple(range(31))
ORIGINAL_MASK = (1 << len(ORIGINALS)) - 1
LOCAL = tuple(sorted(set((*Q, *R, *TARGET))))
FLIP = str.maketrans("01", "10")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_at(path, expected):
    data = subprocess.check_output(["git", "show", f"{SEAL}:{path}"], cwd=ROOT)
    require(sha256(data).hexdigest() == expected, f"Sealed input changed at {path}")
    return json.loads(gzip.decompress(data) if str(path).endswith(".gz") else data)


def words(n):
    return ["".join(bits) for bits in product("01", repeat=n)]


def clauses(laws):
    return [[sign * (name + 1) for name in law] for law in laws for sign in (1, -1)]


def pins(names, bits):
    return [name + 1 if bit == "1" else -name - 1 for name, bit in zip(names, bits, strict=True)]


def values(state, names):
    return "".join(str(state >> name & 1) for name in names)


def obeys(state, laws):
    return all(values(state, law) not in ("000", "111") for law in laws)


def whole(solver):
    return sum(1 << (value - 1) for value in solver.get_model() if 0 < value <= len(REAL))


def projection(laws, axes, held=()):
    table = {}
    with Glucose4(bootstrap_with=clauses(laws)) as solver:
        for signs in words(len(axes)):
            if solver.solve(assumptions=[*held, *pins(axes, signs)]):
                state = whole(solver)
                require(values(state, axes) == signs and obeys(state, laws),
                        "A literal state violates the observed word or roster")
                table[signs] = hex(state)
    return table


def archived():
    result = read_at(ARTIFACTS / "result.json", RESULT_SHA)
    candidate = result["witness"]
    base, births = (tuple(map(tuple, candidate[key])) for key in ("base", "births"))
    require(candidate["rank"] == result["last_rank"] == 130 and tuple(candidate["axes"]) == TARGET
            and tuple(candidate["old_quartet"]) == Q and tuple(candidate["lost_by_bin"]) == NEW_MISSING
            and tuple(candidate["old_excluded"]) == OLD_MISSING and len(base) == 32 and len(births) == 28
            and births[-1] == N and births[-2] == (15, 19, 27) and births[23] == EARLIER and base[8] == START
            and base[29] == (6, 15, 19), "The explanation is not the sealed stopped rank")
    source = result["original_input_diagnostic"]
    diagnostic = read_at(ARTIFACTS / source["path"], source["sha256"])
    return candidate, base, births, diagnostic, source


def summarize_relations(base, births, candidate):
    before = base + births[:-1]
    after = base + births
    prior_q = projection(before, Q)
    r23 = projection(base + births[:23], R)
    r24 = projection(base + births[:24], R)
    rfull = projection(before, R)
    two_laws = projection((START, EARLIER), R)
    require(set(prior_q) == set(words(4)) - set(OLD_MISSING) and list(r23) == words(4)
            and set(r24) == set(words(4)) - set(NEW_MISSING) and r24.keys() == rfull.keys() == two_laws.keys(),
            "The selected two-law reading is not the exact old four-name restriction")
    require(all(list(projection((law,), R)) == words(4) for law in (START, EARLIER)),
            "One selected law suffices without the other")
    joined = {"Q_and_N": {}, "Q_R_and_N": {}}
    for signs in words(len(LOCAL)):
        bits = dict(zip(LOCAL, signs, strict=True))
        word = lambda names: "".join(bits[name] for name in names)
        if word(Q) not in prior_q or word(N) in ("000", "111"):
            continue
        new_word = word(TARGET)
        joined["Q_and_N"].setdefault(new_word, []).append(signs)
        if word(R) in two_laws:
            joined["Q_R_and_N"].setdefault(new_word, []).append(signs)
    real_target = projection(after, TARGET)
    require(set(joined["Q_and_N"]) == set(words(4))
            and sorted(joined["Q_R_and_N"]) == list(real_target) == candidate["after_words"],
            "The predicted composed quartet disagrees with the exact actual reading")
    six_actual = projection(after, LOCAL)
    six_reduced = {w for states in joined["Q_R_and_N"].values() for w in states}
    require(set(six_actual) < six_reduced and (len(six_actual), len(six_reduced)) == (34, 36),
            "The six-name scope of equality was misreported")
    return {
        "earlier_Q": {"order": Q, "excluded": OLD_MISSING, "witnesses": prior_q},
        "derived_R": {"order": R, "start_index": 8, "starting_knot": START,
                      "birth": 24, "later_knot": EARLIER, "quantified_name": 22,
                      "at_23": r23, "at_24": r24, "at_27": rfull, "two_law_witnesses": two_laws,
                      "either_law_alone_allows": words(4), "excluded": NEW_MISSING},
        "six_name_order_for_reduced_states": LOCAL, "derived_later_word_completions": joined,
        "actual_later_quartet": {"order": TARGET, "allowed": list(real_target), "witnesses": real_target},
        "actual_six_name_count": len(six_actual), "selected_summary_six_name_count": len(six_reduced),
        "summary_only_six_name_words": sorted(six_reduced - set(six_actual)),
    }


def sufficient_fixed_names(pre, lost_word):
    """Audit sufficient subsets of the five given values for forcing name 2."""
    selected = dict(zip(TARGET, lost_word, strict=True))
    x = selected[28]
    selected[15] = x
    ordered = tuple(sorted(selected))
    valid = []
    measured = []
    with Minisat22(bootstrap_with=clauses(pre)) as solver:
        for size in range(len(ordered) + 1):
            for subset in combinations(ordered, size):
                signs = "".join(selected[name] for name in subset)
                alternative = solver.solve(assumptions=pins(subset, signs) + pins((2,), x.translate(FLIP)))
                if not alternative and not any(set(earlier) <= set(subset) for earlier in valid):
                    valid.append(subset)
                measured.append({"names": subset, "values": signs,
                                 "opposite_2_witness": hex(whole(solver)) if alternative else None})
    require(valid == [(5, 10, 28)], "Unexpected minimal local premise for name 2")
    return {"given_values": selected, "forced_2": int(x), "inclusion_minimal_subsets": valid,
            "all_local_subset_tests": measured}


def timed_carriers(base, births):
    before = base + births[:-1]
    actual = base + births
    omit_m = base + births[:-2] + births[-1:]
    omit_start = base[:29] + base[30:] + births
    rows = []
    for lost in NEW_MISSING:
        x = lost[2]
        timed = {}
        for age in (11, 23, 24, 26, 27):
            timed[str(age)] = projection(base + births[:age], (2, 15), pins(TARGET, lost))
        require(any(bit[0] != x for bit in timed["23"])
                and {bit[0] for bit in timed["24"]} == {x}
                and {bit[1] for bit in timed["26"]} == {"0", "1"}
                and list(timed["27"]) == [x * 2], "The exact carrier change is mistimed")
        reduced = {label: projection(stage, (2, 15, 22), pins(TARGET, lost)) for label, stage in (
            ("before_28_intact", before), ("after_28_intact", actual),
            ("after_28_omit_M", omit_m), ("after_28_omit_start_29", omit_start),
        )}
        opposite = x.translate(FLIP)
        require(list(reduced["before_28_intact"]) == [x + x + opposite]
                and not reduced["after_28_intact"]
                and all(list(reduced[k]) == [x + opposite + opposite]
                        for k in ("after_28_omit_M", "after_28_omit_start_29")),
                "The restored lost word does not change precisely its projected value of 15")
        rows.append({"word": lost, "projection_order_at_stages": (2, 15), "stage_projections": timed,
                     "cut_projection_order": (2, 15, 22), "cut_states": reduced,
                     "local_premises_for_2": sufficient_fixed_names(before, lost)})
    return rows


def complete_inputs(base, births, diagnostic):
    before, after = base + births[:-1], base + births
    earlier_incident = [(i, law) for i, law in enumerate(births[:-1], 1) if 28 in law]
    require(not any(28 in k for k in base) and [i for i, _ in earlier_incident] == [11, 16, 24],
            "A before-birth holder flip misses a prior incident law")
    cases = []
    for source in diagnostic["by_sign"]:
        lost, sibling = source["word"], source["sibling_word"]
        given = pins(TARGET, lost)
        complete_before = set()
        with Minisat22(bootstrap_with=clauses(before)) as solver:
            # Test every relevant law after a flip against the literal preceding
            # history. Laws omitting 28 keep every value on the same assignment.
            queries = []
            for i, law in [*earlier_incident, (28, N)]:
                for sign in ("0", "1"):
                    would_bad = "".join(sign.translate(FLIP) if name == 28 else sign for name in law)
                    assumptions = given + pins(law, would_bad)
                    require(not solver.solve(assumptions=assumptions),
                            "A completion of a lost word fails after flipping only 28")
                    queries.append({"birth": i, "law": law, "violation_after_flip": sign * 3,
                                    "pinned_before_flip": would_bad, "result": "UNSAT"})
            while solver.solve(assumptions=given):
                original = whole(solver) & ORIGINAL_MASK
                require(original not in complete_before, "An original input was counted twice")
                complete_before.add(original)
                solver.add_clause([-value for value in pins(ORIGINALS, values(original, ORIGINALS))])
        recorded_rows = source["original_rows"]
        require(complete_before == {row["original_input"] for row in recorded_rows} and len(complete_before) == 84
                and source["surviving_original_inputs"] == 84,
                "The independent original-input census differs from the sealed diagnostic")
        for row in recorded_rows:
            old = int(row["before_lost_state"]["actual_state_hex"], 16)
            new = int(row["after_sibling_with_retained_names"]["actual_state_hex"], 16)
            require((old & ORIGINAL_MASK) == (new & ORIGINAL_MASK) == row["original_input"]
                    and obeys(old, before) and obeys(new, after) and values(old, TARGET) == lost
                    and values(new, TARGET) == sibling, "The complete original-input witnesses do not replay")
        example = next(row for row in recorded_rows if
                       int(row["before_lost_state"]["actual_state_hex"], 16)
                       ^ int(row["after_sibling_with_retained_names"]["actual_state_hex"], 16) == 1 << 28)
        low = int(example["before_lost_state"]["actual_state_hex"], 16)
        high = int(example["after_sibling_with_retained_names"]["actual_state_hex"], 16)
        require(low ^ high == 1 << 28 and not obeys(low, after) and obeys(high, before),
                "The example is not a common original input with a former two-way choice")
        cases.append({
            "lost_word": lost, "sibling_word": sibling, "distinct_original_inputs_checked": len(complete_before),
            "all_survive_by_flipping_28_in_every_lost_state": True, "literal_flip_unsat_tests": queries,
            "example": {"original_input_hex": example["original_input_hex"], "before_states": [hex(low), hex(high)],
                        "surviving_state_after": hex(high), "changed_names": [28], "observed_2_15_22_before": values(low, (2, 15, 22))},
        })
    require({row["lost_word"] for row in cases} == set(NEW_MISSING), "Missing one complementary fixed-input case")
    return {"earlier_laws_containing_28": earlier_incident, "first_birth_of_28": earlier_incident[0][0], "sides": cases}


def run():
    candidate, base, births, diagnostic, source = archived()
    return {
        "source_revision": SEAL, "result_sha256": RESULT_SHA, "source_rank": 130, "nomination": N,
        "scope": "One stopped law. Every raw projection is read with the other names free.",
        "relations": summarize_relations(base, births, candidate),
        "carrier": timed_carriers(base, births), "original_input_source": source,
        "fixed_inputs": complete_inputs(base, births, diagnostic), "additional_offers_read": 0,
    }


if __name__ == "__main__":
    result = run()
    output = HERE / "mechanism.json"
    data = (json.dumps(result, indent=2, sort_keys=True) + "\n").encode()
    if output.exists():
        require(output.read_bytes() == data, f"Replay differs at {output}")
    else:
        with output.open("xb") as f:
            f.write(data)
    print(json.dumps({
        "only_rank": result["source_rank"], "Q_N": len(result["relations"]["derived_later_word_completions"]["Q_and_N"]),
        "Q_R_N": len(result["relations"]["derived_later_word_completions"]["Q_R_and_N"]),
        "inputs_surviving": [row["distinct_original_inputs_checked"] for row in result["fixed_inputs"]["sides"]],
    }))
