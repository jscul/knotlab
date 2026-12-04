"""Audit a sealed holder's first later use with the archived actual and private interventions."""

import argparse
from functools import cache
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PRIOR = "FOUR-FROM-A-GROWN-LAYER-20261204-001"
MATCHER = ROOT / "experiments" / PRIOR / (PRIOR + "-E001_independent_start") / "controls.py"
MATCHER_SHA = "1b3c3422384ba0d24dfefdd6253255f92f14aa9e87d66825c0e3ffc5ae567970"
OUT = ROOT / "artifacts" / HERE.parent.name / HERE.name / "controls"
ORIGINALS = tuple(range(27))
ORDERS = ("ascending", "descending")


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


@cache
def archived_controls():
    require(sha256(MATCHER.read_bytes()).hexdigest() == MATCHER_SHA, "Archived intervention code changed")
    spec = importlib.util.spec_from_file_location("four_from_grown_control", MATCHER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def list_digest(rows):
    return sha256(json.dumps(rows, separators=(",", ":")).encode()).hexdigest()


def deletion_outcomes(base, panel):
    """Expose both independent equal-word SAT answers, including all negative cells."""
    require(panel["deletions_checked"] == len(base) and panel["equal_word_checks"] == 2 * len(base),
            "The archived panel did not finish every deletion in both orientations")
    needed = set(panel["needed_start"])
    outcomes = []
    for i, knot in enumerate(base):
        saved = panel["deletion_witnesses"].get(str(i), {})
        allowed = {word: word in saved for word in ("000", "111")}
        require(all(value == (i in needed) for value in allowed.values()), "Unpaired release witness")
        outcomes.append({"index": i, "knot": knot, "equal_words_allowed": allowed})
    return outcomes


def check_support(prefix, output, order, legacy):
    support, witnesses = legacy.off.choose_support(prefix, output, order == "descending")
    require(not legacy.independent.varies(tuple(prefix), tuple(support), output), "Support does not fix the holder")
    require(set(witnesses) == {str(v) for v in support}, "Support minimality is incomplete")
    for dropped, states in witnesses.items():
        left, right = (int(state, 16) for state in states)
        differing = left ^ right
        require(legacy.off.allowed_raw(left, prefix) and legacy.off.allowed_raw(right, prefix)
                and (differing >> output) & 1 and (differing >> int(dropped)) & 1
                and all(not ((differing >> v) & 1) for v in support if v != int(dropped)),
                "A single support-name omission lacks valid opposite-holder states")
    return tuple(support), witnesses


def read_order(base, previous, join, holder, use, order, support_pair, raw):
    started = perf_counter()
    matcher = archived_controls()
    prefix = base + previous
    support, essentials = support_pair
    result = matcher.test_use(base, previous + [join], holder, use, order, support=support, compare=False)
    panel = result["panel"]
    require(panel is not None and tuple(panel["before"]) == tuple(raw["before"])
            and tuple(panel["after"]) == tuple(raw["after"]),
            "Substituting the intact function changed the undeleted port projection")
    result["minimality_witnesses"] = essentials
    result["canonical_knot"] = raw["canonical_after"]
    result["actual_outcomes"] = deletion_outcomes(base, panel)
    table = matcher._table(prefix, holder, support, 4096)
    result["intact_function"] = table
    if not table["exhaustive"]:
        result.update(unresolved=True, private_status="not tested: realized boundary exceeded 4096 rows",
                      reason="The full direct deletion panel is exact; the archived private domain cap was reached.")
    else:
        # The archived selector stopped before this construction at zero actual releases.
        # Here the prospective case is already fixed, so run the same constructor there, too.
        private = matcher._private_comparison(base, previous, join, holder, support, table, panel)
        result["private"] = private
        if private["matched"]:
            control = private["panel"]
            count = 2 * len(panel["needed_start"])
            require(not control["needed_start"] and tuple(control["before"]) == matcher.WORDS
                    and tuple(control["after"]) == matcher.NAE and all(private["gates"].values())
                    and private["standalone_boundary"]["matches_on_intact_domain"]
                    and private["context_boundary"]["matches_on_intact_domain"] and private["context_boundary"]["exact_domain"]
                    and private["privately_repeated_pairs"] and private["previous_held_pairs_at_use"]
                    and private["written_prefixes"]["prefixes_certified"] == len(private["added_comparator_laws"]) + 1
                    and private["whole_releases_preserved"] == count == private["support_port_releases_preserved"],
                    "Matched comparison failed a registered condition")
            result["private_outcomes"] = deletion_outcomes(base, control)
            result["private_status"] = "matched and all individual deletions tested"
            result["verified"] = bool(panel["needed_start"])
            result["reason"] = ("Actual lower release and matched private zero." if result["verified"]
                                else "Actual zero and independently tested matched private zero.")
        else:
            result["private_status"] = "no matched comparator in the finite roster"
            result["reason"] = "The exact actual deletion panel stands; no matched private count is available."
    result["seconds"] = round(perf_counter() - started, 6)
    return result


def audit_case(base, births, holder, determined_at, use):
    matcher = archived_controls()
    legacy = matcher._prior()
    base, births = (list(legacy.referee._triples(rows)) for rows in (base, births))
    require(len(base) == 32 and {v for k in base for v in k} == set(ORIGINALS), "Unexpected starting layer")
    require(type(holder) is int and holder not in ORIGINALS and type(determined_at) is int
            and 1 <= determined_at <= len(births), "Invalid holder or determination index")
    require(len(set(base + births)) == len(base) + len(births), "Repeated law in the submitted history")
    require(any(holder in k for k in births[:determined_at]), "The holder was absent at the reported threshold")
    first_use = next((i for i, knot in enumerate(births, 1) if i > determined_at and holder in knot), None)
    require(use == first_use and (use is None or len(births) == use), "Input must end at the first subsequent incidence")
    at = tuple(base + births[:determined_at])
    require(legacy.independent.varies(at[:-1], ORIGINALS, holder) and not legacy.independent.varies(at, ORIGINALS, holder),
            "The claimed determination threshold does not bracket opposite holder values on one starting input")
    _, errors, _ = legacy.referee._proposal_scan(base, births, "pair")
    prefixes = legacy.alternate.prefix_verdicts(base, births)
    require(not errors and prefixes["end_gate"] and prefixes["prefixes_certified"] == len(births),
            "One or more submitted actual births lack a lawful proposal or fail the whole-stage gate")
    record = {"holder": holder, "determined_at": determined_at, "use": use, "births_observed": len(births),
              "base_sha256": list_digest(base), "births_sha256": list_digest(births),
              "actual_prefixes": prefixes, "all_actual_offers_have_a_prior_held_pair": True,
              "matcher": str(MATCHER.relative_to(ROOT)), "matcher_sha256": MATCHER_SHA, "orders": {}}
    if use is None:
        record["status"] = "no subsequent incidence observed; actual and private interventions untested"
        return record

    previous, join = births[:-1], births[-1]
    prefix = base + previous
    raw = {}
    for key, knots in (("before", prefix), ("after", [*prefix, join])):
        states = legacy.independent.read_words(knots, join)
        require(all(legacy.off.allowed_raw(mask, knots) and matcher._bits(mask, join) == word
                    for word, mask in states.items()), "Raw port witness failed full-state replay")
        raw[key] = tuple(sorted(states))
        raw[key + "_states_hex"] = {word: hex(mask) for word, mask in sorted(states.items())}
    require(raw["before"] == matcher.WORDS and raw["after"] == matcher.NAE,
            "The raw first-incidence projection contradicts the certified growth gate")
    raw["canonical_after"] = legacy.referee._knotlab(raw["after"])
    require(raw["canonical_after"]["is_knot"], "Canonical reader refused the actual six-word relation")
    pairs = legacy.alternate.join_pairs(prefix, join)
    require(pairs, "No held pair at first use")
    pre_names = {v for knot in prefix for v in knot}
    fresh = sorted(set(join) - pre_names)
    require(len(fresh) <= 1, "A held-pair offer introduced more than one fresh name")
    birth_of = {v: next((i for i, knot in enumerate(births, 1) if v in knot), None)
                for v in join if v not in ORIGINALS}
    record.update(status="first subsequent incidence tested", join=join, actual_held_pairs=pairs,
                  raw=raw, intact_reference_sha256=list_digest(prefix),
                  determining_knot=births[determined_at - 1], names_new_at_use=fresh,
                  join_name_origins={v: ("original" if v in ORIGINALS else birth_of[v]) for v in join},
                  complete_pre_use_states_all_extend=bool(fresh),
                  extension_reason=("The fresh third can always be chosen opposite either old port when they agree."
                                    if fresh else "A complete old state realizing 000 or 111 is excluded at this birth."),
                  reference_semantics="One entire intact pre-use copy supplies its holder on the same chosen support word for every actual and private deletion.",
                  comparison_semantics="Matched private construction uses a repeated fresh pair, the same support and full intact reference. Whole raw history values except the replaced holder must extend on each real release. A diagnostic comparator's final join must have a held pair; earlier replacement laws are not asserted to form a freely grown history.")
    # Commit both choices from the pre-use information alone before either deletion panel.
    supports = {order: check_support(prefix, holder, order, legacy) for order in ORDERS}
    for order in ORDERS:
        record["orders"][order] = read_order(base, previous, join, holder, use, order, supports[order], raw)
    record["same_minimal_support"] = supports["ascending"][0] == supports["descending"][0]
    return record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sealed_input", type=Path)
    parser.add_argument("--sha256", required=True, help="Digest supplied with the sealed first-use record")
    args = parser.parse_args()
    raw = args.sealed_input.read_bytes()
    require(sha256(raw).hexdigest() == args.sha256, "Sealed source digest mismatch")
    data = json.loads(raw)
    report = audit_case(data["base"], data["births"], data["holder"], data["determined_at"], data["use"])
    report.update(case=data["case"], source=str(args.sealed_input.resolve().relative_to(ROOT)), source_sha256=args.sha256)
    OUT.mkdir(parents=True, exist_ok=True)
    destination = OUT / "first_use.json"
    if destination.exists():
        previous = json.loads(destination.read_bytes())
        require(previous["source_sha256"] == args.sha256, "Existing receipt belongs to a different sealed case")
        for order in ORDERS:
            if order in report["orders"]:
                report["orders"][order]["seconds"] = previous["orders"][order]["seconds"]
        require(previous == json.loads(json.dumps(report)), "A replay differs from the issued intervention")
    else:
        with destination.open("x") as output:
            json.dump(report, output, indent=2)
            output.write("\n")
    print(destination)


if __name__ == "__main__":
    main()
