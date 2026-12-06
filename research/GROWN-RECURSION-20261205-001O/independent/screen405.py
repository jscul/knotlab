"""Recompute the earlier six-source screen by projecting only the closed b66 rosters."""

from collections import Counter
from contextlib import ExitStack
from itertools import combinations
from time import perf_counter

from source405 import AXES, I, I_SEAL, PREVIOUS, ROUTES, SIGNS, save
from source398 import fresh_status, opening
from chronology370 import names
from pilot394 import spellings
from relations370 import Project, blocked, digest, held, read_at, require
from replay385 import equal
from score398 import exact_payments


def supports_s(board, older_units, u, anchor, y):
    """Requiring the not-yet-written fresh name to be 1 leaves these old assignments."""
    return (board.obtain((), "", older_units + held((u,), "0")) is not None
            or board.obtain((), "", older_units + held((anchor,) if y is None else (anchor, y), "0" if y is None else "00")) is not None)


def at_new_name(old, anchor, current, partner=None):
    """The fresh law or two fresh laws always project back to every old state."""
    names0 = sorted(names(old))
    v = max(names0) + 1
    new_pairs = {tuple(sorted((anchor, current)))}
    if partner is not None:
        new_pairs.add(tuple(sorted((partner, current))))
    with Project(old) as prior:
        for a, b in combinations(names0, 2):
            for bits in ("00", "01", "10", "11"):
                if (a, b) in new_pairs and bits == "11":
                    continue
                if not supports_s(prior, held((a, b), bits), current, anchor, partner):
                    return {"passes": False, "triple": (a, b, v), "missing": bits + "1"}
    return {"passes": True, "tested_old_pairs": len(names0) * (len(names0) - 1) // 2}


def first_candidate_rows(root, actual, arms):
    slots = AXES
    old_word = root["configuration"]["words"][0]
    signs = {"R66": SIGNS[0], **root["configuration"]["alignment"][old_word]}
    axes = root["configuration"]["axes"] | {"R66": AXES}
    cut_rosters = {k: arms[k].arm.bare for k in PREVIOUS} | {"omit_66": actual[:-1]}
    physical_pairs = set(spellings(actual[:-1]))
    for arm in arms.values():
        comparisons = spellings(arm.arm.paid)
        physical_pairs = {pair for pair in physical_pairs if arm.arm.names(pair) in comparisons}
    signed, misses = [], Counter()
    with ExitStack() as stack:
        intact = stack.enter_context(Project(actual))
        cut = {k: stack.enter_context(Project(stage)) for k, stage in cut_rosters.items()}
        bypass = {k: stack.enter_context(Project(stage, blocked(axes[basis], (signs[basis],))))
                  for k, stage in cut_rosters.items() for basis in (ROUTES[k],)}
        for u in slots:
            retained = tuple(x for x in slots if x != u)
            pins = held(retained, "000")
            require(intact.obtain((u,), "0", pins) is None and intact.obtain((u,), "1", pins) is not None,
                    "The source all-zero retained sector no longer forces its current reading's positive holder")
            anchors = sorted(next(x for x in pair if x != u) for pair in physical_pairs if u in pair)
            for a in anchors:
                if not supports_s(intact, pins, u, a, None):
                    misses["no_word_before_close"] += 1
                    continue
                for y in sorted(names(actual) - {a, u}):
                    if supports_s(intact, pins, u, a, y):
                        misses["still_allows_word"] += 1
                        continue
                    audits = {role: supports_s(q, pins, u, a, y) and not supports_s(bypass[role], pins, u, a, y) for role, q in cut.items()}
                    if all(audits.values()):
                        signed.append((u, a, y))
                    else:
                        misses["wrong_or_missing_ancestral_return"] += 1
    return signed, misses


def whole_stage_screen(arms, u, a, y, intro_cache):
    outcomes = {}
    for role, comparison in arms.items():
        mapped = comparison.arm
        stage = mapped.paid
        payer = mapped.names(tuple(sorted((a, u))))
        if payer not in spellings(stage):
            outcomes[role] = {"passes": False, "why": "no exact introductory payer", "mapped_pair": payer}
            continue
        a0, u0, y0 = mapped.names((a, u, y))
        key = role, u0, a0
        if key not in intro_cache:
            intro_cache[key] = at_new_name(stage, a0, u0)
        if not intro_cache[key]["passes"]:
            outcomes[role] = intro_cache[key] | {"when": "intro"}
            continue
        # The pair for the final write consists of the current and fresh holders.
        # It is held by the just-introduced law in every comparison.
        outcomes[role] = at_new_name(stage, a0, u0, y0) | {"when": "closing"}
    return outcomes


def prior_six():
    root = opening()
    saved = read_at(I_SEAL, f"artifacts/{I}/{I}-E001_next_grown/census.json.gz")
    found = []
    for receipt in (r for r in saved["all_donors"] if r["witnesses"]):
        payer0 = tuple(receipt["introduction"]["offer"]["held_pair"])
        intro, interim, controls, _ = fresh_status(root, payer0, crosscheck_all=True)
        require(all(v["passes"] for v in controls.values()), "The sealed I introduction is wrongly included")
        before = root["stage"] + (intro,)
        for qualifies in receipt["witnesses"]:
            k = tuple(qualifies["offer"]["knot"])
            pair = tuple(qualifies["offer"]["held_pair"])
            arms, votes = exact_payments(interim, 66, k, pair)
            require(all(r["passes"] for r in votes.values()), "A sealed I source loses a required whole-stage word")
            actual = before + (k,)
            equal(digest(actual), qualifies["offer"]["stage_sha256"], "the nominated closed b66 source")
            signed, losses = first_candidate_rows(root, actual, arms)
            yes, entries, memo = [], [], {}
            for u, a, y in signed:
                votes = whole_stage_screen(arms, u, a, y, memo)
                survives = all(q["passes"] for q in votes.values())
                if survives:
                    yes.append((u, a, y))
                entries.append({"u": u, "a": a, "y": y, "why": {k: q for k, q in votes.items() if not q["passes"]}, "passes": survives})
            anchor = payer0[0]
            expected = (4, 20, 26) if anchor == 1 else (2, 4, 25, 26)
            equal((len(signed), yes), (11 if anchor == 1 else 10, [(48, anchor, y) for y in expected]),
                  f"the published six-source signed census and original closing partners, independently found {len(signed)} and {yes}")
            explanation = None
            if (intro, k) == ((1, 47, 48), (44, 47, 48)):
                require((48, 1, 27) in signed, "The nominated grown alternative was not available in the earlier signed screen")
                with Project(actual) as exact:
                    sectors = [bits for bits in ("00", "01", "10", "11") if exact.obtain((1, 27), bits, held((12, 48), "01")) is not None]
                equal(sectors, ["01", "10", "11"], "the source-only exact three-word obstruction for a grown closing alternative")
                explanation = {"u": 48, "a": 1, "y": 27, "old_pins": ((12, 48), "01"), "old_partner_values": sectors,
                               "unavailable_new_word": ((12, 48, 49), "011")}
            found.append({"intro": intro, "close": k, "source_sha256": digest(actual), "all_aligned_signed": len(signed),
                          "tested_held_options": entries, "eligible_original_closers": yes, "pruning": losses, "grown_alternative_example": explanation})
    require(len(found) == 6, "The prior source-only audit loses one actually certified b66 path")
    return found


if __name__ == "__main__":
    tick = perf_counter()
    rows = prior_six()
    out = {"I_source_seal": I_SEAL, "closed_prefixes_only": True, "no_new_written_rosters_or_random_draws": True,
           "rows": rows, "runtime_seconds": round(perf_counter() - tick, 3)}
    print(save("closed_six_screen405.json.gz", out, zipped=True))
    print(out["runtime_seconds"], [(d["all_aligned_signed"], d["eligible_original_closers"]) for d in rows])
