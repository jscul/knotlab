"""Reconstruct the paid pre-birth opportunities before stream 3's actual b86 use."""

from contextlib import ExitStack
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from pathlib import Path
from subprocess import check_output

from track import ALL_LANES, HOLDER_BIT, MARK, ORIGINALS, Q, ROOT, S, SIGNS, STUDY
from track import archived, inputs, known_holder_values, obligations, original_units, roster_arms, signed_sets


HERE = Path(__file__).resolve().parent
STREAM, AGE, TARGET = 3, 86, (3, 4, 44, 45)


def bits(model, names):
    return tuple((model >> name) & 1 for name in names)


def model_under(roster, units):
    with archived.model(roster) as solver:
        if solver.solve(assumptions=units):
            return sum(1 << (literal - 1) for literal in solver.get_model() if literal > 0)
    return None


def relabel(names, layout):
    return tuple(v + sum(delta for pivot, delta in layout["shifts"] if v >= pivot) for v in names)


def lift(raw, layout, width):
    real = range(width)
    out = sum(((raw >> v) & 1) << new for v, new in zip(real, relabel(real, layout), strict=True))
    out |= sum((((raw >> v) & 1) ^ flip) << private for private, v, flip in layout["private_bits"])
    assert bits(out, relabel(real, layout)) == bits(raw, real)
    assert all(sum(bits(out, law)) in (1, 2) for law in layout["roster"])
    return hex(out)


def load_paid(stop, payment, pre):
    code = stop["code_seal"]
    relative = Path("experiments") / STUDY / f"{STUDY}-E001_free" / "reading.py"
    file = ROOT / relative
    assert file.read_bytes() == check_output(["git", "show", f"{code}:{relative}"], cwd=ROOT)
    spec = spec_from_file_location("_b387_locked_fork", file)
    reader = module_from_spec(spec)
    spec.loader.exec_module(reader)
    source = reader._fixed_origin()
    layouts = {name: {k: source["paid"][name][k] for k in ("roster", "shifts", "private_bits")} for name in ALL_LANES}
    for name, layout in layouts.items():
        assert archived.canonical_hash(layout["roster"]) == payment["initial_paid_stage_sha256"][name]
    for step in payment["retained_steps"]:
        if step["birth"] == AGE:
            break
        for name, layout in layouts.items():
            check = step["arms"][name]
            assert check["passes"] and check["drawn_used"] and check["before_sha256"] == archived.canonical_hash(layout["roster"])
            layout["roster"] += (tuple(check["mapped_knot"]),)
            assert check["gate"]["ordered_stage_sha256"] == archived.canonical_hash(layout["roster"])
    for name, layout in layouts.items():
        raw = archived.without(pre, source["cuts"][name])
        private = {v for v, *_ in layout["private_bits"]}
        assert sorted(law for law in layout["roster"] if private.isdisjoint(law)) == sorted(relabel(law, layout) for law in raw)
    return layouts


def opportunities(rosters, all_h, layouts, width):
    result = {}
    for h in all_h:
        options = {}
        for sign in SIGNS:
            queries = obligations(sign)
            sides = {}
            for v in "01":
                held = archived.pins((h,), v)
                immediate = inputs(rosters["immediate"], queries["immediate_S"] + held)
                same, older = [], {}
                for x in sorted(immediate):
                    raw = model_under(rosters["intact"], queries["intact_opposite_44"] + held + original_units(x))
                    if raw is None:
                        continue
                    cut = model_under(rosters["immediate"], queries["immediate_S"] + held + original_units(x))
                    assert cut is not None
                    same.append({"original": hex(x), "immediate_real": hex(cut), "intact_real": hex(raw),
                                 "matched_neutral": lift(cut, layouts["fresh_null"], width),
                                 "matched_true": lift(raw, layouts["fresh_true"], width)})
                for name in ("D", "J"):
                    units = queries[f"{name}_Q_matching_44"] + held
                    older[name] = []
                    for x in sorted(inputs(rosters[name], units)):
                        witness = model_under(rosters[name], units + original_units(x))
                        older[name].append({"original": hex(x), "real": hex(witness), "paid": lift(witness, layouts[f"omit_{name}"], width)})
                sides[v] = {"same_original_keeps_h": same, **older, "common_h_value": bool(same and all(older.values()))}
            options[sign] = sides
        result[h] = options
    return result


def prefix_index(scored):
    result = []
    for reading in scored["histories"]:
        for row in reading["reads"]["prefixes"][1:]:
            if not row["pre_paid_open"]:
                continue
            for choice in row["eligible_panels"]:
                h = str(choice["h"])
                sizes = row["source_h_before"][h]
                if choice["pre_table_full"] and sizes["one_value_works_in_every_cut"]:
                    result.append({"stream": reading["stream"], "before_birth": row["birth"], **choice,
                                   "common_source_sign_and_h_value_counts": sizes["by_sign_by_value"]})
    return result


def actual_target(pre, after, law):
    readings = {}
    sibling_counts = archived.cohort(pre["intact"], after["intact"], TARGET, SIGNS, 3)
    for sign in SIGNS:
        fixed = archived.pins(TARGET, sign)
        accompanying = archived.pins((12,), str(1 - int(sign[0])))
        readings[sign] = {}
        for name in pre:
            readings[sign][name] = {"intact_target_before": sorted(inputs(pre[name], fixed)),
                                    "before_with_12_needed_by_written_knot": sorted(inputs(pre[name], fixed + accompanying)),
                                    "target_after": sorted(inputs(after[name], fixed)),
                                    "after_removing_3_pin": sorted(inputs(after[name], fixed[1:])),
                                    "after_removing_4_pin": sorted(inputs(after[name], fixed[:1] + fixed[2:]))}
        siblings = sibling_counts[sign]
        assert len(siblings["before"]) == 31 and len(siblings["survived"]) == 22
        assert all(model_under(after["intact"], original_units(x)) is None for x in siblings["lost"])
        readings[sign]["siblings"] = siblings
        assert all(readings[sign][role]["before_with_12_needed_by_written_knot"] == readings[sign][role]["target_after"] for role in pre)
    return {"axes": TARGET, "actual_knot": law, "both_signs": readings}


def holder_clock(roots, events):
    """Read h=45 at every prefix from its physical introduction, regardless of later use."""
    previous, changes, arms = None, [], roots.copy()
    queries = {sign: obligations(sign) for sign in SIGNS}
    assert 45 not in set().union(*roots["intact"]) and 45 in events[0]["knot"]
    for age, event in enumerate(events, MARK + 1):
        law = tuple(event["knot"])
        arms = {name: roster + (law,) for name, roster in arms.items()}
        cohorts = signed_sets(arms, queries)
        bank = {v: original_units(v) for signed in cohorts.values() for cohort in signed.values() for v in cohort}
        with ExitStack() as stack:
            solvers = {name: stack.enter_context(archived.model(roster)) for name, roster in arms.items()}
            reading = known_holder_values(solvers, cohorts, queries, bank, (45,))[45]
        if reading != previous:
            changes.append({"birth": age, "knot": law, "payer": event["held_pair"], **reading})
            previous = reading
    assert [row["birth"] for row in changes] == [59, 81, 86, 87, 102]
    return changes


def introductory_payer(roots, event):
    pair = tuple(event["held_pair"])
    assert pair == (6, 10) and tuple(event["knot"]) == (6, 10, 45)
    words = tuple("".join(bits) for bits in product("01", repeat=2))
    result = {}
    for sign in SIGNS:
        queries = obligations(sign)
        result[sign] = {arm: {word: sorted(inputs(roots[arm], queries[f"{arm}_Q_matching_44"] + archived.pins(pair, word)))
                              for word in words} for arm in ("D", "J")}
    assert [word for word in words if result["0110"]["D"][word]] == ["00"]
    assert [word for word in words if result["0110"]["J"][word]] == ["01"]
    return {"event": event, "payer_originals_by_sign": result}


def run():
    blob = (HERE / "result.json").read_bytes()
    scored = json.loads(blob)
    group = scored["histories"][STREAM]
    docs = {key: archived.archive(group[key]["path"], group[key]["revision"]) for key in ("physical", "payment", "stop")}
    assert all(ref == group[key] for key, (_, ref) in docs.items())
    tape, payment, stop = (docs[k][0] for k in ("physical", "payment", "stop"))
    chronology, births, _, _, _, _ = archived.read_inputs()
    source = roster_arms(chronology[0], births[:MARK])
    fresh = tuple(map(tuple, tape["births"]))
    prefix = fresh[:AGE - MARK - 1]
    pre = {label: laws + prefix for label, laws in source.items()}
    width = max(set().union(*pre["intact"])) + 1
    h_values = sorted(set().union(*pre["intact"]) - set().union(*source["intact"]))
    event = tape["accepted_events"][AGE - MARK - 1]
    law = tuple(event["knot"])
    assert event["birth"] == AGE and law == (3, 12, 45)
    after = {label: laws + (law,) for label, laws in pre.items()}
    layouts = load_paid(stop, payment, pre["intact"])
    states = opportunities(pre, h_values, layouts, width)
    for sign in SIGNS:
        available = [v for v, entry in states[45][sign].items() if entry["common_h_value"]]
        assert available == [sign[HOLDER_BIT]]
    return {"replay_receipt_sha256": sha256(blob).hexdigest(), "authorities": {key: pair[1] for key, pair in docs.items()},
            "ordered_paid_prebirth_opportunity_index": prefix_index(scored), "stream": STREAM, "prefix_age": AGE - 1,
            "literal_rosters_at_85": pre, "paid_rosters_at_85": layouts, "prebirth_signed_h_opportunities": states,
            "event": event, "source_axes": {"R": S, "Q": Q}, "h45_clock": holder_clock(source, tape["accepted_events"]),
            "source_payer_values_before_h45_introduction": introductory_payer(source, tape["accepted_events"][0]),
            "actual_target_explanation": actual_target(pre, after, law), "new_draws": 0}


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True, separators=(",", ":")))
