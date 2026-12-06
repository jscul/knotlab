"""Re-enroll only the first sealed L receiving mark. No proposal generator is called."""

from contextlib import ExitStack
import gzip
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import sys
from time import perf_counter
from types import SimpleNamespace


HERE = Path(__file__).resolve().parent
ROOT, TICKET = HERE.parents[2], HERE.parent.name
FAMILY = f"{TICKET}-E001_free_marks"
SEAL = "be77c53e887ec501e3e1d933c138d3fc07120c51"
ARTIFACT = Path("artifacts", TICKET, FAMILY)
SUFFIX = ARTIFACT / "suffixes/rep-1-group-4"
sys.path.insert(0, str(ROOT / "experiments" / TICKET / FAMILY))
import marks


j = marks.j_receiving
sat, require = j.sat, marks.require
LOCAL = {"bare_R": "bare_80", "fresh_true": "fresh_true_80", "fresh_null": "fresh_null_80"}


def replay():
    files = {"origin68": ARTIFACT / "sources/group-4.json.gz", "physical": SUFFIX / "physical.json.gz",
             "readings": SUFFIX / "readings.json.gz", "stop": SUFFIX / "stop.json"}
    histories, refs = {}, {}
    for name, file in files.items():
        histories[name], refs[name] = marks.sealed_json(SEAL, file)
    earlier, tape = histories["origin68"], histories["physical"]
    require(tape["terminal_absolute_birth"] == 80 and len(tape["absolute_accepted_events"]) == 12
            and histories["stop"]["rank"] == 2 and tape["raw"][-1][0] == 49, "Use only the first sealed receiving stop")
    origin = earlier["origin"]
    reader = j.Receiver(origin)
    for event in tape["absolute_accepted_events"]:
        birth, law, before = event["birth"], tuple(event["knot"]), reader.stage
        require(69 <= birth <= 80, "The archived replay left the sealed 80 prefix")
        decision = reader.observe(birth, law, before + (law,), offer=event)
        require(bool(decision) == (birth == 80), "A different receiving mark precedes the sealed one")
    require(marks.normalized(reader.receipts()) == histories["readings"] and marks.normalized(decision) == histories["stop"]["decision"],
            "The real paid suffix differs from the issued stop")
    require(all(receipt["passes"] and receipt["drawn_used"] for step in reader.steps for receipt in step["arms"].values()),
            "One inherited J arm changed the same suffix payer")
    hit = next(row for row in reader.losses if row["complete"])
    q = origin["configuration"]["Q"]
    pair = tuple(event["held_pair"])
    stage = SimpleNamespace(stage=before, Q=q, cuts=reader.cuts,
                            width=1 + max(map(max, before)), pairs=marks.j_source.held(before))
    prep = marks.j_source.local_fork(stage, law, pair, hit, reader.book, full=True)
    require(prep["passes"], "The fixed birth-80 receiving mark failed deterministic local preparation")
    cuts = {**reader.cuts, "bare_80": (len(reader.stage) - 1,), "fresh_true_80": (), "fresh_null_80": (len(reader.stage) - 1,)}
    layouts = {name: arm.export() for name, arm in reader.arms.items()} | {LOCAL[k]: v for k, v in prep["layouts"].items()}
    require(len(cuts) == len(layouts) == 11 and set(cuts) == set(layouts), "One of eleven precise roles is missing")
    s = tuple(hit["axes"])
    r = tuple(origin["configuration"]["R"])
    relatives = {"bare_80": {"axes": s, "holder": hit["holder"], "birth": 80},
                 "bare_R": {"axes": r, "holder": origin["configuration"]["g"], "birth": 68},
                 **{role: {"axes": tuple(q), "holder": None, "birth": origin["configuration"]["M"]}
                    for role in ("omit_D", "omit_J")}}
    alignment = {}
    for word, detail in hit["signed"].items():
        alignment[word] = {"bare_80": word,
                           **{role: detail["restorations"][role]["source_sign"] for role in ("bare_R", "omit_D", "omit_J")}}
    events = origin["events"] + tape["absolute_accepted_events"]
    result = {"birth": 80, "phase": "three_grown", "base": origin["base"], "stage": reader.stage,
              "stage_sha256": marks.digest(reader.stage), "births": reader.stage[len(origin["base"]):], "events": events,
              "mark": decision, "axes": s, "words": tuple(hit["words"]), "youngest": hit["holder"],
              "routes": relatives, "alignment": alignment, "neutral_roles": {"fresh_null": "bare_R", "fresh_null_80": "bare_80"},
              "cuts": cuts, "layouts": layouts, "local_preparation": prep, "original_basis": tuple(range(27)),
              "root_Q": q, "context_role": {key: tuple(reader.cuts[key]) for key in ("omit_D", "omit_M", "omit_J")},
              "ancestry_payment_exception": earlier["historical_reference_alternates"], "past_all_exact": False,
              "references": refs}
    return result, reader, hit


def raw_stage(origin, role):
    return tuple(law for i, law in enumerate(origin["stage"]) if i not in origin["cuts"][role])


def possible_state(board, pins):
    return hex(sat.model(board)) if board.solve(assumptions=pins) else None


def exact_source_models(origin, arms, book):
    stage, cuts, axes = origin["stage"], origin["cuts"], origin["axes"]
    width = 1 + max(map(max, stage))
    sat.verify_maps(stage, cuts, arms, width)
    gates = {role: book.check(arm.stage) for role, arm in arms.items()}
    require(all(gate["passes"] for gate in gates.values()), "A prepared paid prefix is not lawful")
    with ExitStack() as stack:
        intact = sat.solver(stack, stage)
        source = {}
        for sign in origin["words"]:
            source[sign] = {}
            for role in (*origin["routes"], "omit_M"):
                raw = raw_stage(origin, role)
                states = j.engine.original_models(raw, axes, sign, width)
                lifted = {hex(u): hex(value) for u, value in states.items()}
                arm = arms[role]
                paid = j.engine.original_models(arm.stage, arm.names(axes), sign, width + len(arm.private_bits))
                require(states.keys() == paid.keys(), "A source payment changes its exact original sets")
                projected = {hex(u): {} for u in states}
                for u in states:
                    for name in (39, 48):
                        sibling = sat.at(sign, axes.index(name), sat.flip(sign[axes.index(name)]))
                        projected[hex(u)][name] = possible_state(intact, sat.original_pins(u) + sat.pins(axes, sibling))
                no_intact = [hex(u) for u in states if not intact.solve(assumptions=sat.original_pins(u))]
                source[sign][role] = {"count": len(states), "originals": lifted,
                                      "fixed_original_mates": projected, "no_intact_same_originals": no_intact,
                                      "fixed_reversal_counts": {name: sum(data[name] is not None for data in projected.values())
                                                                for name in (39, 48)}}
                if role in origin["routes"]:
                    ancestral = origin["routes"][role]["axes"]
                    expected = origin["alignment"][sign][role]
                    board = sat.solver(stack, raw)
                    require(bool(states) and not any(board.solve(assumptions=sat.pins(axes, sign) + (-unit,))
                                                    for unit in sat.pins(ancestral, expected)), "A declared source signed return bypasses its ancestor")
        return source, gates


def pair_roster(stage):
    thirds = {}
    for law in stage:
        for pair in combinations(law, 2):
            other, = set(law) - set(pair)
            thirds.setdefault(pair, []).append(other)
    blocked = {tuple(sorted(pair)) for candidates in thirds.values() for pair in combinations(candidates, 2)}
    return set(thirds), blocked


def source_opportunities(origin, arms):
    """Necessary future-introduction conditions evaluated as queries on the frozen old states."""
    stage, axes = origin["stage"], origin["axes"]
    width = 1 + max(map(max, stage))
    all_held, initial_blocked = pair_roster(stage)
    physical = all_held - initial_blocked
    common = physical.copy()
    for arm in arms.values():
        held, blocked = pair_roster(arm.stage)
        common = {pair for pair in common if arm.names(pair) in held and arm.names(pair) not in blocked}

    def can_extend(board, pins, pair, value, shift=0):
        return any(board.solve(assumptions=pins + (sat.lit(name, sat.flip(value), shift),)) for name in pair)

    reports = {}
    with ExitStack() as stack:
        intact = sat.solver(stack, stage)
        raw = {role: raw_stage(origin, role) for role in origin["routes"]}
        boards = {role: sat.solver(stack, roster) for role, roster in raw.items()}
        twins = {role: sat.twin(stack, raw[role], stage, width) for role in ("bare_80", "bare_R")}
        for slot in (i for i, name in enumerate(axes) if name < 27):
            retained = axes[:slot] + axes[slot + 1:]
            source_control, supported = {}, []
            for sign in origin["words"]:
                fixed = sign[:slot] + sign[slot + 1:]
                raw_sign = {role: sat.pins(retained, fixed) + sat.pins(info["axes"], origin["alignment"][sign][role])
                            for role, info in origin["routes"].items()}
                source_control[sign] = {role: possible_state(boards[role], pin) for role, pin in raw_sign.items()}
            all_retained = tuple("".join(chars) for chars in product("01", repeat=3))
            open_pairs = [pair for pair in sorted(common) if all(can_extend(intact, sat.pins(retained, word), pair, val)
                                                                for word in all_retained for val in "01")]
            for pair in open_pairs:
                sign = origin["words"][0]
                fixed = sign[:slot] + sign[slot + 1:]
                raw_sign = {role: sat.pins(retained, fixed) + sat.pins(info["axes"], origin["alignment"][sign][role])
                            for role, info in origin["routes"].items()}
                for val in "01":
                    opposite = sat.flip(val)
                    if not all(can_extend(boards[role], raw_sign[role], pair, val) for role in boards):
                        continue
                    compatible = True
                    for role, solver in twins.items():
                        moving = origin["routes"][role]["holder"]
                        changed = sat.at(fixed, retained.index(moving), sat.flip(fixed[retained.index(moving)]))
                        pins = raw_sign[role] + sat.pins(retained, changed, width)
                        if not any(solver.solve(assumptions=pins + (sat.lit(a, opposite), sat.lit(b, opposite, width)))
                                   for a, b in product(pair, repeat=2)):
                            compatible = False
                            break
                    if compatible:
                        supported.append({"held_pair": pair, "chosen_future_holder_value_in_first_sign": val})
            reports[axes[slot]] = {"slot": slot, "retained": retained, "aligned_source_state_by_sign": source_control,
                                   "pairs_preserving_full_preprojection": len(open_pairs),
                                   "conditional_intro_orientations": supported,
                                   "distinct_pairs_with_orientation": len({r["held_pair"] for r in supported})}
    return {"held_pairs": len(all_held), "native_legal_fresh": len(physical), "same_payer_all_eleven_fresh": len(common),
            "slots": reports, "decision": "source-only necessities; no candidate closing knot assessed"}


def main():
    start = perf_counter()
    origin, prior, winner = replay()
    arms = j.engine._arms(origin["layouts"])
    exact, gates = exact_source_models(origin, arms, prior.book)
    geometry = source_opportunities(origin, arms)
    baseline = {word: {role: row["count"] for role, row in roles.items()} for word, roles in exact.items()}
    envelope = {"enrollment_passes": True, "origin": origin, "source_word_checks": exact, "whole_stage_gates": gates,
                "structural_introduction_conditions": geometry, "issued_L_decision": winner["canonical"], "new_draws": 0}
    packed = gzip.compress(json.dumps(envelope, separators=(",", ":")).encode(), mtime=0)
    (HERE / "source.json.gz").write_bytes(packed)
    summary = {"enrollment_passes": True, "stage_sha256": origin["stage_sha256"], "roles": list(arms),
               "source": origin["mark"], "local_template": origin["local_preparation"]["selection"], "source_counts": baseline,
               "mates": {word: {role: row["fixed_reversal_counts"] for role, row in roles.items()} for word, roles in exact.items()},
               "past_payer_exception": origin["ancestry_payment_exception"],
               "intro": {k: v for k, v in geometry.items() if k != "slots"},
               "slot_counts": {slot: {"full_before": vals["pairs_preserving_full_preprojection"],
                                       "distinct_compatible_pairs": vals["distinct_pairs_with_orientation"],
                                       "signed_orientations": len(vals["conditional_intro_orientations"])}
                               for slot, vals in geometry["slots"].items()},
               "source_receipt_sha256": sha256(packed).hexdigest(), "seconds": perf_counter() - start, "new_draws": 0}
    (HERE / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
