"""Replay the single issued rank-three private construction with three actual starting knots."""
from contextlib import ExitStack
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import argparse
from pathlib import Path

from pysat.solvers import Cadical195, Minisat22

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OUT = ROOT / "artifacts" / HERE.parent.parent.name / HERE.parent.name / "control"
B348 = next((ROOT / "experiments/LOWER-446-20261204-001").glob("*/control"))
SPEC = spec_from_file_location("issued_446_private", B348 / "compare.py")
previous = module_from_spec(SPEC)
SPEC.loader.exec_module(previous)
HISTORY, HISTORY_SHA = previous.HISTORY, previous.HISTORY_SHA
TARGETS, WORDS = previous.TARGETS, previous.WORDS
load, native, pins_on = previous.load, previous.native, previous.pins_on
reference_copy, save = previous.reference_copy, previous.save
SEALED = next((ROOT / "artifacts/ALL-READINGS-446-20261204-001").glob("*/control/rank-003"))
SELECTION_SHA = "76a0856ccfea07427be3b8b63dea5f5769e30b271d066f2ce1fc588748261039"
S = (0, 9, 10, 11)
KEPT = (1, 4, 7)
Q = 227


def inputs():
    history = load(HISTORY, HISTORY_SHA)
    base = list(map(tuple, history["base"]))
    births = list(map(tuple, history["births"][:446]))
    selected = load(SEALED / "selection.json", SELECTION_SHA)
    assert selected["rank"] == 3 and tuple(selected["support"]) == S and selected["matched"]
    chosen = selected["selected"]
    arm = load(SEALED / chosen["arm_file"], chosen["arm_sha256"])
    core = load(SEALED / "cores" / chosen["core_file"], chosen["core_sha256"])
    assert arm["context"] == "full raw 445" and arm["q"] == core["q"] == Q
    copied = list(map(tuple, core["private_laws"]))
    sponsor, = map(tuple, arm["sponsor_laws"])
    upper = tuple(arm["upper"])
    assert sponsor == (75, 104, Q) and upper == (75, 156, Q) and births[-1] == (75, 156, 157)
    assert len(base) == 33 and len(births) == 446 and len(copied) == 30
    assert native.digest(base + births[:-1] + copied + [sponsor]) == arm["pre_sha256"]
    assert native.digest(base + births[:-1] + copied + [sponsor, upper]) == arm["post_sha256"]
    lower = [base[i] for i in KEPT]
    assert lower == [(0, 9, 23), (1, 9, 19), (1, 11, 20)]
    raw_pre = lower + births[:-1]
    pre = raw_pre + copied + [sponsor]
    width = max(native.members(raw_pre)) + 1
    assert native.members(copied) & set(range(width)) <= set(S) and width == 201
    return {"base": base, "births": births, "lower": lower, "raw_post": lower + births,
            "reference": base + births[:397], "copied": copied, "sponsor": sponsor, "upper": upper,
            "private_pre": pre, "private_post": pre + [upper], "raw_width": width}


class World:
    def __init__(self, stack, laws, reference, backend=Minisat22):
        self.laws = laws
        self.width = max(native.members(laws)) + 1
        self.reference = reference
        mirror, self.r = reference_copy(reference, S, self.width)
        self.ref_map = {v: v if v in S else self.width + v for v in native.members(reference)}
        self.solver = stack.enter_context(backend(bootstrap_with=native.clauses(laws + mirror)))

    def request(self, word, values=()):
        return pins_on(S, word) + [native.bits(v, b) for v, b in values]

    def witness(self, request):
        if not self.solver.solve(assumptions=request):
            return None
        model = self.solver.get_model()
        raw = native.decode_state(model, self.width)
        positive = {v - 1 for v in model if v > 0}
        ref = sum(1 << i for i, v in self.ref_map.items() if v in positive)
        assert native.contains(raw, self.laws) and native.contains(ref, self.reference)
        assert all(((raw ^ ref) >> v & 1) == 0 for v in S)
        assert all((abs(lit) - 1 in positive) == (lit > 0) for lit in request)
        return {"current_hex": hex(raw), "reference_hex": hex(ref)}


def private_table(stack, laws, reference):
    world = World(stack, laws, reference)
    direct = World(stack, laws, reference, Cadical195)
    rows = []
    order = (world.r, Q, 157, 75, 156)
    for target, t in TARGETS:
        joint = {}
        for bits in product((0, 1), repeat=len(order)):
            m = world.witness(world.request(target, zip(order, bits)))
            if m is not None:
                assert bits[0] == bits[1] == t
                joint["".join(map(str, bits))] = m
        tables = {}
        for tag, index, measured in (("reference_75_156", 0, direct.r), ("q_75_156", 1, Q),
                                     ("physical157_75_156", 2, 157)):
            projected = sorted({w[index] + w[3:] for w in joint})
            # The other holders are free in each direct projected query.
            direct_words = [w for w in WORDS if direct.solver.solve(assumptions=direct.request(target,
                            zip((measured, 75, 156), map(int, w))))]
            assert direct_words == projected
            tables[tag] = projected
        rows.append({"anchor_hex": f"0x{target:07x}", "t": t, "joint": joint, **tables})
    inverse = lambda w: "".join("1" if x == "0" else "0" for x in w)
    assert {inverse(w) for w in rows[0]["joint"]} == set(rows[1]["joint"])
    return rows


def extend(worlds, real, target, t, raw, ref, data):
    assert native.contains(raw, data["raw_post"]) and native.contains(ref, data["reference"])
    assert all(((raw ^ target) >> i & 1) == ((ref ^ target) >> i & 1) == 0 for i in S)
    assert all(((raw >> v) & 1) == t for v in (75, 156)) and ((ref >> 157) & 1) == t
    assert ((raw >> 157) & 1) == 1 - t
    names = range(data["raw_width"])
    fixed = pins_on(names, raw)
    # Reference 157 is observed, while the original physical 157 remains at
    # its launched value in this exact old-assignment extension test.
    ref_pins = [(real.ref_map[i], (ref >> i) & 1) for i in real.ref_map]
    assert real.witness(fixed + real.request(target, ref_pins)) is not None
    profiles = {}
    for tag, world in worlds.items():
        old_ref = [(world.ref_map[i], (ref >> i) & 1) for i in world.ref_map]
        common = fixed + world.request(target, old_ref)
        with_q = world.witness(common + [native.bits(Q, t)])
        free_q = world.witness(common)
        assert (with_q is None) == (free_q is None)
        for m in (with_q, free_q):
            if m is not None:
                witness = int(m["current_hex"], 16)
                assert witness & ((1 << data["raw_width"]) - 1) == raw and ((witness >> Q) & 1) == t
                assert int(m["reference_hex"], 16) == ref
        profiles[tag] = {"with_q_t": with_q, "with_q_free": free_q}
    compatible = ((raw >> 104) & 1) != t
    assert (profiles["before"]["with_q_t"] is not None) == compatible
    assert profiles["after"]["with_q_free"] is None
    return {"actual_raw_hex": hex(raw), "original_hex": f"0x{raw & ((1 << 27) - 1):07x}",
            "reference_hex": hex(ref), "raw_104": (raw >> 104) & 1, "sponsor_compatible": compatible,
            "private_extension": profiles}


def stage_tables(data):
    with ExitStack() as stack:
        real = World(stack, data["raw_post"], data["reference"])
        worlds = {k: World(stack, data["private_" + tag], data["reference"])
                  for k, tag in (("before", "pre"), ("after", "post"))}
        before = private_table(stack, data["private_pre"], data["reference"])
        after = private_table(stack, data["private_post"], data["reference"])
        sectors = []
        for target, t in TARGETS:
            values = []
            for bit in (1 - t, t):
                # No assumption on physical 157. The retained actual 446 sets
                # it to 1-t on the tested equal partner pair.
                fixed = [(real.r, t), (75, t), (156, t), (104, bit)]
                state = real.witness(real.request(target, fixed))
                witness = None if state is None else extend(
                    worlds, real, target, t, int(state["current_hex"], 16), int(state["reference_hex"], 16), data)
                values.append({"104": bit, "extends_translated_sponsor": bit != t, "possible": state is not None,
                               "witness": witness})
            sectors.append({"anchor_hex": f"0x{target:07x}", "t": t, "classes": values})
    assert [v["possible"] for v in sectors[0]["classes"]] == [v["possible"] for v in sectors[1]["classes"]]
    return {"source_arm_sha256": "bd01551ad296a741d086c405d5ee733c1d43d9621d9a6e4604f6bbc30d5d44aa",
            "kept_starting_indices": KEPT, "kept_starting_knots": data["lower"], "support": S,
            "intact_reference_laws": len(data["reference"]), "raw_names": data["raw_width"], "q": Q,
            "private_before_sha256": native.digest(data["private_pre"]), "private_after_sha256": native.digest(data["private_post"]),
            "joint_ports": ["intact reference 157", "private 227", "physical 157", 75, 156],
            "before": before, "after": after, "actual_release_sponsor_sectors": sectors,
            "universal_criterion": "For each raw post-446 release, all 201 old raw values extend before exactly "
                "when raw 104=1-t. The clone shares only S and forces q=t. Its sponsor (75,104,q) is "
                "mixed exactly in that sector. Its final (75,156,q) forbids both sectors."}


def supplied_witnesses(data, actual_sha):
    issued = load(OUT.parent / "actual/primary.json", actual_sha)["three"]
    assert tuple(issued["retained_start_indices"]) == KEPT
    assert list(map(tuple, issued["retained_start_knots"])) == data["lower"]
    rows = []
    with ExitStack() as stack:
        real = World(stack, data["raw_post"], data["reference"])
        worlds = {k: World(stack, data["private_" + tag], data["reference"])
                  for k, tag in (("before", "pre"), ("after", "post"))}
        for (target, t), bin_data in zip(TARGETS, issued["signed_use"], strict=True):
            assert int(bin_data["anchor"], 16) == target and bin_data["reference_157"] == t
            witnesses = bin_data["after"]["equal_opportunities"]
            assert bool(witnesses) == bin_data["released_after"]
            for row in witnesses:
                assert row["satisfies_final_446"] and row["reference_holder"] == t
                m, ref = (int(row[k], 16) for k in ("actual_state_hex", "reference_state_hex"))
                replay = extend(worlds, real, target, t, m, ref, data)
                assert int(replay["original_hex"], 16) == int(row["actual_original_word_hex"], 16)
                rows.append({"anchor_hex": f"0x{target:07x}", "t": t, **replay})
    return {"actual_primary_sha256": actual_sha, "kept_starting_indices": KEPT, "tested": len(rows),
            "pre_join_extensions": sum(r["sponsor_compatible"] for r in rows),
            "post_join_extensions_with_q_free": sum(r["private_extension"]["after"]["with_q_free"] is not None for r in rows),
            "rows": rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=["tables", "witnesses"])
    parser.add_argument("--actual-sha", help="Issued SHA-256 for actual/primary.json")
    args = parser.parse_args()
    data = inputs()
    if args.phase == "tables":
        result = stage_tables(data)
        save(OUT / "tables.json", result)
        print("actual release classes", [[v["possible"] for v in r["classes"]]
                                          for r in result["actual_release_sponsor_sectors"]])
    else:
        if not args.actual_sha:
            parser.error("--actual-sha is required to replay the issued full raw states")
        result = supplied_witnesses(data, args.actual_sha)
        save(OUT / "supplied_witnesses.json", result)
        print("supplied complete states", result["tested"], "extend before", result["pre_join_extensions"],
              "extend after", result["post_join_extensions_with_q_free"])


if __name__ == "__main__":
    main()
