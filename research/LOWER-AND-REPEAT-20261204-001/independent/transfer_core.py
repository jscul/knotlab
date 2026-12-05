"""Independent fixed-original opposition and solo-change tests for a chosen grown layer."""

from collections import Counter
from contextlib import ExitStack
from itertools import combinations

from pysat.solvers import Cadical195, Glucose3

from lower import admitted, clauses, exact, model, names, pins, require, signed_bin


def two_copy(stage, originals, holder):
    scope = names(stage)
    require(holder in scope and holder not in originals and set(originals) <= set(scope), "The comparison does not refer to a grown distinction and its original input")
    width = max(scope) + 1
    shared = set(originals)
    right = {name: name if name in shared else width + name for name in scope}
    other = tuple(tuple(right[x] for x in law) for law in stage)
    cnf = list(clauses(stage + other)) + [(-holder - 1,), (right[holder] + 1,)]
    return cnf, right


def solo_formula(stage, holder):
    touching = tuple(tuple(x for x in law if x != holder) for law in stage if holder in law)
    require(touching, "The solo test expected an established holder")
    # Changing only the holder preserves each incident NAE exactly when its other two names differ.
    different = [(x + 1, y + 1) for x, y in touching] + [(-x - 1, -y - 1) for x, y in touching]
    return touching, list(clauses(stage)) + different + [(-holder - 1,)]


def opposition_from_model(solver, stage, right, originals, holder):
    values = {x - 1 for x in solver.get_model() if x > 0}
    scope = names(stage)
    left = sum(1 << x for x in scope if x in values)
    other = sum(1 << x for x in scope if right[x] in values)
    original_mask = sum(1 << x for x in originals)
    require(not (left ^ other) & original_mask and (left >> holder) & 1 == 0 and (other >> holder) & 1 == 1
            and all(admitted(state, law) for state in (left, other) for law in stage), "An independently opposed pair fails its exact original bits or raw law")
    return left & original_mask, (hex(left), hex(other))


def joint_candidates(stage, originals, holder, word_upper=None):
    """Enumerate complementary representatives supporting both values but no solo change."""
    require(originals == tuple(range(len(originals))) and originals, "The independently ordered original word uses consecutive labels from zero")
    incident, solo = solo_formula(stage, holder)
    common_originals = set(originals).intersection(*(set(pair) for pair in incident))
    if common_originals:
        # On any fixed original word that allows both signs, use the state where
        # holder equals this shared original. Changing only the holder then makes
        # them opposite in every incident law.
        return {"certified_empty_by_common_original": min(common_originals), "ambiguous_representatives": None, "joint": []}
    twin, mirrored = two_copy(stage, originals, holder)
    representative = (-originals[-1] - 1,)
    paired, eligible = 0, []
    with (Cadical195(bootstrap_with=twin) as opposed, Glucose3(bootstrap_with=solo) as one):
        while opposed.solve(assumptions=representative):
            original, pair = opposition_from_model(opposed, stage, mirrored, originals, holder)
            prior = pins(originals, exact.as_word(original, originals))
            opposed.add_clause(tuple(-x for x in prior))
            if word_upper is not None and original > word_upper:
                continue
            paired += 1
            if not one.solve(assumptions=prior):
                eligible.append({"raw_original": original, "opposing_full_states_hex": pair})
    return {"certified_empty_by_common_original": None, "ambiguous_representatives": paired, "joint": sorted(eligible, key=lambda row: row["raw_original"])}


def exact_selected_pair(stage, originals, holder, words):
    """Validate the two concrete complementary target inputs in the selected prefix."""
    full_mask = sum(1 << x for x in originals)
    require(len(words) == 2 and words[0] < words[1] and words[0] ^ words[1] == full_mask,
            "The two input identities are not complementary in the registered original layer")
    _, solo = solo_formula(stage, holder)
    rows = []
    with (Cadical195(bootstrap_with=list(clauses(stage))) as signs, Glucose3(bootstrap_with=solo) as single):
        for raw in words:
            m, allowed = signed_bin(signs, originals, raw, holder)
            require(m == 3 and not single.solve(assumptions=pins(originals, exact.as_word(raw, originals))),
                    "The sealed target is not a fixed-original opposition requiring another distinction to change")
            states = [allowed[0], allowed[1]]
            require(all((state & full_mask) == raw and all(admitted(state, law) for law in stage) for state in states),
                    "The target's opposition witness does not keep the same full original choice")
            rows.append({"raw_original": raw, "independent_completions_hex": [hex(state) for state in states],
                         "fixed_others_change_impossible": True})
    return rows


def smallest_feasible_originals(stage, originals, limit):
    """Find the exact first feasible complementary representatives in numeric word order."""
    require(originals == tuple(range(len(originals))) and 0 < limit <= 64, "The scheduled initial word limit or unsigned order differs")
    words = []
    top = -originals[-1] - 1
    with Glucose3(bootstrap_with=list(clauses(stage))) as solver:
        while len(words) < limit and solver.solve(assumptions=(top,)):
            fixed = [top]
            word = 0
            for name in reversed(originals[:-1]):
                zero = -name - 1
                if solver.solve(assumptions=(*fixed, zero)):
                    fixed.append(zero)
                else:
                    fixed.append(-zero)
                    word |= 1 << name
            require(solver.solve(assumptions=fixed), "The first feasible bit-order path lacks its own model")
            state = model(solver)
            require(exact.as_word(state, originals) == exact.as_word(word, originals) and all(admitted(state, k) for k in stage),
                    "The independent lexicographic original word is infeasible")
            words.append(word)
            solver.add_clause(tuple(-x for x in fixed))
    require(words == sorted(set(words)), "The feasible original-word order repeats or is not numeric")
    return words


def first_scheduled_candidate(stage, originals, limit=64):
    """Reproduce a checkpoint with words primary and holder numbers secondary."""
    words = smallest_feasible_originals(stage, originals, limit)
    grew = tuple(x for x in names(stage) if x not in originals)
    original_mask = sum(1 << x for x in originals)
    counts = Counter()
    alternatives = {}
    common = set()
    for holder in grew:
        partners, rows = solo_formula(stage, holder)
        if set(originals).intersection(*(set(p) for p in partners)):
            common.add(holder)
        else:
            alternatives[holder] = rows
    with ExitStack() as cleanup:
        sat = cleanup.enter_context(Cadical195(bootstrap_with=list(clauses(stage))))
        solo_solvers = {}
        for order, original in enumerate(words, 1):
            for holder in grew:
                counts["eligible_order_positions_visited"] += 1
                if holder in common:
                    counts["impossible_by_common_original"] += 1
                    continue
                supported, _ = signed_bin(sat, originals, original, holder)
                if supported != 3:
                    counts["not_open"] += 1
                    continue
                if holder not in solo_solvers:
                    solo_solvers[holder] = cleanup.enter_context(Glucose3(bootstrap_with=alternatives[holder]))
                if solo_solvers[holder].solve(assumptions=pins(originals, exact.as_word(original, originals))):
                    counts["solo_change_possible"] += 1
                    continue
                selected = original, original ^ original_mask
                proof = exact_selected_pair(stage, originals, holder, selected)
                return {"source_feasible_originals": words, "grown_holders_in_order": grew, "count_before_inclusive": dict(counts),
                        "chosen": {"word_position": order, "original_words": selected, "holder": holder, "independent_pair_proof": proof}}
    return {"source_feasible_originals": words, "grown_holders_in_order": grew, "count_before_inclusive": dict(counts), "chosen": None}


def complementary_timeline(base, prefix, suffix, holder, originals, targets):
    current = list(base + prefix)
    observations, event = [], None
    full_mask = sum(1 << x for x in originals)
    with Cadical195(bootstrap_with=list(clauses(current))) as solver:
        for offset in range(len(suffix) + 1):
            if offset:
                addition = suffix[offset - 1]
                new = set(addition) - set(names(current))
                current.append(addition)
                for clause in clauses((addition,)):
                    solver.add_clause(clause)
            signed = [signed_bin(solver, originals, word, holder) for word in targets]
            m, opposite = (pair[0] for pair in signed)
            require(opposite == (m & 1) * 2 + (m >> 1), "Complementary inputs have asymmetric signed evolution")
            ordinal = len(prefix) + offset
            observations.append([ordinal, m, opposite])
            for expected, (_, states) in zip(targets, signed, strict=True):
                require(all(state & full_mask == expected and (state >> holder) & 1 == bit
                            and all(admitted(state, k) for k in current) for bit, state in states.items()),
                        "A signed prefix model does not satisfy the declared original word and every actual law")
            if m != 3:
                require(offset and not new and event is None and offset == len(suffix),
                        "The recorder ended after its earliest event or credited a fresh third for losing an older sign")
                event = {"birth": ordinal, "outcome": "erased" if m == 0 else "fixed", "raw_offer": addition,
                         "already_held_pairs": sorted({p for k in current[:-1] for p in combinations(k, 2)} & set(combinations(addition, 2))),
                         "touches_holder": holder in addition}
    require(observations[0][1:] == [3, 3], "The continuation began from a different signed state")
    return {"event": event, "prefix_masks": observations,
            "final_witnesses": [{str(bit): hex(state) for bit, state in models.items()} for _, models in signed],
            "sign_queries": 4 * len(observations), "all_four_sign_ledger_sha256": exact.stamp(observations)}
