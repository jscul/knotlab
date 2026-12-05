"""Conditional comparison after admission of the three registered fresh-sponsor offers."""
from contextlib import ExitStack
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
from pathlib import Path

from pysat.solvers import Cadical195

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OUT = ROOT / "artifacts" / HERE.parent.parent.name / HERE.parent.name / "control"
EARLIER = next((ROOT / "experiments/THREE-AT-446-20261204-001").glob("*/control/compare.py"))
SPEC = spec_from_file_location("issued_three_knot_control", EARLIER)
old = module_from_spec(SPEC)
SPEC.loader.exec_module(old)
PRIOR = next((ROOT / "artifacts/THREE-AT-446-20261204-001").glob("*/control"))
TABLE_SHA = "99b422b00951390c0915409628b0e05633cc7b0f892763f2c2d3349deceae7f4"
WITNESS_SHA = "c894232da1791a4e370838b128d95183c651554443bf2ff539382d2bc3f59cc4"
CORE_SHA = "c0eac377b6c34df641d19f35d0749243ba86bf5775d8267c88e3024fd8e3cb39"
H = 228


def inputs():
    data = old.inputs()
    unchanged = data["lower"] + data["births"][:-1] + data["copied"]
    assert data["private_pre"] == unchanged + [(75, 104, old.Q)]
    assert max(old.native.members(unchanged)) + 1 == H
    first = (75, 104, H)
    second = (75, old.Q, H)
    final = data["upper"]
    new_pre = unchanged + [first, second]
    assert final == (75, 156, old.Q)
    assert data["sponsor"] not in new_pre and data["births"][-1] not in new_pre
    data.update(new_pre=new_pre, new_post=new_pre + [final], private_names=old.native.members(data["copied"]) - set(old.S))
    return data


def examples():
    earlier = old.load(PRIOR / "tables.json", TABLE_SHA)
    issued = old.load(PRIOR / "supplied_witnesses.json", WITNESS_SHA)
    cases = []
    for row in earlier["actual_release_sponsor_sectors"]:
        assert {c["104"] for c in row["classes"] if c["possible"]} == {0, 1}
        for case in row["classes"]:
            witness = case["witness"]
            cases.append(("104 class", int(row["anchor_hex"], 16), row["t"],
                          int(witness["actual_raw_hex"], 16), int(witness["reference_hex"], 16)))
    for row in issued["rows"]:
        cases.append(("issued actual state", int(row["anchor_hex"], 16), row["t"],
                      int(row["actual_raw_hex"], 16), int(row["reference_hex"], 16)))
    assert len(cases) == 6
    return cases


def literal_table(stack, laws, reference):
    joined = old.World(stack, laws, reference)
    projected = old.World(stack, laws, reference, Cadical195)
    axes = (joined.r, old.Q, H, 157, 75, 156)
    rows = []
    for target, t in old.TARGETS:
        states = {}
        for bits in product((0, 1), repeat=len(axes)):
            raw = joined.witness(joined.request(target, zip(axes, bits)))
            if raw is not None:
                assert bits[0] == bits[1] == t
                states["".join(map(str, bits))] = raw
        triples = sorted({w[0] + w[4:] for w in states})
        private_triples = sorted({w[1] + w[4:] for w in states})
        directly = [w for w in old.WORDS if projected.solver.solve(assumptions=projected.request(
            target, zip((projected.r, 75, 156), map(int, w))))]
        direct_private = [w for w in old.WORDS if projected.solver.solve(assumptions=projected.request(
            target, zip((old.Q, 75, 156), map(int, w))))]
        assert triples == directly == private_triples == direct_private
        rows.append({"anchor_hex": f"0x{target:07x}", "t": t, "all_six": states,
                     "reference_75_156_with_q_h_157_free": triples, "private_227_75_156": private_triples})
    assert {"".join(str(1-int(b)) for b in w) for w in rows[0]["all_six"]} == set(rows[1]["all_six"])
    return rows


def main():
    data = inputs()
    core = old.load(old.SEALED / "cores/core-397-ascending.json", CORE_SHA)
    standalones = {}
    for (_, t), receipt in zip(old.TARGETS, core["standalone_checks"], strict=True):
        assert receipt["holder_mask"] == (1 << t)
        standalones[t] = int(receipt["states_by_sign_hex"][str(t)], 16)
        assert old.native.contains(standalones[t], data["copied"])
    private_mask = sum(1 << v for v in data["private_names"])
    mask_201 = (1 << data["raw_width"]) - 1
    results = []
    with ExitStack() as stack:
        before = old.World(stack, data["new_pre"], data["reference"])
        after = old.World(stack, data["new_post"], data["reference"])
        for name, target, t, raw, ref in examples():
            assert raw & mask_201 == raw and old.native.contains(raw, data["raw_post"])
            assert old.native.contains(ref, data["reference"]) and ((ref >> 157) & 1) == t
            assert all(((raw ^ ref) >> i & 1) == ((raw ^ target) >> i & 1) == 0 for i in old.S)
            assert all(((raw >> v) & 1) == t for v in (75, 156))
            # One private source witness per sign works for every old raw state
            # in the bin. Only the fresh names are written into the old model.
            extended = raw | (standalones[t] & private_mask) | ((1-t) << H)
            assert extended & mask_201 == raw and old.native.contains(extended, data["new_pre"])
            assert not old.native.contains(extended, [data["upper"]])
            # The read-only reference uses its own names aside from S. Assemble
            # the joint model explicitly, preserving even its nonoriginal names.
            mirrored = [tuple(before.ref_map[i] for i in law) for law in data["reference"]]
            joint = extended | sum(1 << before.ref_map[i] for i in before.ref_map
                                   if i not in old.S and ((ref >> i) & 1))
            assert old.native.contains(joint, data["new_pre"] + mirrored)
            assert all(((joint >> j) & 1) == ((ref >> i) & 1) for i, j in before.ref_map.items())
            physical = old.pins_on(range(data["raw_width"]), raw)
            def same_old(world):
                fixed_ref = [(world.ref_map[k], (ref >> k) & 1) for k in world.ref_map]
                return physical + world.request(target, fixed_ref)
            before_model = before.witness(same_old(before) + [old.native.bits(old.Q, t), old.native.bits(H, 1-t)])
            assert before_model is not None and after.witness(same_old(after)) is None
            assert (int(before_model["current_hex"], 16) & mask_201) == raw
            assert int(before_model["reference_hex"], 16) == ref
            results.append({"source": name, "original_hex": f"0x{raw & ((1<<27)-1):07x}", "t": t,
                            "104": (raw >> 104) & 1, "h": 1-t, "full_raw_hex": hex(raw),
                            "full_reference_hex": hex(ref), "constructed_pre_join_extension": hex(extended),
                            "post_with_q_h_free": False})
        pre_table = literal_table(stack, data["new_pre"], data["reference"])
        post_table = literal_table(stack, data["new_post"], data["reference"])
        for (_, t), pre, post in zip(old.TARGETS, pre_table, post_table, strict=True):
            allowed = [w for w in old.WORDS if int(w[0]) == t]
            assert pre["reference_75_156_with_q_h_157_free"] == allowed
            assert post["reference_75_156_with_q_h_157_free"] == [w for w in allowed if w != str(t) * 3]
    unrestricted = {"before": old.native.project(data["new_pre"], (old.Q, 75, 156)),
                    "after": old.native.project(data["new_post"], (old.Q, 75, 156))}
    assert unrestricted == {"before": old.WORDS, "after": old.WORDS[1:-1]}
    record = {"previous_control_sha256": old.SELECTION_SHA, "frozen_source_core_sha256": CORE_SHA,
              "earlier_sector_sha256": TABLE_SHA, "earlier_examples_sha256": WITNESS_SHA,
              "kept_starting_indices": old.KEPT, "source_pins": old.S, "q": old.Q, "h": H,
              "private_before_sha256": old.native.digest(data["new_pre"]),
              "private_after_sha256": old.native.digest(data["new_post"]),
              "universal_extension": "Keep the entire actual and reference state; the source clone shares only S. "
                "Use the supplied source model of the matching sign and set h=1-75. Both sponsors are mixed. "
                "On any returned equal word 75=156=q=t, the final join forbids every extension.",
              "one_private_model_per_sign": {str(t): hex(m) for t, m in standalones.items()},
              "six_name_order": ["reference 157", "private 227", "fresh 228", "physical 157", 75, 156],
              "private_unrestricted": unrestricted, "complete_examples": results, "before": pre_table, "after": post_table}
    old.save(OUT / "comparison.json", record)
    print("all six complete examples extend before and are excluded after")


if __name__ == "__main__":
    main()
