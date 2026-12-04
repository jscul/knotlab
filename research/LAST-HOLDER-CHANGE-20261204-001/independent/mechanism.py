"""Check the reported local elimination, implication cores and concrete trace."""

from hashlib import sha256
from itertools import product
import json
from time import perf_counter

from pysat.solvers import Cadical195, Glucose3

from replay import HERE, ROOT, HOLDER, INPUTS, JOIN, MIXED, SOURCE_SHA, Twin, clauses, load_source, valid, word_at


PRODUCED = (ROOT / "artifacts/LAST-HOLDER-CHANGE-20261204-001"
            / "LAST-HOLDER-CHANGE-20261204-001-E001_determining_birth/mechanism")


def literal(x, bit):
    return (2 * bit - 1) * (x + 1)


def check_normalized(pre, claim):
    x_sign = claim["sign_original"]
    with Twin(pre) as twin:
        for sign in (0, 1):
            pin = literal(x_sign, sign)
            if not twin.solver.solve(assumptions=(pin,)):
                raise ValueError("A normalized polarity is vacuous")
            for role, row in claim["allowed_values_in_normalized_ambiguous_pairs"].items():
                function = twin.one if role == "matching_holder" and sign or role == "opposite_holder" and not sign else twin.zero
                for name, bits in row.items():
                    observed = [b for b in (0, 1) if twin.solver.solve(assumptions=(pin, (2 * b - 1) * function(int(name))))]
                    if observed != sorted(b ^ sign for b in bits):
                        raise ValueError("The independently pinned pre-stage bit projection differs under one polarity")
    return "both complementary polarities"


def local_projection(base, before, post, claim):
    local = tuple(tuple(k) for k in claim["local_laws"])
    if local != tuple(post[len(base) + birth - 1] for birth in claim["births"]):
        raise ValueError("At least one law in the explanatory elimination does not match its real birth")
    parent = tuple(claim["parent_order"])
    distinct = sorted({x for k in local for x in k})
    if set(distinct) != set(parent) | set(JOIN) or set(parent).intersection(JOIN):
        raise ValueError("The local explanation omits one named parent or joins the boundary to an unlisted variable")
    words6 = {"".join(w) for w in product("01", repeat=6)}
    checked = {}
    for row in claim["deletions"]:
        omitted = row["omitted_birth"]
        have = local if omitted is None else tuple(k for birth, k in zip(claim["births"], local, strict=True) if birth != omitted)
        present = set()
        for bits in product((0, 1), repeat=len(distinct)):
            state = sum(bit << x for x, bit in zip(distinct, bits, strict=True))
            if valid(state, have):
                present.add(word_at(state, parent))
        absent = sorted(words6 - present)
        if len(present) != row["allowed_parent_words"] or absent != row["excluded_parent_words"]:
            raise ValueError("Direct local enumeration disagrees with a six-place elimination or one of its deletions")
        checked["all" if omitted is None else str(omitted)] = {"allowed": len(present), "excluded": absent}
    global_relations = {}
    for stage_name, raw in (("pre", before), ("post", post)):
        with Glucose3(bootstrap_with=list(clauses(raw))) as solver:
            present = [w for w in sorted(words6) if solver.solve(assumptions=tuple(literal(x, int(bit))
                                                                                  for x, bit in zip(parent, w, strict=True)))]
        global_relations[stage_name] = {"allowed": len(present),
                                        "erasure_cardinalities": [len({w[:i] + w[i + 1:] for w in present}) for i in range(6)]}
    return {"parent_order": parent, "local_four_law_elimination": checked,
            "full_roster_parent_projection": global_relations}


def describe_pair(raw, stage, width):
    pair = tuple(int(x, 16) for x in raw)
    a, b = pair
    if (min(pair) < 0 or max(pair).bit_length() > width or not valid(a, stage) or not valid(b, stage)
            or word_at(a, INPUTS) != word_at(b, INPUTS) or [word_at(s, (HOLDER,)) for s in pair] != ["0", "1"]):
        raise ValueError("A core-omission witness violates its partial law set or raw pair semantics")
    return pair


def core_certificate(stage, core, target, arm=None, sign_name=1):
    indices = core["global_indices"]
    if indices != sorted(set(indices)) or len(indices) != core["size"] or any(not 0 <= i < len(stage) for i in indices):
        raise ValueError("A sufficient core has a duplicate, omitted index or an unavailable law")
    formatted = {"starting_indices_zero_based": [i for i in indices if i < 32],
                 "accepted_births_one_based": [i - 31 for i in indices if i >= 32]}
    if formatted != core["laws"]:
        raise ValueError("The displayed core labels do not identify the same raw laws")
    laws = tuple(stage[i] for i in indices)
    signs = (0, 1) if target else (None,)
    for sign in signs:
        with Twin(laws) as query:
            if sign is not None:
                var = query.one if (arm == "losing" and sign == 0) or (arm == "matching" and sign == 1) else query.zero
                query.solver.add_clause(tuple((1 - 2 * (bit ^ sign)) * var(x) for x, bit in target.items()))
            conditioning = () if sign is None else (literal(sign_name, sign),)
            if query.solver.solve(assumptions=conditioning):
                raise ValueError("An independent solver found a counterexample to the supplied core")
    omissions = core["each_omission_allows_a_counterexample"]
    if sorted(row["omitted_global_index"] for row in omissions) != indices:
        raise ValueError("An inclusion-minimality claim is missing a single-omission check")
    width = max(x for law in stage for x in law) + 1
    for row in omissions:
        omit = row["omitted_global_index"]
        result = describe_pair(row["full_states_hex"], tuple(stage[i] for i in indices if i != omit), width)
        if target:
            side = result[int(arm == "losing")]
            if word_at(side, (sign_name,)) != "0" or all((side >> x) & 1 == val for x, val in target.items()):
                raise ValueError("A listed single omission does not break the normalized target implication")
    return {"laws": len(indices), "omission_witnesses": len(omissions), "independent_polarity_queries": len(signs)}


def essential_in_full(post, claim):
    with Twin(post) as original:
        if original.solver.solve():
            raise ValueError("The full stage permits an opposing pair")
        n = original.width
        source = [(i, law) for i, law in enumerate(post)]
        flags = tuple(2 * n + 1 + i for i, _ in source)
        guarded = [(-q, *clause) for (i, knot), q in zip(source, flags, strict=True)
                   for name in (original.zero, original.one) for clause in clauses((knot,), name)]
        guarded.extend(((-HOLDER - 1,), (original.one(HOLDER),)))
        reopened = []
        with Glucose3(bootstrap_with=guarded) as solver:
            for i, flag in enumerate(flags):
                if solver.solve(assumptions=flags[:i] + (-flag,) + flags[i + 1:]):
                    reopened.append(i)
    reported = claim["individually_necessary_laws"]
    declared = sorted(reported["starting_indices_zero_based"] + [i + 31 for i in reported["accepted_births_one_based"]])
    if reopened != declared or len(reopened) != claim["individually_necessary_count"]:
        raise ValueError("The independently checked full-stage single omissions produce a different list")
    for birth, consequential in claim["individual_necessity_of_local_births"].items():
        if (int(birth) + 31 in reopened) != consequential:
            raise ValueError("A local factor's removal was mislabeled in the full stage")
    return {"count": len(reopened), "all_omissions_checked": len(post), "displayed_register": reported}


def trace_steps(stage, start, steps):
    held = dict(start)
    for step in steps:
        actual = tuple(step["knot"])
        peers = dict(step["from"])
        x, bit = step["forces"]
        if (stage[31 + step["birth"]] != actual or set(actual) != {*peers, x}
                or len(peers) != 2 or len(set(peers.values())) != 1
                or any(held.get(y) != val or bit == val for y, val in peers.items())
                or (x in held and held[x] != bit)):
            raise ValueError("The concrete trace cites an unheld or incorrect NAE implication")
        held[x] = bit
    return held


def check_trace(pre, post, record):
    if (record["selection"]["sha256"] != SOURCE_SHA or record["birth"] != 364 or tuple(record["new_knot"]) != JOIN
            or record["original_name_order"] != list(INPUTS)):
        raise ValueError("The displayed trace is attached to a different stage or input scope")
    word = record["original_word"]
    pair = describe_pair([r["state_hex"] for r in record["before"]], pre, max(x for k in pre for x in k) + 1)
    if any(word_at(s, INPUTS) != word for s in pair) or not valid(pair[0], post) or valid(pair[1], post):
        raise ValueError("A concrete trace example does not reproduce the two different outcomes")
    fixed = record["fixed_word_trace"]
    start = dict(fixed["original_assumptions_used"] + [fixed["holder_assumption"]])
    values = trace_steps(pre, start, fixed["unit_steps"])
    if "".join(str(values[x]) for x in JOIN) != fixed["forced_word"]:
        raise ValueError("The fixed-word trace does not produce the stated forbidden word")
    broad = record["broader_trace"]
    start = dict(broad["original_assumptions_used"] + [broad["holder_assumption"]])
    unsplit = trace_steps(pre, start, broad["before_case_split"])
    failed = broad["failed_literal"]
    assumed, bit = failed["assume"]
    trial = trace_steps(pre, unsplit | {assumed: bit}, failed["unit_steps"])
    conflict = failed["contradiction"]
    true = dict(conflict["values"])
    if (tuple(conflict["knot"]) != pre[31 + conflict["birth"]] or set(true) != set(conflict["knot"])
            or any(trial.get(x) != val for x, val in true.items()) or len(set(true.values())) != 1
            or tuple(failed["conclude"]) != (assumed, 1 - bit)):
        raise ValueError("The reported failed-literal trace does not reach its exact conflict")
    forced = trace_steps(pre, unsplit | {assumed: 1 - bit}, broad["after_case_split"])
    outcome = "".join(str(forced[x]) for x in JOIN)
    if outcome != broad["forced_word"]:
        raise ValueError("The partially fixed trace does not force the stated joined word")
    with Glucose3(bootstrap_with=list(clauses(pre))) as solver:
        for sign in (0, 1):
            pins = tuple(literal(x, val ^ sign) for x, val in start.items())
            if not solver.solve(assumptions=pins) or any(solver.solve(assumptions=(*pins, literal(x, 1 ^ sign ^ int(val))))
                                                       for x, val in zip(JOIN, outcome, strict=True)):
                raise ValueError("A broad trace counterexample or vacuous polarity was found")
    return {"recorded_input": word, "old_joined_words": [word_at(s, JOIN) for s in pair], "surviving_holder": 0,
            "trace_pre_birth_laws": True, "failed_literal": failed["assume"], "forced_joined_word": outcome,
            "partial_pins_nonempty_and_force_word_in_both_polarities": True}


def main():
    started = perf_counter()
    base, pre, post = load_source()
    path = PRODUCED / "mechanism.json"
    trace = PRODUCED / "concrete_trace.json"
    claim, trace_claim = (json.loads(p.read_bytes()) for p in (path, trace))
    if claim["source_sha256"] != SOURCE_SHA or claim["holder"] != HOLDER or [claim["pre_knots"], claim["post_knots"]] != [395, 396]:
        raise ValueError("The proof sources are not the two frozen rosters")
    normalized = check_normalized(pre, claim)
    local = local_projection(base, pre, post, claim["local_elimination"])
    named = claim["pre_stage_implication_cores"]
    parents = claim["local_elimination"]["parent_order"]
    targets = {"all_24_original_values_at_normalized_ambiguity":
               ({int(x): v for x, v in claim["old_original_coordinates_fixed_by_normalized_ambiguity"].items()}, "matching"),
               "six_parent_values_on_losing_side": ({x: 1 for x in parents}, "losing"),
               "four_parent_values_on_matching_side": ({x: 1 for x in parents[:4]}, "matching")}
    cores = {k: core_certificate(pre, named[k], target, side) for k, (target, side) in targets.items()}
    whole = claim["whole_stage_determination"]
    cores["whole_post_stage"] = core_certificate(post, whole["sufficient_core"], {})
    removal = essential_in_full(post, whole)
    rendered = check_trace(pre, post, trace_claim)
    ordinary = claim["ordinary_poststage_without_requiring_old_ambiguity"]
    for key, record in ordinary.items():
        state = int(record["state_hex"], 16)
        x, y = (1, HOLDER) if key == "holder_differs_from_original_1" else JOIN[:2]
        if not valid(state, post) or word_at(state, (x, y)) in ("00", "11"):
            raise ValueError("A claimed limitation of the compact rule has no valid post-stage example")
    result = {"mechanism_source_sha256": sha256(path.read_bytes()).hexdigest(), "trace_source_sha256": sha256(trace.read_bytes()).hexdigest(),
              "normalized_checks": normalized, "four_law_elimination": local, "inclusion_minimal_cores": cores,
              "full_stage_individual_necessity": removal, "trace": rendered, "limits_of_the_conditioned_rule_verified": list(ordinary),
              "seconds": round(perf_counter() - started, 6)}
    (HERE / "mechanism.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
