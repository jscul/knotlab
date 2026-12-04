"""Independent replay of the selected off-catalogue cases and supplied control."""

import argparse
from collections import Counter
from itertools import combinations, product
import json
from pathlib import Path

from pysat.solvers import MinisatGH

from job import unpack
from referee import ALL_WORDS, NAE_WORDS, _archive_name, _issued, _knotlab, _stage_gate, _triples, audit
from starts import starts


HERE = Path(__file__).resolve().parent
ARTIFACTS = HERE.parents[2] / "artifacts" / HERE.parent.name / HERE.name
RECORDED = {"h0029": (86,), "h0078": (200, 228)}
PRIVATE_COMPARISONS = {
    ("h0029", 86): ("plain86_original_pair.json",),
    ("h0078", 200): ("grown200_original_pair.json",),
    ("h0078", 228): ("grown228_paid_pair.json",),
}
ALTERNATES = {
    ("h0029", 86): ("plain86_all_minimal.json", (1, 8, 15, 16, 23, 24, 26)),
    ("h0078", 228): ("grown228_all_minimal.json", (6, 8, 13, 14, 16, 21, 22, 26)),
}


def laws_as_clauses(knots):
    for knot in knots:
        yield tuple(x + 1 for x in knot)
        yield tuple(-x - 1 for x in knot)


def bits_of(state, names):
    return "".join("1" if state & (1 << name) else "0" for name in names)


def valid_state(state, knots):
    return all(bits_of(state, knot) not in ("000", "111") for knot in knots)


def read_words(knots, names, table=None):
    """Project an independent SAT model. A table supplies a partial reading."""
    clauses = list(laws_as_clauses(knots))
    if table is not None:
        support, word_to_bit, placeholder = table
        boundary = (*support, placeholder)
        for bits in product("01", repeat=len(boundary)):
            if word_to_bit.get("".join(bits[:-1])) != int(bits[-1]):
                clauses.append(tuple(x + 1 if bit == "0" else -x - 1 for x, bit in zip(boundary, bits)))
    words = {}
    with MinisatGH(bootstrap_with=clauses) as solver:
        for word in map("".join, product("01", repeat=len(names))):
            pins = [x + 1 if bit == "1" else -x - 1 for x, bit in zip(names, word)]
            if solver.solve(assumptions=pins):
                words[word] = sum(1 << (x - 1) for x in solver.get_model() if x > 0)
    return words


def support_table(knots, support, output):
    possible = read_words(knots, (*support, output))
    table = {word[:-1]: int(word[-1]) for word in possible}
    if len(table) != len(possible):
        raise ValueError("A claimed support word has both output values")
    return table, possible


def boundary_rows(knots, support, output):
    rows = {}
    for word in read_words(knots, (*support, output)):
        rows.setdefault(word[:-1], []).append(int(word[-1]))
    return rows


def varies(knots, shared, output):
    width = 1 + max((*shared, output, *(x for knot in knots for x in knot)))
    public = set(shared)
    copy = tuple(tuple(x if x in public else x + width for x in knot) for knot in knots)
    with MinisatGH(bootstrap_with=list(laws_as_clauses(knots + copy))) as solver:
        return solver.solve(assumptions=(-output - 1, output + width + 1))


def first_determined(base, births, support, output):
    lo = next(i for i, knot in enumerate(births, 1) if output in knot)
    hi = len(births)
    if varies(base + births, support, output):
        return None
    while lo < hi:
        middle = (lo + hi) // 2
        if varies(base + births[:middle], support, output):
            lo = middle + 1
        else:
            hi = middle
    return lo


def verify_support(base, prebirths, output, claim):
    support = tuple(claim["names"])
    if support != tuple(sorted(set(support))) or not set(support) <= set(range(27)):
        raise ValueError("Claimed support is not a set of starting distinctions")
    pre = base + prebirths
    table, states = support_table(pre, support, output)
    if not claim["table"]["exhaustive"] or table != claim["table"]["words"]:
        raise ValueError("Exhaustive support table disagrees with the stored table")
    for removed in support:
        rest = tuple(x for x in support if x != removed)
        a, b = (int(word, 16) for word in claim["minimality_witness_pairs"][str(removed)])
        if (not all(valid_state(state, pre) for state in (a, b)) or bits_of(a, rest) != bits_of(b, rest)
                or bits_of(a, (output,)) == bits_of(b, (output,))):
            raise ValueError("A reported minimality witness does not separate the output")
    if len(table) != claim["table"]["reachable"] or 2 ** len(support) != claim["table"]["input_count"]:
        raise ValueError("Stored support counts disagree")
    return support, table, states


def panel(base, prebirths, join, output, support=None, table=None, reference_states=None, post_extra=()):
    translated = 1 + max(x for k in base + prebirths + (join,) + post_extra for x in k)
    boundary = None if support is None else (support, table, translated)
    ports = join if boundary is None else tuple(translated if x == output else x for x in join)
    post = prebirths + (join,) + post_extra
    pre_words = tuple(read_words(base + prebirths, ports, boundary))
    post_words = tuple(read_words(base + post, ports, boundary))
    needed, details = [], {}
    for i, law in enumerate(base):
        kept = base[:i] + base[i + 1:] + post
        words = read_words(kept, ports, boundary)
        if "000" not in words:
            if "111" in words:
                raise ValueError("Singleton agreement violates complement symmetry")
            continue
        needed.append(i)
        if boundary is None:
            continue
        example = words["000"] & ((1 << translated) - 1)
        support_word = bits_of(example, support)
        reference = reference_states[support_word + "0"]
        if (not valid_state(example, kept) or valid_state(example, (law,))
                or bits_of(example, (output,)) != "1" or bits_of(example, tuple(x for x in join if x != output)) != "00"
                or bits_of(example, support) != bits_of(reference, support)):
            raise ValueError("Invalid agreement witness in the deletion panel")
        details[str(i)] = {"law": law, "support_word": support_word, "current_state": hex(example),
                           "intact_prejoin_state": hex(reference), "native_output": 1, "reading": 0}
    return {"before": pre_words, "after": post_words, "needed_start": needed,
            "deletions_checked": len(base), "agreement_witnesses": details,
            "without_start": tuple(read_words(post, ports, boundary))}


def compare_panel(result, claim):
    for our_key, their_key in (("before", "before"), ("after", "after"),
                              ("needed_start", "needed_start"), ("without_start", "after_removing_all_start")):
        if tuple(result[our_key]) != tuple(claim[their_key]):
            raise ValueError(f"Independent panel disagrees on {our_key}")


def recorded_agreements(base, prebirths, join, output, support, table, claim):
    other = tuple(x for x in join if x != output)
    checked = {}
    for key, witness in claim["deletion_witnesses"].items():
        i = int(key)
        current = int(witness["current_hex"], 16)
        intact = int(witness["intact_hex"], 16)
        word = witness["support_word"]
        if (tuple(witness["law"]) != base[i] or table.get(word) != 0
                or bits_of(current, support) != word or bits_of(intact, support) != word
                or not valid_state(intact, base + prebirths)
                or not valid_state(current, base[:i] + base[i + 1:] + prebirths + (join,))
                or valid_state(current, (base[i],)) or bits_of(current, other) != "00"
                or bits_of(current, (output,)) != "1" or bits_of(intact, (output,)) != "0"):
            raise ValueError("Invalid recorded agreement assignment")
        checked[key] = word
    if sorted(map(int, checked)) != claim["needed_start"]:
        raise ValueError("Recorded agreements do not cover every claimed necessary law")
    return checked


def pair_reachability(base, offered):
    """Exact reachability confined to the listed raw laws, before gate reads."""
    seen = {pair for knot in base for pair in combinations(knot, 2)}
    remaining = list(offered)
    while remaining:
        next_remaining = []
        for knot in remaining:
            pairs = tuple(combinations(knot, 2))
            if any(pair in seen for pair in pairs):
                seen.update(pairs)
            else:
                next_remaining.append(knot)
        if len(next_remaining) == len(remaining):
            break
        remaining = next_remaining
    return remaining


def private_comparison(base, prebirths, join, output, support, table, states, actual_panel, claim):
    prefix = base + prebirths
    public = {*support, output}
    occupied = {x for law in prefix + (join,) for x in law}
    remap = {int(k): v for k, v in claim["private_name_map"].items()}
    indices = claim["private_source_indices"]
    source = tuple(prefix[i] for i in indices)
    private = _triples(claim["private_laws"])
    if (len(indices) != len(set(indices)) or any(i < 0 for i in indices)
            or set(remap) != ({x for knot in source for x in knot} - public)
            or set(remap.values()) & occupied or len(set(remap.values())) != len(remap)
            or private != _triples(tuple(remap.get(x, x) for x in knot) for knot in source)):
        raise ValueError("Private source, name freshness, or relabelling disagrees")
    pair_counts = Counter(pair for knot in source for pair in combinations(knot, 2) if set(pair) <= set(remap))
    fresh_pairs = [[*pair, remap[pair[0]], remap[pair[1]], count]
                   for pair, count in sorted(pair_counts.items()) if count > 1]
    if fresh_pairs != claim["repeated_original_pairs_made_private"]:
        raise ValueError("Private repeated pair report disagrees")
    offer = claim.get("retained_offering_knot")
    sponsor = _triples([offer]) if offer is not None else ()
    earliest = next((knot for knot in prefix if len(set(join).intersection(knot)) >= 2), None)
    if "earliest_original_offering_knot" in claim and list(earliest or ()) != claim["earliest_original_offering_knot"]:
        raise ValueError("Earlier held pair does not have the recorded source")
    if sponsor and (sponsor[0] not in prebirths or output not in sponsor[0] or len(set(join).intersection(sponsor[0])) < 2):
        raise ValueError("Retained offering law is not a prior incident pair law")
    removed = [i for i, knot in enumerate(prebirths, 1) if output in knot and knot not in sponsor]
    retained = tuple(knot for knot in prebirths if output not in knot) + sponsor
    extra = tuple(knot for knot in private if knot not in set(base + retained))
    if removed != claim["removed_incident_births"] or len(retained) != claim["retained_previous_births"]:
        raise ValueError("Control did not preserve the remaining pre-join prefix")
    paid = _triples(claim.get("paid_private_anchors", ()))
    pre_control = base + retained + extra
    paid_replay = []
    for i, knot in enumerate(paid):
        before_paid = pre_control + paid[:i]
        held_paid = sorted(set(combinations(knot, 2)) & {pair for law in before_paid for pair in combinations(law, 2)})
        paid_replay.append({"law": knot, "already_held_pairs": held_paid,
                            "registered_gate": _stage_gate(before_paid + (knot,))})
    addition = retained + extra + paid
    if len(set(base + addition + (join,))) != len(base) + len(addition) + 1:
        raise ValueError("Matched control repeats a law")
    if claim["required_pre_knots_laid"] or claim["required_post_knots_laid"]:
        raise ValueError("This audit covers the supplied control without further laid laws")
    private_rows = boundary_rows(private, support, output)
    outside = {word: values for word, values in private_rows.items() if word not in table}
    preserve_domain = claim.get("preserve_domain_in_core", True)
    if (any(private_rows.get(word) != [bit] for word, bit in table.items()) or len(table) != claim["partial_reader_rows_matched"]
            or (preserve_domain and outside)):
        raise ValueError("Private laws differ on the intact support words or expand a fixed domain")
    if "private_boundary_rows" in claim and claim["private_boundary_rows"] != private_rows:
        raise ValueError("Private reading's extra input words disagree")
    all_outside_free = len(private_rows) == 2 ** len(support) and all(values == [0, 1] for values in outside.values())
    if "all_outside_domain_words_free" in claim and claim["all_outside_domain_words_free"] != all_outside_free:
        raise ValueError("Private comparator disagrees on the unreached input words")
    in_context = boundary_rows(base + addition, support, output)
    if any(in_context.get(word) != [bit] for word, bit in table.items()) or (preserve_domain and len(in_context) != len(table)):
        raise ValueError("Replacement changes the support relation on the matched domain in context")
    if "full_intervention_boundary_rows" in claim and claim["full_intervention_boundary_rows"] != in_context:
        raise ValueError("Replacement has different additional words in context")
    ordered = addition + (join,)
    gates = tuple(_issued("gate").prefix_gates(base, ordered))
    before_gate = _stage_gate(base + ordered[:-1])
    after_gate = _stage_gate(base + ordered)
    if before_gate["passes"] != claim["gate_pre"]["passed_as_written"] or after_gate["passes"] != claim["gate_post"]["passed_as_written"]:
        raise ValueError("Independent registered gate disagrees on the private control")
    reading_panel = panel(base, addition, join, output, support, table, states)
    compare_panel(reading_panel, claim["deletion_panel"])
    preserved = {}
    old_others = sorted(occupied - {output})
    for key, old_witness in actual_panel["deletion_witnesses"].items():
        i = int(key)
        old_state = int(old_witness["current_hex"], 16)
        word = bits_of(old_state, support)
        kept = base[:i] + base[i + 1:] + addition
        signs = [x + 1 if old_state & (1 << x) else -x - 1 for x in old_others]
        with MinisatGH(bootstrap_with=list(laws_as_clauses(kept))) as solver:
            before = solver.solve(assumptions=signs)
            for clause in laws_as_clauses((join,)):
                solver.add_clause(clause)
            after = solver.solve(assumptions=signs)
        if not before or after:
            raise ValueError("Private comparison changes the preserved deletion assignment before the join")
        if "actual_deleted_state_extensions" in claim:
            declared = claim["actual_deleted_state_extensions"][key]
            extension = int(declared["extension_hex"], 16)
            if (declared["support_word"] != word or bits_of(old_state, old_others) != bits_of(extension, old_others)
                    or not valid_state(extension, kept) or valid_state(extension, (join,))):
                raise ValueError("Private comparator's recorded extension does not preserve the original other values")
        preserved[key] = {"support_word": word, "extends_before_join": before, "extends_after_join": after}
    unreach = pair_reachability(base, ordered)
    unreach_after_retained = pair_reachability(base + retained, extra + paid + (join,))
    held_pairs = sorted(set(combinations(join, 2)) & {p for knot in base + ordered[:-1] for p in combinations(knot, 2)})
    if "join_pairs_in_private_prefix" in claim and list(map(list, held_pairs)) != claim["join_pairs_in_private_prefix"]:
        raise ValueError("Independent comparison disagrees on the join's prior held pairs")
    return {"phase": "matched private comparator", "source_knot_count": len(private),
            "copied_start_law_indices": [i for i in indices if i < len(base)],
            "renamed_private_distinctions": len(remap), "repeated_fresh_pairs": fresh_pairs,
            "partial_input_words": len(table), "total_input_words": 2 ** len(support),
            "private_input_words": len(private_rows), "private_outputs_outside_intact_domain": outside,
            "all_input_words_outside_the_intact_domain_are_free": all_outside_free,
            "inputs_in_control_context": len(in_context),
            "before_gate": before_gate, "after_gate": after_gate, "panel": reading_panel,
            "preserved_actual_deletion_assignments": preserved,
            "retained_offering_law": sponsor[0] if sponsor else None,
            "paid_offer_laws": paid_replay,
            "previous_held_pairs_at_private_join": held_pairs,
            "as_written_order": "Retained nonincident births, retained offering law if any, private laws in source order, paid laws if any, then join",
            "as_written_prefixes_checked": len(gates),
            "as_written_prefix_refusals": {i: g.reason for i, g in enumerate(gates, 1) if not g.passed},
            "w_pair_unreachable_laws_within_control_roster": unreach,
            "w_pair_unreachable_even_after_retained_births": unreach_after_retained}


def alternate_support(base, prebirths, join, output, files, spec):
    filename, support = spec
    claim = json.loads((files / filename).read_text())
    row = next(p for p in claim["deletions"] if tuple(p["support"]) == support)
    pre = base + prebirths
    table, states = support_table(pre, support, output)
    minimal = all(varies(pre, tuple(x for x in support if x != omitted), output) for omitted in support)
    if not minimal or len(table) != row["words"]:
        raise ValueError("Alternative does not reproduce the reported minimal support")
    read = panel(base, prebirths, join, output, support, table, states)
    if (read["before"] != ALL_WORDS or tuple(row["allowed_after"]) != read["after"]
            or row["needed_start"] != read["needed_start"]):
        raise ValueError("Alternative support's deletion panel differs")
    return {"support": support, "input_words": len(table), "possible_input_words": 2 ** len(support),
            "first_determined_by_support": first_determined(base, prebirths, support, output),
            "individually_minimal": minimal, "panel": read}


def audit_case(case):
    row = json.loads((ARTIFACTS / "candidates" / f"{case}.json").read_text())
    source = unpack(row["births_zlib"], row["births_sha256"])
    births = _triples(source)
    base = tuple(starts()[row["start"]])
    claims = ARTIFACTS / "off_catalogue"
    supports = json.loads((claims / "supports.json").read_text())["cases"][case]
    panels = json.loads((claims / "panels.json").read_text())["cases"][case]
    if _archive_name(base) != row["start"] or supports["births_sha256"] != row["births_sha256"]:
        raise ValueError("Candidate does not identify the archived start and recorded run")
    output = supports["output"]
    if panels["output"] != output:
        raise ValueError("Stored support and panel records identify different outputs")
    cadence = row["cadence"]
    last_step = 0
    reports = []
    for birth in RECORDED[case]:
        prebirths, join = births[:birth - 1], births[birth - 1]
        pre = base + prebirths
        prior = {x for knot in pre for x in knot}
        new = sorted(set(join) - prior)
        uses = {x: next((i for i, knot in enumerate(births[birth:], birth + 1) if x in knot), None)
                for x in {*new, output}}
        last_step = max(last_step, birth, *(i for i in uses.values() if i is not None))
        cs = next(entry for entry in supports["events"] if entry["birth"] == birth)
        cp = next(entry for entry in panels["events"] if entry["birth"] == birth)
        if output not in join or tuple(cs["knot"]) != join or tuple(cp["knot"]) != join:
            raise ValueError("The claimed joining knot is absent at the recorded birth")
        raw = panel(base, prebirths, join, output)
        info = {"birth": birth, "join": join, "fresh_at_join": new, "first_reuse_after_join": uses,
                "previous_held_pairs": sorted(set(combinations(join, 2)) & {p for k in pre for p in combinations(k, 2)}),
                "first_determined_by_all_start_names": first_determined(base, prebirths, tuple(range(27)), output),
                "output_varies_at_same_start_values_when_lower_laws_removed": varies(prebirths, tuple(range(27)), output),
                "raw_join_projection": raw, "support_panels": []}
        info["fresh_name_reuses"] = [
            {"name": x, "birth": uses[x], "knot": births[uses[x] - 1], "determined_by_start_before_reuse":
             not varies(base + births[:uses[x] - 1], tuple(range(27)), x)}
            for x in new if uses[x] is not None
        ]

        found = set()
        for order, claim in cs["supports"].items():
            support, table, states = verify_support(base, prebirths, output, claim)
            if support in found:
                continue
            found.add(support)
            stored = next(entry for entry in cp["panels"] if tuple(entry["support"]) == support)
            read = panel(base, prebirths, join, output, support, table, states)
            compare_panel(read, stored)
            first = first_determined(base, prebirths, support, output)
            if first is None or read["before"] != ALL_WORDS or read["after"] != NAE_WORDS:
                raise ValueError("Determination or the projected binding failed independent replay")
            item = {"support": support, "orders": stored["orders"], "input_words": len(table),
                    "possible_input_words": 2 ** len(support), "first_determined_by_support": first,
                    "support_input_words_without_start": len(read_words(prebirths, support)),
                    "recorded_agreement_support_words": recorded_agreements(base, prebirths, join, output, support, table, stored),
                    "panel": read, "knotlab": _knotlab(read["after"])}
            comparisons = {}
            for filename in PRIVATE_COMPARISONS.get((case, birth), ()):
                path = claims / filename
                if not path.is_file():
                    continue
                control = json.loads(path.read_text())
                if tuple(control["support"]) == support:
                    comparisons[filename] = private_comparison(base, prebirths, join, output, support, table, states,
                                                               stored, control)
            if comparisons:
                item["private_controls"] = comparisons
            info["support_panels"].append(item)
        if (case, birth) in ALTERNATES:
            info["alternate_support"] = alternate_support(base, prebirths, join, output, claims, ALTERNATES[case, birth])
        reports.append(info)

    stop = min(len(births), last_step + (-last_step % cadence))
    history = audit({"base": base, "births": births[:stop], "weighting": row["weighting"], "cadence": cadence})
    if history["proposal_failures"] or history["single_prefix_refusals"] or not history["endpoint_passes"]:
        raise ValueError("A recorded candidate or its first reuse has an invalid growth prefix")
    return {"case": case, "start": row["start"], "output": output, "births_sha256": row["births_sha256"],
            "first_seen": next(i for i, knot in enumerate(births, 1) if output in knot),
            "audited_through": stop, "history_check": history, "joins": reports}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=RECORDED, nargs="+")
    for case in parser.parse_args().case:
        print(json.dumps(audit_case(case)), flush=True)


if __name__ == "__main__":
    main()
