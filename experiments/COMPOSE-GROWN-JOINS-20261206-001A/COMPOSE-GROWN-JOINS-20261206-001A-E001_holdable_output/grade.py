"""Grade the complete measured panel, held sign and its paid lower causes."""

from itertools import product

from pay import final_controls, isolated, replay, steps_for
from population import require
from sectors import literals


ORIGINAL_MASK = (1 << 27)-1


def complement(word):
    return word.translate(str.maketrans("01", "10"))


def bits(value, names):
    return "".join(str((value >> n) & 1) for n in names)


def satisfying(state, stage):
    return all(0 < sum((state >> n) & 1 for n in law) < 3 for law in stage)


def complete_table(book, names, roots):
    """The upper four-law projection is a pointwise function of the originals."""
    has = (book.all ^ book.mask(tuple((v, 1) for v in roots)),
           book.all ^ book.mask(tuple((v, 0) for v in roots)))
    before, after = [], []
    for value in product((0, 1), repeat=len(names)):
        assigned = book.mask(literals(names, value))
        if not assigned:
            continue
        sector = "".join(map(str, value))
        before.extend((sector+"0", sector+"1"))
        for output in (0, 1):
            if assigned & has[output]:
                after.append(sector + str(output))
    present = set(after)
    losses = tuple(sorted(set(before)-present))
    projection_counts = tuple(len({w[:i]+w[i+1:] for w in present}) for i in range(len(names)+1))
    expected = 1 << len(names)
    return {"before": before, "after": after, "before_size": len(before), "after_size": len(after), "losses": losses,
            "proper_projection_counts": projection_counts, "full_proper_projections": all(n == expected for n in projection_counts)}


def sides(spec):
    names = spec["roots"]
    measured = spec["measured"]
    first, = set(names[:2])-{measured[0]}
    second, = set(names[2:])-{measured[1]}
    return (measured[0], first), (measured[1], second)


def causal_cuts(frame, spec, first, second):
    public = spec["public_names"]
    fixed = literals(public, spec["public_values"])
    pairs = sides(spec)
    receipts = []
    for side, index in enumerate((first, second)):
        own_read, own_hidden = pairs[side]
        cross_read, cross_hidden = pairs[1-side]
        local = frame.support(fixed+((own_read, 1), (own_hidden, 0)), index)
        counterpart = frame.support(fixed+((cross_read, 1), (cross_hidden, 0)), index)
        other_has_witness = frame.support(fixed+((cross_read, 1), (cross_hidden, 1)), index)
        full = frame.support(fixed+((own_read, 1), (own_hidden, 0), (cross_read, 1), (cross_hidden, 1)), index)
        receipts.append({"side": side, "lower_index": index, "knot": frame.base[index], "isolated_own_hidden_release": local,
                         "crossed_hidden_reversal": counterpart, "crossed_hidden_retained": other_has_witness,
                         "joint_original_restoration": full,
                         "passes": bool(local["count"] and not counterpart["count"] and other_has_witness["count"] and full["count"])})
    return receipts


def original_state(original, upper):
    return int(original, 16) | sum(b << n for n, b in zip(range(27, 30), upper, strict=True))


def carry(state, mapping, lifts):
    placed = sum(((state >> n) & 1) << m for n, m in enumerate(mapping))
    for private, real in lifts:
        placed |= (1-((placed >> real) & 1)) << private
    return placed


def controlled_witnesses(raw, matched, public_axes):
    reports = {"upper": {}, "lower": []}
    for role, model in raw.items():
        states = matched["upper"][role]
        prefix = raw[role]["real_before_stage"]
        steps = tuple(tuple(row["knot"]) for row in states["steps"])
        scratch = prefix + steps[:2]
        orders = (scratch + (steps[3],), scratch + (steps[2],))
        lift = tuple((p, v) for p, v, _ in states["all_real_projection_lift"])
        values = []
        for real, physical in zip((model["before_missing"], model["after_allowed"]), orders, strict=True):
            new = carry(real, range(30), lift)
            require(satisfying(new, physical), "A native output witness lacks its matched closing lift")
            values.append({"real": hex(real), "matched": hex(new), "word": bits(real, public_axes)})
        reports["upper"][role] = values
    for controls in matched["lower"]:
        cut = controls["lower_index"]
        mapping = controls["real_to_physical"]
        lifts = controls["all_real_projection_lift"]
        actual = raw["intact"]["after_allowed"]
        restored = raw[f"lower_{cut}"]["after_allowed"]
        pair = []
        for real, stage in ((actual, controls["true_stage"]), (restored, controls["fresh_stage"])):
            placed = carry(real, mapping, lifts)
            require(satisfying(placed, stage), "A lower true or fresh state has no exact lift")
            pair.append({"real": hex(real), "matched": hex(placed), "word": bits(real, public_axes)})
        reports["lower"].append({"index": cut, "true_and_fresh": pair})
    return reports


def grade(frame, spec, cut_choices):
    roots = tuple(spec["roots"])
    public, measured = tuple(spec["public_names"]), tuple(spec["measured"])
    word_for = "".join(map(str, spec["public_values"]))+"110"
    public_axes = public + measured + (29,)
    require(len(set(roots)) == 4 and not set(roots) & set(public) and all(p in frame.held() for p in
            (tuple(sorted(roots[:2])), tuple(sorted(roots[2:])))), "The actual upper spell falls outside its declared family")
    whole = complete_table(frame.book(), public+measured, roots)
    candidate = {"spec": spec, "axes": public_axes, "observed_missing_word": word_for, "complete_word_table": whole}
    if not whole["full_proper_projections"] or word_for not in whole["losses"] or complement(word_for) not in whole["losses"]:
        return candidate | {"status": "not_a_proper_new_signed_loss"}
    old_pins = literals(public, spec["public_values"])
    own = [{"before_original_rest": frame.support(old_pins+((seen, 1), (hidden, 1))),
            "opposite_hidden": frame.support(old_pins+((seen, 1), (hidden, 0)))} for seen, hidden in sides(spec)]
    original = frame.support(old_pins+tuple((v, 1) for v in roots))
    if not original["count"] or any(not r["before_original_rest"]["count"] or r["opposite_hidden"]["count"] for r in own):
        return candidate | {"status": "the_two_isolated_own_signs_do_not_force_the_lost_value", "isolated_forces": own}
    moves = steps_for(*roots)
    final, physical = replay(frame.base, moves)
    isolated_proof = isolated(frame.base, moves)
    candidate.update(physical=physical, isolated_parts=isolated_proof, isolated_forces=own)
    if final is None or not all(isolated_proof[part]["passes"] for part in ("A", "B")):
        return candidate | {"status": "native_physical_or_isolated_refusal"}

    variants = []
    for first, second in cut_choices:
        if first == second:
            continue
        causes = causal_cuts(frame, spec, first, second)
        trial = {"lower_indices": (first, second), "causal_checks": causes}
        variants.append(trial)
        if not all(cut["passes"] for cut in causes):
            trial["status"] = "missing_isolated_or_crossed_release"
            continue
        raw = {"intact": {"before_missing": original_state(original["witness"], (0, 0, 0)),
                           "after_allowed": original_state(original["witness"], (0, 0, 1)), "real_before_stage": final[:-1]}}
        stages = {"intact": final}
        for n, omission in enumerate((first, second)):
            role = f"lower_{omission}"
            cut_stage, checked = replay(frame.roster(omission), moves)
            independent = isolated(frame.roster(omission), moves)
            trial[role] = {"real_payments": checked, "isolated": independent}
            if cut_stage is not None and all(independent[p]["passes"] for p in ("A", "B")):
                grown = (1, 0, 0) if n == 0 else (0, 1, 0)
                restored = original_state(causes[n]["joint_original_restoration"]["witness"], grown)
                raw[role] = {"before_missing": restored, "after_allowed": restored, "real_before_stage": cut_stage[:-1]}
                stages[role] = cut_stage
        if len(stages) != 3:
            trial["status"] = "a_lower_omission_cannot_pay"
            continue
        matched = final_controls(frame.base, (first, second), stages, public_axes, roots, moves)
        trial["private_comparisons"] = matched
        if not matched["passes"]:
            trial["status"] = "no_paid_matched_fresh_comparison"
            continue
        mate, incipient = raw["intact"]["after_allowed"], raw["intact"]["before_missing"]
        require(satisfying(mate, stages["intact"]) and satisfying(incipient, stages["intact"][:-1]) and
                bits(mate, public_axes) == word_for[:-1]+"1" and bits(incipient, public_axes) == word_for,
                "The intended return or fixed-input holding does not extend")
        real_witnesses = {}
        for arm, proof in raw.items():
            before, after = proof["before_missing"], proof["after_allowed"]
            bound = (1 << 30)-1
            require(satisfying(before, stages[arm][:-1]) and satisfying(after, stages[arm]) and satisfying(after ^ bound, stages[arm]),
                    "The concrete real signed ages differ from their arithmetic projections")
            real_witnesses[arm] = {"before_missing": hex(before), "after_allowed": hex(after), "complementary_after": hex(after ^ bound),
                                   "word_after": bits(after, public_axes), "complete_originals_first_sign": hex(after & ORIGINAL_MASK),
                                   "complete_originals_second_sign": hex((after ^ bound) & ORIGINAL_MASK)}
        trial.update(status="verified", actual_witnesses=real_witnesses, paid_witnesses=controlled_witnesses(raw, matched, public_axes))
        return candidate | {"status": "verified", "chosen_lower_indices": (first, second), "lower_trials": variants,
                            "same_sign_payer": (roots[0], 29), "same_sign_value": 1,
                            "same_sign_real_state": hex(mate), "same_sign_complement_real_state": hex(mate ^ ((1 << 30)-1)),
                            "source_close_omission_replays_same_original": hex(incipient & ORIGINAL_MASK),
                            "source_close_omission_reopens_missing_sign": hex(incipient)}
    return candidate | {"status": "no_two_distinct_paid_own_lower_causes", "lower_trials": variants}
