"""Test birth 99 only after the source-only choice was recorded. No proposals or substitute private arms."""

from collections import Counter
from importlib.util import spec_from_file_location, module_from_spec
from itertools import combinations, product
import hashlib
import json

import source_choice as src


SELECTION_SHA = "d04f8227273bd0c76461845300ab6a6b8b847e9c14ccf7b2854b752d5db805c4"
P = (0, 1, 45, 10)
TARGET_SIGNS = ("0111", "1000")
WORDS = tuple(map("".join, product("01", repeat=4)))
PORTS = tuple(map("".join, product("01", repeat=3)))
ORIG = tuple(range(27))
MASK = (1 << 27) - 1


def present(panel):
    return {w: s for w, s in panel.items() if s is not None}


def sector(stage, axes, sign):
    found = {}
    with src.world(stage) as solver:
        pins = src.pin(axes, sign)
        while (state := src.model(solver, pins, stage)) is not None:
            u = state & MASK
            src.require(u not in found, "projected blocking repeated an input")
            found[u] = state
            solver.add_clause([-lit for lit in src.pin(ORIG, src.pattern(u, ORIG))])
    return found


def ids(values):
    return {"count": len(values), "sha256": hashlib.sha256(json.dumps(sorted(values), separators=(",", ":")).encode()).hexdigest()}


def exact_support(before, after, sign, q, forbidden):
    slot = P.index(45)
    opposite = sign[:slot] + ("1" if sign[slot] == "0" else "0") + sign[slot + 1:]
    pre = sector(before, P, sign)
    post = sector(after, P, sign)
    remaining = set()
    any_value = set()
    with src.world(after) as solver:
        for u in pre:
            fixed = src.pin(ORIG, src.pattern(u, ORIG))
            if src.model(solver, fixed + src.pin(P, opposite), after) is not None:
                remaining.add(u)
            if src.model(solver, fixed, after) is not None:
                any_value.add(u)
    src.require(post.keys() <= pre.keys() and any_value == (post.keys() | remaining), "support partition failed")
    allowed_before = {u for u in pre if src.pattern(u, q) not in forbidden}
    allowed_after = {u for u in post if src.pattern(u, q) not in forbidden}
    out = {"sibling": opposite, "before_target": ids(pre), "after_target": ids(post),
           "before_supporting_sibling_after": ids(remaining), "before_supporting_any_sign_after": ids(any_value),
           "before_original_inputs_erased": ids(pre.keys() - any_value), "before_fixed_to_sibling": ids(remaining - post.keys()),
           "before_either_holder_sign_after": ids(post.keys() & remaining), "before_target_with_reimposed_Q": ids(allowed_before),
           "after_target_with_reimposed_Q": ids(allowed_after), "after_originals_by_Q_word": dict(Counter(src.pattern(u, q) for u in post))}
    return out, set(pre), set(post)


def chronology(base, births, offers, omit):
    actual, reduced = tuple(base), tuple(base)
    events, unpaid, alternate = [], [], []
    width = max(map(max, base)) + 1
    for at, (k, offer) in enumerate(zip(births, offers[:len(births)], strict=True), 1):
        drawn = tuple(offer["held_pair"])
        src.require(offer["birth"] == at and tuple(offer["knot"]) == k and
                    [i for i, law in enumerate(actual) if set(drawn) <= set(law)] == offer["payer_roster_indices"],
                    "physical donor did not replay")
        actual += (k,)
        if at in omit:
            src.require(max(k) < width, "cannot erase a fresh real introduction without a substitute")
            continue
        src.require(max(k) <= width and k not in reduced, "retained offer skips a fresh name or repeats")
        donors = [{"pair": pair, "donors": [law for law in reduced if set(pair) <= set(law)]} for pair in combinations(k, 2)]
        payable = [row["pair"] for row in donors if row["donors"]]
        chosen = drawn if drawn in payable else next(iter(payable), None)
        record = {"birth": at, "knot": k, "drawn": drawn, "chosen": chosen, "width": width,
                  "donors": donors, "prior_unfunded": bool(unpaid)}
        if chosen is None:
            unpaid.append(record)
        elif chosen != drawn:
            alternate.append(record)
        events.append([at, k, drawn, chosen])
        reduced += (k,)
        width += int(max(k) == width)
    folder = src.ROOT / "experiments/REUSE-JOINT-23-20261204-001/REUSE-JOINT-23-20261204-001-E001_later_free_use/growth"
    spec = spec_from_file_location("_sealed_prefix_gate", folder / "prefix_proof.py")
    native = module_from_spec(spec)
    spec.loader.exec_module(native)
    retained = tuple(k for at, k in enumerate(births, 1) if at not in omit)
    gates = native.issue(base, retained)
    checked = native.verify(base, retained, gates)
    return {"recorded_retained_birth_count": len(retained), "chronologically_funded": not unpaid,
            "entire_recorded_stream_payable_on_its_actual_pair": not unpaid and not alternate,
            "unpaid_at": unpaid, "alternate_pair_at": alternate, "retained_payments": events,
            "birth99_donors_on_supplied_roster": record["donors"], "native_static_gate_check": checked,
            "gate_certificate_on_retained_prefixes": gates,
            "qualification": "Gate validation concerns each literal roster. After the first unpaid retained birth, "
                             "the later payer counts describe a supplied static sequence."}


def run():
    sealed = (src.HERE / "selection.json").read_bytes()
    src.require(hashlib.sha256(sealed).hexdigest() == SELECTION_SHA, "wrong already-issued temporal choice")
    choice = json.loads(sealed)
    base, all_births, offers, control, files = src.raw()
    births = all_births[:src.END]
    m, k = choice["M_birth"], choice["choice"]["birth"]
    q, forbidden = tuple(choice["Q"]), tuple(choice["source_forbidden"])
    j, d = choice["source_founder"]["founder_birth"], choice["source_lower_index"]
    n = births[-1]
    src.require(n == (11, 42, 45) and m < k < src.END and tuple(choice["choice"]["knot"]) == births[k - 1],
                "source choice does not match the one target")
    def stage(age, omitted=()):
        return base + tuple(law for at, law in enumerate(births[:age], 1) if at not in omitted)
    contexts = {"intact": (), "omit_M": (m,), "omit_repeat": (k,), "omit_both": (m, k)}
    at_source = {}
    for label, at, omitted in (("first_source", m, ()), ("first_repeated_loss_with_M_omitted", k, (m,))):
        before, after = stage(at - 1, omitted), stage(at, omitted)
        at_source[label] = {"birth": at, "before": {}, "after": {}}
        for w in forbidden:
            at_source[label]["before"][w] = present(src.panel(before, births[at - 1], PORTS, src.pin(q, w)))
            at_source[label]["after"][w] = present(src.panel(after, births[at - 1], PORTS, src.pin(q, w)))
            src.require(bool(at_source[label]["before"][w]) and set(at_source[label]["before"][w]) <= {"000", "111"}
                        and not at_source[label]["after"][w], "wrong signed source restriction")
    filters = [tuple(-lit for lit in src.pin(q, w)) for w in forbidden]
    panels, support, restoration = {}, {}, {}
    domains = {}
    for label, omitted in contexts.items():
        panels[label], support[label], domains[label] = {}, {}, {}
        for age in (k, src.END - 1, src.END):
            roster = stage(age, omitted)
            data = panels[label][age] = {"Q": src.panel(roster, q, WORDS)}
            if age == k:
                continue
            data["target"] = src.panel(roster, P, WORDS)
            data["Q_on_target"] = {w: present(src.panel(roster, q, WORDS, src.pin(P, w))) for w in TARGET_SIGNS}
            data["target_reimposing_Q"] = {}
            with src.world(roster, filters) as solver:
                for w in WORDS:
                    state = src.model(solver, src.pin(P, w), roster)
                    src.require(state is None or src.pattern(state, q) not in forbidden, "wrong reimposition model")
                    data["target_reimposing_Q"][w] = None if state is None else hex(state)
        for w in TARGET_SIGNS:
            row, u_pre, u_post = exact_support(stage(src.END - 1, omitted), stage(src.END, omitted), w, q, forbidden)
            support[label][w] = row
            domains[label][w] = u_pre, u_post
        src.require(all({MASK ^ u for u in domains[label][TARGET_SIGNS[0]][v]} == domains[label][TARGET_SIGNS[1]][v]
                        for v in (0, 1)), "sign cohorts differ by more than complement")
    for w in TARGET_SIGNS:
        raw_orig, restored_orig = domains["intact"][w][0], domains["omit_both"][w][1]
        support["omit_both"][w]["overlap_with_intact_before_target_cohort"] = ids(raw_orig & restored_orig)
        completed = panels["omit_both"][99]["target"][w]
        src.require(completed is not None and all(panels[other][99]["target"][w] is None for other in contexts
                    if other != "omit_both") and panels["omit_both"][99]["target_reimposing_Q"][w] is None,
                    "the two-omission interpretation fails")
        state = int(completed, 16)
        src.require(all(not src.holds(state, [births[at - 1]]) for at in (m, k)) and
                    src.holds(state, [base[d], births[j - 1], n]) and src.pattern(state, q) in forbidden,
                    "restoration does not violate both omitted laws and retain D, J and N")
        restoration[w] = {"full": hex(state), "original": hex(state & MASK), "Q_word": src.pattern(state, q),
                          "M_word": src.pattern(state, births[m - 1]), "repeat_word": src.pattern(state, births[k - 1]),
                          "D_word": src.pattern(state, base[d]), "J_word": src.pattern(state, births[j - 1]),
                          "N_word": src.pattern(state, n), "target_word": src.pattern(state, P)}
    # The target only has two possibilities for Q once its three original coordinates
    # are pinned. Check both in the double deletion, including all eight N words.
    route_ports = {}
    for age in (98, 99):
        both = stage(age, (m, k))
        route_ports[age] = {}
        for w in TARGET_SIGNS:
            route_ports[age][w] = {v: present(src.panel(both, n, PORTS, src.pin(P, w) + src.pin(q, v)))
                                   for v in panels["omit_both"][98]["Q_on_target"][w]}
    return {"label": "retrospective single locked double omission, one physical birth 99", "archive": src.SEAL,
            "source_choice_sha256": SELECTION_SHA, "inputs": files, "target": P, "target_signs": TARGET_SIGNS,
            "M": [m, births[m - 1]], "repeat": [k, births[k - 1]], "retained_D": [d, base[d]],
            "retained_J": [j, births[j - 1]], "N": [99, n], "Q": q, "source_forbidden": forbidden,
            "source_signed_alternatives": at_source, "panels": panels, "signed_originals": support,
            "complete_restorations": restoration, "conditional_N_words_in_double_omission": route_ports,
            "real_chronology_after_double_omission": chronology(base, births, offers, (m, k))}


if __name__ == "__main__":
    report = run()
    print("replay.json", src.save("replay.json", report))
