"""Pin each original assignment returning a lost target and release all grown values."""

import json
import subprocess

from pysat.solvers import Minisat22

from measure import HERE, ROOT, CURRENT, PRIOR, SCIENCE, OLD_SEAL, T, SIGNS, artifact, clauses, fixed, originals


def compare(all_laws, omitted_index, axes, words, expected, grown=None):
    omitted = all_laws[:omitted_index] + all_laws[omitted_index + 1:]
    name_count = max(max(law) for law in all_laws) + 1
    result = {}
    with Minisat22(bootstrap_with=clauses(all_laws)) as intact, Minisat22(bootstrap_with=clauses(omitted)) as cut:
        for sign in words:
            target = fixed(axes, sign)
            assert not intact.solve(assumptions=target)
            returned, _ = originals(omitted, target)
            assert returned and returned == sorted(expected[sign])
            shared = []
            allowed_grown = {}
            example = None
            for original in returned:
                pins = [(i + 1) if original & (1 << i) else -(i + 1) for i in range(27)]
                assert cut.solve(assumptions=pins + target)
                removed_model = cut.get_model()
                if not intact.solve(assumptions=pins):
                    continue
                kept_model = intact.get_model()
                shared.append(original)
                if grown is not None:
                    possibilities = [value for value in "01" if intact.solve(assumptions=pins + fixed((grown,), value))]
                    opposite = "1" if sign[axes.index(grown)] == "0" else "0"
                    assert possibilities == [opposite]
                    allowed_grown[hex(original)] = possibilities[0]
                if example is None:
                    def encode(model):
                        ones = {lit - 1 for lit in model if lit > 0}
                        return sum(1 << i for i in range(name_count) if i in ones)
                    cut_state, intact_state = encode(removed_model), encode(kept_model)
                    assert cut_state & ((1 << 27) - 1) == intact_state & ((1 << 27) - 1) == original
                    example = {"original": hex(original), "restored_state": hex(cut_state), "intact_state": hex(intact_state)}
            result[sign] = {"returned": list(map(hex, returned)), "also_intact": list(map(hex, shared)),
                            "retained_grown_values_intact": allowed_grown, "same_original_example": example}
    complement = (1 << 27) - 1
    for label in ("returned", "also_intact"):
        assert {hex(int(x, 16) ^ complement) for x in result[words[0]][label]} == set(result[words[1]][label])
    return result


def main():
    base = artifact(PRIOR, "donors/group-2.json", OLD_SEAL)["base"]
    prefix = artifact(PRIOR, "formation/group-2.json", OLD_SEAL)["births"]
    tape = artifact(CURRENT, "streams/stream-6/N.json", SCIENCE)["births"]
    peak = json.loads((HERE / "result.json").read_bytes())["target_58"]["K"]
    expected = {w: [int(x, 16) for x in peak[w]["after_reimposition"]["none"]["originals"]] for w in SIGNS}
    new = compare(base + (prefix + tape)[:58], len(base) + 45, T, SIGNS, expected)

    witness_path = "research/FREE-TWO-GENERATION-20261205-001/witness.json"
    witness = json.loads(subprocess.check_output(["git", "show", f"{OLD_SEAL}:{witness_path}"], cwd=ROOT))
    old_base = witness["initial_knots"]
    laws = old_base + [p["knot"] for p in witness["physical_prefix"]]
    assert witness["physical_prefix"][-1]["birth"] == 114 and witness["physical_prefix"][98]["birth"] == 99
    previous = compare(laws, len(old_base) + 98, witness["target"], witness["excluded"],
                       witness["signed_deletion_original_inputs"]["N"]["open"], grown=45)
    assert all(len(v["returned"]) == 7 and not v["also_intact"] for v in new.values())
    assert all(len(v["returned"]) == len(v["also_intact"]) == 32 for v in previous.values())
    return {"original_count": 27, "new_draws": 0, "current_tape_seal": SCIENCE,
            "archived_witness_at": f"{OLD_SEAL}:{witness_path}", "omit_46_at_58": new, "omit_99_at_114": previous}


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
