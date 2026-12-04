"""Replay only older archived intervention calibrations."""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import combinations, product
import json
import os
from pathlib import Path
import subprocess
import sys

from pysat.solvers import Glucose3


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PRIOR = "FOUR-FROM-A-GROWN-LAYER-20261204-001"
SOURCE = Path("artifacts") / PRIOR / (PRIOR + "-E001_independent_start") / "growth/selection.json"
MILESTONES = Path("research") / PRIOR / "milestones.json"
PLAIN_ARCHIVE = (Path("artifacts/REUSE-GROWN-20261203-001")
                 / "REUSE-GROWN-20261203-001-E001_free_births/witness_plain.json")
OUTPUT = ROOT / "artifacts" / HERE.parent.name / HERE.name / "controls/calibration.json"
SOURCE_HASH = "fcefe92e597029de1f42e53bd889b72b1aeeb1e8b89f36cd59bde084cb1d35a9"
WORDS = tuple("".join(row) for row in product("01", repeat=3))
NAE_WORDS = WORDS[1:-1]


def check(condition, message):
    if not condition:
        raise ValueError(message)


def clauses(knots, offset=0):
    for knot in knots:
        yield tuple(offset + name + 1 for name in knot)
        yield tuple(-offset - name - 1 for name in knot)


def pins(variables, row):
    return [v if bit == "1" else -v for v, bit in zip(variables, row, strict=True)]


def word(mask, names):
    return "".join(str((mask >> name) & 1) for name in names)


def allowed(mask, knots):
    return all(len(set(word(mask, knot))) == 2 for knot in knots)


def projection(solver, variables):
    return ["".join(row) for row in product("01", repeat=len(variables))
            if solver.solve(assumptions=pins(variables, row))]


def raw_projection(knots, names):
    with Glucose3(bootstrap_with=list(clauses(knots))) as solver:
        return projection(solver, [x + 1 for x in names])


def opposite_states(knots, inputs, holder):
    """Use two disjoint copies and explicit equality at the original inputs."""
    width = max(x for knot in knots for x in knot) + 1
    cnf = [*clauses(knots), *clauses(knots, width)]
    for name in inputs:
        left, right = name + 1, width + name + 1
        cnf.extend(((-left, right), (left, -right)))
    with Glucose3(bootstrap_with=cnf) as solver:
        if not solver.solve(assumptions=[holder + 1, -(width + holder + 1)]):
            return None
        model = sum(1 << (v - 1) for v in solver.get_model() if v > 0)
    a, b = model & ((1 << width) - 1), model >> width
    check(allowed(a, knots) and allowed(b, knots) and word(a, inputs) == word(b, inputs)
          and (word(a, (holder,)), word(b, (holder,))) == ("1", "0"),
          "an opposite-holder witness fails raw replay")
    return [hex(a), hex(b)]


def input_support(knots, originals, holder, *, reverse):
    support = list(originals)
    check(opposite_states(knots, support, holder) is None, "the holder is undetermined at the use")
    for name in sorted(support, reverse=reverse):
        reduced = [x for x in support if x != name]
        if opposite_states(knots, reduced, holder) is None:
            support = reduced
    check(all(opposite_states(knots, [x for x in support if x != name], holder) is not None
              for name in support), "the selected support is not inclusion-minimal")
    return support


def fixed_panel(base, added, reference, join, holder, support):
    width = max(x for knot in (*base, *added, *reference, join) for x in knot) + 1
    cnf = list(clauses(reference, width))
    for name in support:
        a, b = name + 1, width + name + 1
        cnf.extend(((-a, b), (a, -b)))
    ports = tuple(x + 1 + (width if x == holder else 0) for x in join)
    with Glucose3(bootstrap_with=cnf + list(clauses(base + added))) as solver:
        before = projection(solver, ports)
        for rule in clauses([join]):
            solver.add_clause(rule)
        after = projection(solver, ports)
    needed = []
    for i in range(len(base)):
        kept = base[:i] + base[i + 1:] + added + [join]
        with Glucose3(bootstrap_with=cnf + list(clauses(kept))) as solver:
            a, b = (solver.solve(assumptions=pins(ports, equal)) for equal in ("000", "111"))
        check(a == b, "the complemented lower-law releases differ")
        if a:
            needed.append(i)
    with Glucose3(bootstrap_with=cnf + list(clauses(added + [join]))) as solver:
        without_start = projection(solver, ports)
    return {"before": before, "after": after, "needed_start": needed, "deletions_checked": len(base),
            "after_removing_all_start": without_start}


def compare_panel(verified, recorded):
    for key, value in verified.items():
        existing = recorded[key]
        if isinstance(value, list):
            existing = list(existing)
        check(value == existing, f"the archived or production panel disagrees on {key}")


def compare_outcomes(base, panel, outcomes):
    check(len(outcomes) == len(base), "the listed outcomes omit a starting-law deletion")
    needed = set(panel["needed_start"])
    for index, (law, row) in enumerate(zip(base, outcomes, strict=True)):
        check(row["index"] == index and tuple(row["knot"]) == tuple(law)
              and row["equal_words_allowed"] == {equal: index in needed for equal in ("000", "111")},
              "an individual deletion differs from the independent panel")


def canonical(allowed_words):
    labels = ("A", "B", "c")
    cnf = "; ".join(" ".join(("~" if bit == "1" else "") + label
                            for label, bit in zip(labels, row, strict=True))
                    for row in WORDS if row not in allowed_words)
    result = subprocess.run([sys.executable, "-B", "-m", "knotlab", "check", "--cnf", cnf,
                             "--loops", "A", "B", "--contact", "c", "--json"],
                            cwd=ROOT, env={**os.environ, "PYTHONPATH": str(ROOT / "tools")},
                            capture_output=True, text=True, check=True)
    verdict = json.loads(result.stdout)
    check(verdict["allowed"] == allowed_words and verdict["is_knot"], "the projected relation failed K1–K3")
    return {key: verdict[key] for key in ("allowed", "binding", "loss_on_erasure", "coexistence", "is_knot")}


def held_pairs(before, join):
    return [list(pair) for pair in combinations(join, 2) if any(set(pair) <= set(knot) for knot in before)]


def replay_private(base, added, join, holder, support, archived):
    """Check the recorded private roster and witnesses without searching for a roster."""
    original = base + added
    private = archived["private"]
    private_added = [list(knot) for knot in private["added_comparator_laws"]]
    check(private["matched"] and all(private["gates"].values())
          and private["written_prefixes"]["prefixes_certified"] == len(private_added) + 1,
          "the official private gate receipt is incomplete")
    check(held_pairs(base + private_added, join) == private["previous_held_pairs_at_use"],
          "the private receipt's held pair does not occur before the use")

    table = raw_projection(original, (*support, holder))
    official_table = archived["intact_function"]["words"]
    check(table == [row + str(official_table[row]) for row in sorted(official_table)]
          and raw_projection(base + private_added, (*support, holder)) == table
          and raw_projection(private["private_laws"], (*support, holder)) == table,
          "the archived private holder changes the intact boundary")
    was_held = {x for knot in original + [join] for x in knot}
    pairs = Counter(p for knot in private["private_laws"] for p in combinations(knot, 2)
                    if not was_held.intersection(p))
    check([[*p, count] for p, count in sorted(pairs.items()) if count >= 2] == private["privately_repeated_pairs"],
          "the archived repeated private pairs disagree with the source laws")

    panel = fixed_panel(base, private_added, original, join, holder, support)
    compare_panel(panel, private["panel"])
    check(panel["needed_start"] == [] and panel["after_removing_all_start"] == list(NAE_WORDS),
          "the archived private comparison still relies on the original start")

    focused = sorted(set(support) | (set(join) - {holder}))
    whole = sorted(was_held - {holder})
    replayed = 0
    witnesses = archived["panel"]["deletion_witnesses"]
    check(sorted(map(int, witnesses)) == archived["panel"]["needed_start"], "incomplete archived deletion witnesses")
    for index, uses in witnesses.items():
        i = int(index)
        actual_kept = base[:i] + base[i + 1:] + added + [join]
        private_kept = base[:i] + base[i + 1:] + private_added
        check(set(uses) == {"000", "111"}, "both orientations of the archived release are required")
        for equal, witness in uses.items():
            a, b = (int(witness[k], 16) for k in ("current_hex", "intact_hex"))
            check(witness["law"] == base[i] and allowed(a, actual_kept) and not allowed(a, [base[i]])
                  and allowed(b, original) and word(a, support) == word(b, support) == witness["support_word"]
                  and "".join(word(b if x == holder else a, (x,)) for x in join) == equal,
                  "an original deletion witness fails raw replay")
            match = private["release_matches"][index][equal]
            for names, key, before_key, after_key in (
                (focused, "support_ports_extension_hex", "support_ports_before", "support_ports_after"),
                (whole, "whole_extension_hex", "whole_before", "whole_after"),
            ):
                extension = int(match[key], 16)
                check(match[before_key] and not match[after_key] and allowed(extension, private_kept)
                      and word(extension, names) == word(a, names) and word(extension, join) == equal,
                      "an archived private extension fails raw replay")
            replayed += 1
    check(replayed == private["support_port_releases_preserved"] == private["whole_releases_preserved"],
          "the archived match counts disagree with the checked extensions")
    return {"panel": panel, "intact_boundary_words": len(table), "original_release_witnesses_replayed": replayed,
            "private_extensions_replayed": 2 * replayed, "archived_written_prefixes": len(private_added) + 1}


def zero_branch(read_order=None):
    raw = (ROOT / PLAIN_ARCHIVE).read_bytes()
    old = json.loads(raw)
    base, holder, use = old["base"], 27, 169
    added, join = old["births"][:use - 1], old["births"][use - 1]
    prefix = base + added
    originals = sorted({x for knot in base for x in knot})
    check(old["using_births_one_based"] == [86] and holder in join, "wrong archived lower-level zero fixture")
    support = input_support(prefix, originals, holder, reverse=False)
    check(support == [1, 15, 16, 17, 23, 24], "the archived zero fixture's support differs")
    raw_rows = {"before": raw_projection(prefix, join), "after": raw_projection(prefix + [join], join)}
    check(raw_rows == {"before": list(WORDS), "after": list(NAE_WORDS)}, "the archived zero fixture lacks eight-to-six")
    actual = fixed_panel(base, added, prefix, join, holder, support)
    check(actual["needed_start"] == [], "the archived zero fixture has a lower-law release")
    result = {"source_file": str(PLAIN_ARCHIVE), "source_sha256": sha256(raw).hexdigest(),
              "case": "h0029", "birth": use, "holder": holder, "join": join, "support": support,
              "actual": actual, "scope": "Later archived incidence used to test the lower-level zero branch."}
    if read_order is not None:
        raw_rows["canonical_after"] = canonical(raw_rows["after"])
        minimality = {str(x): opposite_states(prefix, [v for v in support if v != x], holder) for x in support}
        production = read_order(list(map(tuple, base)), list(map(tuple, added)), tuple(join),
                                holder, use, "ascending", (tuple(support), minimality), raw_rows)
        compare_panel(actual, production["panel"])
        compare_outcomes(base, actual, production["actual_outcomes"])
        private = production["private"]
        check(private["matched"] and not production["verified"], "the production zero branch was misclassified")
        substitute = [list(knot) for knot in private["added_comparator_laws"]]
        private_panel = fixed_panel(base, substitute, prefix, join, holder, support)
        compare_panel(private_panel, private["panel"])
        compare_outcomes(base, private_panel, production["private_outcomes"])
        check(private_panel["needed_start"] == [], "the production private zero did not replay")
        result["production_private"] = private_panel
    return result


def calibration(audit_case=None, read_order=None):
    raw = (ROOT / SOURCE).read_bytes()
    selected = json.loads(raw)
    milestones = json.loads((ROOT / MILESTONES).read_bytes())
    check(sha256(raw).hexdigest() == SOURCE_HASH == milestones["source_sha256"], "wrong sealed h0009 source")
    holder, use = selected["holder"], selected["use"]
    milestone = milestones["first_determined_on_originals"]
    determined_at, originals = milestone["after_birth"], milestone["inputs"]
    base, births = selected["base"], selected["births"][:use]
    check((selected["case"], holder, determined_at, use) == ("h0009", 27, 364, 379),
          "the known positive changed identity or dates")
    earlier = base + births[:determined_at - 1]
    opposite = opposite_states(earlier, originals, holder)
    stored = [int(v, 16) for v in milestone["opposite_outputs_before"]]
    check(opposite is not None and all(allowed(v, earlier) for v in stored)
          and word(stored[0], originals) == word(stored[1], originals)
          and {word(v, (holder,)) for v in stored} == {"0", "1"}
          and opposite_states(earlier + [births[determined_at - 1]], originals, holder) is None,
          "birth 364 fails the exact threshold bracket")
    check(next(i for i, knot in enumerate(births, 1) if i > determined_at and holder in knot) == use,
          "the archived positive is not the first later written incidence")

    added, join = births[:-1], births[-1]
    reference = base + added
    check(join == [27, 52, 77] and join not in reference and held_pairs(reference, join) == [[27, 77]],
          "the first later incidence or its held pair changed")
    raw_before, raw_after = raw_projection(reference, join), raw_projection(reference + [join], join)
    check(raw_before == list(WORDS) and raw_after == list(NAE_WORDS), "the raw use does not give eight then six")
    verdict = canonical(raw_after)

    control_path = Path(selected["control_path"])
    control_bytes = (ROOT / control_path).read_bytes()
    archive = json.loads(control_bytes)
    check(sha256(control_bytes).hexdigest() == selected["control_sha256"]
          and (archive["case"], archive["use"], archive["output"], archive["order"]) == ("h0009", use, holder, "ascending"),
          "the official archived positive control changed")
    archived = archive["result"]
    orders = {}
    for order in ("ascending", "descending"):
        support = input_support(reference, originals, holder, reverse=order == "descending")
        panel = fixed_panel(base, added, reference, join, holder, support)
        check(panel["before"] == raw_before and panel["after"] == raw_after, "the fixed reading changes intact join words")
        orders[order] = {"support": support, "panel": panel}
    check(orders["ascending"]["support"] == archived["support"] and archived["verified"],
          "the independent and archived ascending choice differ")
    compare_panel(orders["ascending"]["panel"], archived["panel"])
    private = replay_private(base, added, join, holder, archived["support"], archived)

    earlier_use = max(i for i, knot in enumerate(births, 1) if i < determined_at and holder in knot)
    old_join = births[earlier_use - 1]
    old_prefix = base + births[:earlier_use - 1]
    old_raw = [raw_projection(old_prefix, old_join), raw_projection(old_prefix + [old_join], old_join)]
    old_opposite = opposite_states(old_prefix, originals, holder)
    check(old_raw == [list(WORDS), list(NAE_WORDS)] and old_opposite is not None,
          "the earlier raw incidence fails the pre-determination control")
    result = {
        "schema_version": 1, "case": "h0009", "holder": holder,
        "selection_file": str(SOURCE), "selection_sha256": SOURCE_HASH,
        "control_file": str(control_path), "control_sha256": selected["control_sha256"],
        "first_determined_at": determined_at, "opposite_before_threshold_hex": opposite,
        "first_later_incidence": use, "join": join, "held_pairs": [[27, 77]],
        "raw_projection": {"before": raw_before, "after": raw_after, "canonical": verdict},
        "orders": orders, "archived_ascending_private": private,
        "earlier_recorded_incidence": {"birth": earlier_use, "join": old_join, "before": old_raw[0], "after": old_raw[1],
                                       "opposite_holders_before_hex": old_opposite},
        "archived_lower_level_zero": zero_branch(read_order),
        "scope": ("An unwritten old triple of a faithful stage has all eight words. "
                  "A fresh member likewise extends every word of the free held pair. "
                  "A new NAE knot then keeps exactly its six mixed words. "
                  "An intact determining reading has the same projection as the holder. "
                  "Lower-law releases and the matched private comparison require separate checks."),
    }
    if audit_case is not None:
        no_use = audit_case(base, births[:determined_at + 1], holder, determined_at, None)
        check(no_use["use"] is None and no_use["orders"] == {} and "raw" not in no_use,
              "the production no-use prefix was treated as a tested intervention")
        replay = audit_case(base, births, holder, determined_at, use)
        production = replay["orders"]
        published_orders = {}
        for order, expected in orders.items():
            actual = production[order]
            check(list(actual["support"]) == expected["support"], "the production support order disagrees")
            compare_panel(expected["panel"], actual["panel"])
            compare_outcomes(base, expected["panel"], actual["actual_outcomes"])
            published_orders[order] = {"verified": actual["verified"]}
            if actual["verified"]:
                control = actual["private"]
                substitute = [list(knot) for knot in control["added_comparator_laws"]]
                private_panel = fixed_panel(base, substitute, reference, join, holder, expected["support"])
                compare_panel(private_panel, control["panel"])
                compare_outcomes(base, private_panel, actual["private_outcomes"])
                check(control["matched"] and private_panel["needed_start"] == [],
                      "the verified production private comparison did not replay")
                published_orders[order]["private"] = private_panel
        check(production["ascending"]["verified"], "production did not recover the official positive calibration")
        result["production"] = {"orders": published_orders,
                                "no_later_incidence_through_birth": determined_at + 1}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit-production", action="store_true", help="also check audit_case on this archived history")
    args = parser.parse_args()
    audit = order_reader = None
    if args.audit_production:
        from intervention import audit_case, read_order
        audit = audit_case
        order_reader = read_order
    result = calibration(audit, order_reader)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(result, indent=2) + "\n")
    print("Replayed the archived threshold, first later use, eight deletion witnesses and private control.")


if __name__ == "__main__":
    main()
