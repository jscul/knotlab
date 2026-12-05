"""Replay the selected B366 word through the actual earlier birth sequence."""
import argparse
from dataclasses import dataclass
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations, product
import gzip
import json
from pathlib import Path
import subprocess

from pysat.solvers import Glucose4


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TICKET = HERE.name
PHYSICAL = ROOT / "experiments" / TICKET / f"{TICKET}-E001_starting_knot/physical.py"
INDIRECT_REF = ROOT / "research/INDIRECT-27-20261205-001/independent/sealed_reconciliation.json"
INDIRECT_SHA = "93dacfd12b081eb11afe7c39fd2d207d0fa0105e3963a3055c27521d451e1780"
DONOR_ID = "REPEAT-FREE-USE-20261204-001"
ORIGIN = ROOT / "artifacts" / DONOR_ID / f"{DONOR_ID}-E001_independent_history/growth/origin.json"
ORIGIN_SHA = "286aa6273999c8a714e8108e823bd3437509d300ff54bf5aaf6289d8c1c782cc"
ORIGIN_REF = ROOT / "research" / DONOR_ID / "independent/origin_replay.json"
ORIGIN_REF_SHA = "86ab1f3024c7eee7b3f711e24c9f5c534353055b1933fffbbcecb87fb24f6de5"
ORIGINALS = tuple(range(27))
ORIGINAL_MASK = (1 << len(ORIGINALS)) - 1
HIDDEN = (27, 30)
COMPLEMENT = str.maketrans("01", "10")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def owned_module():
    spec = spec_from_file_location("hidden_lower_timing_physical", PHYSICAL)
    mod = module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def frozen_json(path, expected=None, revision=None):
    if revision:
        digest = subprocess.check_output(["git", "rev-parse", f"{revision}^{{commit}}"], cwd=ROOT).decode().strip()
        data = subprocess.check_output(["git", "show", f"{digest}:{path.relative_to(ROOT)}"], cwd=ROOT)
    else:
        data = path.read_bytes()
    actual = sha256(data).hexdigest()
    require(expected in (None, actual), f"Archived input differs at {path}")
    reference = {"path": str(path.relative_to(ROOT)), "sha256": actual}
    if revision:
        reference["revision"] = digest
    return json.loads(gzip.decompress(data) if path.suffix == ".gz" else data), reference


def bits(value, names):
    return "".join(str((value >> name) & 1) for name in names)


def units(names, values):
    return [name + 1 if bit == "1" else -name - 1 for name, bit in zip(names, values, strict=True)]


def clauses(laws):
    return [[sign * (v + 1) for v in law] for law in laws for sign in (1, -1)]


def satisfies(value, laws):
    return all(bits(value, law) not in ("000", "111") for law in laws)


def model(solver, assumptions, known, laws):
    if not solver.solve(assumptions=assumptions):
        return None
    values = set(solver.get_model())
    # Original distinctions remain declared even if an omitted law leaves an
    # original unmentioned. Such a distinction can take the recorded zero.
    relevant = set().union(*laws) | {abs(lit) - 1 for lit in assumptions}
    require(all(name + 1 in values or -name - 1 in values for name in relevant),
            "A complete state does not assign an observed or constrained distinction")
    state = sum(1 << name for name in known if name + 1 in values)
    require(satisfies(state, laws) and all(((state >> (abs(lit) - 1)) & 1) == (lit > 0) for lit in assumptions),
            "The issued complete state fails a retained law or requested value")
    return {
        "complete_state_hex": hex(state), "original_input_hex": hex(state & ORIGINAL_MASK),
        "known_values_in_order": bits(state, known), "hidden_values": {str(v): int(state >> v & 1) for v in HIDDEN if v in known},
    }


@dataclass(frozen=True)
class Omission:
    origin: str
    index: int
    knot: tuple

    @property
    def entry(self):
        return self.index if self.origin == "birth" else 0


def given_laws(base, births, age, omission):
    initial = tuple(("start", i, knot) for i, knot in enumerate(base))
    formed = tuple(("birth", i, knot) for i, knot in enumerate(births[:age], 1))
    return tuple(row for row in initial + formed if omission is None or row != (omission.origin, omission.index, omission.knot))


def paying_birth(base, births, age, omission, recorded):
    if age == 0:
        return None
    law = births[age - 1]
    if omission is not None and omission.origin == "birth" and omission.index == age:
        return {"status": "law_omitted", "law": law, "recorded_pair": recorded.get(age), "held_aliases": [],
                "recorded_pair_remains_held": None}
    previous = given_laws(base, births, age - 1, omission)
    aliases = []
    for pair in combinations(law, 2):
        donors = [{"origin": origin, "index": i, "law": knot} for origin, i, knot in previous if set(pair) <= set(knot)]
        if donors:
            aliases.append({"pair": pair, "third": next(v for v in law if v not in pair), "donors": donors})
    original = recorded.get(age)
    remains = None if original is None else any(alias["pair"] == original for alias in aliases)
    return {"status": "retained_law", "law": law, "recorded_pair": original, "held_aliases": aliases,
            "recorded_pair_remains_held": remains, "some_pair_remains_held": bool(aliases)}


def origin_evidence(base, selected_index):
    record, provenance = frozen_json(ORIGIN, ORIGIN_SHA)
    independent, replay = frozen_json(ORIGIN_REF, ORIGIN_REF_SHA)
    saved = record["attempts"][record["selected_index"]]["record"]
    full = tuple(map(tuple, saved["knots list"]))
    kept = tuple(map(tuple, saved["thinned list"]))
    require(kept == base == tuple(map(tuple, record["base"]))
            and tuple(k for k in full if k in set(kept)) == kept and len(full) == len(set(full)) == 65,
            "The stage-zero roster is not the certified donor subsequence")
    earlier = independent["shortlist_examined"][record["selected_index"]]["full_donor_qualifying_prefixes"]
    require(independent["donor_input_sha256"] == provenance["sha256"]
            and independent["selected_seed"] == record["selected_seed"]
            and earlier["growth_roster_prefixes_certified"] == len(full),
            "The separate donor replay did not certify the source chronology")
    positions = []
    for i, knot in enumerate(kept):
        position = full.index(knot) + 1
        first = 1
        for unit in saved["units"]:
            last = first + unit["knots"] - 1
            if first <= position <= last:
                positions.append({
                    "starting_index": i, "knot": knot, "before_thinning_position": position,
                    "unit": unit["unit"], "successful_unit_attempt": unit["attempts"],
                    "position_within_successful_unit": position - first + 1,
                })
                break
            first = last + 1
    require(len(positions) == len(base), "A kept knot has no recorded donor unit")
    return {"source": provenance, "independent_replay": replay, "donor_seed": record["selected_seed"],
            "retained_knots_before_thinning": len(full), "starting_roster_count": len(kept),
            "selected_starting_knot": None if selected_index is None else positions[selected_index],
            "retained_positions": positions, "full_donor_order_available": True,
            "global_raw_draw_ordinal_available": False,
            "order_scope": "The 65 knots retained from successful unit attempts. Thinning keeps a subsequence. Failed unit attempts do not supply one global draw ordinal."}


def projection(rows, visible, target, known, admitting, omission=None):
    laws = tuple(knot for _, _, knot in rows)
    active = tuple(name for name in HIDDEN if name in known)
    fixed = units(visible, target)
    states = {}
    extra = None
    extra_admits_M = None
    with Glucose4(bootstrap_with=clauses(laws)) as solver:
        for values in product("01", repeat=len(active)):
            sign = "".join(values)
            witness = model(solver, fixed + units(active, sign), known, laws)
            if witness is not None:
                states[sign] = witness
        if omission is not None and omission.origin == "start":
            admitted_if_removed = [fixed + units(omission.knot, str(sign) * len(omission.knot)) for sign in (0, 1)]
            extra = next((state for more in admitted_if_removed if
                          (state := model(solver, more, known, laws)) is not None), None)
            if 27 in active:
                need = units((27,), str(admitting))
                extra_admits_M = next((state for more in admitted_if_removed if
                                      (state := model(solver, more + need, known, laws)) is not None), None)
    available_signs = None if 27 not in active else sorted({value[active.index(27)] for value in states})
    return {
        "outer_word_available": bool(states), "present_hidden_names": active,
        "absent_hidden_names": tuple(name for name in HIDDEN if name not in active),
        "hidden_words": list(states), "hidden_word_witnesses": states,
        "values_of_27": available_signs,
        "has_would_be_M_admitting_sign": None if available_signs is None else str(admitting) in available_signs,
        "complete_state_excluded_by_starting_law": extra,
        "M_admitting_complete_state_excluded_by_starting_law": extra_admits_M,
    }


def project_signature(row):
    return (row["outer_word_available"], row["present_hidden_names"], row["hidden_words"])


def first_row(rows, condition):
    return next((row["birth"] for row in rows if condition(row)), None)


def arm_summary(rows, intact):
    active_rows = [row for row in rows if row["omission_active"]]
    observed = [row for row in rows if row["has_would_be_M_admitting_sign"] is not None]
    first_admission = first_row(observed, lambda row: row["has_would_be_M_admitting_sign"])
    first_loss = first_row(
        observed,
        lambda row: first_admission is not None and row["birth"] > first_admission and not row["has_would_be_M_admitting_sign"],
    )
    first_unavailable = first_row(observed, lambda row: not row["has_would_be_M_admitting_sign"])
    first_visible = first_row(rows, lambda row: not row["outer_word_available"])
    return {
        "first_27_present": observed[0]["birth"] if observed else None,
        "first_M_admitting_sign": first_admission, "first_M_incompatible_prefix_with_27": first_unavailable,
        "first_loss_of_previously_available_M_sign": first_loss,
        "first_outer_word_unavailable": first_visible,
        "first_projection_difference_from_intact": first_row(
            active_rows, lambda row: project_signature(row) != project_signature(intact[row["birth"]])
        ),
        "first_complete_state_excluded_by_removed_start": first_row(
            active_rows, lambda row: row["complete_state_excluded_by_starting_law"] is not None
        ),
        "first_M_sign_state_excluded_by_removed_start": first_row(
            active_rows, lambda row: row["M_admitting_complete_state_excluded_by_starting_law"] is not None
        ),
        "first_M_sign_availability_gain_over_intact": first_row(
            active_rows, lambda row: row["has_would_be_M_admitting_sign"] is True
            and intact[row["birth"]]["has_would_be_M_admitting_sign"] is False
        ),
        "first_disappearing_recorded_payment": first_row(
            rows, lambda row: row["funding"] is not None and row["funding"]["recorded_pair_remains_held"] is False
        ),
        "first_unsupported_retained_offer": first_row(
            rows, lambda row: row["funding"] is not None and row["funding"].get("some_pair_remains_held") is False
        ),
    }


def observations(base, births, visible, target, admitting, arms, recorded):
    result = {}
    for label, omission in arms.items():
        rows = []
        for age in range(len(births) + 1):
            exposed = given_laws(base, births, age, omission)
            known = tuple(sorted(set(ORIGINALS) | {v for _, _, law in exposed for v in law}))
            read = projection(exposed, visible, target, known, admitting, omission)
            active = omission is not None and age >= omission.entry
            newly_born = tuple(v for v in known if not rows or v not in rows[-1]["known_names"])
            row = {"birth": age, "law": None if age == 0 else births[age - 1], "omission_active": active,
                   "known_names": known, "new_distinctions": newly_born,
                   "funding": paying_birth(base, births, age, omission, recorded), **read}
            if not rows:
                changed = ["initial_projection"]
            else:
                previous = rows[-1]
                changed = [key for key in ("outer_word_available", "present_hidden_names", "hidden_words",
                                           "has_would_be_M_admitting_sign", "omission_active")
                           if previous[key] != row[key]]
                prev_full = previous["complete_state_excluded_by_starting_law"] is not None
                this_full = row["complete_state_excluded_by_starting_law"] is not None
                if prev_full != this_full:
                    changed.append("exists_complete_state_excluded_by_starting_law")
                prev_signed = previous["M_admitting_complete_state_excluded_by_starting_law"] is not None
                this_signed = row["M_admitting_complete_state_excluded_by_starting_law"] is not None
                if prev_signed != this_signed:
                    changed.append("exists_M_admitting_complete_state_excluded_by_starting_law")
            row["changes"] = changed
            rows.append(row)
        result[label] = {"omission": None if omission is None else {
            "origin": omission.origin, "index": omission.index, "knot": omission.knot, "entry": omission.entry
        }, "rows": rows}
    for arm in result.values():
        arm["summary"] = arm_summary(arm["rows"], result["intact"]["rows"])
    return result


def source_payers(births):
    held, reference = frozen_json(INDIRECT_REF, INDIRECT_SHA)
    timeline = held["exact_chronology"]["actual_births"]
    require(tuple(row["birth"] for row in timeline) == tuple(range(1, 27))
            and tuple(tuple(row["law"]) for row in timeline) == tuple(births[:26])
            and all(row["passes"] for row in timeline), "Historical payer chronology is not the sealed real parent")
    return {row["birth"]: tuple(row["funding"]["paid_pair"]) for row in timeline}, reference


def self_check():
    physical = owned_module()
    base, birth, _, _ = physical.source()
    record, _ = source_payers(birth)
    origin = origin_evidence(base, 13)
    require(origin["selected_starting_knot"]["knot"] == (3, 14, 22)
            and origin["selected_starting_knot"]["before_thinning_position"] == 28,
            "The donor chronology calibration changed")
    arms = {"intact": None, "omit_J": Omission("birth", 25, birth[24]),
            "omit_L": Omission("birth", 26, birth[25])}
    results = observations(base, birth, (0, 5, 10), "010", 1, arms, record)
    intact = results["intact"]["rows"]
    require(intact[3]["present_hidden_names"] == () and intact[4]["present_hidden_names"] == (27,)
            and intact[18]["present_hidden_names"] == (27,) and intact[19]["present_hidden_names"] == HIDDEN,
            "Archived introductions of 27 and 30 changed")
    require(set(intact[24]["hidden_words"]) == {"00", "01", "10", "11"}
            and set(intact[25]["hidden_words"]) == {"00", "01", "10"} and intact[26]["hidden_words"] == ["01"],
            "Wrong known archived hidden words on 010 in order (0,5,10)")
    require(results["intact"]["summary"]["first_loss_of_previously_available_M_sign"] == 26
            and results["omit_J"]["rows"][26]["hidden_words"] == ["01", "11"],
            "Archived earlier-cut timing does not replay")
    return {"new_birth27_offers_read": 0, "original_donor_knots_verified": 65,
            "known_first_appearances": {"27": 4, "30": 19}, "archived_last_birth": 26,
            "archived_case_words_at_24_25_26": [intact[n]["hidden_words"] for n in (24,25,26)]}


def carrier_proof(base, births, visible, target, starting_index):
    """Check the particular forcing chain through original 25 on the sealed winner."""
    if starting_index != 29 or births[-1] != (15, 19, 27) or visible != (0, 5, 10, 15, 19):
        return None
    values = dict(zip(visible, map(int, target), strict=True))
    t = values[15]
    require(values[19] == values[10] == t and values[5] == values[0] == 1 - t,
            "The selected word is outside the verified carrier pattern")
    presumed = {**values, 25: 1 - t}
    deductions = []
    for kind, i, expected_name in (
        ("start", 29, 6), ("birth", 2, 14), ("birth", 3, 8),
        ("birth", 6, 4), ("birth", 9, 13), ("birth", 15, 21),
    ):
        knot = base[i] if kind == "start" else births[i - 1]
        left = tuple(v for v in knot if v in presumed)
        require(len(left) == 2 and set(knot) - set(left) == {expected_name}
                and presumed[left[0]] == presumed[left[1]], "A carrier deduction is not licensed")
        forced = 1 - presumed[left[0]]
        deductions.append({"origin": kind, "index": i, "knot": knot,
                           "held": {str(v): presumed[v] for v in left}, "forced_name": expected_name, "forced_value": forced})
        presumed[expected_name] = forced
    clash = base[16]
    require(clash == (5, 13, 21) and len({presumed[v] for v in clash}) == 1,
            "The proposed earlier deduction does not yield the literal conflict")
    tests = []
    cut = Omission("start", 29, base[29])
    for age, distinction in ((0, 6), (14, 25), (15, 25), (18, 30), (19, 30)):
        cases = {}
        for label, omission in (("intact", None), ("omit_starting", cut)):
            roster = tuple(knot for _, _, knot in given_laws(base, births, age, omission))
            known = tuple(sorted(set(ORIGINALS) | {x for knot in roster for x in knot}))
            if distinction not in known:
                cases[label] = {"present": False, "possible_values": None, "witnesses": None}
                continue
            with Glucose4(bootstrap_with=clauses(roster)) as solver:
                result = {str(s): model(solver, units(visible, target) + units((distinction,), str(s)), known, roster)
                          for s in (0, 1)}
            cases[label] = {"present": True, "possible_values": [s for s, full in result.items() if full is not None],
                            "witnesses": result}
        tests.append({"birth": age, "distinction": distinction, "arms": cases})
    outcomes = [(r["arms"]["intact"]["possible_values"], r["arms"]["omit_starting"]["possible_values"]) for r in tests]
    require(outcomes == [([str(1 - t)], ["0", "1"]), (["0", "1"], ["0", "1"]), ([str(t)], ["0", "1"]),
                         (None, None), ([str(1 - t)], ["0", "1"])],
            "The original or grown carrier timing differs from the exact projection")
    return {
        "starting_6_value": 1 - t, "wrong_assumed_25_value": 1 - t, "deductions_excluding_that_25_value": deductions,
        "conflict": {"starting_index": 16, "knot": clash, "word": str(presumed[5]) * 3},
        "first_25_forced": {"birth": 15, "value": t}, "first_30_forced": {"birth": 19, "value": 1 - t},
        "exact_value_query_states": tests,
    }


def chronological_evidence(path, seal, issued, earlier_birth, starting_index, payer, summaries):
    record, source = frozen_json(path, revision=seal)
    require(record["rank"] == issued["rank"] and record["knot"] == issued["knot"]
            and record["earlier_birth"] == earlier_birth and record["starting_index"] == starting_index
            and record["passes"] and tuple(record["selection"]["physical_final_pair"]) == payer,
            "The paid evidence is for another offer, intervention or actual payer")
    keys = ("gates_pass", "all_original_payments_valid", "all_steps_have_a_legal_payment",
            "chronological_as_written", "chronological_with_alternate_payers")
    result = {}
    for label, rows in record["chronology"].items():
        measures = {key: rows[key] for key in keys}
        require(measures["all_original_payments_valid"] == (summaries[label]["first_disappearing_recorded_payment"] is None)
                and measures["all_steps_have_a_legal_payment"] == (summaries[label]["first_unsupported_retained_offer"] is None),
                "The static payer replay contradicts the sealed chronological evidence")
        result[label] = measures
    return {"source": source, "chronological_arms": result}


def analyze(path, seal, target, earlier_birth, starting_index, payer=None, classification="selected", control=None):
    issued, evidence = frozen_json(path, revision=seal)
    loss, = (row for row in issued["losses"] if row["word"] == target)
    physical = owned_module()
    base, old_births, parent, _ = physical.source()
    offer = tuple(issued["knot"])
    require(len(offer) == 3 and tuple(sorted(offer)) == offer and offer[-1] == 27
            and offer not in parent and issued["parent_sha256"] == physical.STAGE26_SHA,
            "The selected comparison does not belong to the archived B366 parent")
    births = old_births + (offer,)
    visible = tuple(issued["visible"])
    expected = tuple(sorted({0, 5, 10, offer[0], offer[1]}))
    require(visible == expected and len(target) == len(visible) and set(target) <= {"0", "1"}
            and loss["complement"] == target.translate(COMPLEMENT), "Wrong sealed visible reading")
    require(target in issued["before"]["allowed"] and target not in issued["after"]["allowed"],
            "A retrospective loss must have been observed on this sealed comparison")
    past_payers, payment_evidence = source_payers(old_births)
    if payer is not None:
        payer = tuple(sorted(payer))
        require(any(payer == tuple(alias["held_pair"]) for alias in issued["funding"]["actual"]["aliases"]),
                "Nominated original payer is absent from the actual offered roster")
        past_payers[27] = payer
    arms = {"intact": None, "omit_M": Omission("birth", 27, offer)}
    endpoint = {"intact": False, "omit_M": True}
    if earlier_birth is not None:
        require(earlier_birth in (25, 26), "Earlier omission must be J or L")
        arms["omit_earlier"] = Omission("birth", earlier_birth, births[earlier_birth - 1])
        endpoint["omit_earlier"] = loss["cuts"]["omit_J" if earlier_birth == 25 else "omit_L"]["both_restored"]
    if starting_index is not None:
        require(0 <= starting_index < len(base), "No such starting knot")
        arms["omit_starting"] = Omission("start", starting_index, base[starting_index])
        lowered = loss["starting_cuts"][starting_index]
        require(lowered["index"] == starting_index and tuple(lowered["knot"]) == base[starting_index],
                "The selected lower result has another roster position")
        endpoint["omit_starting"] = lowered["both_restored"]
    signs = []
    for label in (target, target.translate(COMPLEMENT)):
        a, b = (label[visible.index(name)] for name in offer[:2])
        require(a == b, "A mixed earlier pair could not have lost any word by adding M")
        need = 1 - int(a)
        current = observations(base, births, visible, label, need, arms, past_payers)
        require(all(current[key]["rows"][-1]["outer_word_available"] == allowed for key, allowed in endpoint.items()),
                "End-stage prefix timing disagrees with the already sealed word result")
        signs.append({"word": label, "equal_M_operands": a, "would_be_M_admitting_27": need, "arms": current,
                      "earlier_carrier": carrier_proof(base, births, visible, label, starting_index)})
    for arm in arms:
        first, second = [row["arms"][arm]["rows"] for row in signs]
        for a, b in zip(first, second, strict=True):
            require(a["present_hidden_names"] == b["present_hidden_names"]
                    and sorted(sign.translate(COMPLEMENT) for sign in a["hidden_words"]) == b["hidden_words"]
                    and a["has_would_be_M_admitting_sign"] == b["has_would_be_M_admitting_sign"],
                    "Complementary prefix readings disagree")
    m_context = {label: arm["rows"][-1]["funding"] for label, arm in signs[0]["arms"].items()}
    joint_payers = sorted(set.intersection(*(
        {alias["pair"] for alias in side["held_aliases"]}
        for side in m_context.values() if side["status"] == "retained_law"
    )))
    donor = origin_evidence(base, starting_index)
    chronology = chronological_evidence(control, seal, issued, earlier_birth, starting_index, payer, {
        label: detail["summary"] for label, detail in signs[0]["arms"].items()
    }) if control is not None else None
    return {
        "scope": classification, "receipt": evidence, "parent_stage_sha256": physical.STAGE26_SHA, "rank": issued["rank"],
        "M": offer, "visible_names": visible, "selected_earlier_birth": earlier_birth,
        "selected_starting_index": starting_index, "recorded_M_payer": payer,
        "funding_source_through_birth26": payment_evidence, "all_held_pair_choices_at_M": m_context,
        "paid_chronology": chronology,
        "static_common_M_payers_in_all_retaining_arms": joint_payers, "donor_provenance": donor, "signs": signs,
        "retained_law_semantics": "All original distinctions outside the specified word and all later born distinctions remain free. Only the indicated law is omitted in each arm.",
        "retrospective_M_test": "Where 27 already exists, does a completion give it the opposite of the common value on M's two original operands?",
        "funding_scope": "Held pairs in the literal retained prefix. Unconditioned chronological legality is a separate replay.",
    }


def write(path, payload):
    data = (json.dumps(payload, sort_keys=True, indent=2) + "\n").encode()
    if path.exists():
        require(path.read_bytes() == data, f"Existing replay differs at {path}")
    else:
        with path.open("xb") as handle:
            handle.write(data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-check", action="store_true")
    parser.add_argument("--receipt", type=Path)
    parser.add_argument("--seal")
    parser.add_argument("--word")
    parser.add_argument("--earlier-birth", type=int, choices=(25, 26))
    parser.add_argument("--starting-index", type=int)
    parser.add_argument("--payer", type=int, nargs=2)
    parser.add_argument("--control", type=Path)
    parser.add_argument("--classification", choices=("selected", "closest_measured"), default="selected")
    parser.add_argument("--write", action="store_true")
    opts = parser.parse_args()
    if opts.self_check:
        print(json.dumps(self_check(), sort_keys=True))
        return
    if not (opts.receipt and opts.seal and opts.word):
        parser.error("a sealed --receipt, --seal and observed --word are required")
    result = analyze(opts.receipt.resolve(), opts.seal, opts.word, opts.earlier_birth,
                     opts.starting_index, opts.payer, opts.classification, opts.control.resolve() if opts.control else None)
    if opts.write:
        write(HERE / "timing.json", result)
    print(json.dumps({"rank": result["rank"], "signs": [
        {"word": sign["word"], "arms": {label: arm["summary"] for label, arm in sign["arms"].items()}}
        for sign in result["signs"]
    ]}, sort_keys=True))


if __name__ == "__main__":
    main()
