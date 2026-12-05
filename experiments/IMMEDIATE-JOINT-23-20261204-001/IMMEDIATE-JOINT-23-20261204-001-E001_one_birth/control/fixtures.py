"""Calibrate one-offer payer and placement checks without opening a study case."""

from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import sys
from tempfile import NamedTemporaryFile
from unittest.mock import patch

import compare


OLD_REPORT = (Path("artifacts/REUSE-JOINT-23-20261204-001")
              / "REUSE-JOINT-23-20261204-001-E001_later_free_use/control/calibration.json")
OLD_SHA = "5c92991318afd638c116285f55f611035c11a08394ff3ffa7e68798cf3ad32eb"


def historical_fixture():
    raw = (compare.ROOT / OLD_REPORT).read_bytes()
    assert sha256(raw).hexdigest() == OLD_SHA
    saved = json.loads(raw)
    with patch.dict(sys.modules, {"compare": compare.archived}):
        old = compare.import_file("b354_predecessor_calibration", compare.PREVIOUS / "calibrate.py")
        replayed = json.loads(json.dumps(old.run()))
    assert replayed == saved
    return {"file": str(OLD_REPORT), "sha256": OLD_SHA, "exact_match": True,
            "historical_placements": [row["placement"] for row in replayed["predecessor_placements"]],
            "historical_paid_endpoints_per_placement": [len(row["two_known_paid_endpoints"])
                                                        for row in replayed["predecessor_placements"]],
            "predecessor_synthetic_checks": len(replayed["synthetic_checks"])}


def offer(law, alias):
    return {"birth": 24, "knot": law, "held_pair": alias["held_pair"], "third": alias["third"],
            "verdict": "accepted"}


def alias_fixture(gates):
    actual = ((0, 1, 3), (0, 2, 4))
    supplied = ((0, 2, 4), (1, 3, 5))
    law = (0, 1, 2)
    aliases = compare.actual_aliases(actual, law)
    assert aliases == [{"held_pair": (0, 1), "third": 2, "donor_knots": ((0, 1, 3),)},
                       {"held_pair": (0, 2), "third": 1, "donor_knots": ((0, 2, 4),)}]
    funding = [gates.replay_funding(supplied, gates.mapped_offers([offer(law, alias)]))[0]
               for alias in aliases]
    assert [row["funded"] for row in funding] == [False, True]
    second = compare.decide(aliases, [row["funded"] for row in funding])
    assert second["qualified"] and second["qualified_placement"] == "chronological"
    assert second["selected_paying_pair"] == [0, 2]
    assert [row["chronological_qualified"] for row in second["aliases"]] == [False, True]
    first = compare.decide(aliases, [True, None])
    assert first["selected_paying_pair"] == [0, 1]
    assert [row["chronological_qualified"] for row in first["aliases"]] == [True, None]
    assert not compare.decide(aliases, [False, False])["qualified"]
    endpoint = compare.decide(aliases, [False, False], endpoint_pass=True)
    assert endpoint["qualified"] and endpoint["qualified_placement"] == "fixed_endpoint"
    assert [row["chronological_qualified"] for row in endpoint["aliases"]] == [False, False]
    assert [row["endpoint_qualified"] for row in endpoint["aliases"]] == [True, True]
    return {"actual": actual, "supplied": supplied, "law": law, "aliases": aliases, "funding": funding,
            "second_payer_selection": second, "first_payer_stop": first, "law_level_endpoint": endpoint}


def missing_literal_words(laws):
    """Verify the toy gate by enumerating all 64 states directly."""
    states = [bits for bits in product((0, 1), repeat=6)
              if all(0 < sum(bits[x] for x in law) < 3 for law in laws)]
    words = set(product((0, 1), repeat=3))
    missing = []
    for names in combinations(range(6), 3):
        seen = {tuple(bits[x] for x in names) for bits in states}
        expected = words - {(0, 0, 0), (1, 1, 1)} if names in laws else words
        missing.extend((names, word) for word in sorted(expected - seen))
    return missing


def distinct_law_fixture(gates):
    stage = ((0, 1, 2), (0, 1, 3), (0, 4, 5))
    payer = (1, 2)
    invalid, valid = (1, 2, 4), (1, 2, 3)
    assert not missing_literal_words(stage)
    initial = gates.referee().endpoint_gate(stage)
    rows = []
    for law, expected in ((invalid, False), (valid, True), (invalid, False)):
        alias = next(row for row in compare.actual_aliases(stage, law) if row["held_pair"] == payer)
        mapped = gates.mapped_offers([offer(law, alias)])
        funding, = gates.replay_funding(stage, mapped)
        missing = missing_literal_words(stage + (law,))
        gate = gates.replay_faithfulness(stage, (law,), initial)
        assert funding["funded"] and (not missing) == expected
        assert (gate["first_failure"] is None) == expected
        if not expected:
            failure = gate["first_failure"]["endpoint"]
            assert (failure["triple"], failure["missing_word"]) in missing
        rows.append({"offer": offer(law, alias), "funded": True, "faithful": expected,
                     "first_missing_literal_word": missing[0] if missing else None, "gate": gate})
    assert rows[0] == rows[2]
    crossed = {**rows[1]["offer"], "third": rows[0]["offer"]["third"]}
    aliases = compare.actual_aliases(stage, valid)
    cross_report = [crossed if row["held_pair"] == payer else row for row in aliases]
    try:
        compare.check_reported_aliases(aliases, cross_report)
    except ValueError:
        pass
    else:
        raise AssertionError("accepted a payer/third claim from a different law")
    try:
        gates.mapped_offers([crossed])
    except ValueError:
        pass
    else:
        raise AssertionError("accepted a receipt for a different law at the same birth")
    return {"stage": stage, "shared_payer": payer, "rows": rows, "misapplied_alias_rejected": True}


def run():
    gates = compare.archived.replay_gates
    return {"schema_version": 1, "study_cases_read": 0, "historical": historical_fixture(),
            "only_second_payer": alias_fixture(gates), "distinct_laws_at_one_birth": distinct_law_fixture(gates)}


def save(result):
    path = compare.OUT / "calibration.json"
    encoded = (json.dumps(result, indent=2) + "\n").encode()
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, prefix=".calibration-") as pending:
        pending.write(encoded)
        pending.flush()
        try:
            path.hardlink_to(pending.name)
        except FileExistsError:
            if path.read_bytes() != encoded:
                raise ValueError("The issued calibration changed")
    print(f"{path.relative_to(compare.ROOT)}  {sha256(encoded).hexdigest()}")


if __name__ == "__main__":
    save(run())
