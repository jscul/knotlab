"""Reconcile the twelve released lineages and explain the strongest actual links."""

from argparse import ArgumentParser
from collections import Counter
import gzip
from hashlib import sha256
from itertools import combinations
import json
from math import comb
from time import perf_counter

from replay_s import HERE, digest
from grown_census import history
from grown_controls import literal, orientations, remove, signed
from grown_inputs import ancestry, at, q_tape, remember, require


def both(table):
    return bool(table) and all(v is not None for v in table.values())


def signed_flags(table):
    return {w: {"aligned": row["aligned"] is not None, "bypass": row["bypass"] is not None} for w, row in table.items()}


def exclusive(table):
    return bool(table) and all(v["exclusive"] for v in table.values())


def roles(row):
    return [{"holder": h, "introduced": age} for h, age in row["available_earlier_holders"]]


def paired(stage, length, born, early, later):
    ea, la = early["birth"], later["birth"]
    old, axes = early["axes"], later["axes"]
    stayed = set(old).intersection(axes)
    if ea >= la or len(stayed) != 3:
        return None
    entering, = set(axes) - stayed
    retired, = set(old) - stayed
    if born[entering] <= ea or entering not in later["actual"]["knot"]:
        return None
    aligned = orientations(axes, later["words"], old, early["words"])
    require(len(aligned) <= 1, "A three-name overlap cannot agree with both earlier complementary words")
    alignment = aligned[0] if aligned else {}
    lower = {r["index"]: r["knot"] for r in early["literal_returning_lowers"]}
    record = {"earlier_age": ea, "earlier_axes": old, "earlier_roles": roles(early), "lower_rows_at_source": list(lower),
              "later_age": la, "later_axes": axes, "retired": retired, "entered": entering, "entered_at": born[entering],
              "alignment": alignment, "status": "retained_sign_incompatible", "tested_choices": []}
    endpoint = stage[:length + la]
    earlier_cut = remove(endpoint, (length + ea - 1,))
    flags = {"literal_earlier": literal(earlier_cut, axes, later["words"]), "literal_same_lower": {},
             "exclusive_earlier": False, "exclusive_same_lowers": [], "earlier_actual": early["actual"],
             "later_actual": later["actual"], "lower_knots": lower, "signed_earlier_models": None, "signed_lower_models": {}}
    flags["literal_same_lower"] = {str(i): literal(remove(endpoint, (i,)), axes, later["words"]) for i in lower}
    if alignment:
        r = signed(earlier_cut, axes, later["words"], old, alignment)
        flags["signed_earlier_models"] = r
        flags["exclusive_earlier"] = exclusive(r)
        d = {str(i): signed(remove(endpoint, (i,)), axes, later["words"], old, alignment) for i in lower}
        flags["signed_lower_models"] = d
        flags["exclusive_same_lowers"] = [int(i) for i, result in d.items() if exclusive(result)]
        if not record["earlier_roles"]:
            record["status"] = "no_initial_holder"
        elif not lower:
            record["status"] = "no_lower_return_at_source"
        else:
            record["earlier_literal"] = signed_flags(r)
            if not flags["exclusive_earlier"]:
                record["status"] = "no_exclusive_earlier_return"
            else:
                record["lower_literal"] = {i: signed_flags(table) for i, table in d.items()}
                record["status"] = "no_exclusive_shared_lower_return"
                require(not flags["exclusive_same_lowers"], "A fresh pair requires the full registered signed paid audit")
    return record, flags


def one_row(our, foreign, summary, qseal):
    g, weight = our["group"], our["arm"]
    base, events, _, stop, refs = q_tape(qseal, g, weight, need_receiving=False)
    real, born = history(base, events, digest)
    require(our["prefix"]["stop"] == summary["end_scored_birth"] == summary["end_physical_birth"] == len(events)
            and len(foreign["clock"]) == len(events) and foreign["q_terminal_disposition"] == stop["stop"]
            and foreign["winner"] is None and our["first_complete"] is None and foreign["new_draws"] == 0,
            "An observation extends its registered real history or changes the endpoint disposition")
    for path, expected in foreign["physical_inputs"].items():
        _, verified = at(qseal, path)
        _, previously = at(expected["seal"], path)
        require(verified["sha256"] == previously["sha256"] == expected["sha256"], "A lineage has detached from its sealed accepted history")
    known = our["enrollment"]
    losses = []
    for row in known:
        actual = row["actual"]
        losses.append({"age": row["birth"], "axes": row["axes"], "lost": row["words"], "knot": actual["knot"],
                       "payer": actual["held_pair"], "third": actual["third"], "source_roles": roles(row),
                       "lower_rows": [x["index"] for x in row["literal_returning_lowers"]]})
    require(losses == foreign["physical_mark_readings"] and len(losses) == summary["readings"]
            and sum(bool(r["lower_rows"]) for r in losses) == summary["readings_with_lower_rows"],
            "The exact four-word reading, actual offer, earlier-role or lower-cut registry differs")
    by_birth = Counter(row["birth"] for row in known)
    for index, before in enumerate(foreign["clock"], 1):
        prior_grown = sum(1 for b in born.values() if b < index)
        here = [r for r in losses if r["age"] == index]
        require(before["age"] == index and by_birth[index] == before["exact_losses"]
                and before["physical_existing_four_names"] == comb(prior_grown, 4)
                and before["known_no_loss_on_fresh"] == (index in born.values())
                and before["candidate_source_pairs"] == sum(len(x["source_roles"]) for x in here)
                and before["sources_with_lower_return"] == sum(bool(x["lower_rows"]) for x in here),
                "A live stage changes the exact chronological enrollment or its denominator")
    comparisons = [pair for a, b in combinations(known, 2) if (pair := paired(real, len(base), born, a, b)) is not None]
    sort = lambda r: (r["earlier_age"], r["earlier_axes"], r["later_age"], r["later_axes"])
    returned = sorted((main for main, _ in comparisons), key=sort)
    other = sorted(foreign["pair_work"], key=sort)
    require(returned == other and len(returned) == summary["paired_readings"]
            and Counter(x["status"] for x in returned) == summary["pair_dispositions"] and not summary["role_dispositions"],
            "An actual three-retained lineage, signed bypass or nearest stopping disposition differs")
    require(len({r["age"] for r in losses}) == summary["physical_births_with_readings"] and not summary["provisional"],
            "The producer summary overstates independent marks or a winning path")
    terminal_tally = Counter()
    helped_sources = set()
    closest = []
    for comp, extra in comparisons:
        held = bool(comp["earlier_roles"])
        both_earlier = both(extra["literal_earlier"])
        lower_ok = [i for i, x in extra["literal_same_lower"].items() if both(x)]
        if held:
            helped_sources.add((comp["earlier_age"], tuple(comp["earlier_axes"])))
        if held and lower_ok and both_earlier or comp["status"] == "no_exclusive_shared_lower_return":
            closest.append(comp | {"expanded_exact_returns": extra})
        terminal_tally.update(all_structural_links=1, links_with_initial_holder=held,
                              links_with_earlier_literal_and_initial_holder=held and both_earlier,
                              links_with_literal_same_lower_plus_earlier_and_initial_holder=held and both_earlier and bool(lower_ok))
    first_only = [mark for mark in known if mark["literal_returning_lowers"] and (mark["birth"], tuple(mark["axes"])) not in helped_sources]
    return {"group": g, "arm": weight, "accepted_births": len(events), "exact_readings": losses, "counts": terminal_tally,
            "pair_dispositions": summary["pair_dispositions"], "closest": closest,
            "lower_preserving_first_only_readings": first_only, "Q_stop": refs["stop"]}


def run(science, qseal, r_seal):
    ancestry(qseal, r_seal, science)
    ownpath = HERE / "result.json.gz"
    own = json.loads(gzip.decompress(ownpath.read_bytes()))["evidence"]
    name = HERE.parent.name
    directory = f"artifacts/{name}/{name}-E001_two_marks"
    production, ref = at(science, f"{directory}/summary.json")
    require(own["examined_arms"] == 12 == len(production["results"]) and not production["not_scored"] and not own["unexamined_after_stop"]
            and own["Q_input"] == production["q_science_seal"] == qseal and own["producer_science"] == science
            and production["new_draws"] == own["new_draws"] == 0 and own["first_complete"] is None, "A population or closure differs")
    ancestry(own["design"], production["code"], science)
    all_rows, total, dispositions = [], Counter(), Counter()
    for earlier, logged in zip(own["results"], production["results"], strict=True):
        require((earlier["group"], earlier["arm"]) == (logged["group"], logged["arm"]), "Prospective groups are out of their frozen order")
        detail, v = at(science, logged["record"]["path"])
        require(v["sha256"] == logged["record"]["sha256"] and detail["plan"] == production["design"] == own["design"]
                and detail["code"] == production["code"], "A signed arm receipt differs from the freeze or its commitment")
        row = one_row(earlier, detail, logged, qseal)
        total.update(row["counts"])
        dispositions.update(row["pair_dispositions"])
        all_rows.append(row | {"producer_arm": v})
    return {"input_Q_seal": qseal, "R_terminal": r_seal, "S_science": science, "producer_summary": ref,
            "independent_forward_result_sha256": sha256(ownpath.read_bytes()).hexdigest(),
            "all_exact_matching_arms": all_rows, "counts": total, "pair_dispositions": dispositions,
            "first_complete": None, "new_drawing": 0}


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--q-seal", required=True)
    p.add_argument("--r-seal", required=True)
    p.add_argument("--science-seal", required=True)
    opts = p.parse_args()
    began = perf_counter()
    d = run(opts.science_seal, opts.q_seal, opts.r_seal)
    print(json.dumps({"receipt": remember(HERE, "reconciliation.json.gz", d, {"elapsed_s": perf_counter() - began}),
                      "counts": d["counts"], "pair_dispositions": d["pair_dispositions"],
                      "first_only_readings": sum(len(a["lower_preserving_first_only_readings"]) for a in d["all_exact_matching_arms"])}, separators=(",", ":")))
