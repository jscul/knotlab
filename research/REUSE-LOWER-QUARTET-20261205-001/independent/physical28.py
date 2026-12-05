"""Reconstruct the saved parent and read native offer and static omission tables."""

from itertools import combinations, product
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PREVIOUS = ROOT / "research/TWO-HIDDEN-LOWER-20261205-001/independent"
sys.path.insert(0, str(PREVIOUS))
from visible_states import ExactGate, FLIP, Project, digest, enumerate_offers, git_bytes, held, mask, obeys, parent, read_at, require, word
from gate_receipts import complete, names, verify_parent_to_offer
sys.path.pop(0)


PARENT_SEAL = "999c58d8497ff585a3e684cc6b5a6d3df476c244"
PARENT_SHA = "3a9a9e643b6150e30f9b758bff29297fc577cb02854491dcbb7d7d13d6be7ee0"
PARENT_FAMILY = "TWO-HIDDEN-LOWER-20261205-001/TWO-HIDDEN-LOWER-20261205-001-E001_starting_knot"
PARENT_STAGE_SHA = "027a9a8e71d44a57c0e26f7c084f1b28bf2164a411db77eaaa9d8511f858b410"
Q = (5, 10, 15, 19)
OLD_LOST = ("0111", "1000")
BLOCK_OLD = tuple(tuple(-lit for lit in held(Q, bits)) for bits in OLD_LOST)
HOLDERS = (27, 28, 29, 30)
SOURCE = (15, 19, 27)
LOWER_INDEX = 29
LOWER = (6, 15, 19)
WORDS = tuple("".join(bits) for bits in product("01", repeat=4))
ORIGINAL_MASK = (1 << 27) - 1


def baseline():
    base, earlier, _ = parent()
    saved = read_at(PARENT_SEAL, f"artifacts/{PARENT_FAMILY}/result.json", PARENT_SHA)
    w = saved["witness"]
    require(saved["last_rank"] == w["rank"] == 148 and tuple(w["knot"]) == SOURCE
            and w["starting_index"] == LOWER_INDEX and base[LOWER_INDEX] == tuple(w["starting_knot"]) == LOWER,
            "The source no longer names the saved controlled use")
    births = tuple(map(tuple, saved["actual_births_at_stop"]))
    whole = base + births
    require(births == earlier + (SOURCE,) and len(whole) == len(set(whole)) == 59
            and names(whole) == list(range(31)) and digest(whole) == PARENT_STAGE_SHA,
            "The saved source or old distinction identities differ")
    return base, births, whole


def cuts(base, births):
    require(len(births) == 27 and births[-1] == SOURCE and base[LOWER_INDEX] == LOWER,
            "The kept laws have a different source or starting knot")
    return {"omit_source": (base + births[:-1], SOURCE),
            "omit_starting": (base[:LOWER_INDEX] + base[LOWER_INDEX + 1:] + births, LOWER)}


def offer_menu(base, births):
    holding_set = set(HOLDERS)
    old = enumerate_offers(base, births)
    eligible = [{**row, "full_old_rank": row["rank"]} for row in old if holding_set.intersection(row["knot"])]
    for i, row in enumerate(eligible, 1):
        row["rank"] = i
    require([r["knot"] for r in eligible] == sorted({r["knot"] for r in eligible}),
            "The allowed old offers repeat a knot or move it out of numeric order")
    return eligible


def readings():
    return tuple((h, slot, Q[:slot] + (h,) + Q[slot + 1:]) for h in HOLDERS for slot in range(len(Q)))


def canonical(allowed):
    return 0 < len(allowed) < len(WORDS) and all(len({w[:i] + w[i + 1:] for w in allowed}) == 8 for i in range(4))


def classification(pre, post):
    require(set(post) <= set(pre), "An added law cannot widen the same named projection")
    if list(pre) != list(WORDS):
        return "not_free_before"
    if list(post) == list(WORDS):
        return "still_free"
    return "new_canonical" if canonical(post) else "proper_projection_restricted"


def compatible_old_missing(slot, target):
    actual = target[:slot] + target[slot + 1:]
    results = [bits for bits in OLD_LOST if actual == bits[:slot] + bits[slot + 1:]]
    require(len(results) <= 1, "The retained three values do not identify one missing source word")
    return results[0] if results else None


def state_record(state, axes, target, roster):
    require(state is not None and state < 1 << 31 and obeys(state, tuple(map(mask, roster))) and word(state, axes) == target,
            "A witness has the wrong old distinctions or violates a retained literal law")
    return {"actual_state_hex": hex(state), "starting_input_hex": hex(state & ORIGINAL_MASK),
            "visible": target, "old_q": word(state, Q)}


def sponsor_list(roster, offer):
    return [{"pair": pair, "donors": tuple(k for k in roster if set(pair) <= set(k))}
            for pair in combinations(offer, 2) if any(set(pair) <= set(k) for k in roster)]


def signed_cuts(base, births, law, axes, slot, representative):
    result = {}
    for key, (roster, deleted) in cuts(base, births).items():
        augmented = roster + (law,)
        rows = {}
        with Project(augmented) as direct, Project(augmented, BLOCK_OLD) as reimposed:
            for value in (representative, representative.translate(FLIP)):
                exact = direct.obtain(axes, value)
                clause_bypass = reimposed.obtain(axes, value)
                old_missing = compatible_old_missing(slot, value)
                missing_mark = Q[slot]
                if old_missing is None:
                    literal_bypass = exact
                    via_q = None
                else:
                    literal_bypass = direct.obtain(axes, value, held((missing_mark,), old_missing[slot].translate(FLIP)))
                    via_q = direct.obtain(axes, value, held((missing_mark,), old_missing[slot]))
                require((clause_bypass is None) == (literal_bypass is None)
                        and (exact is not None) == (clause_bypass is not None or via_q is not None),
                        "The full old relation and the one unobserved original bit give different restoration answers")
                require(clause_bypass is None or word(clause_bypass, Q) not in OLD_LOST,
                        "A reimposed restoration uses a word that the exact older relation forbids")
                witnesses = {}
                for label, found in (("restored", exact), ("restored_via_old_q", via_q), ("without_the_old_q_word", clause_bypass)):
                    if found is not None:
                        require(not obeys(found, (mask(deleted),)), "A returned word does not depend on the literal single omission")
                        witnesses[label] = state_record(found, axes, value, augmented)
                rows[value] = {"compatible_missing_q": old_missing, "restores": exact is not None,
                               "restores_via_old_q": via_q is not None, "reimposition_bypass": clause_bypass is not None,
                               "witnesses": witnesses}
        tags = {(r["restores"], r["restores_via_old_q"], r["reimposition_bypass"]) for r in rows.values()}
        require(len(tags) == 1, "An unrestricted single cut changes under global complementation")
        restores, via_q, bypass = tags.pop()
        result[key] = {"erased_law": deleted, "native_payments_at_endpoint": sponsor_list(roster, law), "by_word": rows,
                       "restores": restores, "uses_missing_q": via_q, "reimposition_bypass": bypass,
                       "exclusive_old_q": restores and not bypass}
    return result


def signed_before_after(prior, after, before, after_stage, offer, axes, slot, representative):
    out = {}
    for lost in (representative, representative.translate(FLIP)):
        vanished = prior.obtain(axes, lost)
        sibling = lost[:slot] + lost[slot].translate(FLIP) + lost[slot + 1:]
        kept = after.obtain(axes, sibling)
        require(after.obtain(axes, lost) is None and vanished is not None
                and not obeys(vanished, (mask(offer),)), "A newly missing sign fails the exact before and after rosters")
        out[lost] = {"lost_before": state_record(vanished, axes, lost, before),
                     "sibling_word": sibling, "surviving_sibling": state_record(kept, axes, sibling, after_stage) if kept is not None else None}
    return out


def earlier_fixture():
    """Use only B366's completed stages and truth table before any new-offer replay."""
    base, births, whole = baseline()
    expected = {"intact": [v for v in WORDS if v not in OLD_LOST],
                "omit_source": list(WORDS), "omit_starting": list(WORDS)}
    stages = {"intact": whole, **{key: item[0] for key, item in cuts(base, births).items()}}
    for name, roster in stages.items():
        with Project(roster) as raw, Project(roster, BLOCK_OLD) as imposed:
            require(list(raw.table(Q)) == expected[name] and list(imposed.table(Q)) == expected["intact"],
                    "The predecessor's exact four-name relation and two release calibrations no longer match")
    actual = ExactGate(whole).baseline
    eligible = offer_menu(base, births)
    for holder, slot, axes in readings():
        for value in WORDS:
            equivalent = compatible_old_missing(slot, value)
            meaning = [missing for missing in OLD_LOST if all(x == holder or value[i] == missing[i] for i, x in enumerate(axes))]
            require(meaning == ([equivalent] if equivalent else []), "The one-slot prefilter does not match direct agreement")
    return {"gate": actual, "known_q_tables": expected, "known_parent_sha256": digest(whole),
            "eligible_syntax": len(eligible), "eligible_paying_aliases": sum(len(r["payers"]) for r in eligible),
            "capped_syntax_aliases": sum(len(r["payers"]) for r in eligible[:200]),
            "tested_one_slot_literal_with_full_relation_rows": len(readings()) * len(WORDS)}


if __name__ == "__main__":
    import json
    print(json.dumps(earlier_fixture(), indent=2))
