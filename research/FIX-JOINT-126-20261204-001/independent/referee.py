"""Independent exact signed-input and supported-offer checks on the fixed endpoint."""

import argparse
from collections import defaultdict
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import subprocess
import sys

from pysat.solvers import Cadical195


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PRIOR = ROOT / "research/RELEASE-SHARED-27-20261204-001/independent"
sys.path.insert(0, str(PRIOR))
from endpoint import INPUTS, atomic_record, exact, projected_holder, projected_port, require, signed_twins
from semantic_gate import OfferGate, admitted, clauses, model, names, pins
from terminal import FOLLOWUP_SHA, freedom, load_terminal
sys.path.pop(0)


HOLDER = 126
BASE_BIRTH = 1476
ORIGINALS = (0x000AFFD, 0x7FF5002)
FULL_INPUT_MASK = (1 << len(INPUTS)) - 1
FROZEN = "5c2fd44c15969779524669e39cecdf18fe079fb5"
SCOPE = HERE.parent.name
ARTIFACT = ROOT / "artifacts" / SCOPE / (SCOPE + "-E001_one_birth")


def endpoint():
    _, prior, base, _, births = load_terminal()
    require(len(base) == 32 and len(births) == BASE_BIRTH and (ORIGINALS[0] ^ ORIGINALS[1]) == FULL_INPUT_MASK,
            "The frozen endpoint or the two complementary input identities differ")
    return base + births, prior["stage_sha256"]


def remaining_states(stage, word, sign):
    width = max(names(stage)) + 1
    fixed = pins(INPUTS, exact.as_word(word, INPUTS)) + pins((HOLDER,), str(sign))
    with Cadical195(bootstrap_with=list(clauses(stage))) as solver:
        require(solver.solve(assumptions=fixed), "A registered signed original input has no baseline completion")
        mask = model(solver)
        require(mask.bit_length() <= width and mask & FULL_INPUT_MASK == word and (mask >> HOLDER) & 1 == sign
                and all(admitted(mask, law) for law in stage), "An independent baseline state violates the signed raw endpoint")
    return hex(mask)


def equality_classes(cnf, scope, fixed):
    """Separate whole blocks by each new SAT witness. Prove the remaining equalities to one representative."""
    calls = 0
    signatures = {name: 0 for name in scope}
    established = set()
    samples = []
    with Cadical195(bootstrap_with=cnf) as solver:
        require(solver.solve(assumptions=fixed), "The signed baseline has no completions")
        current = model(solver)
        while True:
            rows = defaultdict(list)
            bit = 1 << len(samples)
            samples.append(current)
            for name in scope:
                if current >> name & 1:
                    signatures[name] |= bit
                rows[signatures[name]].append(name)
            blocks = tuple(sorted(tuple(row) for row in rows.values()))
            another = None
            for row in blocks:
                leader = row[0]
                for member in row[1:]:
                    pair = leader, member
                    if pair in established:
                        continue
                    for unequal in ("01", "10"):
                        calls += 1
                        if solver.solve(assumptions=fixed + pins(pair, unequal)):
                            another = model(solver)
                            break
                    if another is not None:
                        break
                    established.add(pair)
                if another is not None:
                    break
            if another is None:
                return blocks, {"raw_separating_states_hex": [hex(m) for m in samples],
                                "unequal_pin_queries": calls, "certified_representative_equalities": len(established)}
            current = another


def signed_partitions(stage, original_words):
    scope = names(stage)
    cnf = list(clauses(stage))
    out = {}
    for original in original_words:
        for sign in (0, 1):
            fixed = pins(INPUTS, exact.as_word(original, INPUTS)) + pins((HOLDER,), str(sign))
            blocks, certificate = equality_classes(cnf, scope, fixed)
            require(all((int(hexmask, 16) & FULL_INPUT_MASK) == original and (int(hexmask, 16) >> HOLDER) & 1 == sign
                        and all(admitted(int(hexmask, 16), law) for law in stage) for hexmask in certificate["raw_separating_states_hex"]),
                    "A saved separator does not realize its entire signed input")
            out[original, sign] = (blocks, certificate)
    return out


def by_support(stage, blocks):
    seen = set(stage)
    held_pairs = sorted({p for law in stage for p in combinations(law, 2)})
    block_of = {member: row for row in blocks for member in row}
    supported = defaultdict(set)
    for a, b in held_pairs:
        row = block_of[a]
        if row != block_of[b]:
            continue
        for c in row:
            if c == a or c == b:
                continue
            triple = tuple(sorted((a, b, c)))
            require(triple not in seen, "A realized signed input is constant on all members of an existing law")
            supported[triple].add((a, b))
    return {triple: tuple(sorted(sponsors)) for triple, sponsors in sorted(supported.items())}


def native_roster_count(stage):
    scope = names(stage)
    neighbors = {x: set() for x in scope}
    held = {pair for law in stage for pair in combinations(law, 2)}
    for a, b in held:
        neighbors[a].add(b)
        neighbors[b].add(a)
    doubles = sum(len(row) * (len(row) - 1) // 2 for row in neighbors.values())
    triples = sum(sum(x > b for x in neighbors[a] & neighbors[b]) for a, b in held)
    old = len(held) * (len(scope) - 2) - doubles + triples - len(stage)
    return {"old": old, "fresh": len(held), "raw_pair_third_channels_on_three_distinct_old_names": len(held) * (len(scope) - 2),
            "old_double_support_overcount": doubles, "old_triple_support_inclusion_exclusion": triples}


def group(triple):
    if HOLDER in triple:
        return "C"
    if triple[0] < len(INPUTS):
        return "B"
    return "A"


def candidate_order(stage, partitions):
    word, complement = ORIGINALS
    for sign in (0, 1):
        require(partitions[word, sign][0] == partitions[complement, 1 - sign][0],
                "Signed equality groupings do not reproduce under the exact complementary word")
    first = by_support(stage, partitions[word, 0][0])
    second = by_support(stage, partitions[word, 1][0])
    split = {label: [] for label in "ABC"}
    witness = {}
    contracted = sorted(set(first) ^ set(second))
    for triple in contracted:
        killed, sponsorship = (0, first[triple]) if triple in first else (1, second[triple])
        label = group(triple)
        serialized = f"FIX-JOINT-126-20261204-001|{','.join(map(str, triple))}"
        entry = sha256(serialized.encode("ascii")).hexdigest(), triple
        split[label].append(entry)
        witness[triple] = {"group": label, "support_pairs": sponsorship, "excluded_sign_on_first_original": killed,
                           "order_digest": entry[0]}
    ordered = []
    for label in split:
        split[label].sort()
    for i in range(max(map(len, split.values()), default=0)):
        for label in "ABC":
            if i < len(split[label]):
                candidate = split[label][i][1]
                ordered.append({"triple": candidate, **witness[candidate]})
    native = native_roster_count(stage)
    counts = {"native_roster": native, "old_erasing_sign_0": len(first), "old_erasing_sign_1": len(second),
              "old_erasing_both_signs": len(first.keys() & second.keys()),
              "old_erasing_neither_sign": native["old"] - len(first.keys() | second.keys()),
              "gate_candidates": len(ordered), "candidate_groups": {label: len(rows) for label, rows in split.items()}}
    require(sum(counts[k] for k in ("old_erasing_both_signs", "old_erasing_neither_sign", "gate_candidates")) == native["old"],
            "The exact filter does not account for all old supported offers")
    return counts, ordered


def conditioned_port_rows(stage, triple):
    rows = []
    with Cadical195(bootstrap_with=list(clauses(stage))) as solver:
        for original in ORIGINALS:
            boundary = pins(INPUTS, exact.as_word(original, INPUTS))
            for sign in (0, 1):
                fixed = boundary + pins((HOLDER,), str(sign))
                allowed = {}
                for word in exact.ALL3:
                    if solver.solve(assumptions=fixed + pins(triple, word)):
                        state = model(solver)
                        require(state & FULL_INPUT_MASK == original and (state >> HOLDER) & 1 == sign
                                and exact.as_word(state, triple) == word and all(admitted(state, law) for law in stage),
                                "A conditional triple completion violates its exact signed input")
                        allowed[word] = hex(state)
                rows.append({"original": original, "holder_sign": sign, "words": allowed})
    return rows


def signed_outcome(stage, triple, words=ORIGINALS):
    with Cadical195(bootstrap_with=list(clauses(stage + (triple,)))) as solver:
        signed = []
        for raw in words:
            outcomes = {}
            fixed = pins(INPUTS, exact.as_word(raw, INPUTS))
            for sign in (0, 1):
                if solver.solve(assumptions=fixed + pins((HOLDER,), str(sign))):
                    m = model(solver)
                    require(m & FULL_INPUT_MASK == raw and (m >> HOLDER) & 1 == sign
                            and all(admitted(m, law) for law in stage + (triple,)), "A retained sign fails the raw augmented roster")
                    outcomes[sign] = hex(m)
            signed.append({"original": raw, "allowed_signs": sorted(outcomes), "states_hex": outcomes})
    return signed


def published_defect(stage, triple, projection, word):
    written = projection in stage or projection == triple
    required = exact.NAE3 if written else exact.ALL3
    require(set(projection) <= set(names(stage)) and word in required, "The rejected candidate's missing word is not required by the gate")
    pins_word = pins(projection, word)
    with (Cadical195(bootstrap_with=list(clauses(stage))) as before,
          Cadical195(bootstrap_with=list(clauses(stage + (triple,)))) as after):
        require(before.solve(assumptions=pins_word) and not after.solve(assumptions=pins_word),
                "The asserted required missing word does not disappear")
        good = model(before)
        require(all(admitted(good, law) for law in stage) and exact.as_word(good, projection) == word,
                "The prior truth-table evidence fails its raw word")
    return {"triple": projection, "missing_word": word, "was_written_after": written, "before_positive_witness": hex(good)}


def full_gate(stage, triple):
    verdict = OfferGate(stage).inspect(triple)
    require(verdict["passes"], "A supposed gate-positive joint fix fails the independent full truth tables")
    pre, post = projected_port(stage, triple), projected_port(stage + (triple,), triple)
    require(tuple(pre) == exact.ALL3 and tuple(post) == exact.NAE3, "The claimed law gives a different raw pre/post projection")
    return {"independent_whole_stage_gate": verdict, "canonical": exact.canonical(triple, exact.NAE3), "raw_words_before": pre, "raw_words_after": post}


def calibrate():
    # An abstract allowed-state calibration of the filter, independent of the native experiment.
    cnf = [(-1, 2), (1, -2), (-2, 3), (2, -3), (4, -4)]
    classes, _ = equality_classes(cnf, (0, 1, 2, 3), ())
    expected = ((0, 1, 2), (3,))
    require(classes == expected, "The checker failed to identify the movable equal class")
    with Cadical195(bootstrap_with=cnf) as solver:
        variable = all(solver.solve(assumptions=[lit]) for x in (1, 2, 3) for lit in (-x, x))
    with Cadical195(bootstrap_with=cnf + list(clauses(((0, 1, 2),)))) as solver:
        survives = solver.solve()
    require(variable and not survives, "The calibration fails to distinguish movable equality from independent fixation")
    stage, digest = endpoint()
    witnesses = {f"{word:07x},{sign}": remaining_states(stage, word, sign) for word in ORIGINALS for sign in (0, 1)}
    atomic_record(HERE / "baseline.json", {"endpoint_file_sha256": FOLLOWUP_SHA, "endpoint_roster_sha256": digest,
                 "both_signs_on_each_fixed_sample": witnesses,
                 "calibration": {"allowed_triple_words": ["000", "111"], "all_members_vary": variable,
                                 "any_state_survives_the_NAE": survives, "universal_equalities": expected}})
    print(HERE / "baseline.json")


def check_freeze():
    frozen = []
    for path in (ROOT / "research" / SCOPE / "preregistration.md", ROOT / "experiments" / SCOPE / (SCOPE + "-E001_one_birth") / "contract.json"):
        sealed = subprocess.check_output(["git", "show", f"{FROZEN}:{path.relative_to(ROOT)}"], cwd=ROOT)
        require(sealed == path.read_bytes(), "A local copy differs from the frozen formal design")
        frozen.append([str(path.relative_to(ROOT)), sha256(sealed).hexdigest()])
    return frozen


def prepare():
    freeze = check_freeze()
    stage, digest = endpoint()
    partitions = signed_partitions(stage, ORIGINALS)
    count, order = candidate_order(stage, partitions)
    result = {"frozen_commit": FROZEN, "frozen_records": freeze, "source_sha256": FOLLOWUP_SHA, "stage_sha256": digest, "counts": count,
              "signed_partitions": [{"original": raw, "holder_sign": sign, "classes": blocks, "certificate": receipt}
                                    for (raw, sign), (blocks, receipt) in partitions.items()],
              "full_order_triples_sha256": exact.stamp([row["triple"] for row in order]), "first_384": order[:384]}
    atomic_record(HERE / "filter.json", result)
    print(HERE / "filter.json")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("calibrate", "prepare"))
    args = parser.parse_args()
    (calibrate if args.phase == "calibrate" else prepare)()


if __name__ == "__main__":
    main()
