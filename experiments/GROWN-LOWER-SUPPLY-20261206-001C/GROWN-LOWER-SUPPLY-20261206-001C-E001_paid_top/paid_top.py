"""Dynamic-width adaptations of the verified ternary and private-lift controls."""

from itertools import combinations
from pathlib import Path
import sys

from role_menu import law, laws, offer, realizes, require, signed_word, without


ROOT = Path(__file__).resolve().parents[3]
PRIOR = ROOT / "research/DEEPER-GROWN-JOINS-20261206-001/recursive"
sys.path.insert(0, str(PRIOR))
from paid import Refused, Tables, advance, gate, held_pairs, lift, rename, shifted


def first_fresh_obstruction(stage, move):
    """If two old knots on one pair force both sponsors equal, its fresh triple loses a mixed word."""
    payer, fresh, introduces = move
    if not introduces:
        return None
    x, y = payer
    a = {tuple(v for v in k if v != x) for k in stage if x in k and y not in k}
    b = {tuple(v for v in k if v != y) for k in stage if y in k and x not in k}
    common = a & b
    if common:
        pair = min(common)
        return {"failure": "fresh_common_forcing_pair", "knot": law(move), "blocked_triple": (*pair, fresh),
                "absent_word": "001", "old_witnessing_knots": (tuple(sorted((*pair, x))), tuple(sorted((*pair, y))))}
    return None


def run(base, tape, *, cut=None, native=False):
    """Stop at the first unchanged physical payer failure, even if aliases exist."""
    dropped_lower, dropped_birth = (None, None) if cut is None else cut
    stage = tuple(base) if dropped_lower is None else without(base, dropped_lower)
    transcript = []
    if native:
        base_gate = gate(tuple(sorted(stage)), ())
        if not base_gate["passes"]:
            return {"passes": False, "first_refusal": {"birth": 0, "failure": "whole_stage_missing_word", "native": base_gate}, "trace": ()}
    for age, move in enumerate(tape, 1):
        if age == dropped_birth:
            continue
        try:
            possible, row = advance(stage, move, age, "retained_actual_offer")
            obstruction = first_fresh_obstruction(stage, move)
            if obstruction:
                raise Refused(row | obstruction)
            if native:
                check = gate(tuple(sorted(possible)), ())
                if not check["passes"]:
                    raise Refused(row | {"failure": "whole_stage_missing_word", "native": check})
                row["native"] = check
        except Refused as failure:
            alternatives = tuple(p for p in combinations(law(move), 2) if p != move[0] and p in held_pairs(stage))
            return {"passes": False, "first_refusal": failure.row | {"alternative_pairs": alternatives}, "trace": transcript}
        transcript.append(row)
        stage = possible
    return {"passes": True, "stage": stage, "trace": transcript}


def matched_fork(n, prefix, marked, age, tail, anchor, axes, expected, tables, models, *, earlier=()):
    """Build true and fresh replacements with the previous exact payment/decoding kernel."""
    pivot = max(v for k in prefix for v in k) + 1
    require(pivot >= n and not marked[2], "A matched comparison must replace a previously grown old-name write")
    p, q = pivot, pivot + 1
    encoded_axes = rename(axes, pivot)
    stage, sponsorship = prefix, []
    info = {"anchor": anchor, "private": (p, q), "lift_opposite_real_names": (anchor[0], marked[1]), "mark_age": age,
            "encoded_axes": encoded_axes}
    try:
        for move, only in ((offer(anchor, p, True), (p,)), (offer((anchor[0], p), q, True), (p, q))):
            stage, step = advance(stage, move, age, "private_sponsor", only)
            sponsorship.append(step)
    except Refused as failure:
        return info | {"passes": False, "first_refusal": failure.row, "sponsors": sponsorship}
    arms, endpoints = {}, {}
    for arm, replacement in (("true", marked), ("fresh", offer((p, q), marked[1], False))):
        current, transcript = stage, []
        try:
            current, step = advance(current, replacement, age, arm, (p, q))
            transcript.append(step)
            for later, actual in tail:
                current, step = advance(current, shifted(actual, pivot), later, "retained_actual_offer", (p, q))
                transcript.append(step | {"actual_real_payer": actual[0], "actual_real_third": actual[1]})
            literal = tuple(k for k in current if p not in k and q not in k)
            decoded = tuple(rename(k, pivot) for k in expected[arm])
            require(sorted(literal) == sorted(decoded), "A private comparison did not retain the exact real laws")
            comparison = tables.compare(current, encoded_axes, expected[arm], axes)
        except Refused as failure:
            arms[arm] = {"passes": False, "trace": transcript, "first_refusal": failure.row}
            continue
        lifted_rows = []
        for row in models[arm]:
            real = int(row["state"], 16)
            final = real
            for level in (*earlier, info):
                final = lift(final, level)
            width_mask = (1 << n) - 1
            require(real & width_mask == final & width_mask and realizes(current, final)
                    and signed_word(final, encoded_axes) == row["word"], "The private lift failed to preserve a complete signed original witness")
            lifted_rows.append({"word": row["word"], "original": hex(real & width_mask), "real": hex(real), "paid_state": hex(final),
                                "classification": row["classification"]})
        arms[arm] = {"passes": True, "trace": transcript, "comparison": comparison, "lifted": lifted_rows}
        endpoints[arm] = current
    return info | {"passes": all(a["passes"] for a in arms.values()), "sponsors": sponsorship, "arms": arms, "endpoints": endpoints}


def matched(n, prefix, marked_choices, age, tail, axes, expected, tables, models, *, earlier=(), preferred=()):
    """First passing anchor in the chosen fixed order, recording each refusal before it."""
    if max(v for k in prefix for v in k) < n - 1:
        return {"passes": False, "failure": "original_namespace_loses_last_label_before_private_fork", "attempts": ()}
    held = held_pairs(prefix)
    trials = []
    for marked in marked_choices:
        used = set(axes) | set(marked[0]) | {marked[1]}
        anchors = tuple(p for p in sorted(held) if p[1] < n and not used.intersection(p))
        order = tuple(p for p in preferred if p in anchors) + tuple(p for p in anchors if p not in preferred)
        for pair in order:
            fork = matched_fork(n, prefix, marked, age, tail, pair, axes, expected, tables, models, earlier=earlier)
            if fork["passes"]:
                return fork | {"reinstall_payer": marked[0], "earlier_refusals": trials}
            trials.append({"anchor": pair, "reinstall_payer": marked[0], "prep": fork.get("first_refusal"),
                           "arms": {k: a.get("first_refusal") for k, a in fork.get("arms", {}).items() if not a["passes"]}})
    return {"passes": False, "failure": "no_retained_actual_paid_match", "attempts": trials}


def short(fork):
    return {key: value for key, value in fork.items() if key != "endpoints"}


def literal_returns(base, tape, signed, interventions):
    """Inherit a removed knot's two newly required words from its terminal cut witness."""
    intact = run(base, tape, native=True)
    if not intact["passes"]:
        return {"passes": False, "failed_role": "intact", "literal": {"intact": intact}}
    rows = {"intact": intact}
    for label, (i, age) in interventions.items():
        actual = run(base, tape, cut=(i, age))
        if not actual["passes"]:
            return {"passes": False, "failed_role": label, "literal": rows | {label: actual}}
        old = base[i] if i is not None else law(tape[age - 1])
        recorded = tuple(s["cuts"][label]["crossed"] for s in signed)
        masks = (1 << (max(v for k in actual["stage"] for v in k) + 1)) - 1
        cut_states = (recorded[0], hex(masks ^ int(recorded[0], 16)))
        require(all(state and realizes(actual["stage"], int(state, 16)) for state in recorded), "The original signed cut witness changed")
        require(all(state and realizes(actual["stage"], int(state, 16)) and not realizes((old,), int(state, 16)) for state in cut_states),
                "A terminal return does not witness the removed knot's newly free monochromes")
        require({signed_word(int(state, 16), old) for state in cut_states} == {"000", "111"}, "The two cut witnesses do not cover both new ternary words")
        rows[label] = actual | {"native_cut_justification": {"omitted": old, "witnesses": cut_states,
                                                            "other_required_words_inherited_from_the_checked_intact_prefixes": True}}
    return {"passes": True, "literal": rows}


def controls(n, base, tape, axes, signed, interventions, *, nested=True, preferred=()):
    raw = literal_returns(base, tape, signed, interventions)
    if not raw["passes"]:
        return raw | {"stage": "literal"}
    tables, final, earlier, nested_final = Tables(), {}, {}, {}
    real = raw["literal"]
    intact = real["intact"]["stage"]
    age = len(tape)

    def evidence(label, true):
        found = []
        for row in signed:
            w = row["word"]
            if label == "intact":
                state, word = (row.get("after_sibling"), row.get("sibling_word")) if true else (row["before"], w)
            else:
                state, word = row["cuts"][label]["crossed"], w
            if state:
                found.append({"state": state, "word": word, "classification": label})
        return found

    for label, row in real.items():
        stage = row["stage"]
        model = {"true": evidence(label, True), "fresh": evidence(label, False)}
        fork = matched(n, stage[:-1], (tape[-1],), age, (), axes, {"true": stage, "fresh": stage[:-1]}, tables, model, preferred=preferred)
        final[label] = short(fork)
        if not fork["passes"]:
            return raw | {"passes": False, "stage": "final_fork", "failed_role": label, "final_forks": final}
    for label, (lower, birth) in interventions.items():
        if lower is not None:
            prefix = without(base, lower)
            omitted = base[lower]
            bodies = tuple(p for p in combinations(omitted, 2) if p in held_pairs(prefix))
            choices = tuple(offer(p, next(iter(set(omitted) - set(p))), False) for p in bodies)
            mark = 0
        else:
            prefix = base + laws(tape[:birth - 1])
            choices = (tape[birth - 1],)
            mark = birth
        before_omitted = real[label]["stage"]
        models = {"true": evidence("intact", True), "fresh": evidence(label, True)}
        fork = matched(n, prefix, choices, mark, tuple(enumerate(tape[mark:], mark + 1)), axes,
                       {"true": intact, "fresh": before_omitted}, tables, models, preferred=preferred)
        earlier[label] = short(fork)
        if not fork["passes"]:
            return raw | {"passes": False, "stage": "earlier_reinstallation", "failed_role": label, "final_forks": final, "earlier_forks": earlier}
        if not nested:
            continue
        for kind, endpoint in fork["endpoints"].items():
            name = "intact" if kind == "true" else label
            mapped_top = shifted(tape[-1], fork["private"][0])
            model = {"true": evidence(name, True), "fresh": evidence(name, False)}
            top = matched(n, endpoint[:-1], (mapped_top,), age, (), fork["encoded_axes"], {"true": endpoint, "fresh": endpoint[:-1]},
                          tables, model, earlier=(fork,), preferred=preferred)
            nested_final[label + "_" + kind] = short(top)
            if not top["passes"]:
                return raw | {"passes": False, "stage": "nested_final_fork", "failed_role": label + "_" + kind,
                              "final_forks": final, "earlier_forks": earlier, "nested_forks": nested_final}
    return raw | {"passes": True, "final_forks": final, "earlier_forks": earlier, "nested_forks": nested_final,
                  "entire_decoded_tables": tables.unique, "decoded_table_comparisons": tables.comparisons}
