"""Read the final D survivor lists and independently check the old A-closing cofactors."""

from collections import Counter
from hashlib import sha256
from itertools import product
import gzip
import json
from pathlib import Path

from pysat.solvers import Cadical195


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CASE = "GROWN-LOWER-SUPPLY-20261206-001D"
FAMILY = CASE + "-E001_older_words"
ARTIFACTS = ROOT / "artifacts" / CASE / FAMILY
REGISTRATION = ROOT / "experiments" / CASE / FAMILY / "sample_distance_runs.json"


def from_gzip(path):
    data = path.read_bytes()
    return json.loads(gzip.decompress(data)), sha256(data).hexdigest()


def roster_hash(roster):
    return sha256(json.dumps(roster, separators=(",", ":")).encode()).hexdigest()


def raw_pins(compact_pins, labels):
    values = tuple((labels[n], b) for n, b in compact_pins)
    assert len(values) == len(dict(values)) and all(b in (0, 1) for _, b in values)
    return tuple(sorted(values))


def literals(pins, sign):
    return tuple((n+1) * (2*(b ^ sign)-1) for n, b in pins)


def raw_int(state, labels):
    return sum((int(state, 16) >> i & 1) << n for i, n in enumerate(labels))


def realizes(state, roster, pins, sign):
    return (all((state >> n & 1) == b ^ sign for n, b in pins)
            and all(len({state >> n & 1 for n in row}) == 2 for row in roster))


def check_roster(report, expected):
    source = report["base_source"]
    input_raw = (ROOT / source["path"]).read_bytes()
    assert sha256(input_raw).hexdigest() == source["sha256"] == expected["growth_receipt_sha256"]
    original, = (r for r in json.loads(input_raw)["snapshots"] if r["original_n"] == report["n"])
    labels = tuple(source["physical_name_for_original_index"])
    assert len(labels) == report["n"] == expected["n"] and len(labels) == len(set(labels))
    assert labels == tuple(original["physical_name_for_original_index"])
    assert report["base"] == original["roster"]
    assert roster_hash(report["base"]) == original["roster_sha256"] == report["base_sha256"] == expected["base_sha256"]
    roster = tuple(tuple(labels[i] for i in row) for row in report["base"])
    assert roster_hash(roster) == source["physical_roster_sha256"] == original["physical_roster_sha256"]
    return labels, roster


def viable(candidate, labels, roster, board):
    assert candidate["relative_sign"] == 1
    fixed = raw_pins(candidate["signed_original_pins"], labels)
    merged, drops = {}, []
    parents = candidate["parents"]
    assert candidate["family"] == "".join(sorted(row["family"] for row in parents))
    for row in parents:
        retained = dict(raw_pins(row["original_pins"], labels))
        original = dict(raw_pins(row["old_original_pins"], labels))
        assert all(k not in merged or merged[k] == v for k, v in retained.items())
        merged.update(retained)
        if row["family"] == "A":
            dropped = labels[row["replaced_original"]]
            sign = original.pop(dropped)
            drops.append((dropped, sign))
        else:
            assert row["family"] == "C" and row["replaced_original"] is None
        assert original == retained
    assert fixed == tuple(sorted(merged.items()))

    raw_mask = sum(1 << n for n in labels)
    archived = tuple(raw_int(v, labels) for v in candidate["complete_originals_hex"])
    assert archived[0] ^ archived[1] == raw_mask
    reverse_bits = tuple((n, 1-b) for n, b in drops)
    cofactors, witnesses = [], []
    for sign in (0, 1):
        assert realizes(archived[sign], roster, fixed, sign)
        f = literals(fixed, sign)
        assert board.solve(assumptions=f)
        words = []
        for bits in product((0, 1), repeat=len(drops)):
            # For each role 1 asks to escape the old missing sign.
            pins = tuple((n, b ^ escape) for (n, b), escape in zip(drops, bits, strict=True))
            if board.solve(assumptions=f + literals(pins, sign)):
                words.append("".join(map(str, bits)))
        cofactors.append(words)
        if "1" * len(drops) in words:
            assert board.solve(assumptions=f + literals(reverse_bits, sign))
            model = sum(1 << (v - 1) for v in board.get_model() if v > 0) & raw_mask
            assert realizes(model, roster, (*fixed, *reverse_bits), sign)
            witnesses.append(hex(model))

    assert cofactors[0] == cofactors[1]
    words = cofactors[0]
    forced = [n for i, (n, _) in enumerate(drops) if not any(w[i] == "1" for w in words)]
    status = "individually_forced" if forced else "joint_only_obstruction" if not witnesses else "escape_exists"
    assert (status == "escape_exists") == candidate["A_old_context_both_signs_live"]
    assert len(witnesses) in (0, 2)
    return {"case_id": candidate["case_id"], "physical_variant_indices": candidate["physical_variant_indices"],
            "family": candidate["family"], "raw_F": fixed, "raw_old_dropped_forbidden_signs": drops,
            "relative_escape_words_in_each_sign": words, "individually_forced_raw_names": forced,
            "of_those_already_pinned_by_crossed_F": [n for n in forced if n in merged],
            "complete_raw_escape_witnesses_by_sign": witnesses, "status": status}


def main():
    schedule_bytes = REGISTRATION.read_bytes()
    schedule = json.loads(schedule_bytes)
    results, checked_paths = [], set()
    for expected in schedule["cells"]:
        roster_id = expected["roster_id"]
        cap = expected["fixed_nominal_draws"]
        path = ARTIFACTS / f"sample_distance_{roster_id}-at-{cap}.json.gz"
        report, checkpoint_sha = from_gzip(path)
        assert report["roster_id"] == roster_id and report["raw_nominal_draws"] == cap == 8_000_000
        assert report["sample_seal"]["sample_distance_runs_sha256"] == sha256(schedule_bytes).hexdigest()
        assert report["sample_seal"]["contract_sha256"] == schedule["contract_sha256"]
        labels, roster = check_roster(report, expected)
        clauses = [tuple((n+1)*b for n in row) for row in roster for b in (1, -1)]
        survivors = []
        with Cadical195(bootstrap_with=clauses) as board:
            for entry in report["survivor_receipts"]:
                survivor_path = ARTIFACTS / Path(entry["path"]).name
                assert survivor_path not in checked_paths
                checked_paths.add(survivor_path)
                receipt, archived_sha = from_gzip(survivor_path)
                assert archived_sha == entry["sha256"] and receipt["base_sha256"] == expected["base_sha256"]
                assert receipt["base"] == report["base"] and receipt["base_source"] == report["base_source"]
                assert receipt["roster_id"] == roster_id and receipt["original_projection"]["status"] == "full"
                candidate, = receipt["passing_candidates"]
                survivors.append(viable(candidate, labels, roster, board) | {"file": survivor_path.name, "sha256": archived_sha})
        assert len(survivors) == len(report["native_paid_candidates"])
        assert len({tuple(r["physical_variant_indices"]) for r in survivors}) == len(survivors)
        by_family = {k: dict(Counter(r["status"] for r in survivors if r["family"] == k))
                     for k in sorted({r["family"] for r in survivors})}
        results.append({"roster": roster_id, "n": expected["n"], "checkpoint": str(path.relative_to(ROOT)),
                        "checkpoint_sha256": checkpoint_sha, "nominal_draw_cut": cap,
                        "signed_eight_draws": report["whole_sample_counts"]["signed_eight"],
                        "full_original_draws": report["whole_sample_counts"].get("full", 0),
                        "distinct_published_receipts": len(survivors), "by_family": by_family, "receipts": survivors})
        print(roster_id, len(survivors), by_family)
    assert checked_paths == set(ARTIFACTS.glob("*full-*.json.gz"))
    output = {"registration": str(REGISTRATION.relative_to(ROOT)), "registration_sha256": sha256(schedule_bytes).hexdigest(),
              "checkpoint_cells": results}
    (HERE / "proof_a_viability.json").write_text(json.dumps(output, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main()
