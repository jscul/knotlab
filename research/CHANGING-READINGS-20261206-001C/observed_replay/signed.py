"""Direct signed source checks for one selected reading and its causal arms."""

from itertools import combinations

from pysat.solvers import Cadical195

from ancestry import digest
from physical import FLIP, ORIGINALS, PAIRS, WORDS, chronological, clauses, matched_close, model, payers, pins, relation, require, word


def omitted(base, index):
    return base[:index] + base[index+1:]


def stage_of(base, events):
    return base + tuple(tuple(e["knot"]) for e in events)


def original_support(stage, axes, target):
    """Quantify upper assignments and count distinct original inputs exactly."""
    originals = tuple(sorted(ORIGINALS))
    mask = (1 << len(originals))-1
    found = set()
    with Cadical195(bootstrap_with=clauses(stage)) as solver:
        while solver.solve(assumptions=pins(axes, target)):
            visible = model(solver) & mask
            require(visible not in found, "A complete original input was counted twice")
            found.add(visible)
            solver.add_clause([-p for p in pins(originals, word(visible, originals))])
    return found


def own_choices(base, by_side, measured, outputs, fixed, shared, target, axes):
    options = []
    for events, own, output in zip(by_side, measured, outputs, strict=True):
        value = target[axes.index(own)]
        local = relation(stage_of(base, events), (output,), fixed=fixed + (own,), fixed_word=shared + value)
        options.append(local)
    return options


def connected(part, payment, output, actual_fresh, lower_size):
    ages = [ev["birth"] for ev in part]
    names = [{v for v in ev["knot"] if v not in ORIGINALS} for ev in part]
    neighbors = {i: set() for i in ages}
    for i, j in combinations(range(len(part)), 2):
        if names[i] & names[j]:
            neighbors[ages[i]].add(ages[j])
            neighbors[ages[j]].add(ages[i])
    for age, row in zip(ages, payment["steps"], strict=True):
        if any(old < lower_size for old in row["payer_indices"]):
            continue
        for old in row["payer_indices"]:
            ancestor = ages[old-lower_size]
            neighbors[age].add(ancestor)
            neighbors[ancestor].add(age)
    introduced, = (ev["birth"] for ev in part if ev["birth"] in actual_fresh and ev["third"] == output)
    reached, waiting = {introduced}, [introduced]
    while waiting:
        i = waiting.pop()
        for near in neighbors[i]-reached:
            reached.add(near)
            waiting.append(near)
    return reached == set(ages)


def analyze(base, history, certificate, *, skipped=(), count_originals=True):
    saved_events = history["events"]
    events = tuple(e for e in saved_events if e["birth"] not in skipped)
    previous, current = events[:-1], events[-1]
    stage = stage_of(base, events)
    actual_fresh = history["fresh_ages"]
    axes = tuple(certificate["axes"])
    outputs = tuple(certificate["joined"])
    measured = tuple(certificate["own_measured_names"])
    fixed = tuple(certificate["fixed_names"])
    targets = tuple(certificate["signed_lost_words"])
    lower_indices = tuple(certificate["selected_lower_indices"])
    background = next(b for b in certificate["backgrounds"] if any(c["close"]["passes"] for c in b.get("matched_controls", ())))
    anchor = tuple(next(c["close"]["first_common_anchor"] for c in background["matched_controls"] if c["close"]["passes"]))
    earlier, later = relation(stage[:-1], axes), relation(stage, axes)
    raw = {"before_words": list(earlier), "after_words": list(later), "missing": sorted(earlier.keys() - later.keys())}
    if tuple(earlier) != WORDS or tuple(sorted(earlier.keys() - later.keys())) != targets or tuple(later) != tuple(certificate["after"]):
        return {"passes": False, "at": "different_joint_table", "raw": raw}
    require(len(later) == 14 and all(len({w[:i] + w[i+1:] for w in later}) == 8 for i in range(4)),
            "The recovered table is not a properly open four-distinction reading")
    families = [tuple(e for e in previous if e["birth"] in allowed) for allowed in certificate["part_births"]]
    private_names = [set(v for ev in part for v in ev["knot"]) for part in families]
    grown = [side - ORIGINALS for side in private_names]
    if grown[0] & grown[1] or any(grown[0].intersection(ev["knot"]) and grown[1].intersection(ev["knot"]) for ev in previous):
        return {"passes": False, "at": "earlier_union_of_selected_parts", "raw": raw}
    require(set(outputs).isdisjoint(axes) and all(a in own and a not in ORIGINALS and visible in own-other
                                               for a, visible, (own, other) in zip(outputs, measured, (private_names, private_names[::-1]), strict=True)),
            "The named joining or measured private distinctions do not belong to the claimed parts")
    require(len(set(lower_indices)) == 2 and all(
        set(base[i]).intersection((own-other) & ORIGINALS) for i, (own, other) in zip(lower_indices, (private_names, private_names[::-1]), strict=True)),
        "A named lower law does not contribute a private original distinction to its own part")
    individual = [chronological(base, part, actual_fresh)[1] for part in families]
    if not all(x["passes"] for x in individual):
        return {"passes": False, "at": "isolated_part_loses_a_real_payment", "parts": individual, "raw": raw}
    if not all(connected(part, proof, output, actual_fresh, len(base)) for part, proof, output in zip(families, individual, outputs, strict=True)):
        return {"passes": False, "at": "a_selected_write_detaches_from_the_own_output", "parts": individual, "raw": raw}

    base_roles = {"intact": base, **{f"omit_{i}": omitted(base, i) for i in lower_indices}}
    role_tapes, role_funding = {}, {}
    for name, start in base_roles.items():
        real, payment = chronological(start, events, actual_fresh)
        role_funding[name] = payment
        if not payment["passes"]:
            return {"passes": False, "at": "a_real_lower_arm_loses_payment", "role_funding": role_funding, "raw": raw}
        role_tapes[name] = real
    third, = set(current["knot"]) - set(outputs)
    signs = {}
    for i, target in enumerate(targets):
        fixed_word = background["fixed_word"] if i == 0 else background["complement_fixed_word"]
        held = fixed_word[fixed.index(third)]
        outside = held.translate(FLIP)
        private_word = "".join(target[axes.index(n)] for n in measured)
        actual_before = relation(stage[:-1], measured, fixed=fixed, fixed_word=fixed_word, alphabet=PAIRS)
        actual_after = relation(stage, measured, fixed=fixed, fixed_word=fixed_word, alphabet=PAIRS)
        if tuple(actual_before) != PAIRS or tuple(actual_after) != tuple(w for w in PAIRS if w != private_word):
            return {"passes": False, "at": "different_before_after_on_same_signed_setting", "raw": raw}
        per_role = {}
        for arm, start in base_roles.items():
            own = own_choices(start, families, measured, outputs, fixed, fixed_word, target, axes)
            observed = relation(role_tapes[arm], outputs, fixed=fixed+axes, fixed_word=fixed_word+target, alphabet=PAIRS)
            if arm == "intact":
                required = ((held,), (held,))
                after_expected = ()
            else:
                side = lower_indices.index(int(arm.split("_")[1]))
                required = tuple(("0", "1") if side == j else (held,) for j in range(2))
                after_expected = (outside + held,) if side == 0 else (held + outside,)
                require(all(word(int(state, 16), base[lower_indices[side]]) in ("000", "111") for state in observed.values()),
                        "A purported restoration still satisfies the omitted lower knot")
            if tuple(tuple(r) for r in own) != required or tuple(observed) != after_expected:
                return {"passes": False, "at": "an_isolated_own_or_cross_release_changes", "role": arm, "word": target,
                        "own_choices": own, "joint_returns": observed, "raw": raw}
            per_role[arm] = {"isolated_allowed_operands": own, "after_measured_word_with_retained_close": observed}
        signs[target] = {"fixed_word": fixed_word, "private_measured_word": private_word, "full_private_product_before": actual_before,
                         "full_private_product_after": actual_after, "roles": per_role}

    width = max(max(k) for k in stage)+1
    common_anchors = set.intersection(*(set(payers(real[:-1])) for real in role_tapes.values()))
    forbidden = set(axes) | set(fixed) | set(current["knot"]) | {v for i in lower_indices for v in base[i]}
    candidates = sorted(p for p in common_anchors if set(p) <= ORIGINALS and not set(p) & forbidden)
    require(anchor in candidates, "The archived matched control anchor is forbidden or unheld")
    controls = []
    for candidate in candidates:
        arms = {name: matched_close(real[:-1], current, candidate, axes, width) for name, real in role_tapes.items()}
        controls.append({"anchor": candidate, "roles": arms})
        if all(x["passes"] for x in arms.values()):
            break
    else:
        return {"passes": False, "at": "no_full_matched_fresh_control", "controls": controls, "raw": raw}
    if not skipped:
        require(controls[-1]["anchor"] == anchor, "The production and independent first matched anchors disagree")

    cohorts = None
    if count_originals:
        source = {"intact_before": stage[:-1], **{f"omit_{i}_after": role_tapes[f"omit_{i}"] for i in lower_indices}}
        exact = {target: {role: original_support(real, axes, target) for role, real in source.items()} for target in targets}
        complement = (1 << len(ORIGINALS))-1
        require(all({o ^ complement for o in assigned} == exact[targets[1]][role] for role, assigned in exact[targets[0]].items()),
                "The complete original inputs disagree under global reversal")
        cohorts = {target: {"counts": {k: len(v) for k, v in arm.items()},
                            "pair_overlaps": {f"{a}/{b}": len(arm[a] & arm[b]) for a, b in combinations(arm, 2)},
                            "input_hashes": {k: digest(sorted(v)) for k, v in arm.items()}}
                   for target, arm in exact.items()}
    return {"passes": True, "axes": axes, "joined": outputs, "remaining_closing_operand": third, "fixed_names": fixed,
            "measured_private_distinctions": measured, "part_births": [[e["birth"] for e in side] for side in families],
            "part_individual_payments": individual, "lower_indices": lower_indices, "lower_knots": [base[i] for i in lower_indices],
            "lower_arm_payments": role_funding, "closed_actual_words": raw, "signed_returns": signs,
            "matched_controls": controls, "first_paid_anchor": controls[-1]["anchor"], "complete_original_inputs": cohorts}
