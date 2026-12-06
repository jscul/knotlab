"""Exact signed tests for a closing knot using two separately grown parts."""

from itertools import product
from pathlib import Path
import sys

from pysat.solvers import Glucose4


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "research/WEIGHTED-PASSING-20261205-001/grading"))
from parts import FLIP, ORIGINALS, PAIR_WORDS, Tape, connected, isolated_replay, native_gate, read_words
from grown_census import cnf, pins, witness, word
from grown_controls import held_pairs, literal_payment, local_match
from grown_inputs import digest, require


ALL = tuple(f"{i:04b}" for i in range(16))


def complement(value):
    return value.translate(FLIP)


def selected_names(tape, ages):
    return frozenset(v for age in ages for v in tape.knots[age])


def split_scope(tape, ages, joined, measured, private_outputs):
    """Find the two observed names and their original shared interface."""
    names = tuple(selected_names(tape, side) for side in ages)
    grown = tuple(side - ORIGINALS for side in names)
    if len(set(joined)) != 2 or not set(joined) <= set(tape.closing):
        return None, "closer_does_not_join_two_old_parts"
    if tuple(joined) != tuple(v for v, side in zip(joined, grown, strict=True) if v in side):
        return None, "joining_distinction_is_absent_from_its_part"
    if grown[0] & grown[1] or set(ages[0]) & set(ages[1]):
        return None, "overlapping_forming_histories"
    if any(grown[0].intersection(k) and grown[1].intersection(k) for k in tape.before):
        return None, "earlier_joint_use"
    if set(joined) & set(measured):
        return None, "lost_word_pins_a_joining_distinction"
    third, = set(tape.closing) - set(joined)
    if private_outputs is None:
        from_each = tuple(tuple(v for v in measured if v in side) for side in grown)
        if not all(len(side) == 1 for side in from_each):
            return None, "need_a_private_measured_grown_name_from_each_part"
        private_outputs = tuple(side[0] for side in from_each)
    reads = tuple(private_outputs)
    if third in reads or not set(reads) <= set(measured) or any(v not in (side - other) for v, (side, other) in zip(reads, (names, names[::-1]), strict=True)):
        return None, "measured_distributions_are_not_private_to_the_two_parts"
    rest = set(measured) - set(reads)
    if len(rest) != 2 or not rest <= ORIGINALS:
        return None, "the_two_other_measured_names_must_be_original"
    shared = names[0] & names[1] & ORIGINALS
    fixed = tuple(sorted(shared | rest | {third}))
    private_originals = tuple((side - other) & ORIGINALS for side, other in (names, names[::-1]))
    return {"names": names, "grown": grown, "words_on": reads, "other_closing_name": third,
            "shared_originals": tuple(sorted(shared)), "fixed": fixed, "private_originals": private_originals}, None


def possible(board, units, axes, words):
    return tuple(w for w in words if board.solve(assumptions=units + pins(axes, w)))


def pinned_backgrounds(stage, axes, value, background, width):
    """Enumerate each actual before witness background once, quantifying private names."""
    units = pins(axes, value)
    with Glucose4(bootstrap_with=cnf(stage)) as board:
        while board.solve(assumptions=units):
            actual = witness(board, width)
            fixed_word = word(actual, background)
            yield fixed_word, actual
            board.add_clause([-lit for lit in pins(background, fixed_word)])


def allowed_operand(stage, fixed, signature, output, width):
    units = pins(fixed, signature)
    values = {}
    with Glucose4(bootstrap_with=cnf(stage)) as board:
        for bit in "01":
            if board.solve(assumptions=units + pins((output,), bit)):
                values[bit] = hex(witness(board, width))
    return values


def signed_state(board, units, width):
    if not board.solve(assumptions=units):
        return None
    state = witness(board, width)
    return hex(state), hex(state ^ ((1 << width) - 1))


def attribute(tape, ages, joined, axes, loss, scope, fixed_word, required_cuts):
    """Prove each lower release on its own isolated part and on the same full reading."""
    fixed, reads = scope["fixed"], scope["words_on"]
    third = scope["other_closing_name"]
    third_value = fixed_word[fixed.index(third)]
    released = complement(third_value)
    own_values = tuple(loss[0][axes.index(r)] for r in reads)
    own_pins = tuple((fixed + (r,), fixed_word + bit) for r, bit in zip(reads, own_values, strict=True))
    part_laws = tuple(tuple(tape.knots[i] for i in side) for side in ages)
    intact = tuple(allowed_operand(tape.base + side, names, value, a, tape.width)
                   for side, (names, value), a in zip(part_laws, own_pins, joined, strict=True))
    if any(tuple(observed) != (third_value,) for observed in intact):
        return {"passes": False, "at": "intact_isolated_operand_is_not_forced", "isolated": intact}

    found, rejected = ([], []), []
    for role, side in enumerate(scope["names"]):
        own_originals = scope["private_originals"][role]
        for index, lower in enumerate(tape.base):
            if required_cuts is not None and index != required_cuts[role] or not own_originals.intersection(lower):
                continue
            cut = tape.base[:index] + tape.base[index + 1:]
            dispositions = tuple(allowed_operand(cut + writes, names, value, a, tape.width)
                                 for writes, (names, value), a in zip(part_laws, own_pins, joined, strict=True))
            if released not in dispositions[role] or tuple(dispositions[1 - role]) != (third_value,):
                rejected.append({"side": role, "index": index, "knot": lower, "at": "own_release_or_cross_control", "isolated": dispositions})
                continue
            common = pins(fixed, fixed_word) + pins(axes, loss[0])
            with Glucose4(bootstrap_with=cnf(cut + tape.knots[1:])) as board:
                states = signed_state(board, common + pins((joined[role], joined[1-role]), released + third_value), tape.width)
                if states is None:
                    rejected.append({"side": role, "index": index, "knot": lower, "at": "no_same_background_joint_return"})
                    continue
                require(not board.solve(assumptions=common + pins((joined[role],), third_value)), "A return bypassed the released own-side operand")
            require(word(int(states[0], 16), lower) in ("000", "111"), "A return satisfies the supposed necessary lower knot")
            found[role].append({"lower_index": index, "lower_knot": lower, "joint_returns": dict(zip(loss, states, strict=True)),
                                "own_operand_was_released_and_other_remained_forced": dispositions,
                                "all_lower_names_used_in_own_growth": set(lower) <= side,
                                "real_lower_arm": literal_payment(tape.base, tape.events, lower_index=index)})
    return {"passes": bool(found[0] and found[1]), "cut_matches": found, "intact_isolated_own_forcing": intact, "refused_lower_roles": rejected}


def matched_controls(tape, axes, first, second, fixed):
    cuts = tuple(c["lower_index"] for c in (first, second))
    prefixes = {"intact": tape.before,
                **{f"omit_{i}": tape.before[:i] + tape.before[i + 1:] for i in cuts}}
    forbidden = set(tape.closing) | set(axes) | set(fixed) | set(first["lower_knot"]) | set(second["lower_knot"])
    common = set.intersection(*(set(held_pairs(p)) for p in prefixes.values()))
    anchors = sorted(p for p in common if set(p) <= ORIGINALS and not set(p) & forbidden)
    tables = {role: (read_words(stage, axes), read_words(stage + (tape.closing,), axes)) for role, stage in prefixes.items()}
    tries = []
    for anchor in anchors:
        # The inherited preparation provides its exact payer, native gate and
        # projection lift. Limiting its anchor list enforces one shared choice.
        row = {role: local_match(stage, tape.events[-1], ORIGINALS - set(anchor)) for role, stage in prefixes.items()}
        tries.append({"anchor": anchor, "arms": row})
        if not all(control["passes"] for control in row.values()):
            continue
        for role, control in row.items():
            before, after = tables[role]
            require(read_words(control["true_stage"], axes) == after and read_words(control["neutral_stage"], axes) == before,
                    "A private comparison changes the reference's real projected words")
        return {"passes": True, "first_common_anchor": anchor, "references": tables, "attempts": tries}
    return {"passes": False, "attempts": tries, "references": tables}


def compare(base, events, *, parts, joined, axes, private_outputs=None, raw_tables=None, background_limit=None, required_cuts=None):
    """Check the bounded two-original, two-developed-name joint reading and each lower role."""
    axes = tuple(axes)
    tape = Tape(base, events)
    scope, why = split_scope(tape, parts, joined, axes, private_outputs)
    result = {"passes": False, "axes": axes, "joined": joined, "part_births": parts, "actual_offer": tape.events[-1],
              "stage_sha256": digest(tape.stage)}
    if scope is None:
        return result | {"at": why}
    before, after = raw_tables if raw_tables else (read_words(tape.before, axes), read_words(tape.stage, axes))
    losses = tuple(sorted(set(before) - set(after)))
    signed_pairs = tuple((w, complement(w)) for w in losses if w[0] == "0" and complement(w) in losses)
    result.update(before=before, after=after, all_new_missing_words=losses, table_sizes=(len(before), len(after)),
                  exact_16_to_14=len(before) == 16 and len(after) == 14)
    if not signed_pairs or any(len({w[:i] + w[i+1:] for w in after}) != 8 for i in range(4)):
        return result | {"at": "no_new_signed_loss_in_a_properly_open_four_name_reading"}
    gate = native_gate(tape.stage)
    if not gate["passes"]:
        return result | {"at": "physical_whole_stage_rejected", "gate": gate}
    gates = tape.before_law_is_faithful()
    separate = tuple(isolated_replay(tape, side) for side in parts)
    result.update(physical_gate=gates, independent_replays=separate)
    if any(not r["passes"] or not connected(tape, side, output) for r, side, output in zip(separate, parts, joined, strict=True)):
        return result | {"at": "part_cannot_replay_with_its_actual_payers"}
    fixed, reads = scope["fixed"], scope["words_on"]
    result.update(fixed_names=fixed, own_measured_names=reads, shared_originals=scope["shared_originals"], backgrounds=[])
    named = ((loss, background, state) for loss in signed_pairs for background, state in
             pinned_backgrounds(tape.before, axes, loss[0], fixed, tape.width))
    with Glucose4(bootstrap_with=cnf(tape.before)) as earlier, Glucose4(bootstrap_with=cnf(tape.stage)) as later:
        for rank, (loss, background, state) in enumerate(named, 1):
            if background_limit is not None and rank > background_limit:
                return result | {"at": "background_budget", "unresolved": True, "completed_backgrounds": rank - 1}
            fixed_units = pins(fixed, background)
            pre = possible(earlier, fixed_units, reads, PAIR_WORDS)
            post = possible(later, fixed_units, reads, PAIR_WORDS)
            record = {"loss": loss, "fixed_word": background, "complement_fixed_word": complement(background), "preclose_lost_word_witness": hex(state),
                      "before_output_pairs": pre, "after_output_pairs": post}
            result["backgrounds"].append(record)
            lost_pair = word(state, reads)
            if pre != PAIR_WORDS or post != tuple(w for w in PAIR_WORDS if w != lost_pair):
                record["at"] = "no_exact_same_background_product_change"
                continue
            attribution = attribute(tape, parts, joined, axes, loss, scope, background, required_cuts)
            record["lower_attribution"] = attribution
            if not attribution["passes"]:
                continue
            for first, second in product(*attribution["cut_matches"]):
                if first["lower_index"] == second["lower_index"] or not all(c["real_lower_arm"]["passes"] for c in (first, second)):
                    continue
                match = matched_controls(tape, axes, first, second, fixed)
                record.setdefault("matched_controls", []).append({"lower_indices": (first["lower_index"], second["lower_index"]), "close": match})
                if match["passes"]:
                    lower_axes = tuple(sorted(ORIGINALS))
                    originals = word(state, lower_axes)
                    full_input = pins(lower_axes, originals) + fixed_units
                    record["fixed_complete_original_sensitivity"] = {
                        "original_word": originals,
                        "before": possible(earlier, full_input, reads, PAIR_WORDS),
                        "after": possible(later, full_input, reads, PAIR_WORDS),
                        "cut_cannot_restore_on_this_input": True,
                        "restoring_original_words": [word(int(cut["joint_returns"][loss[0]], 16), lower_axes) for cut in (first, second)],
                    }
                    return result | {"passes": True, "at": "complete", "selected_lower_indices": (first["lower_index"], second["lower_index"]), "signed_lost_words": loss}
    return result | {"at": "no_complete_same_background_paid_attribution"}
