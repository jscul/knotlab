"""Issue or literally replay full-state certificates for the registered gate panels."""

import argparse
import json
from pathlib import Path
from time import perf_counter

import coverage as certificates
import gates


OUT = gates.OUT
SRC = gates.SRC
GATES = OUT / "gates.json"
MODELS = OUT / "model_coverage.json.gz"
PREFIXES = OUT / "prefix_states.json.gz"
VERIFIED = OUT / "verified.json"


def stages():
    results = SRC.read(GATES)
    assert results["design"] == gates.lock()
    assert results["all_three_pass"] and results["first_failure"] is None
    _, births, base, private, _, _, _ = gates.inputs()
    raw = base + births
    stage = raw + private
    rosters = {"reduced_raw_445": raw, "supplied_predecessor": stage}
    current_sources = list(zip(base, (("starting_index", i) for i in gates.REDUCED), strict=True))
    current_sources.extend((law, ("actual_birth", index)) for index, law in enumerate(births, 1))
    current_sources.extend((law, ("supplied_private_source_position", index)) for index, law in enumerate(private, 1))
    for index, (label, law, row) in enumerate(zip(
            gates.LABELS, gates.OFFERS, results["chronological_new_offers"], strict=True), 1):
        held = set().union(*stage)
        pairs = [[a, b] for i, a in enumerate(law) for b in law[i + 1:]
                 if any(a in old and b in old for old in stage)]
        pair = tuple(row["registered_pair"])
        sponsors = [{"law": list(old), "origin": tag, "index": number} for old, (tag, number) in current_sources
                    if all(name in old for name in pair)]
        assert sponsors and row["prior_written_sponsors"] == sponsors
        assert pairs == row["all_held_pairs_in_law"] == [list(pair)] and pair == gates.PAIRS[index - 1]
        assert row["position"] == index and row["law"] == list(law) and law not in stage
        assert {row["third"]} == set(law) - set(pair)
        assert (set(law) - held == {max(held) + 1} == {row["third"]}) if index == 1 else set(law) <= held
        current_sources.append((law, ("new_offer", index)))
        stage += (law,)
        rosters[label] = stage
    assert set(rosters) == set(results["gates"])
    assert all(SRC.digest(laws) == results["gates"][label]["stage_sha256"] for label, laws in rosters.items())
    return results, rosters, base, births + private + gates.OFFERS


def prior_states(base, additions, expected_reference):
    assert SRC.ref(PREFIXES) == expected_reference
    receipt = SRC.read(PREFIXES)
    assert tuple(map(tuple, receipt["base"])) == base
    assert len(additions) == receipt["number_of_laws_added_to_supplied_three_knot_base"]
    records = iter(receipt["all_precursor_equal_witnesses"])
    held = set().union(*base)
    previous = list(base)
    used = 0
    for index, law in enumerate(additions, 1):
        if set(law) <= held:
            record = next(records)
            assert record["next_index"] == index and tuple(record["triple"]) == law
            state = int(record["all_zero_before_state_hex"], 16)
            assert 0 <= state < 1 << (max(held) + 1)
            assert all((state >> v) & 1 == 0 for v in law)
            assert all(len({(state >> v) & 1 for v in old}) == 2 for old in previous)
            used += 1
        held.update(law)
        previous.append(law)
    assert next(records, None) is None
    summary = {"prefixes_certified": len(additions), "future_laws_tested": used, "failures": []}
    assert summary == receipt["checker_summary"]
    return summary


def main(mode):
    results, rosters, base, additions = stages()
    if mode == "issue":
        proofs = {label: certificates.positive(laws) for label, laws in rosters.items()}
        assert all(proof["passes"] for proof in proofs.values())
        SRC.store(MODELS, {"gates": SRC.ref(GATES),
                           "bit_order": "Bit i is the value on names[i]. Each row also certifies its full complement.",
                           "stages": proofs})
    recorded = SRC.read(MODELS)
    assert recorded["gates"] == SRC.ref(GATES) and set(recorded["stages"]) == set(rosters)
    checked = {}
    for label, laws in rosters.items():
        row = certificates.verify_positive(laws, recorded["stages"][label])
        assert row["required_words"] == results["gates"][label]["required_signed_triple_words"]
        checked[label] = row
    prefixes = prior_states(base, additions, results["all_written_prefixes"])
    verified = {"registered_results": SRC.ref(GATES), "model_certificates": SRC.ref(MODELS),
                "prefix_certificates": SRC.ref(PREFIXES), "stage_checks": checked, "prefix_checks": prefixes,
                "registered_pairs_verified": [list(pair) for pair in gates.PAIRS],
                "replay": "Check every stored state against every written knot and check all required triple words over those states and their complements. Recheck every all-old precursor state for every written prefix.",
                "code": [SRC.ref(Path(__file__)), SRC.ref(Path(certificates.__file__))]}
    if mode == "issue":
        SRC.store(VERIFIED, verified)
    else:
        assert SRC.read(VERIFIED) == verified
    return {"verified": SRC.ref(VERIFIED), "stages": checked, "prefixes": prefixes}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("issue", "check"))
    started = perf_counter()
    report = main(parser.parse_args().mode)
    print(json.dumps({**report, "seconds": round(perf_counter() - started, 6)}))
