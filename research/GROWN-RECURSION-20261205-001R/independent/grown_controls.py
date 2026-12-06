"""Literal signed returns, complete originals and independent paid comparisons."""

from itertools import combinations

from pysat.solvers import Glucose4

from grown_census import Cover, FLIP, LOWER_WIDTH, cnf, pins, witness, word
from grown_inputs import digest, require


ORIGINALS = tuple(range(LOWER_WIDTH))
ORIGINAL_MASK = (1 << LOWER_WIDTH) - 1


def remove(stage, indices):
    omitted = set(indices)
    return tuple(knot for i, knot in enumerate(stage) if i not in omitted)


def read_state(stage, assumptions=(), extra=()):
    width = max(max(max(k) for k in stage) + 1, max(map(abs, assumptions), default=0))
    with Glucose4(bootstrap_with=cnf(stage) + list(extra)) as board:
        return hex(witness(board, width)) if board.solve(assumptions=assumptions) else None


def own_word(bits, axes, target):
    expected = dict(zip(axes, target, strict=True))
    return all(v not in expected or bit == expected[v] for v, bit in bits.items())


def complement(w):
    return w.translate(FLIP)


def flip(w, index):
    return w[:index] + complement(w[index]) + w[index + 1:]


def orientations(next_axes, next_loss, earlier_axes, earlier_loss):
    require(len(next_loss) == len(earlier_loss) == 2 and next_loss[1] == complement(next_loss[0])
            and earlier_loss[1] == complement(earlier_loss[0]), "Both losses must name complementary words")
    return [dict(zip(next_loss, choice, strict=True)) for choice in (earlier_loss, earlier_loss[::-1])
            if all(own_word(dict(zip(next_axes, later, strict=True)), earlier_axes, earlier)
                   for later, earlier in zip(next_loss, choice, strict=True))]


def route(stage, axes, target, ancestor, expected):
    """Measure any return and falsify exclusivity with one mismatching full state."""
    current, older = pins(axes, target), pins(ancestor, expected)
    supported = read_state(stage, current)
    if supported is None:
        return {"return": None, "aligned": None, "bypass": None, "exclusive": False}
    aligned = read_state(stage, current + older)
    bypass = read_state(stage, current, ([-lit for lit in older],))
    return {"return": supported, "aligned": aligned, "exclusive": aligned is not None and bypass is None,
            "bypass": None if bypass is None else {"state": bypass, "older_word": word(int(bypass, 16), ancestor)}}


def signed(stage, axes, loss, ancestor, alignment):
    return {w: route(stage, axes, w, ancestor, alignment[w]) for w in loss}


def literal(stage, axes, loss):
    return {w: read_state(stage, pins(axes, w)) for w in loss}


def points(state):
    return [i + 1 if state & (1 << i) else -i - 1 for i in ORIGINALS]


def originals(stage, assumptions):
    """Block complete lower inputs, quantifying away all grown and private distinctions."""
    width = max(max(max(k) for k in stage) + 1, max(map(abs, assumptions), default=0), LOWER_WIDTH)
    representatives = {}
    with Glucose4(bootstrap_with=cnf(stage)) as board:
        while board.solve(assumptions=assumptions):
            state = witness(board, width)
            o = state & ORIGINAL_MASK
            require(o not in representatives, "Blocking all original literals could not revisit the same input")
            board.add_clause([-p for p in points(o)])
            representatives[o] = hex(state)
    return representatives


def matched_originals(stage, originals_to_match, assumptions):
    width = max(max(max(k) for k in stage) + 1, max(map(abs, assumptions), default=0), LOWER_WIDTH)
    with Glucose4(bootstrap_with=cnf(stage)) as board:
        return {o: hex(witness(board, width)) for o in sorted(originals_to_match)
                if board.solve(assumptions=points(o) + list(assumptions))}


def complete_siblings(before, after, axes, losses, holder):
    report = {}
    position = axes.index(holder)
    for missing in losses:
        cohort = originals(before, pins(axes, missing))
        alternative = flip(missing, position)
        survived = matched_originals(after, cohort, pins(axes, alternative))
        report[missing] = {"intact_word": alternative, "before_count": len(cohort), "after_count": len(survived),
                           "complete_before_originals": [hex(o) for o in sorted(cohort)], "passes": bool(cohort) and survived.keys() == cohort.keys(),
                           "counterexample_originals": [hex(o) for o in sorted(cohort.keys() - survived.keys())]}
    return report


def same_original_mate(before, after, erased, axes, loss, earlier, choice, holder, new_holder):
    """Use a single fixed original input. A retired older holder requires the dual reversal."""
    report = {}
    for missing in loss:
        old_word = choice[missing]
        returning = pins(axes, missing) + pins(earlier, old_word)
        restored = originals(erased, returning)
        if holder in axes:
            mate = pins(axes, flip(missing, axes.index(holder)))
            pre = None
        else:
            h_old = pins((holder,), complement(old_word[earlier.index(holder)]))
            mate = pins(axes, flip(missing, axes.index(new_holder))) + h_old
            pre = matched_originals(before, restored, pins(axes, missing) + h_old)
        got = matched_originals(after, restored, mate)
        report[missing] = {"return_count": len(restored), "post_mate_count": len(got), "passes": bool(got),
                           "pre_same_incoming_reversed_old_count": None if pre is None else len(pre),
                           "originals": [hex(o) for o in sorted(restored)],
                           "paired_originals": [hex(o) for o in got],
                           "first_pair": next(({"original": hex(o), "cut": restored[o], "intact": v} for o, v in got.items()), None)}
    return report


def active_names(stage):
    return sorted({v for k in stage for v in k})


def native_gate(stage, only=()):
    """Exact whole ternary obligations, or the new private part after a proved real lift."""
    active = active_names(stage)
    written = set(stage)
    require(len(stage) == len(written), "A payment repeats a previously written knot")
    cover = Cover(active[-1] + 1)
    signed_words = ("000", "001", "010", "011")
    checked, questions = 0, 0
    with Glucose4(bootstrap_with=cnf(stage)) as board:
        for axes in combinations(active, 3):
            if only and not set(only).intersection(axes):
                continue
            checked += 1
            a, b, c = axes
            for w in signed_words[axes in written:]:
                ba = cover.columns[a] ^ cover.columns[b]
                ca = cover.columns[a] ^ cover.columns[c]
                if (ba if w[1] == "1" else cover.population ^ ba) & (ca if w[2] == "1" else cover.population ^ ca):
                    continue
                questions += 1
                if not board.solve(assumptions=pins(axes, w)):
                    return {"passes": False, "triple": axes, "word": w, "checked_triples": checked, "sat_checks": questions}
                cover.add(witness(board, cover.width))
    return {"passes": True, "checked_triples": checked, "sat_checks": questions}


def held_pairs(stage):
    support = {}
    for i, knot in enumerate(stage):
        for pair in combinations(knot, 2):
            support.setdefault(pair, []).append(i)
    return support


def payment_row(stage, law, pair, birth, only=()):
    payers = held_pairs(stage)
    available = payers.get(pair, [])
    attempted = stage + (law,)
    active = active_names(stage)
    legal_names = set(law) - set(active) <= {active[-1] + 1} and set(pair) < set(law)
    gate = native_gate(attempted, only=only) if legal_names and available and law not in stage else None
    return {"birth": birth, "knot": law, "payer": pair, "payer_indices": available,
            "other_held_payers": [k for k in combinations(law, 2) if k != pair and k in payers],
            "passes": bool(gate and gate["passes"]), "gate": gate,
            "reason": None if gate and gate["passes"] else "native_words" if gate else "payer_or_typed_offer",
            "after_sha256": digest(attempted) if gate and gate["passes"] else None}


def literal_payment(base, events, *, lower_index=None, birth_cut=None, allow_alternates_before=None):
    """Separate a literal logical branch from its first physically unpaid birth."""
    require((lower_index is None) != (birth_cut is None), "Track one named literal omission at a time")
    origin = tuple(map(tuple, base))
    omitted = origin[lower_index] if lower_index is not None else tuple(events[birth_cut - 1]["knot"])
    stage = remove(origin, (lower_index,)) if lower_index is not None else origin
    start = 0 if lower_index is not None else birth_cut

    def removed_equal(current):
        # Unchanged required words are witnessed by the intact faithful prefix. The cut
        # makes just one written triple unwritten whenever its three names still exist.
        return (read_state(current, pins(omitted, "000")) is not None
                if set(omitted) <= set(active_names(current)) else True)

    first_gate_failure = 0 if start == 0 and not removed_equal(stage) else None
    first_missing, first_unpaid = None, None
    substitutions = []
    rows = []
    for event in events:
        age = event["birth"]
        if age == birth_cut:
            if not removed_equal(stage):
                first_gate_failure = age
            continue
        law, drawn = tuple(event["knot"]), tuple(event["held_pair"])
        found = held_pairs(stage)
        row = {"birth": age, "knot": law, "payer": drawn, "payer_indices": found.get(drawn, []),
               "other_held_payers": [p for p in combinations(law, 2) if p != drawn and p in found]}
        if not row["payer_indices"] and first_missing is None:
            first_missing = row
        if not row["payer_indices"]:
            if allow_alternates_before is not None and age < allow_alternates_before and row["other_held_payers"]:
                alternate = row["other_held_payers"][0]
                substitutions.append(row | {"registered_historical_alternate": alternate, "alternate_donors": found[alternate]})
            elif first_unpaid is None:
                first_unpaid = row
        stage += (law,)
        if age >= start and first_gate_failure is None and not removed_equal(stage):
            first_gate_failure = age
        rows.append(row)
    result = {"omitted": omitted, "lower_index": lower_index, "birth_cut": birth_cut,
            "passes": first_unpaid is None and first_gate_failure is None,
            "first_missing_actual_payer": first_missing, "first_whole_stage_failure": first_gate_failure,
            "failing_required_word": None if first_gate_failure is None else "000", "payments": rows,
            "real_literal_stage_sha256": digest(stage)}
    if allow_alternates_before is not None:
        result.update(first_unpaid_with_historical_aliases=first_unpaid, historical_substitutions=substitutions)
    return result


def read_map(values, pivot, count):
    return tuple(v + count if v >= pivot else v for v in values)


def local_match(prefix, event, forbidden):
    """Find the registered first original anchor with a legal matched true/neutral source."""
    drawn, law = tuple(event["held_pair"]), tuple(event["knot"])
    age, third = event["birth"], event["third"]
    p = max(active_names(prefix)) + 1
    q = p + 1
    require(third < p and law not in prefix, "The matched control is for an old-name closing write")
    anchored = [pair for pair in sorted(held_pairs(prefix)) if pair[1] < LOWER_WIDTH and set(pair).isdisjoint(forbidden)]
    trials = []
    for rank, (a, b) in enumerate(anchored, 1):
        one, two, null = (a, b, p), (a, p, q), (third, p, q)
        first = payment_row(prefix, one, (a, b), age, only=(p,))
        trial = {"rank": rank, "anchor": (a, b), "first": first}
        trials.append(trial)
        if not first["passes"]:
            continue
        second = payment_row(prefix + (one,), two, (a, p), age, only=(p, q))
        trial["second"] = second
        if not second["passes"]:
            continue
        context = prefix + (one, two)
        true = payment_row(context, law, drawn, age, only=(p, q))
        neutral = payment_row(context, null, (p, q), age, only=(p, q))
        trial.update(true=true, neutral=neutral)
        if true["passes"] and neutral["passes"]:
            # Removing the added three private knots leaves the literal real stage
            # in each arm. Setting p=1-a and q=1-third extends all its completions.
            return {"passes": True, "first_eligible_rank": rank, "eligible_anchors": len(anchored), "anchor": (a, b),
                    "private": (p, q), "projection_lift": ((p, a, 1), (q, third, 1)), "trials": trials,
                    "true_stage": context + (law,), "neutral_stage": context + (null,)}
    return {"passes": False, "eligible_anchors": len(anchored), "trials": trials}


def continue_matched(fork, events, literal_neutral):
    """Replay actual retained payers in each private arm with exact written-triple gates."""
    require(fork["passes"], "A failed local fork cannot be continued")
    p, q = fork["private"]
    results = {}
    for role in ("true", "neutral"):
        stage = fork[f"{role}_stage"]
        steps, failure = [], None
        for event in events:
            age = event["birth"]
            law, pair = (read_map(event[k], p, 2) for k in ("knot", "held_pair"))
            if role == "neutral" and literal_neutral["first_whole_stage_failure"] is not None and age >= literal_neutral["first_whole_stage_failure"]:
                failure = {"birth": age, "reason": "real_literal_omission_gate"}
                break
            move = payment_row(stage, law, pair, age, only=(p, q))
            steps.append(move)
            if not move["passes"]:
                failure = move
                break
            stage += (law,)
        results[role] = {"passes": failure is None, "first_failure": failure, "steps": steps, "stage": stage}
    return results


def introducing_match(base, events, age, holder):
    """Replace the actual introduction J by its registered two writes on the smaller endpoint."""
    event = events[age - 1]
    prefix = tuple(map(tuple, base)) + tuple(tuple(e["knot"]) for e in events[:age - 1])
    a, b = event["held_pair"]
    require(a < b and event["third"] == holder == max(active_names(prefix)) + 1
            and event["knot"] == [a, b, holder], "The separate introducing control uses a different real birth or payer")
    sponsor = ((a, b, holder), (a, holder, holder + 1))
    operations = [(age, h, law, pair) for h, law, pair in zip(("private_first", "real_holder_second"), sponsor,
                                                              ((a, b), (a, holder)), strict=True)]
    for e in events[age:]:
        mapped_pair = read_map(e["held_pair"], holder, 1)
        mapped_law = read_map(e["knot"], holder, 1)
        operations.append((e["birth"], "actual_retained", mapped_law, mapped_pair))
    stage, recorded = prefix, []
    for birth, role, law, payer in operations:
        checked = payment_row(stage, law, payer, birth) | {"role": role}
        recorded.append(checked)
        if not checked["passes"]:
            return {"passes": False, "first_failure": checked, "steps": recorded, "founder": holder,
                    "birth": age, "private_knot_pair": sponsor, "larger_real_holder": holder + 1}
        stage += (law,)
    bare = prefix + tuple(tuple(e["knot"]) for e in events[age:])
    private_rows = tuple(k for k in stage if holder in k)
    public_rows = tuple(k for k in stage if holder not in k)
    require(private_rows == sponsor and public_rows == tuple(read_map(k, holder, 1) for k in bare),
            "The two-write preparation changes real laws beyond removing the recorded introduction")
    return {"passes": True, "first_failure": None, "steps": recorded, "founder": holder,
            "birth": age, "private_knot_pair": sponsor, "larger_real_holder": holder + 1,
            "exact_projection_lift": ((holder, a, 1),), "true_real_history_without_introduction": bare, "stage": stage}
