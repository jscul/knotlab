"""Check old-name repeat offers on just the five nominated saved prefixes."""

from collections import Counter
from contextlib import ExitStack
from hashlib import sha256
from itertools import combinations
import json

from donors381 import path
from records381 import HERE, PAIRED_DONORS, digest, git_bytes, past_path, read_at, require, save
from chronology370 import names, whole_gate
from obstruction381 import SCIENCE
from relations370 import FLIP, Project, held, literal_state, mask, obeys
from source_parent import array_prefix, DONORS as B373_DONORS, OUTCOME as B373_HISTORY, SOURCES as B373_M, prior_path


PAIRED_M = "beb10acf04e50b442364660be9ece2a5e0d7a828"
PAIRED_K = "581a98ef4b4ea8eab826f8fdfe0fd73ef6487d7b"
MIXED = ("001", "010", "011", "100", "101", "110")


def from_records(label, lower, m, j, d, q, signs, k, born, events):
    base = tuple(map(tuple, lower["base"]))
    births = tuple(map(tuple, born))
    before = base + births[:-1]
    law = births[-1]
    actual = events[-1]
    payer = tuple(actual["held_pair"])
    require(len(births) == k and 0 < j < m < k and len(set(q)) == 4 and signs[0].translate(FLIP) == signs[1]
            and tuple(actual["knot"]) == law and actual["birth"] == k
            and actual["stage_sha256"] == digest(before + (law,)), "A named repeat does not match the exact accepted prefix")
    donors = [i for i, rule in enumerate(before) if set(payer) < set(rule)]
    require(actual["payer_roster_indices"] == donors and donors, "The accepted repeat uses a different held pair")
    physical = {"M": m, "K": k, "J": j, "D_index": d, "D": base[d], "Q": tuple(q), "Q_words": tuple(signs),
                "K_knot": law, "K_drawn_payer": payer}
    positions = {"omit_M": len(base) + m - 1, "omit_D": d, "omit_J": len(base) + j - 1}
    cuts = {name: (before[:i] + before[i + 1:], before[i]) for name, i in positions.items()}
    return label, physical, before, cuts


def scenarios():
    for i in (0, 1, 2):
        lower = read_at(SCIENCE, path("donors", i))
        formed = read_at(SCIENCE, path("formation", i))["decision"]
        repeated = read_at(SCIENCE, path("repeat", i))
        k = repeated["decision"]["birth"]
        require(k == repeated["terminal_birth"], "The issued repeat phase extends beyond this diagnostic")
        yield from_records(f"registered group {i}", lower, formed["birth"], formed["J"], formed["D_index"],
                           formed["Q"], formed["Q_words"], k, repeated["births"], repeated["accepted_events"])
    for label, donor_seal, m_seal, k_seal, paths, i in (
        ("archived B374 group 1", PAIRED_DONORS, PAIRED_M, PAIRED_K, past_path, 1),
        ("archived B373 group 6", B373_DONORS, B373_M, B373_HISTORY, prior_path, 6),
    ):
        lower = read_at(donor_seal, paths("donors", i))
        marker = read_at(m_seal, paths("enrollment", i))["decision"]
        m, j = marker["source"], marker["founder"]
        if i == 1:
            repeat = read_at(k_seal, paths("repeat", i))
            k = repeat["terminal_birth"]
            born, events = repeat["births"], repeat["accepted_events"]
            require(k == repeat["decision"]["birth"] == 30, "The archived B374 repeat changed")
        else:
            k = 22
            archive = git_bytes(k_seal, paths("later", i)).decode("ascii")
            born, events = (array_prefix(archive, key, k) for key in ("births", "accepted_events"))
        yield from_records(label, lower, m["source_birth"], j["founder_birth"], m["starting_index"],
                           m["quartet"], m["old_excluded"], k, born, events)


def held_menu(before):
    ids = sorted(names(before))
    written = set(before)
    funding = {}
    for i, law in enumerate(before):
        for pair in combinations(law, 2):
            funding.setdefault(pair, []).append(i)
    candidates = {}
    for knot in combinations(ids, 3):
        if knot in written:
            continue
        payers = tuple(pair for pair in combinations(knot, 2) if pair in funding)
        if payers:
            candidates[knot] = payers
    return ids, funding, candidates


def survives_append(project, law, axes, signed, model):
    if obeys(model, (mask(law),)):
        return True
    # The same exact six mixed triple words give a direct SAT test after appending a NAE law.
    given = held(axes, signed)
    return any(project.obtain(law, mixture, given) is not None for mixture in MIXED)


def detailed_pair(before, cuts, q, signed, law, donors, payers, gate):
    result = {}
    for label, (roster, erased) in cuts.items():
        examples = {}
        with Project(roster) as pre, Project(roster + (law,)) as after:
            for s in signed:
                initial = pre.obtain(q, s)
                selected = after.obtain(q, s)
                require(initial is not None, "A diagnostic starts after its required old word disappeared")
                absent_old = literal_state(initial, roster, q, s, erased)
                allowed = None if selected is None else literal_state(selected, roster + (law,), q, s, erased)
                require(allowed is not None or not obeys(initial, (mask(law),)), "A preceding witness contradicts the signed exclusion")
                examples[s] = {"before_model": absent_old, "after_model": allowed}
        require(len({x["after_model"] is None for x in examples.values()}) == 1, "The exact signed pair violates complement symmetry")
        result[label] = {"signed": examples, "both_remain": all(x["after_model"] is not None for x in examples.values())}
    return {"offer": law, "all_actual_stage_payers": {",".join(map(str, pair)): donors[pair] for pair in payers},
            "native_6_8_gate": gate, "signed_literal_deletions": result,
            "bare_double_M_K_omission_preserves_Q_as_pre_M_cut": all(x["before_model"] for x in result["omit_M"]["signed"].values())}


def compare(producer, item):
    label, roles, before, cuts = item
    ids, donors, menu = held_menu(before)
    require(ids == list(range(len(ids))) and producer["pre_repeat_stage_sha256"] == digest(before)
            and producer["cut_sha256"] == {k: digest(v[0]) for k, v in cuts.items()},
            "One fixed physical or omission roster changes")
    actual = roles["K_knot"]
    q, signed = roles["Q"], roles["Q_words"]
    require(actual in menu and roles["K_drawn_payer"] in menu[actual], "The observed K is unavailable in the physical offer menu")
    classification = {}
    tally = Counter()
    with ExitStack() as ctx:
        reads = {k: ctx.enter_context(Project(stage)) for k, (stage, _) in cuts.items()}
        calibration = {k: s.obtain(q, signed[0]) for k, s in reads.items()}
        require(None not in calibration.values(), "A source is unavailable on a fixed pre-repeat cut")
        for law in menu:
            if survives_append(reads["omit_M"], law, q, signed[0], calibration["omit_M"]):
                continue
            d, j = (survives_append(reads[cut], law, q, signed[0], calibration[cut]) for cut in ("omit_D", "omit_J"))
            classification[law] = d, j
            tally["repeat"] += 1
            tally["D"] += d
            tally["J"] += j
            tally["both"] += d and j
    lawful, vetted, good = Counter(), {}, []
    for law, (d, j) in classification.items():
        verdict = whole_gate(before + (law,))
        vetted[law] = verdict
        if verdict["passes"]:
            lawful["repeat"] += 1
            lawful["D"] += d
            lawful["J"] += j
            lawful["both"] += d and j
            if d and j:
                good.append(law)
    alias = Counter(len(d) for d in menu.values())
    stats = {"existing_names": len(ids), "pre_repeat_laws": len(before), "held_pairs": len(donors),
             "old_offer_triples": len(menu), "old_payer_labels": sum(map(len, menu.values())),
             "old_triples_by_payer_multiplicity": {str(k): v for k, v in sorted(alias.items())},
             "fresh_offer_triples": len(donors), "fresh_payer_labels": len(donors), "fresh_repeat_triples": 0,
             "repeat_M_excluded": tally["repeat"], "repeat_and_D_survives": tally["D"],
             "repeat_and_J_survives": tally["J"], "repeat_and_both_survive": tally["both"],
             "physical_gates_tested": len(vetted), "physical_legal_repeats": lawful["repeat"],
             "physical_legal_and_D_survives": lawful["D"], "physical_legal_and_J_survives": lawful["J"],
             "physical_legal_and_both_survive": lawful["both"]}
    require(producer["case"] == label and stats == producer["counts"], "Independent semantic and native gates change the exhaustive summary")
    require(tuple(producer["first_fully_qualifying_triple"] or ()) == (good[0] if good else ()) and actual in classification
            and dict(zip(("D", "J"), classification[actual], strict=True)) == producer["actual_K_survival"]
            and vetted[actual]["passes"], "A selected static alternative or the physical repeat has a different classification")
    examples = {"actual": detailed_pair(before, cuts, q, signed, actual, donors, menu[actual], vetted[actual])}
    if good:
        first = good[0]
        examples["first_legal_surviving_alternative"] = detailed_pair(before, cuts, q, signed, first, donors, menu[first], vetted[first])
    return {"case": label, "fixed_roles": roles, "same_exhaustive_counts": stats,
            "all_gate_legal_offers_preserving_D_and_J": good, "signed_certificates": examples,
            "old_triple_menu_and_paying_pairs_sha256": digest(list(menu.items())), "pre_repeat_stage_sha256": digest(before)}


if __name__ == "__main__":
    locator = HERE.parent / "repeat_offers" / "result.json"
    producer_data = locator.read_bytes()
    producer = json.loads(producer_data)["evidence"]["cases"]
    cases = [compare(given, computed) for given, computed in zip(producer, scenarios(), strict=True)]
    require([d["signed_certificates"]["actual"]["signed_literal_deletions"]["omit_J"]["both_remain"] for d in cases]
            == [False, False, False, True, True], "The three physical repeats and two archived controls are not distinguished")
    print(save("repeat_offers_referee.json", {"authorized_prefix_seal": SCIENCE, "producer_result_sha256": sha256(producer_data).hexdigest(),
                                             "no_physical_draws": True, "paid_inheritance_not_tested": True,
                                             "fresh_third_preserves_every_old_state_by_an_opposite_held_value": True,
                                             "independent_method": "Direct mixed-word assumptions in Glucose4 plus exact whole-stage gate for every repeater",
                                             "cases": cases}))
