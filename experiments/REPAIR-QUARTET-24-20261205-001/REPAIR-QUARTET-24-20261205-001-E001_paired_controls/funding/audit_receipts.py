"""Replay every issued funding receipt at its recorded stop on the frozen two-study menu."""

import gzip
import json
from pathlib import Path
import subprocess
from time import perf_counter

import reach


SEAL = "525fc0bf10c558dfbbcdef5499517f19d3b70f4b"


def run():
    inputs = [Path(reach.__file__).resolve(), reach.HERE / "prefix_gate.py",
              reach.FAMILY / "contract.json", reach.ROOT / "research" / reach.FAMILY.parent.name / "preregistration.md"]
    for path in inputs:
        sealed = subprocess.check_output(["git", "show", f"{SEAL}:{path.relative_to(reach.ROOT)}"], cwd=reach.ROOT)
        assert sealed == path.read_bytes()
    observed = {}
    for path in reach.OUT.glob("holder-*.json.gz"):
        record = json.loads(gzip.decompress(path.read_bytes()))
        key = (record["layout"]["holder"], record["layout"]["extra_shared"])
        assert key not in observed
        observed[key] = path, record
    menu = [(14, None), *((30, x) for x in reach.EXTRAS)]
    assert set(menu) == set(observed) and len(menu) == 26
    verified = []
    extra_donors = []
    no_direct_pair = []
    for holder, extra in menu:
        path, saved = observed[holder, extra]
        replayed = reach.replay(saved)
        parts = saved["structural"]["q_component_repeated_pairs"]
        q = saved["layout"]["q"]
        direct = [entry for entry in parts if q in entry["fresh_pair"]]
        row = {"holder": holder, "extra_shared": extra, "receipt": reach.ref(path),
               "q": q, "h": saved["layout"]["h"], "repeated_pairs_in_q_component": len(parts),
               "repeated_pairs_containing_q": direct, **replayed}
        verified.append(row)
        if not replayed["passes"]:
            duplicate = replayed["first_failure"]
            assert (holder, extra) == (30, 14) and duplicate["kind"] == "literal_copy_of_original_starting_knot"
            assert duplicate["rows"] == [{"starting_index": 13, "knot": [3, 14, 22], "copy_indices": [13]}]
            assert duplicate["already_written"]["intact"] and not duplicate["already_written"]["cut13"]
            assert duplicate["omitted_starting_indices_reintroduced_in_cut13"] == [13]
            assert replayed["paid_gate_certificates"] == replayed["passed_supplied_additions_across_contexts"] == 0
            continue
        assert parts and replayed["paid_gate_certificates"] == 10
        assert replayed["passed_supplied_additions_across_contexts"] == 106
        if not direct:
            no_direct_pair.append([holder, extra])
        for kind in reach.CONTEXTS:
            steps = saved["contexts"][kind]["paid"]
            assert [r["step"] for r in steps] == ["sponsor_1", "sponsor_2", "join_on", "winner_on", "winner_off"]
            first, second, final, *winner = [r["funding"] for r in steps]
            assert [d["law"] for d in first["donors"]] == [[5, 12, 24]]
            assert [d["law"] for d in second["donors"]] == [first["law"]]
            assert [d["law"] for d in final["donors"]] == [second["law"]]
            for placement, payment in zip(("on", "off"), winner, strict=True):
                donors = [d["law"] for d in payment["donors"]]
                assert payment["specified_pair"] == [5, 22] and payment["third"] == 28 and donors[0] == [5, 12, 22]
                if donors[1:]:
                    extra_donors.append({"holder": holder, "extra_shared": extra, "lower_context": kind,
                                         "private_switch": placement, "additional_donors": donors[1:]})
    assert no_direct_pair == [[30, 25]]
    assert len(extra_donors) == 4 and all(r["extra_shared"] == 5 and r["additional_donors"] == [[5, 22, 40]]
                                         for r in extra_donors)
    valid = [r for r in verified if r["passes"]]
    return {"producer_seal": SEAL, "producer_and_design": [reach.ref(p) for p in inputs],
            "checker": reach.ref(Path(__file__)), "issued": len(verified), "chronologically_legal": len(valid),
            "legal_extra_shared": [r["extra_shared"] for r in valid if r["extra_shared"] is not None],
            "signed_or_quartet_tables_examined": False,
            "checked_paid_stages": sum(r["paid_gate_certificates"] for r in verified),
            "certified_copied_additions_across_contexts": sum(r["passed_supplied_additions_across_contexts"] for r in verified),
            "checked_on_and_off_birth_24_stages": 4 * len(valid),
            "extra_written_donors_for_real_24": extra_donors,
            "qualified_repeated_pair_in_component_but_none_containing_holder": no_direct_pair,
            "cases": verified}


if __name__ == "__main__":
    started = perf_counter()
    report = run()
    path = reach.OUT / "verified_receipts.json"
    raw = reach.encoded(report) + b"\n"
    if not path.exists():
        with path.open("xb") as handle:
            handle.write(raw)
    assert path.read_bytes() == raw
    print(json.dumps({"record": reach.ref(path), "issued": report["issued"], "legal": report["chronologically_legal"],
                      "verified_paid_stages": report["checked_paid_stages"], "seconds": round(perf_counter() - started, 5)}))
