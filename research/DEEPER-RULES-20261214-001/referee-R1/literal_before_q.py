"""Read (328,36) before Q and after paying Q's rival for all eight gate settings."""

import argparse
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from resource import RUSAGE_SELF, getrusage
from time import perf_counter

from literal_births import RESULT_FILES, fixture_path, prepare, replay


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--indices", nargs="+", type=int)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    started = perf_counter()
    sources = {}

    def fixture(filename):
        data = fixture_path(filename).read_bytes()
        sources[filename] = sha256(data).hexdigest()
        return json.loads(data)

    saved = fixture(RESULT_FILES[3][4])
    steps = [tuple(map(tuple, step)) for step in saved["steps"]]
    q, rival = steps[3]
    assert q == (20, 327) and rival == (334, 335)
    base = fixture("gadgets_base_3.json")
    base.update(k=6, probe=steps[0][0], joins=base["tape"][:6])
    tape, rank = prepare(base)
    next_name = len(rank) + 1
    rank.update({name: name for name in range(next_name, next_name + 6 * len(steps))})

    # Choose AA for a true gate and BB for a false gate, in each gadget.
    expected = {
        sum(3 << (2 * position) for position, bit in enumerate(setting) if not bit): setting
        for setting in product((False, True), repeat=3)
    }
    indices = args.indices if args.indices is not None else list(expected)
    assert len(indices) == len(set(indices)) and set(indices) <= expected.keys()
    probes = {step: [(328, 36)] for step in range(len(steps) + 1)}
    histories = []
    baseline = []
    for index in indices:
        row = replay(tape, base, rank, steps, probes, index, baseline, always_rival_at=(4,))
        payments = row["gate_payments"]
        setting = tuple(entry["gate"]["legal"] for entry in payments[:3])
        assert setting == expected[index], (index, setting)
        g1, g2, g3 = setting
        assert payments[3]["gate"]["legal"] == (g2 and not g1), index
        assert payments[3]["rival"]["legal"] and payments[3]["paid"]["pair"] == rival, index
        expected_r = g3 and g2 and not g1
        for step in (3, 4):
            test, = row["reads_after_gate_payments"][step]
            assert test["legal"] == expected_r, (index, step, test)
            assert (not test["absent"]) == (g2 and g3), (index, step, test)
        histories.append({"level_one_gate_bits": setting, "expected_r": expected_r, **row})
        print(f"{row['ways']}: G1/G2/G3 = {tuple(map(int, setting))}; "
              f"R = {int(expected_r)} before and after fixed rival; {row['elapsed_seconds']:.3f} s", flush=True)

    cuts = {}
    for step in probes:
        tests = [row["reads_after_gate_payments"][step][0] for row in histories]
        cuts[step] = {
            "available": sum(not test["absent"] for test in tests),
            "legal": sum(test["legal"] for test in tests),
            "agrees_with_G3_and_Q": all(test["legal"] == row["expected_r"]
                                       for row, test in zip(histories, tests, strict=True)),
        }
    complete = len(indices) == len(expected)
    if complete:
        assert [step for step, counts in cuts.items() if counts["agrees_with_G3_and_Q"]] == [3, 4]
    summary = {
        "coverage": {"settings_checked": len(indices), "total_gate_settings": len(expected),
                     "total_contribution_histories": 64, "sample_indices": indices},
        "R_at_each_cut": cuts,
        "elapsed_seconds": perf_counter() - started,
        "peak_rss_kib": getrusage(RUSAGE_SELF).ru_maxrss,
    }
    print(json.dumps(summary))
    if args.output is not None:
        assert args.output.resolve().parent == Path(__file__).resolve().parent
        report = {
            "sample_rule": "One contribution history per gate setting, using AA for true and BB for false.",
            "payment_rule": "Pay each of G1/G2/G3 where legal and its own rival elsewhere. Pay Q's rival in every history.",
            "named_probe": [328, 36],
            "stages": {0: "before G1", 1: "after G1 payment", 2: "after G2 payment",
                       3: "before Q payment", 4: "after Q's fixed rival payment"},
            "sources_sha256": sources,
            "witness_encoding": "Bit i-1 represents physical name i. Flip the two query names for the other missing word.",
            **summary,
            "histories": histories,
        }
        with args.output.open("x") as output:
            output.write(json.dumps(report, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main()
