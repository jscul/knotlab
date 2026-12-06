"""Test all readings with one changed distinction on the sealed b46 and b58 stages."""

from itertools import product
import json

from replay import FULL_FLIP, ORIGINALS, ORIGINAL_MASK, R as TARGET, SIGNS, WORDS
from replay import ban, model, originals, pins, read_inputs, without


RESTORING_CUTS = ("K", "MK", "D", "J")
TRIPLE_WORDS = tuple("".join(word) for word in product("01", repeat=3))


def allowed_with(board, axes, words, assumptions=()):
    return [word for word in words if board.solve(assumptions=[*assumptions, *pins(axes, word)])]


def count_originals(roster, axes, signs):
    result = {word: sorted(originals(roster, pins(axes, word))[0]) for word in signs}
    a, b = signs
    assert {value ^ ORIGINAL_MASK for value in result[a]} == set(result[b])
    return result


def source_dispositions(at46, axes, missing, indices):
    return {label: count_originals(without(at46, deleted), axes, missing)
            for label, deleted in indices.items()}


def census(at45, at46, target_cuts, indices):
    rows = []
    held = set().union(*at46)
    with model(at45) as earlier, model(at46) as later:
        for x in sorted(held - {3, 4, 25}):
            axes = (3, 4, x, 25)
            before = allowed_with(earlier, axes, WORDS)
            after = allowed_with(later, axes, WORDS)
            assert set(after) <= set(before)
            row = {"x": x, "axes": axes, "original": x in ORIGINALS, "before_words": before, "after_words": after}
            rows.append(row)
            if len(after) != 14:
                continue
            missing = sorted(set(WORDS) - set(after))
            assert missing[0].translate(FULL_FLIP) == missing[1]
            assert all(len({word[:i] + word[i + 1:] for word in after}) == 8 for i in range(4))
            row.update(missing=missing, formed_at_46=len(before) == 16)
            residual = {}
            for name, roster in target_cuts.items():
                with model(roster, ban(axes, missing)) as restricted:
                    residual[name] = allowed_with(restricted, TARGET, SIGNS)
            row["T_words_after_reimposing_S"] = residual
            row["blocks_all_T_returns"] = not any(residual.values())
            if row["blocks_all_T_returns"]:
                row["formation_controls_originals"] = source_dispositions(at46, axes, missing, indices)
                raw = row["formation_controls_originals"]
                row["raw_b46_founder_eligible"] = (row["original"] and row["formed_at_46"]
                                                  and all(all(raw[name].values()) for name in ("K", "D", "founder_22")))
    return rows


def payer_operand_witness(at57, target_cuts, event):
    """Check the written knot's operands on lost and restored target signs."""
    assert event["held_pair"] == [6, 15] and event["third"] == 44
    coords = tuple(event["knot"])
    cases = {}
    for name, roster in {"intact_before_58": at57, **target_cuts}.items():
        with model(roster) as board:
            cases[name] = {word: allowed_with(board, coords, TRIPLE_WORDS, pins(TARGET, word)) for word in SIGNS}
    for word in SIGNS:
        bit = word[2]
        assert cases["intact_before_58"][word] == [bit * 3]
        for name in target_cuts:
            mixture = cases[name][word]
            assert mixture and all(state[0] != bit and state[2] == bit for state in mixture)
    return {"physical_event": event, "old_and_restored_operand_words": cases, "readout": (3, 4, 6, 25)}


def main():
    chronology, births, events, cuts, _, references = read_inputs()
    at45, at46, at57, at58 = (chronology[age] for age in (45, 46, 57, 58))
    founder = next(age for age, law in enumerate(births, 1) if 29 in law)
    assert founder == 22 and births[founder - 1] == (1, 27, 29) and events[45]["held_pair"] == [13, 29]
    checks = {"K": cuts["K"], "D": cuts["D"], "founder_22": (len(chronology[0]) + founder - 1,), "J20": cuts["J"]}
    target_cuts = {name: without(at58, cuts[name]) for name in RESTORING_CUTS}
    target_originals = {name: count_originals(roster, TARGET, SIGNS) for name, roster in target_cuts.items()}
    assert all(all(words.values()) for words in target_originals.values())
    rows = census(at45, at46, target_cuts, checks)
    winners = [row for row in rows if row.get("blocks_all_T_returns")]
    return {"references": references, "formation": events[45], "founder": events[founder - 1],
            "comparison_founder": events[19], "target": TARGET, "target_words": SIGNS,
            "b58_original_inputs": target_originals, "rows": rows, "tested": len(rows),
            "fourteen_word_readings": sum(len(row["after_words"]) == 14 for row in rows),
            "formed_at_46": sum(row.get("formed_at_46", False) for row in rows),
            "blockers": [row["x"] for row in winners],
            "raw_b46_founder_eligible": [row["x"] for row in winners if row["raw_b46_founder_eligible"]],
            "payer_operand": payer_operand_witness(at57, target_cuts, events[57]), "new_draws": 0}


if __name__ == "__main__":
    print(json.dumps(main(), sort_keys=True, separators=(",", ":")))
