"""One prescribed unthinned private copy per previously scored first-use support."""

from collections import Counter
from functools import cache
from hashlib import sha256
import importlib.util
from itertools import combinations
import json
from pathlib import Path

from intervention import HERE, ORDERS, OUT, ROOT, archived_controls, deletion_outcomes, list_digest, require


EVENT = OUT.parent / "continuation/first_use.json"
REGISTERED = OUT / "first_use.json"
DESIGN = ROOT / "research" / HERE.parent.name / "full_copy_diagnostic.md"
EVENT_SHA = "bbf0430942ac382839ecd7347e5c5b6d24b5f263d3416fbb516ae6dfa513a3f1"
REGISTERED_SHA = "9986036fb2d14766ceb60681df3017ff17f36efd30022bf24d474e341551f2e3"
REFEREE = ROOT / "experiments/SECOND-BINDING-20261203-001/SECOND-BINDING-20261203-001-E001_free_continuations/referee.py"


@cache
def independent_gate():
    spec = importlib.util.spec_from_file_location("archived_first_use_gate", REFEREE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.endpoint_gate


def missing_word(laws, previous=None):
    """Replay an already found defect or find one at the same roster by a different gate."""
    reader = archived_controls()._prior().independent
    if previous and previous.get("triple"):
        triple = tuple(previous["triple"])
        words = reader.read_words(laws, triple)
        expected = archived_controls().NAE if triple in laws else archived_controls().WORDS
        missing = sorted(set(expected) - set(words))
        if missing:
            return {"triple": triple, "written": triple in laws, "required_missing": missing,
                    "realized_states_hex": {w: hex(m) for w, m in words.items()}}
    gate = independent_gate()(laws)
    require(not gate["passes"], "The independent whole-stage check passed the failing roster")
    if "triple" not in gate:
        return gate
    triple = tuple(gate["triple"])
    word = "".join(map(str, gate["missing_word"]))
    allowed = reader.read_words(laws, triple)
    expected = archived_controls().NAE if triple in laws else archived_controls().WORDS
    require(word in expected and word not in allowed, "Proposed missing word is present or is allowed to be absent")
    return {"triple": triple, "written": triple in laws, "required_missing": sorted(set(expected) - set(allowed)),
            "realized_states_hex": {w: hex(m) for w, m in allowed.items()}}


def full_copy(base, previous, join, output, original):
    matcher = archived_controls()
    alternate = matcher._prior().alternate
    source = base + previous
    support = tuple(original["support"])
    boundary = original["intact_function"]["words"]
    shared = set(support) | {output}
    initial_fresh = max(matcher._names(source + [join])) + 1
    hidden = sorted(matcher._names(source) - shared)
    renamed = dict(zip(hidden, range(initial_fresh, initial_fresh + len(hidden))))
    private = [tuple(sorted(renamed.get(name, name) for name in law)) for law in source]
    require(len(source) == 306 and len(private) == len(set(private)) == 306, "Full-copy size changed")
    require(matcher._names(private) & matcher._names(source) == shared, "Unexpected shared name in full copy")
    pair_counts = Counter(pair for law in private for pair in combinations(law, 2) if min(pair) >= initial_fresh)
    repeated = [[*pair, count] for pair, count in sorted(pair_counts.items()) if count > 1]
    lower_hits = [[i, law] for i, law in enumerate(base) if law in set(private)]
    standalone = matcher._boundary_match(private, support, output, boundary)
    require(standalone == {"matches_on_intact_domain": True, "exact_domain": True},
            "A bijective copy did not reproduce the intact boundary exactly")
    result = {"support": support, "full_copy_in_source_order_sha256": list_digest(private), "source_laws": len(source),
              "source_to_private_name_map": renamed, "shared_names": sorted(shared), "repeated_fresh_pairs": repeated,
              "literal_lower_laws_in_copy": lower_hits, "standalone_function": standalone, "attempts": [], "matched": False}
    if lower_hits or not repeated:
        result["reason"] = "The inherited literal lower-law prohibition or repeated fresh-pair check refused this copy."
        return result

    kept = [law for law in previous if output not in law]
    sponsors = [(i, law) for i, law in enumerate(previous, 1)
                if output in law and len(set(join) & set(law)) == 2]
    new_laws = [law for law in private if law not in set(base + kept)]
    rosters = set()
    previous_failure = None
    for mode, sponsor, anchors in matcher._sponsors(base, kept, new_laws, join, sponsors,
                                                    initial_fresh + len(hidden), alternate.faithful):
        retained = kept + ([sponsor] if sponsor is not None else [])
        duplicates = [law for law in private if law in set(base + retained)]
        added = retained + [law for law in private if law not in set(base + retained)] + anchors
        if tuple(added) in rosters:
            continue
        rosters.add(tuple(added))
        before = base + added
        require(len(before) == len(set(before)) and join not in before, "Repeated law in comparator")
        after = before + [join]
        held = alternate.join_pairs(before, join)
        require(held, "No held pair at a registered sponsor")
        gates = {"before": alternate.faithful(before), "after": alternate.faithful(after)}
        failures = {}
        for phase, stage in (("before", before), ("after", after)):
            if not gates[phase]:
                failures[phase] = missing_word(stage, previous_failure)
                previous_failure = failures[phase]
        context = matcher._boundary_match(before, support, output, boundary)
        panel = matcher._project_panel(base, added, join, output, support, source)
        outcomes = deletion_outcomes(base, panel) if panel["deletions_checked"] else None
        matches = matcher._release_matches(base, added, join, output, support, source, original["panel"]["deletion_witnesses"])
        witness_rows = [w for signs in matches.values() for w in signs.values()]
        full_preserved = sum(w["whole_before"] and not w["whole_after"] for w in witness_rows)
        words_preserved = sum(w["support_ports_before"] and not w["support_ports_after"] for w in witness_rows)
        required_count = len(original["panel"]["needed_start"]) * 2
        require(len(witness_rows) == required_count, "Some released sign was left untested")
        written = alternate.prefix_verdicts(base, added + [join])
        checks = {"before_gate": gates["before"], "after_gate": gates["after"],
                  "exact_same_context_function": context.get("matches_on_intact_domain") and context.get("exact_domain"),
                  "held_pair_at_use": bool(held), "same_eight_then_six": panel["before"] == matcher.WORDS and panel["after"] == matcher.NAE,
                  "all_individual_deletions_tested_with_zero_releases": outcomes is not None and not panel["needed_start"],
                  "all_actual_support_and_port_releases_matched": words_preserved == required_count,
                  "all_actual_whole_releases_matched": full_preserved == required_count,
                  "all_written_prefixes_certified": written.get("prefixes_certified") == len(added) + 1}
        attempt = {"funding": mode, "retained_sponsor": sponsor, "extra_anchors": anchors, "elided_duplicates": duplicates,
                   "before_laws": len(before), "before_roster_sha256": list_digest(before), "held_pairs_at_use": held,
                   "checks": checks, "gate_failure_examples": failures, "context_function": context,
                   "panel": panel, "individual_outcomes": outcomes, "preservation_of_original_releases": matches,
                   "required_release_states": required_count, "matched_whole_release_states": full_preserved,
                   "matched_support_and_other_ports": words_preserved, "written_prefixes": written}
        result["attempts"].append(attempt)
        if all(checks.values()):
            attempt["joint_support_ports"] = matcher._port_alignment(source, before, join, output, support, boundary)
            result["matched"] = True
            break
    result["reason"] = ("First qualified full-copy comparison." if result["matched"]
                        else "No funded roster for this prescribed full copy satisfied all registered conditions.")
    return result


def run():
    event_bytes, registered_bytes = EVENT.read_bytes(), REGISTERED.read_bytes()
    require(sha256(event_bytes).hexdigest() == EVENT_SHA and sha256(registered_bytes).hexdigest() == REGISTERED_SHA,
            "The sealed history or its original 18 control attempts changed")
    event, registered = json.loads(event_bytes), json.loads(registered_bytes)
    base, births = (list(map(tuple, event[k])) for k in ("base", "births"))
    require(len(births) == registered["use"] == 275 and tuple(registered["join"]) == births[-1], "Wrong actual use")
    return {"design": str(DESIGN.relative_to(ROOT)), "design_sha256": sha256(DESIGN.read_bytes()).hexdigest(),
            "event_sha256": EVENT_SHA, "registered_first_use_sha256": REGISTERED_SHA,
            "case": event["case"], "holder": event["holder"], "using_birth": registered["use"], "using_knot": births[-1],
            "interpretation": "A deletion panel on a gate-failing comparator is diagnostic only. Zero on such a panel is not a matched private zero.",
            "orders": {order: full_copy(base, births[:-1], births[-1], event["holder"], registered["orders"][order])
                       for order in ORDERS}}


if __name__ == "__main__":
    report = run()
    destination = OUT / "full_copy.json"
    normalized = json.loads(json.dumps(report))
    if destination.exists():
        require(json.loads(destination.read_bytes()) == normalized, "Replay differs from the full-copy record")
    else:
        with destination.open("x") as output_file:
            json.dump(report, output_file, indent=2)
            output_file.write("\n")
    for order, result in report["orders"].items():
        print(order, "matched", result["matched"], "funded rosters", len(result["attempts"]))
