"""Independent lawful fresh-pair comparison for a nominated visible-word loss."""

from functools import cache
from itertools import combinations, product
import sys

from visible_states import ORIGINALS, ROOT, Project, held, mask, obeys, require, table, word

PRIOR_CONTROL = ROOT/"research/INDIRECT-27-20261205-001/independent"
sys.path.insert(0, str(PRIOR_CONTROL))
from physical import original_products
from private_control import append_check, funding, whole_stage
sys.path.pop(0)


HOLDER, R, P, Q = 27, 31, 32, 33
OLD_NAMES = tuple(range(31))
RAW_MASK = (1 << len(OLD_NAMES)) - 1


def directions(stage, offer, visible):
    observed = set(visible)
    for t in offer[:2]:
        for c in sorted(ORIGINALS - observed):
            if any({t, c} <= set(knot) for knot in stage):
                yield t, c


def recipe(t, c):
    held_pair = tuple(sorted((t, c)))
    return (
        (tuple(sorted((t, c, R))), held_pair, True),
        ((c, R, P), (c, R), True),
        ((R, P, Q), (R, P), True),
        ((HOLDER, P, Q), (P, Q), False),
    )


def lift(raw, c, q):
    return raw | ((1 - (raw >> c & 1)) << R) | ((1 - q) << P) | (q << Q)


def abstract_calibration():
    """Independently check both corrected forks on seven abstract identities."""
    corner = ((0, 1, 2), (1, 2, 3), (2, 3, 4), (3, 4, 5))
    genuine, substitute = (0, 5, 6), (0, 4, 5)
    counts = {}
    for name, final in (("genuine", genuine), ("substitute", substitute)):
        masks = tuple(map(mask, corner + (final,)))
        counts[name] = sum(obeys(state, masks) for state in range(128))
    require(counts == {"genuine": 40, "substitute": 44}
            and all(whole_stage(corner[:i])["passes"] for i in range(1, 5))
            and all(whole_stage(corner + (x,))["passes"] for x in (genuine, substitute)),
            "The amended isolated control does not reproduce its two lawful abstract forks")
    obsolete = tuple(map(mask, ((0, 1, 3), (0, 3, 4), (3, 4, 5), genuine)))
    missing = sorted({v for v in ("011", "100") if not any(
        obeys(state, obsolete) and word(state, (6, 3, 4)) == v for state in range(128)
    )})
    require(missing == ["011", "100"], "The previous sponsor obstruction does not replay on the abstract fork")
    return {"corrected_complete_state_counts_over_seven_labels": counts,
            "previous_fork_missing_required_mixed_words": missing,
            "previous_fork_order": ("other_original_M_operand", "p", "q")}


@cache
def exact_parent_states(parent):
    before_two = parent[:-2]
    prepared = original_products(before_two)
    j, l = parent[-2:]
    primary_masks = tuple(map(mask, parent))
    surviving = []
    for initial, options in prepared.items():
        names = tuple(options)
        for values in product(*options.values()):
            raw = initial | sum(1 << v for v, value in zip(names, values, strict=True) if value)
            if obeys(raw, (mask(j), mask(l))):
                require(obeys(raw, primary_masks), "A state from the exact starting-input product violates an older law")
                surviving.append(raw)
    require(len(surviving) == len(set(surviving)), "The full-state enumeration repeats a parent state")
    return tuple(sorted(surviving))


def all_projected_states(parent, sponsors, offer, replacement, c):
    """Construct an extension for every literally reachable full raw state."""
    raw_parent = tuple(map(mask, parent))
    sponsor_masks = tuple(map(mask, sponsors))
    alternate = mask(replacement)
    actual = mask(offer)
    counts = {"actual_pre": 0, "sponsors_only": 0, "pure_fresh_after": 0,
              "sponsored_actual_after": 0, "actual_after": 0}
    for raw in exact_parent_states(parent):
        held_bit = raw >> HOLDER & 1
        chosen = lift(raw, c, 1 - held_bit)
        require(all(obeys(lift(raw, c, q), sponsor_masks) for q in (0, 1)),
                "A prescribed private sign does not extend an actual state before the substitute")
        require(raw == chosen & RAW_MASK and obeys(chosen, sponsor_masks + (alternate,)),
                "The paid pure fresh relation does not preserve one complete actual raw state")
        require(obeys(raw, raw_parent), "A projected old state fails its parent")
        keeps_M = obeys(raw, (actual,))
        require(obeys(chosen, (actual,)) == keeps_M, "Changing fresh values changes membership in the literal actual law")
        counts["actual_pre"] += 1
        counts["sponsors_only"] += 1
        counts["pure_fresh_after"] += 1
        counts["sponsored_actual_after"] += keeps_M
        counts["actual_after"] += keeps_M
    return {"scope": "All 31 old identities, unpinned. Private values are existential.",
            "projected_constructive_counts": counts,
            "family_of_extensions": "r equals the opposite of c, p the opposite of q, and q the opposite of 27"}


def q_comparison(parent, sponsors, replacement, t, states):
    stages = {"before_private_join": parent + sponsors, "after_private_join": parent + sponsors + (replacement,)}
    results = {}
    for visible, row in states.items():
        raw = int(row["complete_state_hex"], 16)
        bit = raw >> t & 1
        require(bit == raw >> HOLDER & 1, "A full raw lost-word witness is not an all-equal physical operand state")
        by_phase = {}
        for name, stage in stages.items():
            with Project(stage) as fixed:
                possible = fixed.table((Q,), ("0", "1"), complement=False, more=held(OLD_NAMES, word(raw, OLD_NAMES)))
            require(list(possible) == (["0", "1"] if name == "before_private_join" else [str(1 - bit)])
                    and all((x & RAW_MASK) == raw for x in possible.values()),
                    "The private join has a different exact sign table at one complete fixed raw state")
            by_phase[name] = {q: hex(state) for q, state in possible.items()}
        results[visible] = {"complete_old_state_hex": hex(raw), "27_and_t": bit, "signed_q_complete_certificates": by_phase}
    return results


def fixed_cut_lifts(stages, sponsors, replacement, actual_offer, c, axes, actual_states):
    """Lift restored raw states only in their corresponding literal static cuts."""
    results = {}
    for label, physical in stages.items():
        exact_stage = physical + sponsors + (replacement,)
        outputs = {}
        with Project(exact_stage) as projected:
            for value, data in actual_states[label].items():
                raw = int(data["complete_state_hex"], 16)
                extension = lift(raw, c, 1 - (raw >> HOLDER & 1))
                require(obeys(extension, tuple(map(mask, exact_stage + (actual_offer,))))
                        and extension & RAW_MASK == raw and word(raw, axes) == value
                        and projected.obtain(axes, value) is not None,
                        "The privately extended static omission fails the same literal restored state")
                outputs[value] = {"source_complete_hex": hex(raw), "extended_complete_hex": hex(extension), "target_word": value}
        results[label] = outputs
    return results


def check_static_private_cuts(cuts, t, c, offer, actual_pair):
    """Separately record exact stage gates and funding on the two literal cuts."""
    checked = {}
    for label, parent in cuts.items():
        schedule = recipe(t, c)
        current = parent
        statuses = []
        for i, (law, pair, fresh) in enumerate(schedule, 1):
            statuses.append(check_cut_step(current, law, pair, fresh, f"sponsor_{i}"))
            current += (law,)
        statuses.append(check_cut_step(current, offer, actual_pair, False, "actual"))
        statuses.append(check_cut_step(current, tuple(sorted((t, HOLDER, Q))), (HOLDER, Q), False, "substitute"))
        checked[label] = statuses
    return checked


def check_cut_step(prior, offer, chosen, fresh, label):
    alternatives = [pair for pair in combinations(offer, 2) if funding(prior, offer, pair, fresh)["passes"]]
    return {"stage": label, "law": offer, "specified_payment": funding(prior, offer, chosen, fresh),
            "all_available_payers": alternatives, "whole_stage_gate": whole_stage(prior + (offer,))}


def compare(parent, row, visible_loss, raw_before_states, *, compare_order=("actual", "private")):
    tried = []
    offer = row["knot"]
    axes = row["axes"]
    for t, c in directions(parent, offer, axes):
        trace = []
        trial = {"t": t, "c": c, "trace": trace}
        tried.append(trial)
        roster = parent
        source = recipe(t, c)
        for i, (law, paid, fresh) in enumerate(source, 1):
            check = append_check(roster, law, paid, fresh, "actual_parent", f"sponsor_{i}")
            trace.append(check)
            if not check["passes"]:
                trial["first_failure"] = check
                break
            roster += (law,)
        if "first_failure" in trial:
            continue
        sponsors = roster[len(parent):]
        require([k for k in sponsors if {P, Q} <= set(k)] == list(sponsors[2:]), "The wholly private pair did not recur in its two sponsors")
        m_prime = tuple(sorted((t, Q, HOLDER)))
        payer = row["payers"][0]["pair"]
        expected = {"private": (m_prime, (HOLDER, Q)), "actual": (offer, payer)}
        for arm in compare_order:
            law, pair = expected[arm]
            check = append_check(roster, law, pair, False, "after_sponsors", arm)
            trace.append(check)
            if not check["passes"]:
                trial["first_failure"] = check
                break
        if "first_failure" in trial:
            continue
        pre_words = table(parent, axes)
        actual_words = table(parent + (offer,), axes)
        paid_pre = table(roster, axes)
        paid_joined = table(roster + (offer,), axes)
        paid_pure = table(roster + (m_prime,), axes)
        require(paid_pre.keys() == paid_pure.keys() == pre_words.keys() and paid_joined.keys() == actual_words.keys()
                and all(w in paid_pure and w not in paid_joined for w in raw_before_states),
                "The paid control has a different exact visible truth table")
        return {"passes": True, "visible_loss": visible_loss, "attempts": tried, "chosen_t": t, "chosen_c": c,
                "sponsor_laws": sponsors, "actual_paying_pair": payer, "private_replacement": m_prime,
                "fixed_raw_q_comparison": q_comparison(parent, sponsors, m_prime, t, raw_before_states),
                "full_raw_state_comparison": all_projected_states(parent, sponsors, offer, m_prime, c),
                "visible_tables": {"before": list(pre_words), "actual_after": list(actual_words),
                                   "fresh_after": list(paid_pure), "sponsored_actual_after": list(paid_joined)}}
    return {"passes": False, "visible_loss": visible_loss, "attempts": tried}
