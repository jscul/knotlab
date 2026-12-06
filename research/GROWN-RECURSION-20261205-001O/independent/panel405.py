"""Independent signed and whole-stage tests for the frozen alternating writes."""

from itertools import product

from source405 import AXES, ROUTES, START, archived_source
from origin387 import origin
from original_domain import originals
from payment381 import audit_layout, matched_N
from relations370 import FLIP, Project, blocked, digest, held, literal_state, require, word
from replay379 import native
from score398 import ORIGINAL_MASK, ORIGINALS, change, exact_payments
from retained_originals import Comparison
from screen405 import at_new_name


ODD = (4, 20, 26)
EVEN = (44, 45, 46)
RULES = tuple(product(ODD, EVEN))
ANCESTRAL_MOVERS = {"bare_K": 44, "omit_mark": 45, "omit_second": 46, "omit_64": 47, "omit_66": 48}


def ref_roster(triple):
    return tuple(sorted(triple))


def axes_for(holder):
    return AXES[:1] + (holder,) + AXES[2:]


def sign_pair(rung):
    marker = "0100" if rung % 2 else "0000"
    return marker, marker.translate(FLIP)


def enumerated_originals(stage, axes, w):
    with Project(stage) as q:
        return originals(q, axes, w)


def pinned_mates(cut, original_returns, before_board, after_board, target, value, taken_name, expected_char):
    points = {}
    for original, returned in sorted(original_returns.items()):
        require(word(returned, (taken_name,)) == expected_char, "An older mate starts outside the aligned signed word")
        pins = held(ORIGINALS, word(original, ORIGINALS))
        if taken_name in target:
            target_word = change(value, target.index(taken_name))
            twin_side = after_board.obtain(target, target_word, pins)
            earlier = None
        else:
            target_word = change(value, 1)
            pair = held((taken_name,), expected_char.translate(FLIP))
            twin_side = after_board.obtain(target, target_word, pins + pair)
            earlier = before_board.obtain(target, value, pins + pair)
        if twin_side is not None:
            require(twin_side & ORIGINAL_MASK == original and word(twin_side, (taken_name,)) == expected_char.translate(FLIP),
                    "A matched original failed to reverse the actual older holder")
        if earlier is not None:
            require(earlier & ORIGINAL_MASK == original and word(earlier, (taken_name,)) == expected_char.translate(FLIP),
                    "The prewrite same-new-holder sensitivity has another original or older value")
        points[hex(original)] = {"removed_state": literal_state(returned, cut, target, value),
                                 "intact_matched": None if twin_side is None else hex(twin_side),
                                 "earlier_same_new_holder": None if earlier is None else hex(earlier)}
    return {"matched_count": sum(q["intact_matched"] is not None for q in points.values()),
            "pre_same_new_holder_count": sum(q["earlier_same_new_holder"] is not None for q in points.values()),
            "witnesses": points}


def signed_read(before, after, arms, fixed, motion, axes, values, targets):
    signed = {}
    with Project(before) as live_before, Project(after) as live_after:
        for i, val in enumerate(values):
            checks, authentic, signature = {}, {}, {}
            sibling = change(val, 1)
            exact_originals = enumerated_originals(before, axes, val)
            present = {}
            for original, x in sorted(exact_originals.items()):
                y = live_after.obtain(axes, sibling, held(ORIGINALS, word(original, ORIGINALS)))
                require(y is None or y & ORIGINAL_MASK == original, "A successor's original sibling changes the initial assignment")
                present[hex(original)] = {"before": hex(x), "after_sibling": None if y is None else hex(y)}
            checks["all_original_siblings"] = bool(exact_originals) and all(x["after_sibling"] is not None for x in present.values())
            for role, w in fixed.items():
                omitted = arms[role].arm.bare
                want = targets[i][role]
                removed, = [k for k in after if k not in omitted]
                got = enumerated_originals(omitted, axes, val)
                with Project(omitted, blocked(w, (want,))) as q:
                    alternative = q.obtain(axes, val)
                right = bool(got) and alternative is None
                checks[role + "_signed"] = right
                authentic[role] = {"count": len(got), "expected_earlier_word": want, "exact": right, "earlier_axes": w,
                                   "original_ids": sorted(map(hex, got)),
                                   "witness": None if not got else literal_state(next(iter(got.values())), omitted, axes, val, removed),
                                   "bypass": None if alternative is None else {"state": literal_state(alternative, omitted, axes, val, removed),
                                                                               "earlier_word": word(alternative, w)}}
                if role in motion:
                    pin = motion[role]
                    bit = want[w.index(pin)]
                    rays = pinned_mates(omitted, got if right else {}, live_before, live_after, axes, val, pin, bit)
                    signature[role] = rays
                    checks[role + "_matched_reversal"] = bool(rays["matched_count"])
            signed[val] = {"gates": checks, "original_siblings": present, "ancestral_restorations": authentic, "paired": signature}
    checks = {label: all(v["gates"][label] for v in signed.values()) for label in signed[values[0]]["gates"]}
    sensitive = checks["bare_K_matched_reversal"]
    qualifies = all(passed for gate_name, passed in checks.items() if gate_name != "bare_K_matched_reversal")
    return {"missing": values, "axes": axes, "all_primary_signed": qualifies, "older_58_sensitivity": sensitive, "gates": checks, "signs": signed}


def include_local(before, actual, close, pay, axes, rung):
    o = origin()
    trial, trace = matched_N(before, close, pay, o["source"], o["repeated"], axes)
    if trial is None:
        return {}, trace
    require(trial["omit_N"].bare == before and trial["fresh_null"].bare == before and trial["fresh_true"].bare == actual,
            "The matched fresh forks changed retained real laws or dropped the wrong close")
    birth = START + 2 * rung
    roles = {f"omit_{birth}": "omit_N", f"fresh_true_{birth}": "fresh_true", f"fresh_null_{birth}": "fresh_null"}
    arms = {k: Comparison(trial[name]) for k, name in roles.items()}
    trace["independently_symbolic_lifts"] = {k: audit_layout(q.arm) for k, q in arms.items()}
    return arms, trace


def step_certificate(root, persist, prior, odd, even, rung):
    before = prior
    u, v = 48 + rung - 1, 48 + rung
    a, y = 1, odd if rung % 2 else even
    intro, intra = ref_roster((a, u, v)), (a, u)
    close, payer = ref_roster((y, u, v)), (u, v)
    mid, actual = before + (intro,), before + (intro, close)
    age1, age2 = START + 2 * rung - 1, START + 2 * rung
    assert v == max(max(k) for k in before) + 1
    q1, votes1 = exact_payments(persist, age1, intro, intra)
    doc = {"rung": rung, "before": digest(before), "middle": digest(mid), "after": digest(actual), "direction": (odd, even),
           "intro": (age1, intro, intra), "close": (age2, close, payer), "intro_payments": votes1,
           "first_failure": None, "qualifies": False}
    failures = [name for name, v in votes1.items() if not v["passes"]]
    if failures:
        doc["first_failure"] = {"when": "intro", "roles": failures}
        for label in failures:
            if votes1[label]["reason"] != "required_word_absent":
                continue
            a0, u0 = persist[label].arm.names((a, u))
            probe = at_new_name(persist[label].arm.paid, a0, u0)
            require(not probe["passes"], "A fresh whole-stage refusal is absent under the independent old-state condition")
            doc.setdefault("old_state_ternary_refusals", {})[label] = probe
        return doc, None
    q2, votes2 = exact_payments(q1, age2, close, payer)
    doc["closing_payments"] = votes2
    failures = [name for name, v in votes2.items() if not v["passes"]]
    if failures:
        doc["first_failure"] = {"when": "close", "roles": failures}
        for label in failures:
            if votes2[label]["reason"] != "required_word_absent":
                continue
            a0, u0, y0 = persist[label].arm.names((a, u, y))
            probe = at_new_name(persist[label].arm.paid, a0, u0, y0)
            require(not probe["passes"], "The scheduled closing veto disagrees with the independent old-state projection")
            doc.setdefault("old_state_ternary_refusals", {})[label] = probe
        return doc, None
    axes, lost = axes_for(v), sign_pair(rung)
    with Project(mid) as b, Project(actual) as c:
        w0, w1 = b.table(axes), c.table(axes)
    doc["exact_projection"] = {"axes": axes, "pre": sorted(w0), "post": sorted(w1), "lost": sorted(w0.keys() - w1.keys())}
    if len(w0) != 16 or len(w1) != 14 or sorted(w0.keys() - w1.keys()) != list(lost):
        doc["first_failure"] = {"when": "reading", "roles": ["physical"]}
        return doc, None
    native(axes, w1, 1)
    fixed = {k: root["axes"][v] for k, v in ROUTES.items()}
    extras = {f"omit_{START + 2 * i}": i for i in range(1, rung)}
    fixed |= {role: axes_for(48 + i) for role, i in extras.items()}
    motions = ANCESTRAL_MOVERS | {role: 48 + i for role, i in extras.items()}
    expected = [{k: root["alignment"][w][v] for k, v in ROUTES.items()} |
                {role: sign_pair(i)[sel] for role, i in extras.items()}
                for sel, w in enumerate(sign_pair(0))]
    try:
        measured = signed_read(mid, actual, q2, fixed, motions, axes, lost, expected)
    except KeyError as e:
        raise ValueError(f"A signed reading lacks a registered old comparison on rung {rung}") from e
    doc["signed"] = measured
    if not measured["all_primary_signed"]:
        doc["first_failure"] = {"when": "signed", "roles": [k for k, ok in measured["gates"].items() if not ok and k != "bare_K_matched_reversal"]}
        return doc, None
    local, proof = include_local(mid, actual, close, payer, axes, rung)
    doc["new_local_comparison"] = proof
    if not local:
        doc["first_failure"] = {"when": "matched_fork", "roles": ["fresh_true", "fresh_null"]}
        return doc, None
    doc["qualifies"] = True
    return doc, q2 | local


def schedule(odd, even, rung_bound=4):
    require((odd, even) in RULES and 1 <= rung_bound, "A new schedule or an empty range is outside O")
    root = archived_source()
    stage, arms = root["stage"], root["arms"]
    results = []
    for rung in range(1, rung_bound + 1):
        saved, after = step_certificate(root, arms, stage, odd, even, rung)
        results.append(saved)
        if after is None:
            break
        arms = after
        stage += (saved["intro"][1], saved["close"][1])
    return {"schedule": (odd, even), "evaluated_rungs": len(results), "full_surviving_finite_prefix": all(r["qualifies"] for r in results),
            "first_failed": next((r["first_failure"] for r in results if r["first_failure"] is not None), None), "rungs": results}
