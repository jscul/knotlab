"""Index paid prebirth opportunities and certify the fixed-payer necessary condition."""

from collections import Counter
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
from subprocess import check_output

from source_fixture import MARK, ORIGINAL_MASK, ROOT, S, SIGNS, archived, bits, current, fixed, inputs, model, original_pins, pins, rosters
from track import FLIP, STUDY, source_queries


HERE = Path(__file__).resolve().parent
REQUIRED = ("shared_65_fixed_h_44_opposite_46", "return_58_fixed_h_in_omission", "D_Q_with_44_46_h", "J_Q_with_44_46_h")


def read_index(result, source):
    counts, entries, required = Counter(), [], []
    for group in result["histories"]:
        ref = group["physical"]
        tape, raw_ref = archived.archive(ref["path"], ref["revision"])
        assert ref == raw_ref
        suffix = tuple(map(tuple, tape["births"]))
        for row in group["track"]["prefixes"][1:]:
            if not row["before_paid_open"]:
                continue
            pre = source["stage"] + suffix[:row["birth"] - MARK - 1]
            for panel in row["panels"]:
                if len(panel["before"]) != 16:
                    continue
                h = panel["h"]
                signed = row["source_h_before"][str(h)]["by_sign_by_h"]
                used = 0
                for value, cohort in signed["1110"].items():
                    if not all(cohort[key] for key in REQUIRED):
                        continue
                    used += 1
                    target = "1110"[:panel["slot"]] + value + "1110"[panel["slot"] + 1:]
                    signs = target, target.translate(FLIP)
                    address = {"group": group["group"], "before_birth": row["birth"], "h": h, "slot": panel["slot"],
                               "axes": panel["axes"], "actual_knot": row["law"], "actual_payer": row["payer"],
                               "complementary_target_words": signs, "source_h_for_1110": value, "compatible_counts": cohort}
                    counts["compatible_complementary_orientations"] += 1
                    if h not in row["payer"]:
                        address["fixed_pair_necessary_filter"] = "holder_was_the_drawn_third"
                    else:
                        mate, = set(row["payer"]) - {h}
                        opposite = value.translate(FLIP)
                        refusals = [inputs(pre, pins(panel["axes"], word) + pins((mate,), v))
                                    for word, v in zip(signs, (opposite, value), strict=True)]
                        assert {u ^ ORIGINAL_MASK for u in refusals[0]} == set(refusals[1])
                        address["fixed_pair_necessary_filter"] = "held_names_forced_equal" if not refusals[0] else "held_names_can_disagree"
                        address["payer_member_other_than_h"] = mate
                        address["words_with_mixed_payer"] = {word: {"count": len(restored),
                                                                   "one_complete_state": None if not restored else hex(next(iter(restored.values())))}
                                                            for word, restored in zip(signs, refusals, strict=True)}
                        if not refusals[0]:
                            required.append(address)
                    counts[address["fixed_pair_necessary_filter"]] += 1
                    entries.append(address)
                counts["complete_compatible_panels"] += bool(used)
    return counts, entries, required


def shift(names, layout):
    return tuple(x + sum(delta for at, delta in layout["shifts"] if x >= at) for x in names)


def extension(layout, model, width):
    actual = tuple(range(width))
    shifted = sum(((model >> i) & 1) << v for i, v in zip(actual, shift(actual, layout), strict=True))
    shifted |= sum((((model >> u) & 1) ^ bit) << v for v, u, bit in layout["private_bits"])
    assert bits(shifted, shift(actual, layout)) == bits(model, actual)
    assert all(bits(shifted, law) not in ("000", "111") for law in layout["roster"])
    return hex(shifted)


def locked_reader(code):
    rel = Path("experiments") / STUDY / f"{STUDY}-E001_free/reading.py"
    file = ROOT / rel
    assert file.read_bytes() == check_output(["git", "show", f"{code}:{rel}"], cwd=ROOT)
    spec = spec_from_file_location("_b389_sealed_nearest_paid", file)
    reader = module_from_spec(spec)
    spec.loader.exec_module(reader)
    return reader


def paid_layouts(origin, report, pre, age):
    layouts = {name: {key: form[key] for key in ("roster", "shifts", "private_bits")} for name, form in origin["paid"].items()}
    assert len(layouts) == 14
    for name, layout in layouts.items():
        assert archived.canonical_hash(layout["roster"]) == report["initial_paid_stage_sha256"][name]
    for step in report["retained_steps"]:
        if step["birth"] == age:
            break
        for name, layout in layouts.items():
            check = step["arms"][name]
            assert check["passes"] and check["drawn_used"] and check["before_sha256"] == archived.canonical_hash(layout["roster"])
            pair = shift(step["payer"], layout)
            law = tuple(check["mapped_knot"])
            assert law == shift(step["knot"], layout) and pair == tuple(check["required_payer"])
            assert any(set(pair) < set(old) for old in layout["roster"])
            layout["roster"] += (law,)
            assert check["gate"]["ordered_stage_sha256"] == archived.canonical_hash(layout["roster"])
    for name, layout in layouts.items():
        real = archived.without(pre, origin["cuts"][name])
        private = {q[0] for q in layout["private_bits"]}
        assert sorted(law for law in layout["roster"] if private.isdisjoint(law)) == sorted(shift(law, layout) for law in real)
    return layouts


def signed_prebirth(arms, layouts, entry):
    output = {}
    h = entry["h"]
    width = max(map(max, arms["intact"])) + 1
    for source, word in zip(("1110", "0001"), entry["complementary_target_words"], strict=True):
        queries = source_queries(source)
        held = pins((h,), word[entry["slot"]])
        row = {}
        for role, prior, after, null, true in (("omit_65", "return_65", "mate_65", "fresh_null_65", "fresh_true_65"),
                                               ("omit_58", "return_58", "mate_58_holds_46", "fresh_null", "fresh_true")):
            values = inputs(arms[role], held + queries[prior])
            paired = {}
            with model(arms["intact"]) as solver:
                for u, earlier in values.items():
                    mate = current(solver, original_pins(u) + held + queries[after])
                    if mate is not None:
                        assert bits(earlier, entry["axes"]) == word
                        paired[u] = (earlier, mate)
            assert paired
            u, (state, mate) = min(paired.items())
            row[role] = {"shared_originals": sorted(paired), "example": {"original": hex(u), "real_cut": hex(state), "real_intact": hex(mate),
                                                                        "paid_null": extension(layouts[null], state, width),
                                                                        "paid_true": extension(layouts[true], mate, width)}}
        for role in ("D", "J"):
            matched = inputs(arms[role], held + queries[f"{role}_match"])
            u, state = min(matched.items())
            row[role] = {"originals": sorted(matched), "example": {"original": hex(u), "real": hex(state),
                                                                  "paid": extension(layouts[f"omit_{role}"], state, width)}}
        pins_target = pins(entry["axes"], word)
        before_input = inputs(arms["intact"], pins_target)
        actual_after = inputs(arms["intact"] + (tuple(entry["actual_knot"]),), pins_target)
        assert actual_after
        row["intact_target_on_actual_write"] = {"originals_before": len(before_input), "originals_after": len(actual_after),
                                                "concrete_surviving_state": hex(next(iter(actual_after.values())))}
        output[word] = row
    return output


def run():
    payload = (HERE / "result.json").read_bytes()
    result = json.loads(payload)
    source = fixed()
    totals, index, possible = read_index(result, source)
    assert totals["complete_compatible_panels"] == 48 and totals["compatible_complementary_orientations"] == 62
    assert [(x["group"], x["before_birth"], x["h"], x["slot"]) for x in possible] == [(7, 77, 51, 1), (7, 99, 58, 3)]
    cases = []
    origin = None
    for item in (index[0], *possible):
        record = result["histories"][item["group"]]
        reports = {key: archived.archive(record[key]["path"], record[key]["revision"])[0] for key in ("physical", "paid_readings", "stop")}
        if origin is None:
            origin = locked_reader(reports["stop"]["code_seal"])._fixed_origin()
            assert origin["stage"] == source["stage"]
        suffix = tuple(map(tuple, reports["physical"]["births"][:item["before_birth"] - MARK - 1]))
        arms = {key: laws + suffix for key, laws in rosters(source).items()}
        payments = paid_layouts(origin, reports["paid_readings"], arms["intact"], item["before_birth"])
        cases.append({"opportunity": item, "actual_prefix_sha256": archived.canonical_hash(arms["intact"]), "literal_prebirth_rosters": arms,
                      "paid_prebirth_rosters": payments, "signed_prebirth": signed_prebirth(arms, payments, item)})
    return {"opportunity_receipt_sha256": sha256(payload).hexdigest(), "totals": dict(totals), "ordered_prebirth_orientations": index,
            "explicit_paid_prefixes": cases, "new_draws": 0}


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True, separators=(",", ":")))
