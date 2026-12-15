"""Replay saved automatic readings with each preceding payment forced to its rival."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
from resource import RUSAGE_SELF, getrusage
from time import perf_counter

from literal_births import fixture_path, prepare, replay


PLANS = {
    113: ("auto_ref_inside_live1_101_121_8.json", {3: (339, 20), 4: (14, 345)}),
    120: ("auto_ref_inside_live0_101_121_8.json", {5: (334, 351)}),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seed", type=int, choices=PLANS)
    parser.add_argument("--indices", nargs="+", type=int)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    started = perf_counter()
    directory = Path(__file__).resolve().parent
    sources = {}

    def fixture(path):
        data = path.read_bytes()
        sources[path.name] = sha256(data).hexdigest()
        return json.loads(data)

    filename, queried = PLANS[args.seed]
    last_cut = max(queried)
    saved = fixture(fixture_path(filename))
    seed, = [row for row in saved if row["seed"] == args.seed]
    gate_records = seed["gates"][:last_cut + 1]
    steps = [(tuple(gate["probe"]), tuple(gate["rival"])) for gate in gate_records]
    probes = {0: [], **{cut: [pair] for cut, pair in queried.items()}}
    for cut, pair in queried.items():
        assert steps[cut][0] == pair
        first_issued = gate_records[cut - 1]["issued"]
        assert len(set(pair).intersection(range(first_issued, first_issued + 6))) == 1

    base = fixture(fixture_path("gadgets_base_3.json"))
    base.update(k=6, probe=steps[0][0], joins=base["tape"][:6])
    tape, rank = prepare(base)
    next_name = len(rank) + 1
    rank.update({name: name for name in range(next_name, next_name + 6 * last_cut)})

    prior = fixture(directory / "literal_before_q.json")
    sample = {row["index"]: tuple(row["level_one_gate_bits"]) for row in prior["histories"]}
    assert len(sample) == len(set(sample.values())) == 8
    planned_indices = list(sample) if args.seed == 113 else [0, 12]
    indices = args.indices if args.indices is not None else planned_indices
    assert len(indices) == len(set(indices)) and set(indices) <= set(planned_indices)
    histories = []
    baseline = []
    for index in indices:
        normal = replay(tape, base, rank, steps[:last_cut], probes, index, baseline)
        payments = normal["gate_payments"]
        setting = tuple(entry["gate"]["legal"] for entry in payments[:3])
        assert setting == sample[index], (index, setting)
        g1, g2, g3 = setting
        p = g2 and not g3
        expected_at = {3: p, 4: g1 and not p} if args.seed == 113 else {5: all(setting)}
        readings = []
        for cut, expected in expected_at.items():
            control = replay(tape, base, rank, steps[:cut], {0: [], cut: probes[cut]}, index, baseline,
                             always_rival_at=(cut,))
            control_payments = control["gate_payments"]
            assert normal["base_payments"] == control["base_payments"]
            assert payments[:cut - 1] == control_payments[:cut - 1]
            ordinary_payment = payments[cut - 1]
            forced_payment = control_payments[cut - 1]
            assert forced_payment["rival"]["legal"] and forced_payment["paid"]["pair"] == steps[cut - 1][1]
            assert ordinary_payment["paid"]["issued_first_name"] == forced_payment["paid"]["issued_first_name"] == (
                gate_records[cut - 1]["issued"]
            )
            ordinary, = normal["reads_after_gate_payments"][cut]
            after_rival, = control["reads_after_gate_payments"][cut]
            assert ordinary["legal"] == expected and not ordinary["absent"], (index, cut, ordinary)
            assert not after_rival["absent"], (index, cut, after_rival)
            changed = ordinary["legal"] != after_rival["legal"]
            if changed:
                assert ordinary_payment["paid"]["pair"] != forced_payment["paid"]["pair"]
            readings.append({"pair": probes[cut][0], "cut": cut, "ordinary": ordinary,
                             "preceding_gate": ordinary_payment["gate"],
                             "forced": after_rival, "forced_payment": forced_payment["paid"], "changed": changed})
        if args.seed == 113:
            assert payments[3]["gate"]["legal"] == readings[0]["ordinary"]["legal"]
        else:
            h = payments[4]["gate"]
            assert h["pair"] == (34, 335) and steps[4][1] == (339, 342)
            assert not h["absent"] and h["legal"] == all(setting)
            assert not readings[0]["forced"]["legal"]
        histories.append({"index": index, "ways": normal["ways"], "level_one_gate_bits": setting,
                          "base_births_checked_in_each_branch": len(normal["base_payments"]),
                          "ordinary_gate_payments": [entry["paid"] for entry in payments], "readings": readings})
        print(f"{normal['ways']} {tuple(map(int, setting))}: "
              + ", ".join(f"{r['pair']} {int(r['ordinary']['legal'])} -> {int(r['forced']['legal'])}"
                          for r in readings), flush=True)

    outcomes = []
    for position, cut in enumerate(queried):
        readings = [row["readings"][position] for row in histories]
        outcomes.append({"pair": probes[cut][0],
                         "ordinary_legal": sum(reading["ordinary"]["legal"] for reading in readings),
                         "forced_legal": sum(reading["forced"]["legal"] for reading in readings),
                         "changed_settings": [row["level_one_gate_bits"] for row, reading in zip(histories, readings, strict=True)
                                              if reading["changed"]],
                         "both_names_unpaid_in_both_branches": len(readings)})
    if len(indices) == len(planned_indices):
        assert all(result["changed_settings"] for result in outcomes)
    summary = {"coverage": {"settings_checked": len(indices), "total_gate_settings": len(sample),
                            "total_contribution_histories": 64}, "outcomes": outcomes,
               "elapsed_seconds": perf_counter() - started, "peak_rss_kib": getrusage(RUSAGE_SELF).ru_maxrss}
    print(json.dumps(summary), flush=True)
    if args.output is not None:
        assert args.output.resolve().parent == directory
        with args.output.open("x") as output:
            output.write(json.dumps({"seed": args.seed, "sources_sha256": sources, "payments_and_queries": gate_records,
                                     "control": "Replace just the preceding payment with its recorded rival.",
                                     "witness_encoding": "Bit i-1 represents physical name i. Flip both query names for the other missing word.",
                                     **summary, "histories": histories}, indent=2) + "\n")


if __name__ == "__main__":
    main()
