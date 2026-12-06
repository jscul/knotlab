"""Exact search for the first possible direct closing knot on a new grown name."""

from collections import Counter, defaultdict
from contextlib import ExitStack
from fractions import Fraction
from itertools import combinations

from source398 import MARK, MOVED, NEUTRAL, RETAINED, ROUTES, SLOT, W, W_WORDS, exact_fraction, raw_mass, spellings
from chronology370 import names
from count import remap, two_histories
from original_domain import originals
from payment381 import audit_layout
from relations370 import FLIP, Project, blocked, held, literal_state, mask, obeys, require, word
from replay385 import equal
from replay379 import native


ORIGINALS = tuple(range(27))
ORIGINAL_MASK = (1 << len(ORIGINALS)) - 1
MATE_GATES = tuple(role + "_fixed_mate" for role in MOVED)
ROUTE_GATES = tuple(role + "_only_aligned" for role in ROUTES)
PRIMARY = ("aligned_sign", "all_siblings", *ROUTE_GATES, *MATE_GATES[:-1])
SENSITIVITIES = ("bare_K_fixed_mate", "omit_64_prewrite_same_h")


def change(word0, index):
    return word0[:index] + word0[index].translate(FLIP) + word0[index + 1:]


def target(holder):
    return W[:SLOT] + (holder,) + W[SLOT + 1:]


def aligned(word0):
    hits = [w for w in W_WORDS if w[:SLOT] + w[SLOT + 1:] == word0[:SLOT] + word0[SLOT + 1:]]
    require(len(hits) <= 1, "Two opposite source signs cannot share their three retained values")
    return next(iter(hits), None)


def display_originals(roster, axes, val):
    with Project(roster) as board:
        return originals(board, axes, val)


def filtered_originals(roster, axes, val, ancestral, char):
    combined = dict(zip(axes, val, strict=True))
    for name, bit in zip(ancestral, char, strict=True):
        if combined.setdefault(name, bit) != bit:
            return {}
    return display_originals(roster, tuple(combined), "".join(combined.values()))


def spelling_universe(before, holder):
    by_pair = spellings(before)
    old = names(before)
    written = set(before)
    used = set()
    counts = Counter()
    for payer in by_pair:
        if holder in payer:
            counts["fresh_third_state_preserving"] += 1
            candidate_thirds = old - set(payer)
        else:
            candidate_thirds = {holder}
        for third in candidate_thirds:
            law = tuple(sorted((*payer, third)))
            if law in written:
                counts["already_written"] += 1
            else:
                used.add((law, payer, third))
    counts["available_old_third_spellings"] = len(used)
    counts["available_old_third_knots"] = len({law for law, _, _ in used})
    return used, counts


def structural(before, cuts, config, holder, spellings_by_law):
    """Reduce the full payable menu without positives from underconstrained SAT pins."""
    cuts_names = {r: config["axes"][s] for r, s in ROUTES.items()}
    sign = W_WORDS[0]
    w_value = config["alignment"][sign]
    n = max(names(before)) + 1
    axes = target(holder)
    choices = defaultdict(set)
    audit = {}
    counts = Counter()
    with ExitStack() as stack:
        intact = stack.enter_context(Project(before))
        both = stack.enter_context(two_histories(cuts["omit_64"], before, n))
        reduced = {role: stack.enter_context(Project(stage)) for role, stage in cuts.items()}
        if len(intact.table(axes)) != 16:
            return choices, Counter(restricted_before=1), {"partial_pre_table": sorted(intact.table(axes))}
        for bit in "01":
            val = sign[:SLOT] + bit + sign[SLOT + 1:]
            sibling = change(val, SLOT)
            source_tests = {r: p.obtain(axes, val, held(cuts_names[r], w_value[ROUTES[r]])) is not None
                            for r, p in reduced.items()}
            if not all(source_tests.values()):
                counts["missing_aligned_source_before"] += 1
                audit[val] = {"source_sign_live": source_tests}
                continue
            latest = held(axes, val) + held(W, sign) + held(remap(axes, n), sibling) + held(remap((47,), n), change(sign, SLOT)[SLOT])
            has_mate = both.solve(assumptions=latest)
            if not has_mate:
                counts["missing_newest_same_original_mate_before"] += 1
                audit[val] = {"source_sign_live": source_tests, "amended_prewrite_necessary_mate": False}
                continue
            forced = set()
            for member in sorted(names(before) - {holder}):
                fixed = intact.obtain(axes, val, held((member,), bit.translate(FLIP)))
                complement = intact.obtain(axes, val.translate(FLIP), held((member,), bit))
                require((fixed is None) == (complement is None), "A forced closing operand has inconsistent opposite signs")
                if fixed is None:
                    forced.add(member)
            if len(forced) < 2:
                counts["fewer_than_two_forced_partners"] += 1
            for a, b in combinations(sorted(forced), 2):
                law = tuple(sorted((a, b, holder)))
                require(law not in before, "An allowed word already violates an installed knot")
                if law in spellings_by_law:
                    choices[law].add(val)
                else:
                    counts["no_held_payer"] += 1
            audit[val] = {"source_sign_live": source_tests, "amended_prewrite_necessary_mate": True,
                          "all_forced_closing_operands": sorted(forced)}
    return choices, counts, audit


def complete_mates(before_board, after_board, returns, axes, val, role, source_sign):
    changed, latest_pre, latest_post = {}, None, None
    if role == "omit_64":
        rev = change(source_sign, SLOT)[SLOT]
        extra = held((47,), rev)
        altered = change(val, SLOT)
        latest_pre = 0
        latest_post = 0
    else:
        extra = []
        altered = change(val, axes.index(MOVED[role]))
    for u, restored in sorted(returns.items()):
        pins = held(ORIGINALS, word(u, ORIGINALS)) + extra
        following = after_board.obtain(axes, altered, pins)
        antecedent = before_board.obtain(axes, val, pins) if role == "omit_64" else None
        require(all(s & ORIGINAL_MASK == u for s in (restored, following, antecedent) if s is not None),
                "A same-original mate changes an input value")
        if role == "omit_64":
            latest_pre += antecedent is not None
            latest_post += following is not None
            require(restored >> 47 & 1 == int(source_sign[SLOT]), "A newest matched witness comes from an unaligned return")
        changed[hex(u)] = {"restored": hex(restored), "post": None if following is None else hex(following),
                           "pre": None if antecedent is None else hex(antecedent)}
    count = sum(r["post"] is not None for r in changed.values())
    require(latest_post is None or latest_post == count, "A newest paired-state count differs from literal stored witnesses")
    return {"count": count, "post_dual_reversal_count": latest_post, "pre_same_h_count": latest_pre, "states": changed}


def loss(before, after, post_cuts, axes, missing, config):
    evidence = {}
    with Project(before) as before_board, Project(after) as after_board:
        previous = {w: display_originals(before, axes, w) for w in missing}
        for val in missing:
            sig = aligned(val)
            new_sibling = change(val, SLOT)
            cohort = previous[val]
            intact_rows = {}
            for u, x in sorted(cohort.items()):
                y = after_board.obtain(axes, new_sibling, held(ORIGINALS, word(u, ORIGINALS)))
                require(y is None or y & ORIGINAL_MASK == u, "The retained-word mate changes the shared originals")
                intact_rows[hex(u)] = {"before": hex(x), "after_sibling": None if y is None else hex(y)}
            subsist = sum(v["after_sibling"] is not None for v in intact_rows.values())
            gates = {"aligned_sign": sig is not None, "all_siblings": bool(cohort) and len(cohort) == subsist}
            restores, mates = {}, {}
            for role, ancestors in post_cuts.items():
                reference = config["axes"][ROUTES[role]]
                expected = config["alignment"][sig][ROUTES[role]] if sig is not None else None
                returned = display_originals(ancestors, axes, val)
                erased, = [law for law in after if law not in ancestors]
                if expected is None:
                    bypass, route = None, {}
                else:
                    with Project(ancestors, blocked(reference, (expected,))) as possible:
                        bypass = possible.obtain(axes, val)
                    if bypass is not None:
                        literal_state(bypass, ancestors, axes, val, erased)
                    route = returned if bypass is None else (filtered_originals(ancestors, axes, val, reference, expected) if role in MOVED else {})
                only = bool(returned) and expected is not None and bypass is None
                gates[role + "_only_aligned"] = only
                restores[role] = {"expected_source_word": expected, "only_aligned": only, "count": len(returned),
                                  "states": {hex(u): {"state": literal_state(v, ancestors, axes, val, erased),
                                                      "source_word": word(v, reference)} for u, v in sorted(returned.items())},
                                  "bypass": None if bypass is None else {"state": hex(bypass), "source_word": word(bypass, reference)}}
                if role in MOVED:
                    mates[role] = complete_mates(before_board, after_board, route, axes, val, role, sig) if sig is not None else {"count": 0, "pre_same_h_count": 0}
                    gates[role + "_fixed_mate"] = mates[role]["count"] > 0
            gates["omit_64_prewrite_same_h"] = mates["omit_64"]["pre_same_h_count"] > 0
            evidence[val] = {"source_sign": sig, "gates": gates,
                             "intact_siblings": {"cohort": len(cohort), "all_survive": gates["all_siblings"],
                                                 "across_both_stages": subsist, "states": intact_rows},
                             "restorations": restores, "fixed_mates": mates}
    for role in ROUTES:
        left, right = (evidence[w]["restorations"][role] for w in missing)
        require(left["count"] == right["count"] and {int(u, 16) ^ ORIGINAL_MASK for u in left["states"]} == {int(u, 16) for u in right["states"]},
                "The two independent omission cohorts fail complete-input complementation")
    gate_values = {key: all(r["gates"][key] for r in evidence.values()) for key in (*PRIMARY, *SENSITIVITIES)}
    primary = all(gate_values[k] for k in PRIMARY)
    return {"axes": axes, "holder": axes[SLOT], "slot": SLOT, "words": missing, "signed": evidence, "gates": gate_values,
            "raw_primary": primary, "raw_strongest": primary and gate_values["bare_K_fixed_mate"]}


def exact_payments(arms, age, knot, payer):
    next_arms = {name: a.clone() for name, a in arms.items()}
    rows = {name: comparison.write(age, knot, payer, exact=True) for name, comparison in next_arms.items()}
    return next_arms, rows


def check_signed_projection(after, arms, row):
    axes = row["axes"]
    with Project(after) as b:
        required = b.table(axes)
    result = {}
    for role, a in arms.items():
        layout = a.arm
        require(a.first_failure is None, "A complete winning spelling failed a chronological comparison")
        proof = audit_layout(layout)
        reference_role = NEUTRAL.get(role, role)
        with Project(layout.paid) as paid, Project(layout.bare) as raw:
            values = paid.table(layout.names(axes))
            unframed = raw.table(axes)
        equal(sorted(values), sorted(unframed), "paid and bare four-name sets on a complete history")
        rec = {"full_projection": proof, "target_words": sorted(values), "lift_checks": {}}
        for sign, detail in row["signed"].items():
            if reference_role in ROUTES:
                supported = detail["restorations"][reference_role]["states"]
            else:
                continue
            for key, data in supported.items():
                state = int(data["state"], 16)
                fitted = layout.lift(state)
                require(word(fitted, layout.names(axes)) == sign and fitted & ORIGINAL_MASK == int(key, 16)
                        and obeys(fitted, tuple(map(mask, layout.paid))), "One exact original assignment fails a true private lift")
                rec["lift_checks"].setdefault(sign, {})[key] = hex(fitted)
        if role in ("physical", "fresh_true_64", "fresh_true_second", "fresh_true_mark", "fresh_true"):
            equal(sorted(values), sorted(required), "intact physical and matched-true target words")
        result[role] = rec
    return result


def menu(before, arms, config, holder, *, compute_pilot_payments=False):
    cuts0 = {role: arms[role].arm.bare for role in ROUTES}
    all_possible, universe = spelling_universe(before, holder)
    by_law = defaultdict(list)
    for item in sorted(all_possible):
        by_law[item[0]].append(item)
    choices, rejected, sources = structural(before, cuts0, config, holder, by_law)
    result = {"all_direct_offers": universe, "structural": sorted(choices), "structural_spellings": sum(len(by_law[k]) for k in choices),
              "source_pruning": sources, "rejections": rejected, "signed_counts": Counter(), "exact": [], "qualified": [], "raw_unpaid": []}
    axes = target(holder)
    for law, possibilities in sorted(choices.items()):
        after = before + (law,)
        raw = {role: s + (law,) for role, s in cuts0.items()}
        with Project(after) as board:
            words = board.table(axes)
        admitted = []
        for val in sorted(possibilities):
            missing = tuple(sorted((val, val.translate(FLIP))))
            if len(words) != 14 or set(words).intersection(missing):
                rejected["not_exact_target_loss"] += 1
                continue
            row = loss(before, after, raw, axes, missing, config)
            row.update(knot=law, changed_words=sorted(words))
            result["exact"].append(row)
            result["signed_counts"].update(exact_panels=1, raw_primary=row["raw_primary"], raw_strongest=row["raw_strongest"])
            rejected.update(k for k in (*PRIMARY, SENSITIVITIES[0]) if not row["gates"][k])
            if row["raw_primary"] or compute_pilot_payments:
                admitted.append(row)
        if admitted:
            for item in by_law[law]:
                _, payer, third = item
                next_arms, payments = exact_payments(arms, MARK + 2, law, payer)
                passes = all(v["passes"] for v in payments.values())
                ticket = {"knot": law, "payer": payer, "third": third, "payments": payments,
                          "raw_mass": raw_mass(before, payer, third)["raw_mass"], "panels": admitted}
                if passes and any(row["raw_primary"] for row in admitted):
                    row, = (row for row in admitted if row["raw_primary"])
                    ticket["canonical"] = native(axes, words, SLOT)
                    ticket["paid_projection"] = check_signed_projection(after, next_arms, row)
                    result["qualified"].append(ticket)
                else:
                    result["raw_unpaid"].append(ticket)
    result["mass"] = exact_fraction(sum((Fraction(*x["raw_mass"]) for x in result["qualified"]), Fraction()))
    return result
