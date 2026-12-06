"""Benchmark only named sealed lower and upper histories before any J draw."""

from argparse import ArgumentParser
from fractions import Fraction
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
J = "GROWN-RECURSION-20261205-001J"
sys.path.insert(0, str(ROOT / "experiments" / J / f"{J}-E001_unselected"))
import job
import physical
import receiving


B392 = "GROWN-RECURSION-20261205-001B"
B392_SAMPLE = "e0e9af3e20433c6290795083fc3a2ed225125fa2"
B379 = "FREE-TWO-GENERATION-20261205-001"
B379_CODE = "17040324a33b914dffa27d953e3e6c664ea66f32"
B379_SAMPLE = "893320812319eeeca43a27f781730c11c1330d80"
J_DESIGN = "57720351e40be05597163be286d5e03680fd0f00"


def archived(ticket, family, seal, subpath):
    return json.loads(physical.sealed(seal, Path("artifacts") / ticket / f"{ticket}-E001_{family}" / subpath))


def archived_adapter(ticket, family, seal, module):
    relative = Path("experiments") / ticket / f"{ticket}-E001_{family}" / f"{module}.py"
    path = ROOT / relative
    assert path.read_bytes() == physical.sealed(seal, relative), "Archived adapter changed"
    spec = spec_from_file_location(f"j_calibration_{module}", path)
    loaded = module_from_spec(spec)
    spec.loader.exec_module(loaded)
    return loaded


def remap_root(bundle, former, config):
    def role(name):
        return "bare_R" if name == former else name
    return {"birth": config["birth"], "stage": bundle["stage"], "base": bundle["base"], "configuration": config,
            "cuts": {role(k): v for k, v in bundle["cuts"].items()},
            "paid": {role(k): v for k, v in bundle["paid"].items()},
            "primary_paid": tuple(role(k) for k in bundle["paid"])}


def lower_calibration():
    started = perf_counter()
    engine = physical.registered()
    base, donor, ref = physical.archived_donor(4)
    donor_engine = engine.donor_engine()
    pilot = donor_engine._attempt(donor["seed"])
    lower_elapsed = perf_counter() - started
    assert pilot["qualified"] and tuple(map(tuple, pilot["record"]["thinned list"])) == base
    legacy, slots = physical.archive_layers()
    archived_distinct = physical.compare_archive(base, ())
    assert len(legacy) == 219 and len(slots) <= len(legacy) and not archived_distinct["inequivalent"]
    marked = [row for row in archived_distinct["incidence_checks"] if row["isomorphic"]]
    assert len(marked) == 1 and marked[0]["path"] == ref["path"]
    donor_one = physical.archived_donor(0)[0]
    pairwise = physical.compare_archive(base, (("different_archived_layer", donor_one), ("matched_same_donor", base)))
    assert any(row["path"] == "matched_same_donor" and row["isomorphic"] for row in pairwise["incidence_checks"])
    assert not any(row["path"] == "different_archived_layer" and row["isomorphic"] for row in pairwise["incidence_checks"])

    tape = archived(physical.B381, "free", physical.B381_UPPER, "repeat/group-4.json")
    calls = []

    def stop(birth, law, stage, *, offer):
        calls.append(offer)
        return {"phase": "archived_calibration", "birth": birth} if birth == 16 else None

    before = perf_counter()
    regenerated = engine._stream(base, tape["seed"], 16, stop)
    raw = tape["raw"][:len(regenerated["raw"])]
    assert regenerated["raw"] == raw and calls == tape["accepted_events"][:16]
    assert regenerated["terminal_birth"] == 16 and regenerated["checkpoint"]["at_raw_draw"] == len(raw)
    sealed_config = json.loads(physical.sealed(J_DESIGN, physical.SEEDS))
    numbers = [value for row in sealed_config["groups"] for value in (*row["lower_seeds"], row["upper_seed"])]
    assert all(type(n) is int and n >= 0 for n in numbers) and len(set(numbers)) == 72
    return {"archived_donor": ref, "donor_seed": donor["seed"], "lower_roster": len(base), "archived_references": len(legacy),
            "archive_self_and_pairwise_checks": marked, "lower_generation_seconds": lower_elapsed,
            "archived_upper_seed": tape["seed"], "archived_upper_accepts": len(calls), "archived_upper_offers": len(raw),
            "archived_upper_seconds": perf_counter() - before, "archived_tape_sha256": regenerated["raw_sha256"],
            "new_seed_values_were_not_given_to_a_generator": True,
            "sealed_integer_seed_metadata": {"count": len(numbers), "min_bits": min(n.bit_length() for n in numbers),
                                             "max_bits": max(n.bit_length() for n in numbers),
                                             "both_native_paths": "Python int; lower also uses NumPy default_rng with the same exact integer"}}


def named_source_calibration():
    import source
    started = perf_counter()
    base = physical.archived_donor(4)[0]
    tape = archived(physical.B381, "free", physical.B381_UPPER, "repeat/group-4.json")
    reader = source.Source(base, historical_actual_only=True)
    stage = base
    for offer in tape["accepted_events"][:16]:
        law = tuple(offer["knot"])
        stage += (law,)
        marker = reader.observe(offer["birth"], law, stage, offer=offer)
        assert marker is None or marker["phase"] == "M"
    assert reader.M["birth"] == 8 and reader.R is None
    pre = perf_counter()
    menu = reader.menu()
    menu_seconds = perf_counter() - pre
    assert len(menu["qualified"]) == 16 and Fraction(*menu["exact_raw_mass"]) == Fraction(3, 700)
    offer = tape["accepted_events"][16]
    law = tuple(offer["knot"])
    assert reader.observe(17, law, stage + (law,), offer=offer) is None
    return {"M": reader.M, "menu": menu, "actual_next_offer": offer, "menu_seconds": menu_seconds,
            "replay_and_menu_seconds": perf_counter() - started}


def receiving_58():
    started = perf_counter()
    adapter = receiving.past.first
    fixed = adapter._fixed_origin()
    prefix = adapter.archived_prefix()
    named = {**fixed, "base": prefix["base"]}
    config = {**fixed["configuration"], "g": tuple(fixed["configuration"]["R"])[2]}
    receiver = receiving.Receiver(remap_root(named, "bare_K", config))
    tape = archived(B392, "free", B392_SAMPLE, "streams/stream-4/physical.json")
    offer = tape["accepted_events"][0]
    law = tuple(offer["knot"])
    menu0 = receiver.menu()
    assert not menu0["qualified"] and receiver.age == 58
    assert receiver.observe(59, law, receiver.stage + (law,), offer=offer) is None
    at = perf_counter()
    menu = receiver.menu()
    assert len(menu["qualified"]) == 1 and Fraction(*menu["exact_raw_mass"]) == Fraction(9, 81880)
    assert (tuple(menu["qualified"][0]["payer"]), menu["qualified"][0]["third"]) == ((3,45),44)
    return {"source_58_sha256": fixed["actual_mark_offer"]["stage_sha256"],
            "source_birth": receiver.start, "b59_real_offer": offer, "no_same_birth_holder_menu": menu0,
            "next_paid_menu": menu, "menu_seconds": perf_counter() - at, "replay_and_menu_seconds": perf_counter() - started}


def receiving_114():
    started = perf_counter()
    adapter = archived_adapter(B379, "free", B379_CODE, "controls")
    fixed = adapter.fixed_origin()
    old = fixed["source"]
    layout = fixed["phases"]["after"]["layout"]
    physical_origin = {**fixed, "paid": {k: {"roster": x[0], "shifts": x[1], "private_bits": x[2]} for k, x in layout.items()}}
    receiver = receiving.Receiver(remap_root(physical_origin, "omit_51", {**old, "g": old["source_holder"]}))
    tape = archived(B379, "free", B379_SAMPLE, "physical/group-1.json")
    engine = physical.registered()
    log = job.Menus("use", engine, receiver, 114)
    decisions = []
    for offer in tape["accepted_events"]:
        law = tuple(offer["knot"])
        decision = log.observe(offer["birth"], law, receiver.stage + (law,), offer=offer)
        if decision:
            assert decision["birth"] in (107, 114) and decision["phase"] == "use", decision
            decisions.append(decision)
            if decision["birth"] == 107:
                # Continue only the closed tape to check the later, separately registered B379 witness.
                receiver.decision = None
                log.before_draw()
    assert receiver.age == 114 and not log.disagreements
    use = [row for row in receiver.losses if row["birth"] in (107,114)]
    assert [decision["birth"] for decision in decisions] == [107,114]
    assert any(row["birth"] == 107 and row["complete"] for row in use)
    assert any(row["birth"] == 114 and row["complete"] and row["axes"] == (60,1,45,10) for row in use)
    native_tape = {**tape, "phase_start_birth": 99, "terminal_birth": 114,
                   "raw": [[draw, 99 + local, *rest] for draw, local, *rest in tape["raw"]]}
    return {"menus_and_actual_links": log.receipt(native_tape), "selected_archived_losses": use,
            "first_J_decision": decisions[0], "verified_later_archived_event": decisions[1],
            "continued_beyond_J_stop_on_closed_archive_only": True,
            "source_99_sha256": fixed["source_stage_sha256"], "seconds": perf_counter() - started}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("fixture", choices=("lower", "source", "58", "114"))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    now = perf_counter()
    fn = {"lower": lower_calibration, "source": named_source_calibration, "58": receiving_58, "114": receiving_114}[args.fixture]
    result = fn()
    job.write(args.output, {"fixture": args.fixture, "new_draws": 0, "result": result, "total_seconds": perf_counter() - now})


if __name__ == "__main__":
    main()
