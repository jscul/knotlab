"""Exact replay of the partial-original reading and its individual lower-law deletions."""

from collections import Counter
from itertools import combinations, product
from pathlib import Path
import sys

from pysat.solvers import Glucose3


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PREVIOUS = ROOT / "research/FREE-FIX-JOINT-126-20261204-001/independent"
sys.path.insert(0, str(PREVIOUS))
from referee import FULL_INPUT_MASK, HOLDER, INPUTS, ORIGINALS, admitted, atomic_record, clauses, exact, model, names, pins, projected_port, require
from verify import archive_result
sys.path.pop(0)


SEALED = "5729c8be9c59a04b05dce5b01c655d8208f34942"
SEALED_SHA = "516dfaaefa8629046db10d809c5076f44525cab2aa6c56de35f644288ffd7da4"


def archived_actual():
    record, base, births = archive_result(SEALED, SEALED_SHA)
    require(len(base) == 32 and len(births) == 2035 and births[-1] == (39, 79, 777),
            "The partial-input comparison has a different starting layer or realized final law")
    require(tuple(record["targets"]) == ORIGINALS and record["target_masks_before"] == [3, 3] and record["target_masks_after"] == [1, 2],
            "The signed fully named predecessor does not have the intended transition")
    return base, births


def signed_bin(solver, support, word, holder=HOLDER, enabled=()):
    fixed = pins(support, exact.as_word(word, support))
    states = {}
    for sign in (0, 1):
        if solver.solve(assumptions=enabled + fixed + pins((holder,), str(sign))):
            states[sign] = model(solver)
    return sum(1 << x for x in states), states


def masks(solver, support, holder=HOLDER, enabled=()):
    rows = [signed_bin(solver, support, w, holder, enabled) for w in ORIGINALS]
    left, right = (m for m, _ in rows)
    require(right == (left & 1) * 2 + (left >> 1), "A complementary partial-input comparison is asymmetrical")
    return [left, right], rows


def common_greedy(pre, post, ordered_originals):
    """Release coordinates while preserving the full quantified transition on both bins."""
    require(set(ordered_originals) == set(INPUTS) and len(ordered_originals) == len(INPUTS),
            "The removal sequence must visit every original name once")
    support = INPUTS
    rows = []
    with (Glucose3(bootstrap_with=list(clauses(pre))) as before,
          Glucose3(bootstrap_with=list(clauses(post))) as after):
        require(masks(before, support)[0] == [3, 3] and masks(after, support)[0] == [1, 2],
                "The greedy deletion begins with different original readout")
        for name in ordered_originals:
            reduced = tuple(x for x in support if x != name)
            old = masks(before, reduced)[0]
            new = masks(after, reduced)[0]
            require(old == [3, 3] and (new == [1, 2] or new == [3, 3]), "A pin removal invalidates monotone paired-bin behavior")
            dropped = new == [1, 2]
            rows.append({"attempted_drop": name, "post_masks": new, "dropped": dropped})
            if dropped:
                support = reduced
        minimality = []
        for needed in support:
            reduced = tuple(x for x in support if x != needed)
            current, proof = masks(after, reduced)
            require(current == [3, 3], "A retained support name is unnecessary on the two registered bins")
            examples = []
            for i, (_, models) in enumerate(proof):
                state = models[1 - i]
                require(all(admitted(state, law) for law in post) and exact.as_word(state, reduced) == exact.as_word(ORIGINALS[i], reduced)
                        and (state >> needed) & 1 != (ORIGINALS[i] >> needed) & 1,
                        "An opposing completion does not restore the omitted pin's opposing holder value")
                examples.append(hex(state))
            minimality.append({"omitted_input_name": needed, "reopened_complete_states": examples})
        return {"support": support, "steps": rows, "minimality_checked": minimality}


def release_panel(base, grown, support, holder=HOLDER):
    """Remove each lower law individually while keeping the same partial original pins."""
    stage = base + grown
    nominal_width = max(names(stage)) + 1
    guard_ids = tuple(range(nominal_width + 1, nominal_width + 1 + len(base)))
    gated = [(-g, *clause) for g, law in zip(guard_ids, base, strict=True) for clause in clauses((law,))]
    result = []
    with Glucose3(bootstrap_with=list(clauses(grown)) + gated) as solver:
        ordinary = masks(solver, support, holder, guard_ids)[0]
        require(ordinary == [1, 2], "The normal post-event support has a different paired-input reading")
        for i, removed in enumerate(base):
            flags = guard_ids[:i] + (-guard_ids[i],) + guard_ids[i + 1:]
            outcomes, models = masks(solver, support, holder, flags)
            require(outcomes in ([1, 2], [3, 3]), "A lower law removal loses the originally allowed sign")
            row = {"index": i, "lower_knot": removed, "holder_masks": outcomes, "both_losing_values_released": outcomes == [3, 3]}
            if row["both_losing_values_released"]:
                retained = base[:i] + base[i + 1:] + grown
                proofs = []
                for index, (_, by_sign) in enumerate(models):
                    raw = by_sign[1 - index] & ((1 << nominal_width) - 1)
                    original = raw & FULL_INPUT_MASK
                    changes = [x for x in INPUTS if (original ^ ORIGINALS[index]) >> x & 1]
                    require(exact.as_word(raw, support) == exact.as_word(ORIGINALS[index], support) and not admitted(raw, removed)
                            and all(admitted(raw, law) for law in retained) and set(changes) & set(removed)
                            and not set(changes) & set(support) and (raw >> holder) & 1 == 1 - index,
                            "A reopened sign does not satisfy the whole retained roster or revise an unpinned original in the lost law")
                    proofs.append({"same_bin": index, "released_holder_value": 1 - index, "raw_state_hex": hex(raw),
                                   "original_input_hex": f"0x{original:07x}", "changed_unpinned_original_names": changes})
                row["full_release_witnesses"] = proofs
            result.append(row)
    return {"on_support": support, "holder": holder, "tested_laws": len(base), "released": [r["index"] for r in result if r["both_losing_values_released"]],
            "cases": result}


def match_full_assignments(base, actual, comparators, private_trigger, raw_releases):
    """Test release preservation against an explicit role-preserving private counterpart map."""
    actual_names = exact.names(base + actual)
    observations = []
    for deletion in raw_releases:
        i = deletion["index"]
        pre = base[:i] + base[i + 1:] + comparators
        post = pre + (private_trigger,)
        with (Glucose3(bootstrap_with=list(clauses(pre))) as old,
              Glucose3(bootstrap_with=list(clauses(post))) as new):
            for state in deletion.get("full_release_witnesses", []):
                original = int(state["raw_state_hex"], 16)
                fixed = pins(actual_names, exact.as_word(original, actual_names))
                present = old.solve(assumptions=fixed)
                survives = new.solve(assumptions=fixed)
                observations.append({"deletion": i, "bin": state["same_bin"], "private_extension_before": present,
                                     "private_extension_after": survives})
    return observations


def four_name_tables(stage, support, output, joined):
    boundary = (output,) + tuple(joined)
    width = max(names(stage + (joined,))) + 1
    cnf = list(clauses(stage)) + [(x + 1, -x - 1) for x in boundary if x not in names(stage)]
    table = []
    with Glucose3(bootstrap_with=cnf) as solver:
        for original in ORIGINALS:
            fixed = pins(support, exact.as_word(original, support))
            seen = {}
            for values in product("01", repeat=len(boundary)):
                word = "".join(values)
                if solver.solve(assumptions=fixed + pins(boundary, word)):
                    state = model(solver)
                    require(state.bit_length() <= width and exact.as_word(state, boundary) == word
                            and all(admitted(state, law) for law in stage) and exact.as_word(state, support) == exact.as_word(original, support),
                            "A four-name projected witness does not realize its exact partial input")
                    seen[word] = hex(state)
            table.append(seen)
    return table


def private_match(base, actual, support, raw_release, compared_laws, private, renaming, private_trigger, keep_context, check_gate=True):
    """Verify a reported private roster using its explicit old-to-new name map and literal laws."""
    reference = base + actual[:-1]
    actual_scope = set(exact.names(base + actual))
    shared = set(support) | {HOLDER}
    fresh = set(renaming.values())
    private_names = set(exact.names(private))
    inverted = {new: old for old, new in renaming.items()}
    require(set(renaming).isdisjoint(shared) and fresh.isdisjoint(actual_scope) and len(fresh) == len(renaming)
            and private_names & actual_scope <= shared and HOLDER in private_names and not set(private) & set(base)
            and private_names <= fresh | shared and all(tuple(sorted(inverted.get(x, x) for x in law)) in reference for law in private),
            "A private replacement identifies old names beyond the two-bin reading or literally restores a lower knot")
    correspondence = tuple(renaming[x] for x in actual[-1])
    require(set(private_trigger) == set(correspondence) <= fresh, "The final private law does not replace all three operands by distinct fresh names")
    retained = actual[:-1] if keep_context else ()
    require(compared_laws == retained + private and len(set(base + compared_laws)) == len(base + compared_laws),
            "The private roster changes the specified retained actual context")
    private_pairs = Counter(pair for law in private for pair in combinations(law, 2) if set(pair) <= fresh)
    require(any(count >= 2 for count in private_pairs.values()), "No pair of genuinely private names appears together in two earlier knots")
    before = base + compared_laws
    held_at_join = sorted(exact.such_pairs(before).intersection(combinations(private_trigger, 2)))
    require(held_at_join and private_trigger not in before, "The actual diagnostic join has no previously held private pair")
    after = before + (private_trigger,)
    expected = (four_name_tables(reference, support, HOLDER, actual[-1]), four_name_tables(base + actual, support, HOLDER, actual[-1]))
    matched = (four_name_tables(before, support, HOLDER, correspondence), four_name_tables(after, support, HOLDER, correspondence))
    require([[sorted(x) for x in group] for group in expected] == [[sorted(x) for x in group] for group in matched],
            "The full before and after four-name conditional tables change in the private comparator")
    raw_before, raw_after = projected_port(before, private_trigger), projected_port(after, private_trigger)
    require(tuple(raw_before) == exact.ALL3 and tuple(raw_after) == exact.NAE3, "The private final law gives a different raw whole-port transition")
    panel = release_panel(base, compared_laws + (private_trigger,), support)
    require(not panel["released"], "The matched private binding releases under at least one starting deletion")
    releases = match_full_assignments(base, actual, compared_laws, private_trigger, raw_release["cases"])
    require(len(releases) == 2 * len(raw_release["released"]) and all(r["private_extension_before"] and not r["private_extension_after"] for r in releases),
            "An actual full-raw release already fails before the comparator, or survives its final private join")
    start = base + retained
    gate = exact.gate_and_prefixes(start, private + (private_trigger,), require_offer_support=False) if check_gate else None
    return {"gate": gate, "literal_prior_held_pairs_for_join": held_at_join, "exact_same_four_name_tables": True,
            "raw_word_witnesses": {"before": raw_before, "after": raw_after},
            "private_lower_release_panel": panel, "fully_preserved_then_lost_actual_releases": releases,
            "repeated_pairs_of_private_names": [[*pair, count] for pair, count in sorted(private_pairs.items()) if count >= 2]}


def lower_readback(base, births):
    pre, post = base + births[:-1], base + births
    retained, schedules = {}, {}
    for name, order in (("ascending", INPUTS), ("descending", tuple(reversed(INPUTS)))):
        choice = common_greedy(pre, post, order)
        retained[name] = {"choice": choice}
        removed = [step["attempted_drop"] for step in choice["steps"] if step["dropped"]]
        schedules[name] = [tuple(n for n in INPUTS if n not in removed[:i]) for i in range(len(removed) + 1)]
    covered = {}
    panels = []
    for drops in range(max(map(len, schedules.values()))):
        for order in ("ascending", "descending"):
            if drops >= len(schedules[order]):
                continue
            support = schedules[order][drops]
            if support in covered:
                continue
            panel = release_panel(base, births, support)
            covered[support] = panel
            panels.append({"successful_drops": drops, "first_path": order, "support": support, "panel": panel})
    for label, row in retained.items():
        row["actual"] = covered[row["choice"]["support"]]
    return {"actual_history_sha256": SEALED_SHA, "two_intact_paths": retained, "scored_panels": panels,
            "distinct_support_count": len(panels), "lower_deletion_rosters_scored": len(base) * len(panels),
            "all_4_signed_lower_queries": 4 * len(base) * len(panels), "actual_positive_supports": sum(bool(p["panel"]["released"]) for p in panels)}
