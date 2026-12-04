"""Check the published input ledger and explanatory witnesses against independent exact queries."""

import gzip
from hashlib import sha256
import json

from pysat.solvers import Cadical195

from endpoint import ARTIFACT, HERE, INPUTS, atomic_record, exact, projected_holder, require, signed_twins
from milestone import historical_ledger
from semantic_gate import clauses, pins
from stream import HOLDER
from terminal import FOLLOWUP_SHA, freedom, load_terminal


def projected_without_holder(stage, pairs, original_words):
    kept = tuple(k for k in stage if HOLDER not in k)
    realized = projected_holder(kept, 27)
    top = max(exact.names(stage)) + 2
    forbidden = []
    guards = []
    for low in pairs:
        for high in pairs:
            if set(low) & set(high):
                continue
            guard = top + len(guards)
            guarded_pins = pins(low, "00") + pins(high, "11")
            forbidden.extend((-guard, literal) for literal in guarded_pins)
            guards.append(guard)
    if not guards:
        return set(realized), set()
    forbidden.append(tuple(guards))
    # A fixed assignment to the other names is blocked precisely when both colors are forced against 126.
    some_restricted = set()
    with Cadical195(bootstrap_with=list(clauses(kept)) + forbidden) as solver:
        for word in original_words:
            if word in realized and solver.solve(assumptions=pins(INPUTS, exact.as_word(word, INPUTS))):
                some_restricted.add(word)
    return set(realized), some_restricted


def compare():
    marker, observed, base, _, full = load_terminal()
    root = ARTIFACT / "inputs"
    authored = json.loads((root / "summary.json").read_bytes())
    eligible = json.loads((ARTIFACT / "controls/eligibility.json").read_bytes())
    companion = json.loads((root / "companion_changes.json").read_bytes())
    require(all(row["source_sha256"] == FOLLOWUP_SHA for row in (authored, eligible, companion)), "A published analysis references another history")
    raw = gzip.decompress((root / "words.json.gz").read_bytes())
    require(sha256(raw).hexdigest() == authored["ledger"]["sha256_uncompressed"], "The issued projection ledger has a different byte digest")
    issued = json.loads(raw)
    baseline = historical_ledger()
    ages = [875, marker["milestone_birth"], 1272, 1273, len(full)]
    require(authored["ledger"]["stages"] == ages and len(issued) == len(baseline) == 826, "The issued ledger omits a decisive stage or original word")
    for initial, row in zip(baseline, issued, strict=True):
        original, mask_at_275, a, b, _ = initial
        mask_at_875 = int(a is None or a > 875) + 2 * int(b is None or b > 875)
        require(row[:3] == [original, mask_at_275, mask_at_875], "The full published ledger changes a fixed earlier cohort")
    aggregate = {}
    for i, age in enumerate(ages):
        stage = base + full[:age]
        mapping = projected_holder(stage, HOLDER)
        alternatives = freedom(stage, mapping)
        solo = set(alternatives["solo_original_word_identities"])
        removed, forbidden = projected_without_holder(stage, alternatives["incident_partner_pairs"], (entry[0] for entry in issued))
        expected = [[mapping.get(entry[0], 0), entry[0] in solo, entry[0] in removed, entry[0] in forbidden] for entry in issued]
        require(expected == [entry[3][i] for entry in issued], "A saved word, single-name flip or two-color obstruction differs in an exact independent query")
        require(set(mapping) <= removed <= {entry[0] for entry in issued}, "The independent projection creates an unavailable original word")
        aggregate[str(age)] = {"originals_with_holder_laws": len(mapping), "originals_without_holder_laws": len(removed),
                               "originals_with_a_blocked_other_state": len(forbidden), "solo_words": len(solo)}

    independent = json.loads((HERE / "companion_minimum.json").read_bytes())["results"]
    for age, data in independent.items():
        stage = base + full[:int(age)]
        for row in data["claims"]:
            raw = int(row["original_hex"], 16)
            actual = companion["stages"][age][hex(raw)]
            difference = signed_twins(actual["full_states_with_126_zero_then_one"], stage, HOLDER)
            names = [x for x in exact.names(stage) if x != HOLDER and difference >> x & 1]
            require(names == actual["changed_in_one_minimal_pair"] and len(names) == actual["minimum_other_changes"] == row["min_other_changes"]
                    and actual["always_changed"] == row["individually_necessary_other_names"]
                    and int(actual["full_states_with_126_zero_then_one"][0], 16) & ((1 << len(INPUTS)) - 1) == raw,
                    "The published distance bound or its literal witnesses differ from the independent exact results")

    terminal = base + full
    proof = eligible["terminal_certificate"]
    expected_occurrences = [(row["birth"], row["knot"], not row["determined_before"], not row["determined_after"], row["determined_before"])
                            for row in observed["incidences_from_milestone"]]
    published_occurrences = [(row["birth"], row["knot"], row["opposite_values_on_same_originals_before"],
                              row["opposite_values_on_same_originals_after"], row["eligible"]) for row in eligible["actual_occurrences_from_mark"]]
    require(signed_twins(proof["states_hex"], terminal, HOLDER) == 1 << HOLDER and proof["only_changed_name"] == HOLDER
            and proof["laws_checked_per_state"] == len(terminal) and proof["both_states_also_certify_all_prefixes_from_birth"] == 275
            and expected_occurrences == published_occurrences
            and (eligible["first_determination"], eligible["first_strictly_later_use_of_determined_holder"]) == (None, None)
            and all(value is None for item in eligible["orders"].values() for value in item.values()),
            "A terminal certificate, actual incidence or intervention eligibility differs from the raw history")
    return {"source_sha256": FOLLOWUP_SHA, "verified_original_identities": len(issued), "verified_complete_stage_rows": len(issued) * len(ages),
            "verified_all_published_word_fields": True, "verified_terminal_eligibility": True, "stage_counts": aggregate}


if __name__ == "__main__":
    output = HERE / "publication_check.json"
    atomic_record(output, compare())
    print(output)
