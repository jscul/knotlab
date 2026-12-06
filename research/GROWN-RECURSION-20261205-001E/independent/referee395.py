"""Independently check legal two-write alternatives to the first unpaid comparison."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from fractions import Fraction
from functools import cache
import gzip
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations, product
import json
from pathlib import Path
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = HERE.parent.name
PRIOR = "GROWN-RECURSION-20261205-001C"
DESIGN = "79972580295c4e7a92f12466d043362bf2f87214"
C_SCIENCE = "d18b33d693108e15ca4c3eb80ff57fdabecdbb76"
SOURCE_AGE, FRESH, INTRO, USE = 129, 70, 130, 131
SOURCE_STREAM = 0
ACTUAL_PAIR, ACTUAL_LAW = (44, 46), (44, 46, FRESH)
FIXED_CLOSE, FIXED_PAYER, FIXED_H = (4, 68, FRESH), (4, 68), 68
EXPECTED_WORDS = ("0100", "1011")
PREDICTED_PAYER = (26, 46)
OLD_DONORS, SECOND_SPELLINGS = 306, 441
FAMILY = f"{TICKET}/{TICKET}-E001_twostep"
PRIOR_DATA = f"artifacts/{PRIOR}/{PRIOR}-E001_allholders/census.json.gz"

_spec = spec_from_file_location("c_all_holder_referee", ROOT / "research" / PRIOR / "independent" / "referee.py")
c = module_from_spec(_spec)
_spec.loader.exec_module(c)

from origin391 import MARK, digest, git_bytes, origin, require
from read391 import exact_candidate, mask_of
from relations370 import FLIP, Project, held, mask, obeys, word
from source391 import ROLE, omit


def held_pairs(stage):
    return {pair for law in stage for pair in combinations(law, 2)}


def mapped_donors(layout, payer):
    mapped = layout.names(payer)
    return tuple(i for i, law in enumerate(layout.paid) if set(mapped) < set(law))


@cache
def source():
    """Restore only the actual prefix through 129 and its 17 paid rosters."""
    case = origin()
    births = case["births"]
    arms = {key: arm.clone() for key, arm in case["roots"].items()}
    born = {}
    taken = SOURCE_AGE - MARK
    laws, events, steps, offers, refs = c.stage_window(case, SOURCE_STREAM, taken)
    for law, event, step in zip(laws, events, steps, strict=True):
        births = c.advance(case, births, arms, born, event, law, step)
    stage = case["base"] + births
    recorded_pairs = tuple(sorted(held_pairs(stage)))
    require(len(case["base"]) == 34 and len(births) == SOURCE_AGE and len(arms) == 17
            and arms["physical"].arm.paid == stage and all(not arm.first_failure for arm in arms.values())
            and set(born) == set(range(60, FRESH)) and len(recorded_pairs) == OLD_DONORS
            and set(v for law in stage for v in law) == set(range(FRESH)), "The fixed pre-130 roster or age-129 comparisons differ")
    return {"case": case, "births": births, "arms": arms, "born": born, "stage": stage, "payers": recorded_pairs,
            "evidence": {"stage_sha256": digest(stage), "held_pairs": len(recorded_pairs), "roles": tuple(arms), "born": born,
                         "paid_stage_sha256": {n: digest(a.arm.paid) for n, a in arms.items()}, "archive": refs,
                         "recorded_events_sha256": digest(events), "recorded_raw_draws_through_129": len(offers)}}


def add_fresh(fixed, payer):
    """Pay one candidate exactly in every layout and prove its real extension in each survivor."""
    law = (*payer, FRESH)
    moves, arms = c.gate_outcomes(INTRO, law, payer, fixed["arms"])
    before = fixed["stage"]
    cuts = omit(fixed["case"], fixed["births"])[1]
    projections = {}
    for role, a in arms.items():
        if not moves["roles"][role]["passes"]:
            continue
        prior, after = fixed["arms"][role].arm, a.arm
        literal_label = ROLE[role]
        physical_cut = before if literal_label == "intact" else cuts[literal_label][0]
        mapped = prior.names(law)
        new = prior.names((FRESH,))[0]
        require(prior.bare == physical_cut and after.bare == physical_cut + (law,) and after.paid == prior.paid + (mapped,)
                and all(new not in old for old in prior.paid) and all(v != new and real < FRESH for v, real, _ in prior.private_bits)
                and prior.private_bits == after.private_bits
                and mapped_donors(prior, payer) and held_pairs(prior.paid) == (held_pairs(after.paid) - {p for p in held_pairs(after.paid) if new in p}),
                f"Fresh write changes earlier real assignments or adds an old paying pair in {role}")
        projections[role] = {"mapped_fresh": new, "mapped_law": mapped, "prior_donors": mapped_donors(prior, payer),
                             "new_old_pairs": 0, "prior_projection_preserved": True, "new_stage_sha256": digest(after.paid)}
    return {"payer": payer, "knot": law, **moves, "fresh_extension": projections}, arms


def second_spellings(stage, new):
    """List every held spelling on an unwritten old-name knot that contains the just-added distinction."""
    held_now = held_pairs(stage)
    written = set(stage)
    result = set()
    for p, q in held_now:
        thirds = (v for v in range(new) if v not in (p, q)) if new in (p, q) else (new,)
        for third in thirds:
            law = tuple(sorted((p, q, third)))
            if law not in written:
                result.add((law, (p, q)))
    require(len(result) == SECOND_SPELLINGS, "A legal fresh introduction changes the denominator of second spellings")
    return tuple(sorted(result))


def scored_panel(fixed, births, born, law, h, words):
    axes = (46, h, 44, 58)
    before = fixed["case"]["base"] + births
    with Project(before) as early, Project(before + (law,)) as after:
        previous, later = early.table(axes), after.table(axes)
    missing = set(previous) - set(later)
    if len(previous) != 16 or len(later) != 14 or missing != set(words):
        return None
    return {"holder": h, "holder_birth": born[h], "axes": axes, "slot": c.SLOT, "words_lost": words,
            "before_mask": mask_of(previous), "after_mask": mask_of(later), "exact_16_to_14": True}


def named_control(fixed):
    laws, events, paid, raw, _ = c.stage_window(fixed["case"], SOURCE_STREAM, INTRO - MARK)
    event = events[-1]
    require(laws[-1] == ACTUAL_LAW and event["birth"] == INTRO and tuple(event["held_pair"]) == ACTUAL_PAIR
            and tuple(event["payer_roster_indices"]) == (98,) and raw[-1][0] == event["raw_draw"], "The positive physical control differs from the archive")
    fresh, arms = add_fresh(fixed, ACTUAL_PAIR)
    blocked = {role for role, move in fresh["roles"].items() if not move["passes"]}
    require(fresh["physical"] and blocked == {"bare_X", "framed_X_neutral"}
            and {c.attest391.role(role) for role, p in paid[-1]["arms"].items() if not p["passes"]} == blocked
            and all(not fresh["roles"][role]["donors"] for role in blocked), "The archive must stop exactly on the missing 65 pair")
    next_births = fixed["births"] + (ACTUAL_LAW,)
    born = fixed["born"] | {FRESH: INTRO}
    case = fixed["case"]
    panel = scored_panel(fixed, next_births, born, FIXED_CLOSE, FIXED_H, EXPECTED_WORDS)
    require(panel is not None, "The archived literal 16-to-14 loss is absent")
    signed = exact_candidate(case, next_births + (FIXED_CLOSE,), panel, {}, False)
    choices = set(combinations(FIXED_CLOSE, 2)) & held_pairs(fixed["stage"] + (ACTUAL_LAW,))
    require(choices == {FIXED_PAYER}, "The archived receiving law has a different payer set")
    funding, _ = c.gate_outcomes(USE, FIXED_CLOSE, FIXED_PAYER, arms)
    require(signed["gates"]["raw_strongest"] and funding["physical"] and not funding["all_seventeen"],
            "The archived case must be a fully signed physical alternative with both previously stopped comparisons")
    return {"actual_fresh_offer": event, "donor": fresh, "receiving": {"knot": FIXED_CLOSE, "payer": FIXED_PAYER, "funding": funding,
            "holder": FIXED_H, "words": signed["words"], "signed": c.signed_summary(signed)}}


def symbolic_reduction(fixed):
    """Check the two-law projection identity and the registered names before opening a new endpoint."""
    for a, b, p, q in product((0, 1), repeat=4):
        extends = any(len({a, b, f}) > 1 and len({p, q, f}) > 1 for f in (0, 1))
        require(extends == (not (a == b and p == q and a != p)), "The two-law fresh-variable elimination identity is false")
    stage, cuts = omit(fixed["case"], fixed["births"])
    axes = (46, FIXED_H, 44, 58)
    necessary = []
    with Project(stage) as true, Project(cuts["remove_99"][0]) as deletion:
        for word in EXPECTED_WORDS:
            same = word[c.SLOT]
            pins = held((4,), same)
            require(true.obtain(axes, word) is not None and true.obtain(axes, word, held((4,), same.translate(FLIP))) is None
                    and deletion.obtain(axes, word, pins) is not None, "The antecedent for the candidate-specific donor prediction differs")
            necessary.append(tuple(v for v in range(FRESH) if deletion.obtain(axes, word, pins + held((v,), same)) is None))
    require(necessary[0] == necessary[1] == (26, 44, 46, 58), "Excluding the wrong source word changed the four possible donor names")
    considered = [p for p in combinations(necessary[0], 2) if p in fixed["payers"]]
    availability = [(p, tuple(n for n, a in fixed["arms"].items() if not mapped_donors(a.arm, p))) for p in considered]
    require(availability == [(PREDICTED_PAYER, ()), ((44, 46), ("bare_X", "framed_X_neutral")), ((46, 58), ("bare_Y", "framed_Y_neutral"))],
            f"The candidate-specific necessary payer reduction differs: {availability}")
    return {"binary_cases_checked": 16, "forced_donor_names": necessary[0], "held_pairs_and_missing_roles": availability,
            "predicted_payer": PREDICTED_PAYER, "opened_altered_endpoints": 0}


def first_paid(fixed):
    rows = []
    started = perf_counter()
    for ordinal, payer in enumerate(fixed["payers"], 1):
        row, arms = add_fresh(fixed, payer)
        rows.append(row)
        if row["all_seventeen"]:
            second = second_spellings(arms["physical"].arm.paid, FRESH)
            return {"ordinal": ordinal, "payer": payer, "rows": rows, "syntactic_next_spellings_only": len(second),
                    "evaluated_receiving_spellings": 0}, perf_counter() - started
    raise ValueError("The nominated first-payment pilot has no fully payable introduction")


def save(stem, evidence, timing):
    output = HERE / f"{stem}.json.gz"
    content = {"evidence": evidence, "timing": timing}
    if output.exists():
        previous = json.loads(gzip.decompress(output.read_bytes()))
        require(c.encoded(previous["evidence"]) == c.encoded(evidence), f"Independent evidence changed on replay at {output}")
        return output
    temporary = output.with_suffix(".tmp")
    temporary.write_bytes(gzip.compress(c.encoded(content) + b"\n", mtime=0))
    temporary.replace(output)
    return output


def pilot():
    began = perf_counter()
    fixed = source()
    source_s = perf_counter() - began
    began_control = perf_counter()
    archived = named_control(fixed)
    controlled_s = perf_counter() - began_control
    first, first_s = first_paid(fixed)
    evidence = {"design": DESIGN, "a_science": c.SCIENCE, "c_science": C_SCIENCE, "source": fixed["evidence"],
                "actual_control": archived, "proposed_only": first, "projection_reduction": symbolic_reduction(fixed), "new_draws": 0}
    timing = {"source_s": source_s, "archived_s": controlled_s, "first_payment_scan_s": first_s, "elapsed_s": perf_counter() - began}
    path = save("pilot", evidence, timing)
    return {"path": str(path), "source_sha256": fixed["evidence"]["stage_sha256"], "first_paid": first["payer"],
            "first_paid_ordinal": first["ordinal"], "archived_words": archived["receiving"]["words"], **timing}


def old_only_control(fixed):
    """Recompute the before-130 all-holder control without scoring any later C row."""
    raw, ref = c.bytes_at(C_SCIENCE, PRIOR_DATA)
    row = c.array_prefix(gzip.decompress(raw).decode("ascii"), "rows", INTRO - MARK)[-1]
    own, _ = c.evaluate(fixed["case"], SOURCE_STREAM, fixed["births"], fixed["born"], fixed["arms"], audit=True)
    c.compare_site(own, row, fixed["stage"], fixed["arms"])
    require(not own["full_primary"] and not own["counts"].get("all_paid_core_knots"), "An old-only primary was already legal before 130")
    return {"sealed_reference": ref, "checked_prefix_sha256": own["before_sha256"], "counts": own["counts"],
            "old_only_exclusion": "A fresh first law preserves every old assignment under each surviving layout and adds no old pair. A formerly missing required word on old names remains missing after the same old-only second law.",
            "fresh_second_exclusion": "A globally fresh second third takes the opposite value of a payer name if needed, extending every preceding assignment."}


def receive_payment(law, payer, arms):
    if all(a.arm.names(law) not in a.arm.paid for a in arms.values()):
        return c.gate_outcomes(USE, law, payer, arms)
    copies = {role: a.clone() for role, a in arms.items()}
    votes = {}
    for role, a in copies.items():
        mapped = a.arm.names(law)
        repeated = tuple(i for i, old in enumerate(a.arm.paid) if old == mapped)
        if repeated and a.first_failure is None:
            votes[role] = {"law": mapped, "payer": a.arm.names(payer), "donors": mapped_donors(a.arm, payer),
                           "prior_roster_indices": repeated, "passes": False, "reason": "repeat_written_law"}
        else:
            votes[role] = a.write(USE, law, payer)
    return {"payer": payer, "physical": votes["physical"]["passes"], "all_seventeen": all(p["passes"] for p in votes.values()),
            "governing_thirteen": all(votes[r]["passes"] for r in c.THIRTEEN), "roles": votes}, copies


def receiving(fixed, introduction, arms, *, named_only=False):
    """Test every unpruned receiving triple involving 70, explicitly including the named law."""
    births = fixed["births"] + (introduction["knot"],)
    stage = fixed["case"]["base"] + births
    born = fixed["born"] | {FRESH: INTRO}
    require(arms["physical"].arm.paid == stage and len(born) == 11 and introduction["all_seventeen"],
            "The second comparison cannot start from a stopped introduction")
    spellings = second_spellings(stage, FRESH)
    support = defaultdict(list)
    for law, payer in spellings:
        support[law].append(payer)
    structure, old_panels, checked = {}, 0, {}
    if not named_only:
        _, options, tally = c.shortlist(fixed["case"], births, born)
        old_panels = sum(len(panels) for law, panels in options.items() if FRESH not in law)
        checked = {k: tally[k] for k in ("eligible_holders", "full_before", "source_compatible_orientations")}
        structure = {law: {(p["holder"], p["words"][0]) for p in panels} for law, panels in options.items() if FRESH in law}
        require(structure.keys() <= support.keys(), "A forced-partner triple has an invalid next payer set")
    allowed = {law: set(panels) for law, panels in structure.items()}
    allowed.setdefault(FIXED_CLOSE, set()).add((FIXED_H, EXPECTED_WORDS[0]))
    if not named_only:
        allowed[FIXED_CLOSE].add((FIXED_H, "0000"))
    with Project(stage) as board:
        require(len(board.table((46, FIXED_H, 44, 58))) == 16, "The prior named target is no longer complete")
    exacts, payment, winners, named = [], [], [], None
    for law, reads in sorted(allowed.items()):
        scored = []
        repeated = law in stage
        with Project(stage if repeated else stage + (law,)) as board:
            for h, sign in (() if repeated else sorted(reads)):
                words = sign, sign.translate(FLIP)
                axes = 46, h, 44, 58
                after = mask_of(board.table(axes))
                expected = 65535 ^ (1 << int(words[0], 2)) ^ (1 << int(words[1], 2))
                if after != expected:
                    continue
                panel = {"holder": h, "holder_birth": born[h], "axes": axes, "slot": c.SLOT, "words_lost": words,
                         "before_mask": 65535, "after_mask": after, "exact_16_to_14": True}
                result = exact_candidate(fixed["case"], births + (law,), panel, {}, False)
                scored.append({"holder": h, "words": words, "raw_gates": result["gates"], "signed": c.signed_summary(result), "panel": panel})
            if law == FIXED_CLOSE:
                axes = 46, FIXED_H, 44, 58
                after = mask_of(board.table(axes))
                named = {"physical_repeat": repeated, "post_mask": after, "surviving_words": tuple(w for w in EXPECTED_WORDS if after & (1 << int(w, 2))),
                         "scored_panels": scored, "payments": [], "qualifying_named_payers": []}
        if scored:
            exacts.append({"knot": law, "panels": scored})
        if law != FIXED_CLOSE and not any(p["raw_gates"]["raw_core"] for p in scored):
            continue
        pays = (FIXED_PAYER,) if named_only else sorted(set(combinations(law, 2)) & held_pairs(stage)) if repeated else support[law]
        for pair in pays:
            checked_pay, after_arms = receive_payment(law, pair, arms)
            entry = {"knot": law, **checked_pay}
            payment.append(entry)
            if law == FIXED_CLOSE:
                named["payments"].append(entry)
            if not checked_pay["all_seventeen"]:
                continue
            for candidate in scored:
                if not candidate["raw_gates"]["raw_primary"]:
                    continue
                paid = exact_candidate(fixed["case"], births + (law,), candidate["panel"], {k: a.arm for k, a in after_arms.items()}, True)
                require(paid["gates"]["primary"], "An apparent primary changes its exact paid reading")
                winner = {"holder": candidate["holder"], "knot": law, "payer": pair, "words": candidate["words"], "signed_candidate": paid}
                winners.append(winner)
                if law == FIXED_CLOSE and winner["holder"] == FIXED_H and winner["words"] == EXPECTED_WORDS:
                    named["qualifying_named_payers"].append(pair)
    require(named is not None, "The named comparison disappeared from the receiving test")
    return {"stage_sha256": digest(stage), "born": born, "syntactic_spellings": len(spellings), "structural_old_only_panels": old_panels,
            "structural_counts": checked, "structural_new": {",".join(map(str, law)): sorted(reads) for law, reads in structure.items()},
            "distinct_laws_examined": len(allowed), "named": named, "exacts": exacts, "payments": payment,
            "winners": sorted(winners, key=c.placement)}, stage


def compare_introduction(fixed, own, shown):
    payer = own["payer"]

    def equal(actual, expected, label):
        require(actual == expected, f"Fresh pair {payer} differs on {label}: {actual!r} vs {expected!r}")

    equal((tuple(shown["donor"]), tuple(shown["first_law"]), shown["all_seventeen"]), (payer, own["knot"], own["all_seventeen"]), "identity and verdict")
    roles = {c.attest391.role(label): row for label, row in shown["arms"].items()}
    equal(set(roles), set(own["roles"]), "the seventeen histories")
    for role, here in own["roles"].items():
        shown_role = roles[role]
        arm = fixed["arms"][role].arm
        mapped, mapped_pair = arm.names(own["knot"]), arm.names(payer)
        equal((tuple(shown_role["mapped_pair"]), shown_role["new_name"], tuple(shown_role["paying_indices"]), shown_role["paid"],
               shown_role["passes"], shown_role["before_sha256"], shown_role["after_sha256"]),
              (mapped_pair, mapped[-1], tuple(here["donors"]), bool(here["donors"]), here["passes"], digest(arm.paid), digest(arm.paid + (mapped,))),
              f"{role} exact mapped law, pair, donor indices and disposition")
        if here["donors"]:
            equal(shown_role["whole_gate_passes_by_fresh_criterion"], here["passes"], f"{role} full whole-stage check")


def compare_signed(payer, expected, shown):
    key = expected["holder"], expected["words"], payer
    require(tuple(shown["axes"]) == expected["panel"]["axes"] and shown["slot"] == c.SLOT, f"Receiving {key} axes differ")
    names = ("raw_core", "raw_primary", "raw_strongest")
    require(tuple(shown[n] for n in names) == tuple(expected["raw_gates"][n] for n in names), f"Receiving {key} signed gates differ")
    for sign, read in expected["signed"].items():
        value = shown["signed"][sign]
        keys = ("gates", "pre_originals", "sibling_originals")
        require(all(value[k] == read[k] for k in keys), f"Receiving {key} {sign} loses a signed gate or a supporting original")
        require(value["cuts"].keys() == read["cuts"].keys() and all(value["cuts"][role].get(m) == v
                for role, proof in read["cuts"].items() for m, v in proof.items()), f"Receiving {key} {sign} restores a different original-input set")


def compare_receive_payment(own, shown, law, arms, equal):
    left, right = own["roles"], shown["arms"]
    repeated = {role: vote for role, vote in left.items() if vote.get("reason") == "repeat_written_law"}
    equal({c.attest391.role(role) for role, vote in right.items() if vote["reason"] == "repeat_written_law"}, set(repeated), "repeated mapped laws")
    for role, receipt in right.items():
        key = c.attest391.role(role)
        if key not in repeated:
            continue
        proof = repeated[key]
        equal((receipt["passes"], tuple(receipt["mapped_knot"]), tuple(receipt["mapped_pair"]), tuple(receipt["donors"]), tuple(receipt["prior_roster_indices"])),
              (False, proof["law"], proof["payer"], proof["donors"], proof["prior_roster_indices"]), f"{key} repeated law with exact payer")
        equal("gate" in receipt, False, f"{key} repeat must precede whole-stage gate")
    c.compare_payment(own | {"roles": {k: v for k, v in left.items() if k not in repeated}},
                      shown | {"arms": {k: v for k, v in right.items() if c.attest391.role(k) not in repeated}}, law, arms, equal)


def compare_receiving(own, shown, stage, arms, first, *, named_only=False):
    def equal(actual, expected, field):
        require(actual == expected, f"After first payer {first}, {field} differs: {actual!r} vs {expected!r}")

    equal(shown["named_only"], named_only, "general or named scope")
    equal((shown["before_birth"], shown["eligible_holder_count"], shown["held_distinct_pairs"]), (USE, 11, 308), "receiving chronology, holders, held pairs")
    equal({int(h): age for h, age in shown["born"].items()}, own["born"], "all eleven holder birth ages")
    if not named_only:
        equal(shown["structural_old_only_panels_discharged_by_source129"], own["structural_old_only_panels"], "excluded old-only options")
        equal({k: sorted(map(tuple, v)) for k, v in shown["structural_candidates_with_70"].items()}, own["structural_new"], "all structurally admissible options using 70")
        for field, count in own["structural_counts"].items():
            equal(shown["counts"].get(field, 0), count, field)
    equal(shown["distinct_laws_examined_including_named"], own["distinct_laws_examined"], "all examined knots")

    def panels(rows):
        return {(tuple(r["knot"]), p["holder"], tuple(p["words"])): p for r in rows for p in r["panels"]}

    received, expected = panels(shown["exact"]), panels(own["exacts"])
    equal(received.keys(), expected.keys(), "exact receiving losses")
    for key, proof in expected.items():
        compare_signed(first, proof, received[key])
    moves = {(tuple(r["knot"]), tuple(s["payer"])): s for r in shown["exact"] for s in r["spells"]}
    moves.update({(FIXED_CLOSE, tuple(p["payer"])): p for p in shown["named"]["spellings"]})
    independently = {(p["knot"], p["payer"]): p for p in own["payments"]}
    equal(moves.keys(), independently.keys(), "all exact payer spellings")
    for key, proof in independently.items():
        law, p = key
        equal(moves[key]["third"], next(v for v in law if v not in p), "the third for an exact payer")
        compare_receive_payment(proof, moves[key], law, arms, equal)
    named = shown["named"]
    equal(named["physical_repeat"], own["named"]["physical_repeat"], "distinguished repeated physical law")
    equal(named["post_mask"], own["named"]["post_mask"], "distinguished quartet post-mask")
    equal(set(named["surviving_named_word_states"]), set(own["named"]["surviving_words"]), "distinguished sign survivals")
    for sign, witness in named["surviving_named_word_states"].items():
        state = int(witness, 16)
        equal(word(state, (46, FIXED_H, 44, 58)) == sign and obeys(state, tuple(map(mask, stage + (FIXED_CLOSE,)))), True, "surviving sign witness")
    equal(tuple(map(tuple, named["qualifying_named_payers"])), tuple(own["named"]["qualifying_named_payers"]), "distinguished qualifying payers")
    ties = [c.placement(r) for r in own["winners"]]
    equal([c.placement(t) for t in shown["ordered_ties"]], ties, "ordered complete ties")
    distinct = {(r["knot"], r["payer"]) for r in own["winners"]}
    expected_any = {(r["knot"], r["payer"]) for r in own["winners"] if r["holder"] == FIXED_H}
    equal((shown["any_holder_count"], shown["holder68_count"]), (len(distinct), len(expected_any)), "distinct spellings with any holder and with holder 68")


def compare_certificates(paid, issued, arms):
    """Check the issuer's complete original cohorts and witnesses against each actual paid layout."""
    mates = {"remove_99": (99, 58, "framed_Y_true", "framed_Y_neutral"), "remove_65": (65, 46, "framed_X_true", "framed_X_neutral"),
             "remove_58": (58, 44, "framed_true", "framed_neutral")}
    own = {(r["knot"], r["holder"], r["words"]): r["signed_candidate"] for r in paid}
    shown = {(tuple(r["knot"]), r["holder"], tuple(r["words"])): r["signed"] for r in issued}
    require(own.keys() == shown.keys(), "Issued complete examples omit a signed winning holder or law")
    for key, reading in own.items():
        law, h, words = key
        axes = reading["panel"]["axes"]
        words_and_originals = shown[key]
        require(words_and_originals.keys() == set(words), "Issued complete examples omit a sign")
        layouts = {role: (a.arm, tuple(map(mask, a.arm.paid))) for role, a in arms.items()}

        def state_valid(role, state, target, original, *, after=True):
            layout, roster = layouts[role]
            if after:
                roster += (mask(layout.names(law)),)
            value = int(state, 16)
            source_values = word(int(original, 16), c.read391.ORIGINALS)
            return (obeys(value, roster) and word(value, layout.names(axes)) == target
                    and word(value, layout.names(c.read391.ORIGINALS)) == source_values)

        for sign in words:
            expected, actual = reading["signed"][sign], words_and_originals[sign]
            siblings = actual["all_supporting_originals_and_siblings"]
            require(siblings.keys() == {row["original_input"] for row in expected["siblings"]["rows"]}, "A complete example lists a different sibling cohort")
            for u, (before, after) in siblings.items():
                require(state_valid("physical", before, sign, u, after=False)
                        and state_valid("physical", after, c.switched(sign, axes.index(h)), u), "A sibling witness changes its complete original")
            returns = actual["five_restoring_original_sets"]
            require(returns.keys() == set(c.CUT_LABELS.values()), "An issued example omits a signed return")
            for role, proof in expected["restorations"].items():
                label = c.CUT_LABELS[role]
                bare = c.attest391.role(label)
                restored = returns[label]
                require(proof["originals"].keys() == restored.keys(), f"Complete original sets differ under {label}")
                for u, record in restored.items():
                    literal = int(record["literal"], 16)
                    bare_roster = arms[bare].arm.bare + (law,)
                    require(obeys(literal, tuple(map(mask, bare_roster))) and word(literal, axes) == sign
                            and word(literal, c.read391.ORIGINALS) == word(int(u, 16), c.read391.ORIGINALS)
                            and state_valid(bare, record["paid_omission"], sign, u), f"An issued literal or paid return differs under {label}")
                    if role not in mates:
                        continue
                    age, mover, true_role, neutral_role = mates[role]
                    require(state_valid(neutral_role, record["matched_neutral"], sign, u), f"An issued matched neutral fails under {label}")
                    own_mate = next(r for r in expected["mates"][age]["rows"] if r["original_input"] == u)["intact_fixed_h_and_reversed"]
                    require(("matched_intact" in record) == ("matched_true" in record) == (own_mate is not None), f"A fixed-input return differs under {label}")
                    if own_mate is not None:
                        reverted = c.switched(sign, axes.index(mover))
                        require(state_valid("physical", record["matched_intact"], reverted, u)
                                and state_valid(true_role, record["matched_true"], reverted, u), f"An issued fixed-input mate differs under {label}")


def approved_result(revision, locator):
    design_paths = (f"research/{TICKET}/preregistration.md", f"experiments/{FAMILY}/contract.json")
    for path in design_paths:
        require(git_bytes(revision, path) == git_bytes(DESIGN, path), f"Released result changes the E design at {path}")
    for module in (c, c.origin391, c.read391, c.source391, c.attest391):
        path = Path(module.__file__).relative_to(ROOT)
        require(git_bytes(DESIGN, path.as_posix()) == (ROOT / path).read_bytes(), f"Independent predecessor module differs: {path}")
    result, ref = c.read_at(revision, locator)
    require((result["C_release"], result["design_seal"], result["complete"], result["new_random_draws"], result["observed_new_repairs"])
            == (C_SCIENCE, DESIGN, True, 0, 0), "The issued counterpart is not the sealed finite E result")
    return result, ref


def production(revision, locator):
    started = perf_counter()
    released, reference = approved_result(revision, locator)
    fixed = source()
    require(released["from_stage_sha256"] == fixed["evidence"]["stage_sha256"] and released["source_donors"] == OLD_DONORS
            and released["eligible_holders"] == list(range(60, FRESH + 1)) and released["all_syntactically_payable_second_spellings_using_70_per_donor"] == SECOND_SPELLINGS,
            "The issued E source or registered finite counts differ")
    old = old_only_control(fixed)
    symbolic = symbolic_reduction(fixed)
    issued = released["donors"]
    totals, receipts = Counter(), []
    first, prediction = None, None
    timing = Counter(initialization_s=perf_counter() - started)
    for rank, pair in enumerate(fixed["payers"], 1):
        require(rank <= len(issued), "The issued scan stops before the first independently qualified donor")
        shown = issued[rank - 1]
        now = perf_counter()
        donor, arms = add_fresh(fixed, pair)
        compare_introduction(fixed, donor, shown["introduction"])
        timing["introduction_s"] += perf_counter() - now
        row = {"introduction": donor}
        totals.update(visited_donors=1, all_seventeen_introductions=donor["all_seventeen"], physical_introductions=donor["physical"])
        if donor["all_seventeen"]:
            now = perf_counter()
            received, stage = receiving(fixed, donor, arms)
            compare_receiving(received, shown["closure"], stage, arms, pair)
            timing["receiving_s"] += perf_counter() - now
            row["closure"] = received
            distinct = {(r["knot"], r["payer"]) for r in received["winners"]}
            earlier_h = {(r["knot"], r["payer"]) for r in received["winners"] if r["holder"] == FIXED_H}
            totals.update(named_spelling_histories=len(received["named"]["qualifying_named_payers"]),
                          distinct_spelling_histories_holder68=len(earlier_h), distinct_spelling_histories_any_holder=len(distinct))
            if distinct:
                compare_introduction(fixed, donor, shown["native_introduction_replay"])
                compare_certificates(received["winners"], shown["complete_examples"], arms)
                first = {"donor": pair, "donor_rank_1based": rank, "first": c.placement(received["winners"][0]),
                         "ordered_ties": [c.placement(r) for r in received["winners"]]}
        else:
            require("closure" not in shown, "Issued output continued after a refused introduction")
        receipts.append(row)
        if pair == PREDICTED_PAYER:
            prediction = row
        if first is not None:
            break
    require(len(receipts) == len(issued) == released["general_donors_covered"] and (first is not None or len(receipts) == OLD_DONORS),
            "Independent E follow-up stops outside the registered donor order")
    issuer_first = released["first"]
    if first is not None:
        normalized = {k: issuer_first[k] for k in first}
        normalized.update(donor=tuple(normalized["donor"]), first=c.placement(normalized["first"]),
                          ordered_ties=[c.placement(r) for r in normalized["ordered_ties"]])
        require(normalized == first, "The issued ordered donor or complete ties differ")
    else:
        require(issuer_first is None, "The issued scan claims an independent primary that did not reproduce")
    require(released["terminal"] == ("first_primary_donor" if first else "exhausted_306_donors"), "The terminal classification differs")
    require(all(totals[name] == value for name, value in released["totals"].items()), "The issued totals differ from the independent finite census")
    unit = Fraction(1, 10 * OLD_DONORS) * Fraction(9, 10 * (OLD_DONORS + 2) * (FRESH + 1))
    require(tuple(released["two_unrejected_raw_spelling_mass"]) == (unit.numerator, unit.denominator), "Wrong registered raw mass per legal spelling pair")
    for name, fraction in released["two_raw_draw_masses_in_covered_general_prefix"].items():
        require(Fraction(*fraction) == totals[name] * unit, "Reported raw mass disagrees with distinct ordered spellings")
    require(released["masses_exhaust_entire_donor_domain"] == (len(receipts) == OLD_DONORS), "Raw mass is attributed outside the reached donor ordering")
    if prediction is None:
        introduction, arms = add_fresh(fixed, PREDICTED_PAYER)
        prediction = {"introduction": introduction}
        if introduction["all_seventeen"]:
            prediction["closure"], _ = receiving(fixed, introduction, arms, named_only=True)
    proposed = released["distinguished_prediction"]
    compare_introduction(fixed, prediction["introduction"], proposed["introduction"])
    named = prediction.get("closure", {}).get("named")
    require(proposed["passes"] == bool(named and FIXED_PAYER in named["qualifying_named_payers"])
            and (proposed["closing_record"] is not None) == bool(named), "The predicted specific source-spelling disposition differs")
    if named:
        shown = proposed["closing_record"]
        require((shown["post_mask"], set(shown["surviving_named_word_states"]), tuple(map(tuple, shown["qualifying_named_payers"])))
                == (named["post_mask"], set(named["surviving_words"]), tuple(named["qualifying_named_payers"])), "The folded named receipt differs")
        expected = {(p["holder"], p["words"]): p for p in named["scored_panels"]}
        observed = {(p["holder"], tuple(p["words"])): p for p in shown["scored_panels"]}
        require(expected.keys() == observed.keys(), "The named loss uses a different signed holder")
        for key, proof in expected.items():
            compare_signed(PREDICTED_PAYER, proof, observed[key])
        named_paid, named_arms = add_fresh(fixed, PREDICTED_PAYER)
        require(named_paid["all_seventeen"], "The distinguished receipt loses its first payment on replay")
        own_moves = {p["payer"]: p for p in named["payments"]}
        shown_moves = {tuple(p["payer"]): p for p in shown["spellings"]}
        require(own_moves.keys() == shown_moves.keys(), "The distinguished receipt changes its set of paying pairs")
        def named_equal(actual, expected, field):
            require(actual == expected, f"Distinguished receipt differs on {field}")
        for pair, payment in own_moves.items():
            compare_receive_payment(payment, shown_moves[pair], FIXED_CLOSE, named_arms, named_equal)
        named_winners = [r for r in prediction["closure"]["winners"] if (r["knot"], r["holder"], r["words"]) == (FIXED_CLOSE, FIXED_H, EXPECTED_WORDS)]
        compare_certificates(named_winners, proposed["complete_examples"], named_arms)
    evidence = {"design": DESIGN, "released": reference, "source": fixed["evidence"], "old_only_control": old, "necessary_donor_prediction": symbolic,
                "referee_sha256": sha256(Path(__file__).read_bytes()).hexdigest(), "general": receipts, "prediction": prediction, "counts": dict(totals),
                "first": first, "new_random_draws": 0}
    timing["elapsed_s"] = perf_counter() - started
    path = save("census", evidence, dict(timing))
    return {"path": str(path), "counts": dict(totals), "first": first, "named_passes": proposed["passes"], "timing": dict(timing)}


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--pilot", action="store_true")
    mode.add_argument("--release", help="Immutable E scientific output revision")
    parser.add_argument("--issued", help="Repository-relative path of the released E receipt")
    args = parser.parse_args()
    require(args.pilot or args.issued, "Supply an exact issued E output for referee reconciliation")
    print(json.dumps(pilot() if args.pilot else production(args.release, args.issued), separators=(",", ":")))
