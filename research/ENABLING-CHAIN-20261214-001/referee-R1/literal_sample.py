"""Check the gate's part and its issued name on a matched pair of sample histories."""

import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
PRIOR = HERE.parents[1] / "DEEPER-RULES-20261214-001"
sys.path.insert(0, str(PRIOR / "referee-R1"))
from literal_births import prepare, replay  # noqa: E402


def main():
    gate, rival = (7, 13), (184, 205)
    fixture = json.loads((PRIOR / "results" / "gadgets_base_3.json").read_bytes())
    fixture.update(k=6, probe=gate, joins=fixture["tape"][:6])
    tape, rank = prepare(fixture)
    rank.update((i, i) for i in range(327, 333))
    probes = {0: [(7, 25), (13, 25), (184, 25)], 1: [(327, 25)]}
    common_unpaid = []
    output = []
    for history in (4, 12):
        for force_rival in (False, True):
            case = replay(tape, fixture, rank, [(gate, rival)], probes, history,
                          common_unpaid, always_rival_at=(1,) if force_rival else ())
            payment, = case["gate_payments"]
            assert payment["gate"]["legal"] and payment["rival"]["legal"]
            reads = case["reads_after_gate_payments"]
            assert all(not row["absent"] for rows in reads.values() for row in rows)
            assert [row["legal"] for row in reads[0]] == [True, True, False]
            assert reads[1][0]["legal"] == (history == 4 and not force_rival)
            output.append({"ways": case["ways"], "history": history,
                           "paid": payment["paid"]["pair"], "reads": reads,
                           "seconds": case["elapsed_seconds"]})
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
