"""Read the partial starting-word functions in two saved free histories.

Choose inclusion-minimal supports on the intact pre-join prefix before doing
any deletion. Forward and backward greedy elimination are separate readings.
An independent intact prefix supplies a value only on a word that it realizes.
"""

import argparse
from collections import Counter
from itertools import combinations, product
import json
from pathlib import Path

from pysat.solvers import Solver

from job import ARTIFACTS, unpack
from starts import starts


CASES = {"h0029": 27, "h0078": 37}
NBASE = 27
HERE = ARTIFACTS / "off_catalogue"
WORDS = ["".join(w) for w in product("01", repeat=3)]
NAE = [w for w in WORDS if len(set(w)) == 2]
RULE = ("At each pre-join prefix use all 27 starting names in a same-word two-copy test. "
        "Drop each name if opposite outputs remain impossible. Use ascending and descending "
        "orders separately. Never inspect a deletion to choose a support.")


def clauses(knots, mapping):
    for knot in knots:
        positive = tuple(mapping[x] for x in knot)
        yield positive
        yield tuple(-v for v in positive)


def model_mask(model, mapping):
    high = {x for x in model if x > 0}
    return sum(1 << i for i, x in enumerate(mapping) if x in high)


def read_case(case):
    row = json.loads((ARTIFACTS / "candidates" / f"{case}.json").read_text())
    start = starts()[row["start"]]
    births = [tuple(k) for k in unpack(row["births_zlib"], row["births_sha256"])]
    detail = next(d for d in row["determination"]["determined"] if d["output"] == CASES[case])
    return row, start, births, detail


def choose_support(prefix, output, reverse):
    n = max(max(k) for k in prefix) + 1
    left, right = tuple(range(1, n + 1)), tuple(range(n + 1, 2 * n + 1))
    guards = list(range(2 * n + 1, 2 * n + 1 + NBASE))
    rules = [*clauses(prefix, left), *clauses(prefix, right)]
    for x, guard in enumerate(guards):
        rules.extend(((-guard, -left[x], right[x]), (-guard, left[x], -right[x])))
    keep = list(range(NBASE))
    with Solver(name="g4", bootstrap_with=rules) as s:
        def opposite(shared):
            # Global complementation exchanges the two possible unequal signs.
            return s.solve(assumptions=[left[output], -right[output], *(guards[x] for x in shared)])

        if opposite(keep):
            raise ValueError("the reported name has no function of the starting word at this prefix")
        for x in sorted(keep, reverse=reverse):
            other = [y for y in keep if y != x]
            if not opposite(other):
                keep = other
        essential = {}
        for x in keep:
            if not opposite([y for y in keep if y != x]):
                raise AssertionError("support is not inclusion-minimal")
            model = s.get_model()
            essential[str(x)] = [hex(model_mask(model, left)), hex(model_mask(model, right))]
    return keep, essential


def boundary_graph(prefix, output, support):
    n = max(max(k) for k in prefix) + 1
    rows = {}
    columns = tuple(range(1, n + 1))
    with Solver(name="m22", bootstrap_with=clauses(prefix, columns)) as s:
        for bits in product((0, 1), repeat=len(support)):
            pins = [columns[x] if bit else -columns[x] for x, bit in zip(support, bits)]
            offered = [bit for bit in (0, 1)
                       if s.solve(assumptions=[*pins, columns[output] if bit else -columns[output]])]
            if offered:
                rows["".join(map(str, bits))] = offered
    return rows


def support_table(prefix, output, support):
    if len(support) > 12:
        return {"exhaustive": False, "reason": "more than 4096 public input words; query the intact copy directly"}
    graph = boundary_graph(prefix, output, support)
    if any(len(bits) != 1 for bits in graph.values()):
        raise AssertionError("partial reading takes two values on a common support word")
    rows = {word: bits[0] for word, bits in graph.items()}
    return {"exhaustive": True, "words": rows, "reachable": len(rows), "input_count": 1 << len(support)}


def preselect():
    result = {"support_rule": RULE, "cases": {}}
    for case_id, output in CASES.items():
        source, start, births, detail = read_case(case_id)
        items = []
        for birth in detail["uses_with_lower_dependent_determination"]:
            prefix = start + births[:birth - 1]
            item = {"birth": birth, "knot": births[birth - 1], "supports": {}}
            for direction in ("ascending", "descending"):
                support, proof = choose_support(prefix, output, direction == "descending")
                item["supports"][direction] = {"names": support, "minimality_witness_pairs": proof,
                                                "table": support_table(prefix, output, support)}
            items.append(item)
        result["cases"][case_id] = {"output": output, "start": source["start"], "events": items,
                                    "births_sha256": source["births_sha256"]}
    return result


def save(name, record):
    HERE.mkdir(parents=True, exist_ok=True)
    (HERE / name).write_text(json.dumps(record, indent=2) + "\n")


def project(solver, ports, active):
    return [word for word in WORDS
            if solver.solve(assumptions=[*active, *(v if b == "1" else -v for v, b in zip(ports, word))])]


def allowed_raw(mask, knots):
    return all(len({(mask >> v) & 1 for v in k}) == 2 for k in knots)


def deletion_panel(start, prebirths, joining, output, support, table, *, reference=None, after_extra=()):
    """Keep the independent reading copy intact in every current-stage deletion."""
    pre = start + prebirths
    reference = pre if reference is None else reference
    n = max(max(k) for k in pre + [joining] + list(after_extra) + reference) + 1
    current = tuple(range(1, n + 1))
    # No ending name is shared with the measuring copy except a named raw
    # support input. In particular the holder itself has two distinct roles.
    measuring = tuple(current[x] if x in support else n + 1 + x for x in range(n))
    guards = list(range(2 * n + 1, 2 * n + 1 + len(start)))
    join_guard = 2 * n + len(start) + 1
    rules = [*clauses(prebirths, current), *clauses(reference, measuring)]
    for law, guard in zip(start, guards):
        rules.extend([(-guard, *row) for row in clauses([law], current)])
    rules.extend([(-join_guard, *row) for row in clauses([joining, *after_extra], current)])
    ports = [measuring[output] if x == output else current[x] for x in joining]
    needed, proofs = [], {}
    with Solver(name="m22", bootstrap_with=rules) as s:
        before = project(s, ports, guards)
        after = project(s, ports, [*guards, join_guard])
        for i, knot in enumerate(start):
            active = [*guards[:i], *guards[i + 1:], join_guard]
            if not s.solve(assumptions=active + [-v for v in ports]):
                continue
            left = model_mask(s.get_model(), current)
            right = model_mask(s.get_model(), measuring)
            word = "".join(str((left >> x) & 1) for x in support)
            if not allowed_raw(left, start[:i] + start[i + 1:] + prebirths + [joining, *after_extra]):
                raise AssertionError("deletion witness violates a kept current-stage law")
            if not allowed_raw(right, reference) or any(((left ^ right) >> x) & 1 for x in support):
                raise AssertionError("wrong intact witness or shared support")
            if any((left >> x) & 1 for x in joining if x != output) or (right >> output) & 1:
                raise AssertionError("substitution has not produced the equal word")
            if not ((left >> output) & 1) or allowed_raw(left, [knot]):
                raise AssertionError("the old holder or the removed law could not carry the difference")
            if table["exhaustive"] and table["words"].get(word) != 0:
                raise AssertionError("intact table does not realize the deleted state's support word")
            needed.append(i)
            proofs[str(i)] = {"law": knot, "support_word": word, "current_hex": hex(left), "intact_hex": hex(right)}
        no_start = project(s, ports, [join_guard])
    other = [x for x in joining if x != output]
    previous_names = {x for k in pre for x in k}
    return {"before": before, "after": after, "needed_start": needed, "deletion_witnesses": proofs,
            "after_removing_all_start": no_start, "other_endpoints": other,
            "new_at_join": [x for x in other if x not in previous_names],
            "all_other_endpoints_are_start_values": all(x < NBASE for x in other)}


def panels():
    choices = json.loads((HERE / "supports.json").read_text())
    result = {"cases": {}, "support_rule": choices["support_rule"]}
    for case, case_data in choices["cases"].items():
        source, start, births, detail = read_case(case)
        if case_data["births_sha256"] != source["births_sha256"]:
            raise ValueError("source digest changed after support selection")
        rows = []
        for event in case_data["events"]:
            i = event["birth"]
            by_support = {}
            for order, reading in event["supports"].items():
                key = tuple(reading["names"])
                if key not in by_support:
                    by_support[key] = {"support": key, **deletion_panel(start, births[:i - 1], births[i - 1],
                                                detail["output"], key, reading["table"]), "orders": []}
                by_support[key]["orders"].append(order)
            rows.append({"birth": i, "knot": births[i - 1], "panels": list(by_support.values())})
        result["cases"][case] = {"output": detail["output"], "start": source["start"], "events": rows}
    return result


def private_part(prefix, support, output, table, *, preserve_domain=True, reverse=True):
    """Shrink the observed prefix before relabelling its nonpublic names.

    Against the complement of the entire intact boundary table, deletion of
    an observed knot is retained exactly when no new boundary word appears.
    """
    if not table["exhaustive"]:
        raise ValueError("local controls require a fully enumerated intact boundary table")
    n = max(max(k) for k in prefix) + 1
    names = list(range(1, n + 1))
    guards = list(range(n + 1, n + 1 + len(prefix)))
    rules = []
    for guard, law in zip(guards, prefix):
        rules.extend((-guard, *row) for row in clauses([law], names))
    forbidden_extension_switches = []
    for index, (word, val) in enumerate(table["words"].items()):
        if preserve_domain:
            bits = [*map(int, word), val]
            rules.append(tuple(-names[x] if bit else names[x] for x, bit in zip([*support, output], bits)))
        else:
            guard = n + len(prefix) + index + 1
            forbidden_extension_switches.append(guard)
            for v, bit in zip([*support, output], [*map(int, word), 1 - val]):
                rules.append((-guard, names[v] if bit else -names[v]))
    if not preserve_domain:
        rules.append(tuple(forbidden_extension_switches))
    active = list(range(len(prefix)))
    with Solver(name="g4", bootstrap_with=rules) as s:
        def gives_extra(indices):
            return s.solve(assumptions=[guards[i] for i in indices])
        if gives_extra(active):
            raise ValueError("intact prefix disagrees with its own table")
        for i in sorted(range(len(prefix)), reverse=reverse):
            fewer = [j for j in active if j != i]
            if not gives_extra(fewer):
                active = fewer
    return active


def complete_gate(knots):
    """Only required unsigned implied knots can be added without changing states."""
    from reading import _gate_reader
    result = _gate_reader()(knots)
    info = {"passed_as_written": result.passed, "ties": result.ties[:3], "other_shapes": result.bonds[:3],
            "missing_count": len(result.missing), "other_shape_count": len(result.bonds), "ties_count": len(result.ties)}
    extra = [tuple(t) for t in result.missing]
    if result.ties or result.bonds or not result.allowed:
        info["passed_by_laying_required_knots"] = False
        return info, []
    if extra and not _gate_reader()(knots + extra, stop_on_failure=True).passed:
        raise AssertionError("adding only implied unsigned knots changed the solution set")
    info["passed_by_laying_required_knots"] = True
    return info, extra


def witness_extensions(start, previous, joining, after_extra, output, original_names, support, witnesses):
    n = max(max(k) for k in [*start, *previous, joining, *after_extra]) + 1
    names = tuple(range(1, n + 1))
    extensions = {}
    for omitted, proof in witnesses.items():
        i = int(omitted)
        reduced = start[:i] + start[i + 1:] + previous
        state = int(proof["current_hex"], 16)
        pins = [names[x] if (state >> x) & 1 else -names[x] for x in original_names if x != output]
        pins.append(-names[output])  # The independent intact copy's reading on this word is zero.
        required = sorted(set(support).union(joining) - {output})
        matched_pins = [names[x] if (state >> x) & 1 else -names[x] for x in required] + [-names[output]]
        with Solver(name="m22", bootstrap_with=clauses(reduced, names)) as solver:
            agreed = solver.solve(assumptions=matched_pins)
            word_extension = model_mask(solver.get_model(), names) if agreed else None
            extends = solver.solve(assumptions=pins)
            extension = model_mask(solver.get_model(), names) if extends else None
            if extends and not allowed_raw(extension, reduced):
                raise AssertionError("putative control extension violates a retained law")
            for row in clauses([joining, *after_extra], names):
                solver.add_clause(row)
            after = solver.solve(assumptions=pins)
            word_after = solver.solve(assumptions=matched_pins)
        extensions[omitted] = {"support_word": proof["support_word"], "all_original_other_names_fixed": True,
                               "matched_without_join": extends, "matched_with_join": after,
                               "support_and_other_ports_without_join": agreed, "support_and_other_ports_with_join": word_after,
                               "support_and_ports_extension_hex": hex(word_extension) if agreed else None,
                               "extension_hex": hex(extension) if extends else None}
    return extensions


def private_control(start, prebirths, joining, output, support, table, *, preserve_domain=True, reverse=True,
                    sponsor="none"):
    prefix = start + prebirths
    core = private_part(prefix, support, output, table, preserve_domain=preserve_domain, reverse=reverse)
    public = {*support, output}
    old_private = sorted({v for i in core for v in prefix[i]} - public)
    fresh = max(max(k) for k in prefix + [joining]) + 1
    rename = dict(zip(old_private, range(fresh, fresh + len(old_private))))
    retained = [k for k in prebirths if output not in k]
    old_offer = next((k for k in prefix if len(set(k).intersection(joining)) >= 2), None)
    sponsor_law = None
    if sponsor not in ("none", "paid") and not any(len(set(k).intersection(joining)) >= 2 for k in start + retained):
        if old_offer is None:
            raise ValueError("observed birth has no held offer pair")
        if sponsor.startswith("birth_"):
            sponsor_law = prebirths[int(sponsor.removeprefix("birth_")) - 1]
            if len(set(sponsor_law).intersection(joining)) < 2:
                raise ValueError("requested historical candidate did not offer the joining knot")
        elif sponsor == "original":
            sponsor_law = old_offer
        elif sponsor == "free":
            pair = sorted(set(old_offer).intersection(joining))
            sponsor_law = (*pair, fresh + len(old_private))
        else:
            raise ValueError("unknown offer-pair control")
        retained.append(sponsor_law)
    old = {tuple(sorted(k)) for k in [*start, *retained]}
    private = [tuple(sorted(rename.get(x, x) for x in prefix[i])) for i in core]
    # A wholly public law can coincide with a starting law. Its single
    # occurrence remains deletable at the ordinary starting-law index.
    independent_private = [k for k in private if k not in old]
    before = start + retained + independent_private
    paid = []
    if sponsor == "paid":
        from growth import faithful
        a, b = sorted(set(old_offer).intersection(joining))
        z = fresh + len(old_private)
        incumbents = {u for knot in before if a in knot for u in knot if u not in (a, b)}
        # Choose by registered gates alone, never by the later deletion tests.
        for u in sorted(incumbents):
            offer = [(a, u, z), (a, z, b)]
            if all(faithful(before + offer[:j]) for j in (1, 2)) and faithful(before + offer + [joining]):
                paid = offer
                break
        if not paid:
            raise AssertionError("no two-birth anchor passed in this orientation")
        retained.extend(paid)
        before.extend(paid)
    if len({tuple(sorted(k)) for k in before}) != len(before):
        raise AssertionError("intervention accidentally repeated a physical law")
    gate_pre, added_pre = complete_gate(before)
    gate_post, added_post = complete_gate(before + added_pre + [joining])
    prev = retained + independent_private + added_pre
    initial = support_table(prefix, output, support)
    own = boundary_graph(private, output, support)
    combined = boundary_graph(start + prev, output, support)
    if any(own.get(word) != [bits] or combined.get(word) != [bits] for word, bits in initial["words"].items()):
        raise AssertionError("private reading mismatches the original partial function")
    outside = {"".join(w) for w in product("01", repeat=len(support))} - set(initial["words"])
    panel = deletion_panel(start, prev, joining, output, support, table,
                           reference=prefix, after_extra=added_post)
    pair_counts = Counter(tuple(sorted(pair)) for i in core for pair in combinations(prefix[i], 2)
                          if pair[0] in rename and pair[1] in rename)
    shared = {p: v for p, v in pair_counts.items() if v > 1}
    actual = deletion_panel(start, prebirths, joining, output, support, table)
    names = sorted({x for k in prefix + [joining] for x in k})
    compared = witness_extensions(start, prev, joining, added_post, output, names, support, actual["deletion_witnesses"])
    def held_join_pairs(knots):
        old_pairs = {tuple(sorted(p)) for k in knots for p in combinations(k, 2)}
        return [tuple(sorted(p)) for p in combinations(joining, 2) if tuple(sorted(p)) in old_pairs]
    return {"support": support, "partial_reader_rows_matched": len(initial["words"]), "private_laws": private,
            "paid_private_anchors": paid,
            "private_source_indices_convention": "zero-based indices in the archived start, followed by the accepted births",
            "offer_control": sponsor, "earliest_original_offering_knot": old_offer, "retained_offering_knot": sponsor_law,
            "actual_deleted_state_extensions": compared,
            "join_pairs_in_actual_prefix": held_join_pairs(prefix),
            "join_pairs_in_private_prefix": held_join_pairs(start + prev),
            "private_input_words": len(own), "private_boundary_rows": own,
            "all_outside_domain_words_free": all(own.get(w) == [0, 1] for w in outside),
            "full_intervention_boundary_rows": combined, "preserve_domain_in_core": preserve_domain,
            "reverse_core_elimination": reverse,
            "private_source_indices": core, "private_name_map": rename,
            "repeated_original_pairs_made_private": [[*p, rename[p[0]], rename[p[1]], count]
                                                      for p, count in sorted(shared.items())],
            "retained_previous_births": sum(k in retained for k in prebirths),
            "removed_incident_births": [i for i, k in enumerate(prebirths, 1) if output in k and k not in retained],
            "required_pre_knots_laid": added_pre, "required_post_knots_laid": added_post,
            "gate_pre": gate_pre, "gate_post": gate_post, "deletion_panel": panel}


CONTROL_CASES = {
    "plain86_private": ("h0029", 86, "ascending", True, "none"),
    "plain86_domain_relaxed": ("h0029", 86, "ascending", False, "none"),
    "grown200_private": ("h0078", 200, "descending", False, "none"),
    "grown228_private": ("h0078", 228, "descending", False, "none"),
    "plain86_original_pair": ("h0029", 86, "ascending", True, "original"),
    "grown200_original_pair": ("h0078", 200, "descending", False, "original"),
    "grown228_original_pair": ("h0078", 228, "descending", False, "original"),
    "plain86_free_pair": ("h0029", 86, "ascending", True, "free"),
    "grown200_free_pair": ("h0078", 200, "descending", False, "free"),
    "grown228_free_pair": ("h0078", 228, "descending", False, "free"),
    "grown228_paid_pair": ("h0078", 228, "descending", False, "paid"),
    **{f"grown228_anchor_{i}": ("h0078", 228, "descending", False, f"birth_{i}")
       for i in (107, 131, 173, 200)},
}


def run_control(control_id):
    case, birth, order, exact_domain, sponsor = CONTROL_CASES[control_id]
    row, start, births, detail = read_case(case)
    frozen = json.loads((HERE / "supports.json").read_text())["cases"][case]
    if frozen["births_sha256"] != row["births_sha256"]:
        raise AssertionError("source history changed")
    item = next(e for e in frozen["events"] if e["birth"] == birth)
    selected = item["supports"][order]
    study = private_control(start, births[:birth - 1], births[birth - 1], detail["output"],
                            selected["names"], selected["table"], preserve_domain=exact_domain, sponsor=sponsor)
    return {"case": case, "start": row["start"], "output": detail["output"], "birth": birth,
            "births_sha256": row["births_sha256"], "support_order": order, **study}


def verified_matches():
    """Small replay index for the actual records and their prospective upper uses."""
    panels = json.loads((HERE / "panels.json").read_text())["cases"]
    selected = ("plain86_original_pair", "grown200_original_pair", "grown228_paid_pair", "grown228_anchor_173")
    packed = []
    for label in selected:
        evidence = json.loads((HERE / (label + ".json")).read_text())
        case, birth, direction, _, _ = CONTROL_CASES[label]
        source, start, births, detail = read_case(case)
        item = next(e for e in panels[case]["events"] if e["birth"] == birth)
        actual = next(r for r in item["panels"] if direction in r["orders"])
        matched = evidence["actual_deleted_state_extensions"]
        if set(matched) != {str(i) for i in actual["needed_start"]}:
            raise AssertionError("the panel and its matched deletions name different laws")
        if not all(w["support_and_other_ports_without_join"] and not w["support_and_other_ports_with_join"]
                   for w in matched.values()):
            raise AssertionError("an original measured word lacks its private control")
        control = evidence["deletion_panel"]
        if not (actual["before"] == control["before"] == WORDS and actual["after"] == control["after"] == NAE
                and actual["needed_start"] and not control["needed_start"] and evidence["join_pairs_in_private_prefix"]
                and evidence["gate_pre"]["passed_as_written"] and evidence["gate_post"]["passed_as_written"]):
            raise AssertionError("selected pair-control verdict is not reproduced")
        original = {tuple(sorted(k)) for k in start}
        if any(tuple(sorted(k)) in original for k in evidence["private_laws"]):
            raise AssertionError("a private control reinstates an original law verbatim")
        other_uses = {}
        for x in actual["new_at_join"]:
            later = next(((i, k) for i, k in enumerate(births, 1) if i > birth and x in k), None)
            other_uses[str(x)] = {"earliest": later, "determined_by_start_at_end":
                                  any(r["output"] == x for r in source["determination"]["determined"])}
        packed.append({"control_file": label + ".json", "actual_panel_file": "panels.json",
                       "case": case, "start": source["start"], "using_birth": birth, "knot": item["knot"],
                       "holder": detail["output"], "holder_first_appears": detail["first_seen"],
                       "holder_first_determined": detail["determined_at"], "support": evidence["support"],
                       "realized_support_words": evidence["partial_reader_rows_matched"],
                       "private_input_words": evidence["private_input_words"],
                       "outside_original_domain_free_in_both_values": evidence["all_outside_domain_words_free"],
                       "needed_original_indices": actual["needed_start"], "starting_laws": len(start),
                       "needed_in_control": control["needed_start"],
                       "matched_original_deleted_states": len(matched),
                       "also_match_all_original_other_raw_names": sum(w["matched_without_join"] for w in matched.values()),
                       "pair_paying_for_control_join": evidence["join_pairs_in_private_prefix"],
                       "later_uses_of_new_names": other_uses})
    return packed


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("supports", "panels", "verify", *CONTROL_CASES))
    args = parser.parse_args()
    if args.mode == "supports":
        save("supports.json", preselect())
    elif args.mode == "panels":
        save("panels.json", panels())
    elif args.mode == "verify":
        save("verified_matches.json", verified_matches())
    else:
        save(args.mode + ".json", run_control(args.mode))
