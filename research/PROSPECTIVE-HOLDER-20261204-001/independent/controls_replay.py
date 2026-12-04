"""Check the actual and private first-use interventions without the producing matcher."""

import argparse
from collections import Counter
from functools import cache
from itertools import combinations, product
import sys

from pysat.solvers import Cadical195, Glucose3

from engine import HERE, INPUTS, ROOT, atomic_record, exact, prior, read, source_sha
from run import ARTIFACT, FIRST_USE_SHA, continuation


sys.path.insert(0, str(ROOT / "research/READ-WHILE-FOUR-20261204-001/independent"))
from controls_check import validated_releases
sys.path.pop(0)

REGISTERED = ARTIFACT / "controls/first_use.json"
REGISTERED_SHA = "9986036fb2d14766ceb60681df3017ff17f36efd30022bf24d474e341551f2e3"
FULL_COPY = ARTIFACT / "controls/full_copy.json"
FULL_COPY_SHA = "f222f99450de9100e1874a6c7139b4a6a9ae58a5c517e78e512cbe00fe6f15b8"


def need(condition, message):
    if not condition:
        raise ValueError(message)


@cache
def gate(laws):
    return exact.prior().previous_gate()(laws)


def port_words(laws, target):
    free = set(target) - set(exact.names(laws))
    clauses = list(exact.nae(laws)) + [(x + 1, -x - 1) for x in free]
    with Glucose3(bootstrap_with=clauses) as solver:
        return tuple(word for word in exact.ALL3 if solver.solve(assumptions=exact.pins(target, word)))


def release_outcomes(base, actor, claimed):
    for index, row in enumerate(claimed):
        expected = {w: w in actor["released"].get(index, {}) for w in ("000", "111")}
        need(row == {"index": index, "knot": list(base[index]), "equal_words_allowed": expected},
             "Independent replay differs on a stated deletion orientation")
    need(len(claimed) == len(base), "Not every starting deletion was disclosed")


def panel_matches(real, claim):
    need((list(real["before"]), list(real["after"]), real["indispensable"], real["deletions"], 2 * real["deletions"])
         == (claim["before"], claim["after"], claim["needed_start"], claim["deletions_checked"], claim["equal_word_checks"]),
         "Independent 8-to-6 panel or starting-deletion count disagrees")


def actual_inputs():
    selected, base, births, event, full, _ = continuation()
    need(full[:-1] == births and event["use"] == len(full), "The actual use is not immediately after the sealed prefix")
    need(source_sha(REGISTERED) == REGISTERED_SHA, "The registered intervention changed")
    claim = read(REGISTERED)
    holder, join, source = selected["holder"], full[-1], base + births
    need((claim["holder"], claim["use"], claim["join"], claim["source_sha256"], claim["intact_reference_sha256"],
          claim["base_sha256"], claim["births_sha256"])
         == (holder, len(full), list(join), FIRST_USE_SHA, exact.stamp(source), exact.stamp(base), exact.stamp(full)),
         "The intervention belongs to a different raw history")
    return base, births, holder, join, source, claim


def actual_order(base, births, holder, join, source, order, claim):
    support = prior.reading_choice(source, holder, order)
    need(list(support) == claim["support"], "The independent pruning order selected a different support")
    for dropped, states in claim["minimality_witnesses"].items():
        name = int(dropped)
        a, b = (int(state, 16) for state in states)
        change = a ^ b
        need(name in support and change & (1 << name) and change & (1 << holder)
             and all(not change & (1 << other) for other in support if other != name)
             and exact.valid(a, source) and exact.valid(b, source), "A recorded support-minimality witness is invalid")
    need(set(claim["minimality_witnesses"]) == {str(x) for x in support}, "Support minimality lacks a checked deletion")
    table = exact.compatible_reading(exact.reading_rows(source, support, holder))
    need(table == claim["intact_function"]["words"], "The independently projected exact support table differs")
    panel = exact.reference_panel(base, births, join, support, holder, table)
    panel_matches(panel, claim["panel"])
    release_outcomes(base, panel, claim["actual_outcomes"])
    releases = validated_releases(base, births, join, holder, support, table, panel, claim["panel"]["deletion_witnesses"])
    return support, table, panel, releases


def rename_private(source, indices, support, holder, first_fresh):
    rows = tuple(source[i] for i in indices)
    hidden = sorted(set(exact.names(rows)) - set(support) - {holder})
    renamed = {x: first_fresh + j for j, x in enumerate(hidden)}
    private = tuple(tuple(sorted(renamed.get(x, x) for x in law)) for law in rows)
    counts = Counter(pair for law in private for pair in combinations(law, 2) if pair[0] >= first_fresh)
    repeated = [[*pair, count] for pair, count in sorted(counts.items()) if count > 1]
    return private, renamed, repeated


def minimized_core(source, support, holder, table, exact_domain, reverse):
    columns = support + (holder,)
    laws = [max(exact.names(source)) + 2 + i for i in range(len(source))]
    rules = [(-g, *clause) for g, knot in zip(laws, source, strict=True) for clause in exact.nae((knot,))]
    if exact_domain:
        rules.extend(tuple(-pin for pin in exact.pins(columns, word + str(bit))) for word, bit in table.items())
    else:
        switches = []
        for j, (word, bit) in enumerate(sorted(table.items()), 1):
            switch = laws[-1] + j
            switches.append(switch)
            rules.extend((-switch, pin) for pin in exact.pins(columns, word + str(1 - bit)))
        rules.append(tuple(switches))
    active = list(laws)
    with Cadical195(bootstrap_with=rules) as solver:
        need(not solver.solve(assumptions=active), "The source core already has a forbidden boundary extension")
        for i in sorted(range(len(laws)), reverse=reverse):
            active[i] = -laws[i]
            if solver.solve(assumptions=active):
                active[i] = laws[i]
    return tuple(i for i, literal in enumerate(active) if literal > 0)


def funded_rosters(before, births, holder, join, first_fresh):
    if exact.such_pairs(before) & set(combinations(join, 2)):
        yield "existing", (), ()
        return
    sponsors = [(i, k) for i, k in enumerate(births, 1) if holder in k and len(set(k) & set(join)) == 2]
    if not sponsors:
        return
    _, first = sponsors[0]
    a, b = sorted(set(first) & set(join))
    anchor = tuple(sorted((a, b, first_fresh)))
    yield "first_original", (first,), ()
    yield "fresh_third", (), (anchor,)
    other_names = sorted({name for law in before if a in law for name in law} - {a, b})
    for c in other_names:
        arrival = tuple(sorted((a, c, first_fresh)))
        if all(gate(before + extra)["passes"] for extra in ((arrival,), (arrival, anchor), (arrival, anchor, join))):
            yield "paid_two_births", (), (arrival, anchor)
            break
    for i, sponsor in sponsors[1:]:
        yield f"archived_birth_{i}", (sponsor,), ()


def ground_boundary_claim(rows, table, claim):
    realizable = {word + str(bit) for word, bit in table.items()}
    expected = realizable <= rows and not {word + str(1 - bit) for word, bit in table.items()} & rows
    need(expected == claim["matches_on_intact_domain"], "Computed boundary conflicts with the reported intact-domain match")
    if expected:
        need((realizable == rows) == claim["exact_domain"], "Computed boundary conflicts with the reported exact domain")
        if not claim["exact_domain"]:
            word = claim["outside_word"]
            need(word not in table and any(word + bit in rows for bit in "01"), "An extra reported reading word is impossible")
        return realizable == rows
    example = claim["example"]
    word, bit = example["word"], example["expected"]
    need(table[word] == bit and ((example["kind"] == "lost" and word + str(bit) not in rows)
                                 or (example["kind"] == "opposite output" and word + str(1 - bit) in rows)),
         "The reported comparator boundary counterexample does not reproduce")
    return False


def registered_attempts(base, births, holder, join, source, support, table, claim):
    first_private = max(exact.names(source + (join,))) + 1
    kept = tuple(law for law in births if holder not in law)
    desired = iter(claim["attempts"])
    checked = []
    seen_cores, seen_rosters = set(), set()
    allowed = {word + str(bit) for word, bit in table.items()}
    complement = {word + str(1 - bit) for word, bit in table.items()}
    for domain_exact, reverse in product((True, False), repeat=2):
        template = {"core": "exact_domain" if domain_exact else "intact_outputs", "core_order": "descending" if reverse else "ascending"}
        indices = minimized_core(source, support, holder, table, domain_exact, reverse)
        if indices in seen_cores:
            continue
        seen_cores.add(indices)
        private, renamed, repeated = rename_private(source, indices, support, holder, first_private)
        need(repeated and not set(private) & set(base), "An unexpected literal or no-pair rejection changes the attempted roster")
        copied = set(exact.reading_rows(private, support, holder))
        need(allowed <= copied and not complement & copied and (not domain_exact or allowed == copied),
             "Independently contracted private core changes its registered boundary")
        initial = base + kept + tuple(law for law in private if law not in base + kept)
        for funding, sponsor, anchors in funded_rosters(initial, births, holder, join, first_private + len(renamed)):
            retained = kept + sponsor
            added = retained + tuple(law for law in private if law not in base + retained) + anchors
            if added in seen_rosters:
                continue
            seen_rosters.add(added)
            before = base + added
            report = next(desired, {})
            need({key: report.get(key) for key in (*template, "funding")} == {**template, "funding": funding}
                 and len(before) == len(set(before)) and join not in before
                 and exact.such_pairs(before) & set(combinations(join, 2)),
                 "The independently reconstructed funding sequence differs from the filed registered attempts")
            pre, post = gate(before), gate(before + (join,))
            detail = {**template, "funding": funding, "private_source_knots": len(indices), "roster_sha256": exact.stamp(before)}
            if not (pre["passes"] and post["passes"]):
                need(report["reason"] == "comparator gate failure"
                     and report["gates"] == {"before": pre["passes"], "after": post["passes"]},
                     "Independent whole-stage gate contradicts a registered failure")
                detail["rejection"] = {"before_gate": pre, "after_gate": post}
            else:
                need(report["reason"] == "comparator context changes the intact function",
                     "The claimed registered failure reason differs from the exact stages")
                words = set(exact.reading_rows(before, support, holder))
                need(not ground_boundary_claim(words, table, report["boundary"]),
                     "A registered rejected comparator actually preserves the exact context reading")
                detail["rejection"] = {"context_boundary": report["boundary"]}
            checked.append(detail)
    need(not claim["matched"] and next(desired, None) is None and len(checked) == len(claim["attempts"]),
         "At least one registered comparison is missing or independently qualifies")
    return checked


def port_alignment(source, context, support, holder, join, table, claim):
    cols = support + tuple(x for x in join if x != holder)
    orders = {}
    width = max(exact.names(source + (join,))) + 1
    for side, laws in (("actual", source), ("private", context)):
        allowed = set()
        with Glucose3(bootstrap_with=list(exact.nae(laws)) + [(width, -width)]) as solver:
            for word, sign in table.items():
                for left, right in product("01", repeat=2):
                    rest = iter((left, right))
                    port = "".join(str(sign) if x == holder else next(rest) for x in join)
                    if solver.solve(assumptions=exact.pins(cols, word + left + right)):
                        allowed.add((word, port))
        orders[side] = {"before": allowed, "after": {(word, port) for word, port in allowed if port in exact.NAE3}}
    counts = {side: {phase: len(rows) for phase, rows in sets.items()} for side, sets in orders.items()}
    need(claim["row_counts"] == counts, "The broader support-and-port relation has different projection counts")
    differences = {}
    for phase in ("before", "after"):
        correct = orders["actual"][phase] == orders["private"][phase]
        need(correct == claim[phase + "_equal"], "The reported broader port-table equivalence differs")
        if correct:
            continue
        row = claim["differences"][phase]
        key = row["support_word"], row["ports"]
        need((key in orders["actual"][phase], key in orders["private"][phase]) == (row["actual"], row["private"])
             and row["actual"] != row["private"], "The claimed port-table counterexample is invalid")
        differences[phase] = {"example": row, "symmetric_difference_rows": len(orders["actual"][phase] ^ orders["private"][phase])}
    return {"counts": counts, "differences": differences}


def replay_release_extensions(base, added, source, holder, join, support, releases, claim):
    fixed_names = tuple(x for x in exact.names(source + (join,)) if x != holder)
    selected = tuple(sorted((set(support) | set(join)) - {holder}))
    passed = Counter()
    for equal, items in releases.items():
        for index, proof in items.items():
            state = int(proof["state_hex"], 16)
            kept = base[:index] + base[index + 1:] + added
            reported = claim[str(index)][equal]
            need(reported["support_word"] == proof["support_word"], "The control changes a realized deletion input")
            for kind, columns in (("whole", fixed_names), ("support_ports", selected)):
                word = exact.as_word(state, columns)
                pins = exact.pins(columns + (holder,), word + equal[0])
                with (Glucose3(bootstrap_with=list(exact.nae(kept))) as before,
                      Cadical195(bootstrap_with=list(exact.nae(kept + (join,)))) as after):
                    admitted, retained = before.solve(assumptions=pins), after.solve(assumptions=pins)
                    if kind == "whole":
                        passed["whole_after_with_holder_free"] += after.solve(assumptions=pins[:-1])
                need((admitted, retained) == (reported[kind + "_before"], reported[kind + "_after"]),
                     "A fixed real released assignment does not match the private before/after answers")
                saved = reported[kind + "_extension_hex"]
                if admitted:
                    model = int(saved, 16)
                    need(exact.valid(model, kept) and exact.as_word(model, columns + (holder,)) == word + equal[0]
                         and not exact.valid(model, (join,)), "A written private completion fails retained values or laws")
                else:
                    need(saved is None, "A failed extension was reported with a model")
                passed[kind] += admitted and not retained
    return dict(passed)


def exact_full_copy():
    base, births, holder, join, source, registered = actual_inputs()
    need(source_sha(FULL_COPY) == FULL_COPY_SHA, "The supplementary full-copy receipt changed")
    record = read(FULL_COPY)
    need(source_sha(ROOT / record["design"]) == record["design_sha256"]
         and (record["event_sha256"], record["registered_first_use_sha256"]) == (FIRST_USE_SHA, REGISTERED_SHA),
         "The diagnostic's written design or sealed source hashes differ")
    kept = tuple(law for law in births if holder not in law)
    first_fresh = max(exact.names(source + (join,))) + 1
    results = {}
    for order, claim in record["orders"].items():
        support, table, actual, releases = actual_order(base, births, holder, join, source, order, registered["orders"][order])
        private, renames, repeated = rename_private(source, range(len(source)), support, holder, first_fresh)
        allowed = {word + str(bit) for word, bit in table.items()}
        need((list(support), list(sorted(set(support) | {holder})), {str(x): y for x, y in renames.items()}, exact.stamp(private),
              len(private), repeated) == (claim["support"], claim["shared_names"], claim["source_to_private_name_map"],
              claim["full_copy_in_source_order_sha256"], claim["source_laws"], claim["repeated_fresh_pairs"])
             and not set(base) & set(private) and not claim["literal_lower_laws_in_copy"] and repeated
             and set(exact.reading_rows(private, support, holder)) == allowed,
             "The full private copy changes its provenance or stand-alone boundary")
        attempts = []
        for a in claim["attempts"]:
            sponsor = () if a["retained_sponsor"] is None else exact.raw_knots((a["retained_sponsor"],))
            anchors = exact.raw_knots(a["extra_anchors"])
            need(not sponsor or (sponsor[0] in births and holder in sponsor[0] and len(set(sponsor[0]) & set(join)) == 2),
                 "A retained sponsor is not a law on the real earlier held pair")
            retained = kept + sponsor
            duplicates = [list(law) for law in private if law in base + retained]
            added = retained + tuple(law for law in private if law not in base + retained) + anchors
            before = base + added
            held = sorted(exact.such_pairs(before) & set(combinations(join, 2)))
            need((len(before), exact.stamp(before), list(map(list, held)), duplicates)
                 == (a["before_laws"], a["before_roster_sha256"], a["held_pairs_at_use"], a["elided_duplicates"])
                 and held and len(before) == len(set(before)) and join not in before,
                 "The full-copy roster or the held pair at its final offer differs")
            pre, post = gate(before), gate(before + (join,))
            need((pre["passes"], post["passes"]) == (a["checks"]["before_gate"], a["checks"]["after_gate"]),
                 "Independent exact gate disputes a full-copy phase")
            for phase, stages in (("before", before), ("after", before + (join,))):
                if phase not in a["gate_failure_examples"]:
                    continue
                issue = a["gate_failure_examples"][phase]
                target = tuple(issue["triple"])
                expected = exact.NAE3 if target in stages else exact.ALL3
                actual_words = port_words(stages, target)
                need(issue["written"] == (target in stages) and sorted(set(expected) - set(actual_words)) == issue["required_missing"]
                     and all(exact.valid(int(state, 16), stages) and exact.as_word(int(state, 16), target) == word
                             for word, state in issue["realized_states_hex"].items()), "A reported gate defect does not reproduce")
            need(set(exact.reading_rows(before, support, holder)) == allowed,
                 "The private context does not share the exact realized input to holder relation")
            panel = exact.reference_panel(base, added, join, support, holder, table)
            panel_matches(panel, a["panel"])
            release_outcomes(base, panel, a["individual_outcomes"])
            preserved = replay_release_extensions(base, added, source, holder, join, support, releases,
                                                  a["preservation_of_original_releases"])
            need((preserved["whole"], preserved["support_ports"], sum(map(len, releases.values())))
                 == (a["matched_whole_release_states"], a["matched_support_and_other_ports"], a["required_release_states"]),
                 "The independently enumerated private releases differ")
            anchor_start = before[:-len(anchors)] if anchors else before
            anchor_supports = [sorted(exact.such_pairs(anchor_start + anchors[:i]) & set(combinations(k, 2)))
                               for i, k in enumerate(anchors)]
            result = {"funding": a["funding"], "sponsor": sponsor, "anchors": anchors, "anchors_prior_held_pairs": anchor_supports,
                      "held_pairs": held, "gates": {"before": pre, "after": post},
                      "private_indispensable_indices": panel["indispensable"], "whole_release_states_preserved": preserved["whole"],
                      "whole_release_states_possible_after_with_holder_free": preserved["whole_after_with_holder_free"],
                      "written_prefixes_excluding_start": 0}
            if pre["passes"] and post["passes"]:
                prefixes = exact.gate_and_prefixes(base, added + (join,), require_offer_support=False)
                need(prefixes["prefixes_certified_including_start"] - 1 == a["written_prefixes"]["prefixes_certified"],
                     "One or more intermediate private prefixes differ")
                result["written_prefixes_excluding_start"] = prefixes["prefixes_certified_including_start"] - 1
                result["prefix_certificate_sha256"] = prefixes["certificate_digest"]
            if "joint_support_ports" in a:
                result["broader_support_and_ports"] = port_alignment(source, before, support, holder, join, table,
                                                                    a["joint_support_ports"])
            attempts.append(result)
        matched = any(not a["private_indispensable_indices"] and a["written_prefixes_excluding_start"]
                      and a["whole_release_states_preserved"] == sum(map(len, releases.values())) for a in attempts)
        need(matched == claim["matched"], "The independently checked supplemental comparison has a different verdict")
        results[order] = {"support": support, "realized_words": len(allowed), "actual_indispensable_indices": actual["indispensable"],
                          "repeated_private_pairs": len(repeated), "matched": matched, "attempts": attempts}
    return {"source_sha256": FULL_COPY_SHA, "actual_first_use_sha256": FIRST_USE_SHA, "orders": results}


def exact_registered():
    base, births, holder, join, source, claim = actual_inputs()
    raw = claim["raw"]
    for phase, stage, words in (("before", source, exact.ALL3), ("after", source + (join,), exact.NAE3)):
        need(port_words(stage, join) == tuple(raw[phase]) == words, "The raw port projection does not change from eight to six")
        for word, state_hex in raw[phase + "_states_hex"].items():
            state = int(state_hex, 16)
            need(exact.valid(state, stage) and exact.as_word(state, join) == word, "A raw port completion is invalid")
    canonical = exact.canonical(join, exact.NAE3)
    results = {}
    attempts = Counter()
    for order, outcome in claim["orders"].items():
        support, table, panel, releases = actual_order(base, births, holder, join, source, order, outcome)
        rejected = registered_attempts(base, births, holder, join, source, support, table, outcome["private"])
        attempts.update("gate" if "before_gate" in r["rejection"] else "boundary" for r in rejected)
        results[order] = {"support": support, "realized_words": len(table), "actual_indispensable_indices": panel["indispensable"],
                          "actual_deletion_assignments_checked": sum(map(len, releases.values())), "private_attempts": rejected}
    full = read(ARTIFACT / "inputs/full_input_control.json")
    need(full["first_use_sha256"] == FIRST_USE_SHA and tuple(full["shared_names"]) == INPUTS, "The full-share control changed")
    complete = exact.compatible_reading(exact.reading_rows(source, INPUTS, holder))
    panel = exact.reference_panel(base, births, join, INPUTS, holder, complete)
    panel_matches(panel, full["panel"])
    need(not panel["indispensable"], "A lower deletion reopened binding even though every original name is shared")
    return {"source_sha256": REGISTERED_SHA, "actual_first_use_sha256": FIRST_USE_SHA, "canonical": canonical,
            "actual_raw_words": {"before": list(exact.ALL3), "after": list(exact.NAE3)}, "matched_registered": False,
            "private_rejection_counts": dict(attempts), "orders": results,
            "full_original_input_control": {"realized_words": len(complete), "deletions_tested": len(base),
                                            "two_sign_queries": 2 * len(base), "indispensable_indices": panel["indispensable"]}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("registered", "full_copy"))
    phase = parser.parse_args().phase
    result = (exact_full_copy if phase == "full_copy" else exact_registered)()
    path = HERE / (phase + ".json")
    atomic_record(path, result)
    print(path)


if __name__ == "__main__":
    main()
