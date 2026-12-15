"""Rebuild the separate eight-history example from the physical payments."""

from itertools import combinations, permutations, product
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "THREE-INPUTS-20261214-001" / "referee-R1"))
from exact_replay import Position  # noqa: E402


def check_order(base, switches, gates, rivals, order):
    bits_read = [[] for _ in gates]
    positive_same_part = [0, 0]
    for bits in product((0, 1), repeat=3):
        state = base.copy()
        for index in order:
            common, yes, no = switches[index]
            assert all(state.is_legal((common, alternate)) for alternate in (yes, no))
            state.pay((common, yes if bits[index] else no), "input choice")
        previous = None
        for i, (gate, rival) in enumerate(zip(gates, rivals, strict=True)):
            legal = state.is_legal(gate)
            assert legal == all(bits[:i + 1])
            bits_read[i].append(int(legal))
            if previous is not None:
                before, control, issued = previous
                assert gate[0] in issued and gate[1] in before.unpaid
                assert control.is_legal(gate) is False
                if legal:
                    names = (*gates[i - 1], *rivals[i - 1], gate[1])
                    assert all(before.is_legal(pair) for pair in combinations(names, 2))
                    positive_same_part[i - 1] += 1
            before = state.copy()
            control = before.copy()
            issued = control.pay(rival, "always-rival control")
            assert issued == state.pay(gate if legal else rival, "policy")
            previous = before, control, issued
    return {"choice_order": order, "gate_bits": bits_read,
            "same_part_positive_histories": positive_same_part}


def main():
    source = json.loads((HERE / "choice_chain.json").read_bytes())
    base = Position()
    for pair in source["prefix"]:
        base.pay(pair, "common preparation")
    switches = source["private_choices_common_one_zero"]
    results = [check_order(base, switches, source["gates"], source["rivals"], order)
               for order in permutations(range(len(switches)))]
    assert all(row["gate_bits"] == source["readings_in_lexicographic_bit_order"]
               for row in results)
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
