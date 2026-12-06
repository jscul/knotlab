"""Signed attribution and all-real-preserving paid checks for a top close."""

from top_physical import (ALL_ORIGINAL_BITS, ORIGINALS, exact_table, fixed_pair_example, held_pairs, masked_units,
                          matched_lower, orientation_word, read_map, replay_matched, run, sample, stage_of, traced_parts)
from physical import pins


def value(name, bit):
    return (name + 1) * (1 if bit else -1)


def move_labels(event, mapping):
    return event | {"knot": tuple(sorted(mapping[v] for v in event["knot"])),
                    "held_pair": tuple(sorted(mapping[v] for v in event["held_pair"])), "third": mapping[event["third"]]}


def isolated_source(base, part):
    mapping = dict(zip(ORIGINALS, ORIGINALS, strict=True))
    events = []
    for event in part["history"]:
        if event["fresh"]:
            mapping[event["third"]] = len(mapping)
        events.append(move_labels(event, mapping))
    axes = tuple(mapping[v] for v in part["axes"])
    history = run(base, events)
    if not history["passes"]:
        return history
    after = history["stage"]
    pre, post = exact_table(after[:-1], axes), exact_table(after, axes)
    source = part["source"]
    return {"passes": tuple(pre) == source.before and tuple(post) == source.after, "event_names": mapping,
            "axes": axes, "before": pre, "after": post, "paid": history}


def source_reimposition(stage, units, anchored, source):
    before = sample(stage, units)
    clauses = tuple([-literal for literal in pins(source["axes"], orientation_word(source["source"], s))] for s in (1, 0))
    bypass = sample(stage, units, clauses)
    anchored_bypass = sample(stage, anchored, clauses)
    return {"restore": before, "excluded_by_reimposing_only_source_loss": bool(before) and bypass is None,
            "bypass": bypass, "anchored_bypass": anchored_bypass,
            "source_axes": source["axes"], "source_losses": tuple(orientation_word(source["source"], s) for s in (1, 0)),
            "reimposed_clauses": clauses}


def literal_semantics(frame, pair, events, meta, table, cuts):
    base = frame.base
    axes, wanted = table["axes"], table["wanted"]
    before, after = stage_of(base, events[:-1]), stage_of(base, events)
    pre_table, post_table = exact_table(before, axes), exact_table(after, axes)
    if (tuple(pre_table), tuple(post_table)) != (table["before"], table["after"]):
        raise ValueError("The literal top failed the exact original-input prediction")
    outputs, third = meta["outputs"], meta["third_participant"]
    sources = traced_parts(pair, events, meta)
    sponsor = meta["sponsor"]
    sponsor_feeds = meta["source_steps"][sponsor][0][0] if sponsor is not None else ()
    signed = []
    for sign, word in zip((1, 0), wanted, strict=True):
        units = pins(axes, word)
        anchored = units + [value(third, sign)]
        before_full = sample(before, anchored + [value(o, sign) for o in outputs])
        if before_full is None:
            raise ValueError("The purported signed loss did not occur at its actual normalized third value")
        original = int(before_full, 16) & ALL_ORIGINAL_BITS
        originals = masked_units(original)
        row = {"word": word, "sign": sign, "before_complete_state": before_full, "complete_original": hex(original),
               "intact_after": sample(after, units), "earlier_close_cuts": [], "lower_cuts": [],
               "supporting_original_count": frame.book().mask(tuple(zip(axes, map(int, word), strict=True))).bit_count(),
               "fixed_original_sibling_count": 0, "measured_grown_names": (),
               "other_fixed_original_four_to_three": fixed_pair_example(base, before, after, pair, outputs, third, sign, sponsor_feeds)}
        for side, info in enumerate(sources):
            erased = stage_of(base, events, omitted=info["close"])
            cross = [value(outputs[side], 1 - sign), value(outputs[1 - side], sign)]
            restored = sample(erased, anchored + originals + cross)
            route = source_reimposition(erased, units, anchored, info)
            row["earlier_close_cuts"].append({"side": side, "birth": info["close"], "same_original_restore": restored,
                                             "same_original": hex(original), "other_output_and_third_kept": bool(restored),
                                             "source_only": route})
        for i, index in enumerate(cuts):
            side, slot = divmod(i, 2)
            info = sources[side]
            erased = stage_of(base, events, lower=index)
            selected = (pair.left, pair.right)[side].feeds[slot]
            own_cross = [value(info["operands"][slot], sign), value(info["operands"][slot ^ 1], 1 - sign)]
            output_cross = [value(outputs[side], 1 - sign), value(outputs[1 - side], sign)]
            restored = sample(erased, anchored + own_cross + output_cross + [value(selected.hidden, 1 - sign)])
            route = source_reimposition(erased, units, anchored, info)
            row["lower_cuts"].append({"side": side, "own_part": slot, "lower_index": index, "law": base[index],
                                      "own_hidden_original": selected.hidden, "physical_operand": info["operands"][slot],
                                      "restored": restored, "complete_original": hex(int(restored, 16) & ALL_ORIGINAL_BITS) if restored else None,
                                      "other_source_remains_forced": sample(erased, anchored + [value(outputs[1 - side], 1 - sign)]) is None,
                                      "source_only": route})
        signed.append(row)
    crossed = all(row["intact_after"] is None and all(c["same_original_restore"] for c in row["earlier_close_cuts"])
                  and all(c["restored"] for c in row["lower_cuts"]) for row in signed)
    return {"passes": crossed, "literal_before": pre_table, "literal_after": post_table, "signed": signed,
            "source_only_both_signs": crossed and all(c["source_only"]["excluded_by_reimposing_only_source_loss"]
                                                      for r in signed for c in (*r["earlier_close_cuts"], *r["lower_cuts"])),
            "fixed_original_four_to_three_both_signs": all(r["other_fixed_original_four_to_three"]["passes"] for r in signed),
            "fixed_original_measured_siblings_both_signs": False}


def native_replays(base, events, meta, cuts):
    contexts = {"intact": (base, None)}
    contexts.update((f"lower_{i}", (base[:i] + base[i + 1:], None)) for i in cuts)
    contexts.update((f"close_{i}", (base, i)) for i in meta["source_closes"])
    results = {}
    for role, (lower, cut) in contexts.items():
        results[role] = run(lower, events, omit=cut)
        if not results[role]["passes"]:
            return {"passes": False, "first_failure_role": role, "contexts": results}
    return {"passes": True, "contexts": results}


def compare_same_tables(receipt, before, after, axes):
    if not receipt["passes"]:
        return False
    return (tuple(exact_table(before, axes)), tuple(exact_table(after, axes))) == (
        receipt["arms"]["neutral"]["real_relation"], receipt["arms"]["true"]["real_relation"])


def paid_controls(base, pair, events, meta, table, cuts, literal):
    outer = table["axes"]
    forbidden = set(outer + pair.left.operands + pair.right.operands + (meta["third_participant"],))
    actual_full = stage_of(base, events)
    older = {}
    for index in cuts:
        receipt = matched_lower(base, index, events, forbidden | set(base[index]), outer)
        receipt["real_tables_match"] = compare_same_tables(receipt, stage_of(base, events, lower=index), actual_full, outer)
        older[f"lower_{index}"] = receipt
        if not receipt["real_tables_match"]:
            return {"passes": False, "first_failure": f"lower_{index}", "earlier_matched": older}
    for age in meta["source_closes"]:
        event = events[age - 1]
        receipt = replay_matched(stage_of(base, events[:age - 1]), event, events[age:], forbidden, matched_axes=outer)
        receipt["real_tables_match"] = compare_same_tables(receipt, stage_of(base, events, omitted=age), actual_full, outer)
        older[f"close_{age}"] = receipt
        if not receipt["real_tables_match"]:
            return {"passes": False, "first_failure": f"close_{age}", "earlier_matched": older}
    matched_top = {}
    for role, context in literal["contexts"].items():
        after = context["stage"]
        receipt = replay_matched(after[:-1], events[-1], (), forbidden, matched_axes=outer)
        receipt["real_tables_match"] = compare_same_tables(receipt, after[:-1], after, outer)
        matched_top[role] = receipt
        if not receipt["real_tables_match"]:
            return {"passes": False, "first_failure": f"top_{role}", "earlier_matched": older, "top_matched": matched_top}
    return {"passes": True, "earlier_matched": older, "top_matched": matched_top}


def nested_top(pair, events, meta, table, earlier):
    """Optional top true/fresh fork inside each already matched earlier arm."""
    results = {}
    outer = table["axes"]
    forbidden = set(outer + pair.left.operands + pair.right.operands + (meta["third_participant"],))
    for role, receipt in earlier.items():
        pivot = receipt["preparation"]["private"][0]
        lookup = {name: read_map((name,), pivot, 2)[0] for name in events[-1]["knot"]}
        mapped_top = move_labels(events[-1], lookup)
        physical_axes = receipt["physical_axes"]
        for kind, prior in receipt["arms"].items():
            roster = prior["stage"]
            check = replay_matched(roster[:-1], mapped_top, (), forbidden, matched_axes=physical_axes)
            check["real_tables_match"] = compare_same_tables(check, roster[:-1], roster, physical_axes)
            results[f"{role}_{kind}"] = check
    return results
