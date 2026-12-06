"""Compare the single nominated repeat with the recorded repeat at a fixed prefix."""

from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from pathlib import Path
from subprocess import check_output


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = HERE.parent.name
FAMILY = f"{TICKET}-E001_free"
SEAL = "fe058ff1ac40a9519157e2934a707feae5da5c99"
GROUP, M, K, J, D_INDEX = 2, 24, 25, 20, 13
Q, SIGNS = (3, 4, 18, 25), ("0110", "1001")
PAYER, DONOR = (0, 21), (0, 10, 21)
CHOSEN = {"observed": (0, 21, 22), "static": (0, 21, 28)}
ARCHIVE = f"artifacts/{TICKET}/{FAMILY}"
TRIPLES = tuple("".join(bits) for bits in product("01", repeat=3))


def load(name, relative):
    path = ROOT / relative
    sealed = check_output(["git", "show", f"{SEAL}:{relative}"], cwd=ROOT)
    if path.read_bytes() != sealed:
        raise ValueError(f"Inherited verifier differs from the closed record: {relative}")
    spec = spec_from_file_location(name, path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


source = load("fixed_repeat_source", f"experiments/{TICKET}/{FAMILY}/source.py")
transfer = load("fixed_repeat_transfer", f"experiments/{TICKET}/{FAMILY}/transfer.py")
signed = load("fixed_repeat_originals", f"research/{TICKET}/repeat_words.py")
require, read, Arm = source.require, source.read, source.Arm
deep = source.paired.deep


def single_cut(stage, index):
    return stage[:index] + stage[index + 1:]


def closed_prefix():
    items = [source.request.recorded(SEAL, f"{ARCHIVE}/{phase}/group-{GROUP}.json")
             for phase in ("donors", "formation", "repeat")]
    (donor, formation, repeat), refs = list(zip(*items, strict=True))
    require(formation["terminal_birth"] == M and repeat["terminal_birth"] == K
            and repeat["births"][:-1] == formation["births"]
            and repeat["accepted_events"][:-1] == formation["accepted_events"], "The fixed phase endpoints differ")
    enrolled = source.Source.replay(donor["base"], formation["births"], formation["accepted_events"])
    mark, actual = enrolled.M, repeat["accepted_events"][-1]
    require(enrolled.K is None and enrolled.request_seen is None and not enrolled.switches.steps
            and (mark["birth"], mark["J"], mark["D_index"], mark["Q"], mark["Q_words"]) == (M, J, D_INDEX, Q, SIGNS)
            and read.stamp(enrolled.stage) == formation["stage_sha256"] and tuple(actual["held_pair"]) == PAYER,
            "The comparison no longer starts at the enrolled birth-24 stage")
    official = enrolled.stage + (CHOSEN["observed"],)
    source.validate_accepted(enrolled.stage, CHOSEN["observed"], official, actual, K)
    require(read.stamp(official) == repeat["stage_sha256"] and CHOSEN["static"] not in enrolled.stage,
            "A physical repeat or static candidate differs from the nominated pair")
    return enrolled, actual, refs


def frozen_references(enrolled):
    before, base = enrolled.stage, enrolled.base
    prepared = enrolled.prepared
    baseline = enrolled.switches.initial_paid
    actual_law = enrolled.M["knot"]
    d_bare = single_cut(before, D_INDEX)
    require(tuple(base[D_INDEX]) == (4, 13, 21) and actual_law == (8, 21, 28), "Wrong lower knot or restriction birth")
    absent = [entry["pair"] for entry in prepared["dispositions"]]
    require(PAYER not in absent and DONOR in d_bare and all(set(PAYER) < set(law) for law in (DONOR, *CHOSEN.values())),
            "This specific payer would trigger a different frozen lower comparison")
    context = prepared["context"]
    founder = enrolled.introducing.g
    roles = {"physical": Arm("physical", before, (), ()),
             "intact": source.request.baseline_arm("intact", baseline["keep_M_K"], context),
             "omit_M": source.request.baseline_arm("omit_M", baseline["omit_M"], context),
             "omit_D": source.request.baseline_arm("omit_D", baseline["omit_D"], context),
             "omit_J": Arm("omit_J", baseline["omit_J"], ((founder, 1),), ((founder, enrolled.founder["founder_payer"][0], 1),)),
             "omit_K": source.request.baseline_arm("omit_K", baseline["keep_M_K"], context),
             "omit_M_K": source.request.baseline_arm("omit_M_K", baseline["omit_M"], context)}
    require(not enrolled.switches.first_failure and all(branch.first_failure is None for branch in roles.values()),
            "A required comparison had already stopped")
    m_bare = single_cut(before, len(base) + M - 1)
    j_bare = single_cut(before, len(base) + J - 1)
    raw = {"physical": before, "intact": before, "omit_M": m_bare, "omit_D": d_bare, "omit_J": j_bare,
           "omit_K": before, "omit_M_K": m_bare}
    inherited_D = enrolled.comparison.base.prepare()["chronology"]["changed_prior_payers"]
    return roles, raw, {"route": "baseline_lower", "missing_pairs_at_M": absent,
                        "pair_held_in_literal_D_at_25": True, "triggered": False,
                        "inherited_D_payer_changes_before_M": inherited_D}


def cohort(stage, axes, word, n):
    inputs, example = signed.originals(stage, signed.pins(axes, word), n)
    return {"count": len(inputs), "inputs": [hex(x) for x in sorted(inputs)], "full_state": example}


def read_reference(raw_before, raw_after, arm_before, arm_after, knot, n, skipped):
    rows = {}
    for word in SIGNS:
        early, late = cohort(raw_before, Q, word, n), cohort(raw_after, Q, word, n)
        require(set(late["inputs"]) <= set(early["inputs"]), "Adding a knot opens an original input")
        words_before = {}
        for triple in TRIPLES:
            pins = signed.pins(Q, word) + signed.pins(knot, triple)
            inputs, example = signed.originals(raw_before, pins, n)
            if inputs:
                words_before[triple] = {"originals": len(inputs), "full_state": example}
        for raw, arm, cell in ((raw_before, arm_before, early), (raw_after, arm_after, late)):
            if arm is None:
                continue
            copy = cohort(arm.stage, arm.names(Q), word, n + len(arm.private_bits))
            require(copy["inputs"] == cell["inputs"], "The reached paid arm changes a signed original cohort")
            lifted = None
            if cell["full_state"] is not None:
                witness = int(cell["full_state"], 16)
                lifted = arm.lift(witness)
                require(read.bits(witness, range(n)) == read.bits(lifted, arm.names(range(n)))
                        and read.bits(lifted, arm.names(Q)) == word and deep.law_holds(lifted, arm.stage)
                        and deep.law_holds(witness, raw), "A complete raw state fails its constructive paid lift")
            cell.update(literal_to_paid=None if lifted is None else hex(lifted), paid=copy)
        rows[word] = {"before": early, "after": late, "triple_before": words_before,
                      "supporting_originals_lost": early["count"] - late["count"]}
        if skipped:
            require(raw_before == raw_after and arm_before.stage == arm_after.stage and early["inputs"] == late["inputs"],
                    "A K omission changed a signed state while skipping the candidate")
    flip = (1 << 27) - 1
    for phase in ("before", "after"):
        require({int(v, 16) ^ flip for v in rows[SIGNS[0]][phase]["inputs"]} ==
                {int(v, 16) for v in rows[SIGNS[1]][phase]["inputs"]}, "The signed original cohorts do not complement")
    return rows


def audit_step(which, knot, before, arms, raw, book):
    cases, n = {}, source.width(before)
    for name, arm in arms.items():
        skip = name in ("omit_K", "omit_M_K")
        shown = Arm(name, **arm.export())
        gate_before = book.check(arm.stage)
        mapped = arm.names(PAYER)
        donors = [{"index": i, "knot": earlier} for i, earlier in enumerate(arm.stage) if set(mapped) < set(earlier)]
        require(gate_before["passes"] and len(donors) == 1 and tuple(donors[0]["knot"]) == arm.names(DONOR),
                "The historical payer or before-stage gate differs")
        funding, preferred = None, None
        if not skip:
            funding = shown.retain(book, K, knot, PAYER, n, require_drawn=True)
            preferred = source.old_gates.funding(arm.stage, arm.names(knot), n + len(arm.private_bits), mapped)
            require(preferred["chosen"] == mapped, "The inherited payer rule disagrees on this reached draw")
        reached = skip or funding["passes"]
        real_after = raw[name] if skip else raw[name] + (knot,)
        literal = transfer.layout_proof(arm, before, raw[name])
        after = transfer.layout_proof(shown, before, real_after) if reached else None
        cases[name] = {"skipped": skip, "gate_before": gate_before, "payer_donors": donors,
                       "same_payer_write": funding, "inherited_choice": preferred,
                       "before_projection": literal, "after_projection": after,
                       "signs": read_reference(raw[name], real_after, arm, shown if reached else None, knot, n, skip)}
    def both_signs(name):
        return all(cases[name]["signs"][word]["after"]["count"] > 0 for word in SIGNS)

    require(not both_signs("omit_M") and both_signs("omit_M_K") and not both_signs("omit_K") and both_signs("omit_D"),
            "The repeat or its skipped controls no longer have the nominated signs")
    require(both_signs("omit_J") == (which == "static"), "The nominated contrast under J does not reproduce")
    return {"knot": knot, "actual_payer": PAYER, "controls": cases, "both_signs_after_under_J": both_signs("omit_J"),
            "all_required_same_payer_gates_pass": all(x["skipped"] or x["same_payer_write"]["passes"] for x in cases.values())}


def run():
    enrollment, actual, refs = closed_prefix()
    before = enrollment.stage
    arms, raw, lower = frozen_references(enrollment)
    book = source.old_gates.GateBook()
    cases = {name: audit_step(name, law, before, arms, raw, book) for name, law in CHOSEN.items()}
    require(cases["observed"]["controls"]["physical"]["same_payer_write"]["gate"]["ordered_stage_sha256"] == actual["stage_sha256"],
            "The observed birth-25 gate checks a different physical stage")
    require(cases["observed"]["all_required_same_payer_gates_pass"], "An archived observed comparison fails its gate")
    return {"references": refs, "group": GROUP, "actual_prefix_birth": M, "actual_prefix_sha256": read.stamp(before),
            "Q": Q, "signs": SIGNS, "M": enrollment.M, "J": J, "D_index": D_INDEX, "D": enrollment.base[D_INDEX],
            "actual_observed_offer": actual, "lower_payment": lower, "tested_cases": cases,
            "physical_draws_made": 0, "largest_birth_examined": K, "later_N_preparation_checked": False}


if __name__ == "__main__":
    receipt = run()
    with (HERE / "result.json").open("w") as output:
        json.dump(receipt, output, indent=2)
        output.write("\n")
    print("Exact payer, whole-stage checks and signed original-input counts")
    for label, trial in receipt["tested_cases"].items():
        print(label, trial["all_required_same_payer_gates_pass"],
              {name: [(row["before"]["count"], row["after"]["count"]) for row in result["signs"].values()]
                      for name, result in trial["controls"].items()})
