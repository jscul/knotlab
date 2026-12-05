"""Check the fixed payment failures and the winner's naturally recovered real pair."""

from itertools import product

from audit_inputs import require, read_at, save
from audit_phases import artifact_name
from audit_later import read_selected_source
from control_fixture import neutral
from chronology370 import names, native_pairs
from paid370 import PaidSourceAudit, aliases, gate
from relations370 import Project, digest, literal_state


DONORS = "f96a9d6960e9e2ee0bbd2278d9a811a7cbaab7ff"
ENROLLMENT = "3ff6930aca9081dce3c02046c24b0a9a065f8067"
PAID = "d12c64d86ade55352cd094408544f6138c171104"
DEEP = "c2b08e02c07b3114dd287c3e85d60734d93c67c6"


def material(arm, group, revision):
    base = tuple(map(tuple, read_at(DONORS, artifact_name("donors", arm, group))["base"]))
    stamp = read_at(ENROLLMENT, artifact_name("enrollment", arm, group))
    source = read_selected_source(stamp)
    term = read_at(revision, artifact_name("later", arm, group))
    births = tuple(map(tuple, term["births"]))
    payers = tuple(tuple(r["held_pair"]) for r in term["accepted_events"])
    summary = read_at(revision, artifact_name("summary", arm, group))
    return base, births, payers, source, stamp["decision"], summary


def translated(law, threshold, extra):
    return tuple(v if v < threshold else v + extra for v in law)


def lost_at_gate(pre, post, failure, short_proof):
    axes = tuple(failure["missing_triple"])
    representative = failure["missing_word"]
    complement = "".join("0" if x == "1" else "1" for x in representative)
    require(gate(pre)["passes"] and not gate(post)["passes"] and axes not in post and not failure["passes"],
            "The designated gate boundary or required unwritten triple changed")
    require(all(k in post for k in short_proof), "A law in the local contradiction is missing")
    small_names = sorted({v for law in short_proof for v in law} | set(axes))
    allowed = set()
    for bits in product((0, 1), repeat=len(small_names)):
        v = dict(zip(small_names, bits, strict=True))
        if all(len({v[x] for x in law}) == 2 for law in short_proof):
            allowed.add("".join(str(v[x]) for x in axes))
    require({representative, complement}.isdisjoint(allowed), "The concise three-law proof does not force both missing words")
    with Project(pre) as left, Project(post) as right:
        signed = {w: literal_state(left.obtain(axes, w), pre, axes, w, post[-1]) for w in (representative, complement)}
        require(all(right.obtain(axes, w) is None for w in signed), "A previously present required word survives the failed gate")
    return {"observed_triple": axes, "missing_after": list(signed), "full_states_before": signed,
            "local_three_written_laws": short_proof, "local_allowed": sorted(allowed), "native_gate_before": True, "native_gate_after": False}


def deep_group7():
    base, births, payers, src, choice, summary = material("deep", 7, DEEP)
    j, g = src["prior_introduction"]["birth"], src["prior_introduction"]["holder"]
    a, b = payers[j - 1]
    c = choice["J_choice"]["companion"]
    stage = base + births[:j - 1]
    templates = sorted({next(v for v in law if v not in (a, b)) for law in stage if {a, b} < set(law)})
    attempts = []
    for x in templates:
        laws, prescribed = neutral(a, b, x, g, g + 1, g + 2)
        checks = [pair in native_pairs(stage + laws[:i]) and gate(stage + laws[:i + 1])["passes"] for i, pair in enumerate(prescribed)]
        attempts.append([x, checks])
        if all(checks):
            break
    require(x == c and [list(k) for k in laws] == choice["J_choice"]["template"], "Source-time neutral selection differs")
    stage += laws
    failure = summary["first_J_failure"]
    for age in range(j + 1, 73):
        birth = translated(births[age - 1], g, 2)
        payer = translated(payers[age - 1], g, 2)
        require(payer in native_pairs(stage), "A retained native pair is unavailable before the neutral gate fails")
        if age < 72:
            stage += (birth,)
            require(gate(stage)["passes"], "The fixed comparison fails before the published b72 boundary")
    proof = (birth, (b, g + 1, g + 2), translated(births[58], g, 2))
    actual_step = failure["paid"]["gate"]
    require(j == 12 and g == 28 and failure["birth"] == 72 and failure["knot"] == list(births[71]) and digest(stage + (birth,)) == actual_step["ordered_stage_sha256"],
            "The signed group 7 failure would apply to a different fixed chronology")
    verdict = lost_at_gate(stage, stage + (birth,), actual_step, proof)
    return {"experimental_arm": "deep", "group": 7, "J": j, "J_real_payer": [a, b], "private_thirds_considered_at_J": attempts,
            "lawful_through_real_birth": 71, "first_failed_real_birth": 72, "real_knot": births[71], "funded_real_payer": payers[71],
            "comparison": verdict, "independent_of_c": "All tried common-third constructions contain (b,p,g), and each retains actual b59 and b72."}


def paid_group1():
    base, births, payers, source, choice, summary = material("paid", 1, PAID)
    m = source["birth"]
    plan = PaidSourceAudit(base, births[:m], payers[:m]).first_paid(source["axes"], source["lower_index"])
    require(plan["passes"] and all(plan["selected"][k] == choice["baseline"][k] for k in ("t", "h", "c")),
            "Inherited baseline prior to the supplemental defect changes")
    extra = tuple(map(tuple, choice["paid_choice"]["laws"]))
    added = {}
    for arm, raw in plan["paid_rosters"].items():
        pre = raw
        for law, payer in zip(extra, choice["paid_choice"]["required_pairs"], strict=True):
            require(tuple(payer) in native_pairs(pre), "Compensation has no payer at its fixed source stage")
            pre += (law,)
            require(gate(pre)["passes"], "Compensation lacks an independently valid initial private stage")
        added[arm] = pre
    r, rows = plan["paid_rosters"].copy(), {}
    width = plan["selected"]["private_names"][0]
    for age in range(m + 1, 60):
        for arm, stage in added.items():
            law = translated(births[age - 1], width, 4)
            chosen = translated(payers[age - 1], width, 4)
            pairs = aliases(stage, law, max(names(stage)) + 1)
            require(pairs and (age < 59 or chosen in pairs), "A compensation failure is incorrectly described as having an actual payer")
            prior = r[arm]
            ordinary = translated(births[age - 1], width, 3)
            require(aliases(prior, ordinary, max(names(prior)) + 1), "The ordinary comparison lacks a baseline payment")
            r[arm] += (ordinary,)
            require(gate(r[arm])["passes"], "The inherited comparison also fails before the described additional-law defect")
            if age < 59:
                added[arm] += (law,)
                require(gate(added[arm])["passes"], "The additional private laws fail before the published b59 boundary")
            else:
                given = summary["paid_endpoint"]["comparisons"]["revised"]["first_failure"][arm]
                require(given["birth"] == age and given["knot"] == list(births[age - 1]), "The revised failure refers to another physical law")
                # The independent baseline may order commuting sponsor/final writes differently.
                rows[arm] = lost_at_gate(stage, stage + (law,), given["gate"], extra + (law,))
    return {"experimental_arm": "paid", "group": 1, "baseline_passes_through_birth": 59, "additional_laws": extra,
            "revised_passes_through_birth": 58, "first_failed_real_birth": 59, "real_knot": births[58], "all_three_revised_histories": rows}


def winner_pair():
    base, births, payers, source, choice, summary = material("paid", 3, PAID)
    missing = tuple(sorted((choice["paid_choice"]["x"], choice["paid_choice"]["y"])))
    i = source["lower_index"]
    lower = base[:i] + base[i + 1:]
    require(missing not in native_pairs(lower + births[:source["birth"]]), "The paid winner has no actual initial missing pair in the D cut")
    incidences = []
    for age, (law, pair) in enumerate(zip(births, payers, strict=True), 1):
        if age <= source["birth"] or not set(missing) < set(law):
            continue
        cut = lower + births[:age - 1]
        donors = [k for k, k_law in enumerate(cut) if set(pair) < set(k_law)]
        other = [k for k, k_law in enumerate(cut) if set(missing) < set(k_law)]
        require(donors, "One observed incidence could not use its actual pair in the lower omission")
        incidences.append({"birth": age, "real_knot": law, "actual_payer": pair, "downstairs_donor_indices": donors,
                           "missing_pair_already_returned": bool(other), "specific_pair_donor_indices": other})
    require(len(incidences) == 2 and [r["birth"] for r in incidences] == [40, 65]
            and not incidences[0]["missing_pair_already_returned"] and incidences[0]["actual_payer"] != missing
            and incidences[1]["missing_pair_already_returned"] and incidences[1]["actual_payer"] == missing,
            "The originally missing pair is essential despite the independently shown ordinary renewal")
    stop = summary["decision"]
    require(stop["baseline_paid"] and stop["revised_paid"] and stop["baseline_payer"] == stop["common_payer"] == [5, 22],
            "The fixed winner differs on the two final paid histories")
    return {"experimental_arm": "paid", "group": 3, "initially_missing_pair": missing, "physical_suffix_incidences": incidences,
            "final_law": births[-1], "final_common_real_pair": stop["common_payer"], "baseline_and_revised_paid": True}


if __name__ == "__main__":
    receipt = {"scientific_seals": {"paid": PAID, "deep": DEEP}, "deep_earliest_gate_failure": deep_group7(),
               "paid_added_law_failure": paid_group1(), "why_the_winner_needs_no_payment_repair": winner_pair()}
    print(save("payment_boundaries.json", receipt))
