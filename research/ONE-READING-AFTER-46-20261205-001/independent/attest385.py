"""Check every issued signed table and full model at the three exact losses."""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import combinations
import gzip
import json

from clock385 import path
from origin385 import HERE, MARK, digest, origin, read_at, require, save
from chronology370 import names, native_pairs
from payment381 import audit_layout
from relations370 import Project, blocked, mask, obeys, word
from replay385 import NATIVE, equal
from retained_originals import gate
from score385 import LABELS, omitted_rosters
from transfer381 import ORIGINAL_MASK


def as_state(raw, roster, axes=(), value="", clauses=None, *, scope=None):
    u = int(raw, 16)
    count = mask(names(roster)) if scope is None else scope
    require(u & ~count == 0 and obeys(u, tuple(map(mask, roster))) and word(u, axes) == value
            and (clauses is None or word(u, clauses[0]) not in clauses[1]),
            "An issued complete state violates a retained law, signed reading, scope or source reimposition")
    return u


def table(state, axes, issued, paid, law_filter, scope, totals):
    raw_rule = blocked(*law_filter) if law_filter else ()
    with Project(state, raw_rule) as solver:
        require(set(solver.table(axes)) == set(issued["raw"]), "An issued signed raw word table is incomplete or contains an extra word")
    totals["word_tables"] += 1
    for s, u in issued["raw"].items():
        as_state(u, state, axes, s, law_filter, scope=scope)
        totals["models"] += 1
    if paid is None:
        require("paid" not in issued, "A stopped comparison claims whole witnesses")
        return
    mapped = paid.names(axes)
    rule = (paid.names(law_filter[0]), law_filter[1]) if law_filter else None
    with Project(paid.paid, blocked(*rule) if rule else ()) as solver:
        require(set(solver.table(mapped)) == set(issued["paid"]) == set(issued["raw"]), "A paid table changes the exact literal words")
    totals["word_tables"] += 1
    for s, u in issued["paid"].items():
        as_state(u, paid.paid, mapped, s, rule)
        totals["models"] += 1


def signed_tables(record, views, case, cont, target, lost, totals):
    current, falls = omitted_rosters(case, cont)
    roster = {"intact": (current, ())} | falls
    q, r = case["source"], (case["R"], case["R_words"])
    rules = {"open": None, "R_only": r, "Q_only": (q["axes"], q["forbidden"])}
    order = {"target": target, "Q": q["axes"], "R": r[0]}
    full_scope = mask(names(current))
    for tag, issued in record.items():
        role = NATIVE.get(tag, tag)
        state, erased = roster[LABELS[role]]
        paid = views.get(role)
        require((paid is not None) == issued["paid_reached"], "A paid table is attributed to a stopped arm")
        if paid:
            require(paid.bare == state, "An executable comparison projects away the wrong real laws")
            audit_layout(paid)
        for label, subrecord in issued["tables"].items():
            for mode, rows in subrecord.items():
                table(state, order[label], rows, paid, rules[mode], full_scope, totals)
        require(set(issued["signed"]) == (set(lost) & set(issued["tables"]["target"]["open"]["raw"])), "A preferred complete signed witness is missing")
        for signed, item in issued["signed"].items():
            real = as_state(item["raw"], state, target, signed, scope=full_scope)
            equal([k for k in erased if not obeys(real, (mask(k),))], item["violated_omissions"], "complete signed model's omitted laws")
            equal((word(real, order["Q"]), word(real, order["R"])), (item["Q_word"], item["R_word"]), "complete signed source words")
            totals["models"] += 1
            if paid:
                lift = as_state(item["paid_lift"], paid.paid, paid.names(target), signed)
                real_names = sorted(names(current))
                require(word(lift, paid.names(real_names)) == word(real, real_names), "A saved signed lift changes a real distinction")
                for raw_paid in item["paid_extensions"]:
                    extension = as_state(raw_paid, paid.paid, paid.names(target), signed)
                    require(word(extension, paid.names(real_names)) == word(real, real_names), "A stored private extension changes a real distinction")
                    totals["models"] += 1
                private_mask = mask(range(paid.pivot, paid.pivot + paid.offset))
                pure_real = lift & ~private_mask
                possible = [hex(u) for bits in range(1 << paid.offset)
                            if obeys(u := pure_real | bits << paid.pivot, tuple(map(mask, paid.paid)))]
                equal(sorted(possible), sorted(item["paid_extensions"]), "complete private-bit extension catalogue")
                equal([sum(obeys(int(u, 16), (mask(paid.names(k)),)) for u in item["paid_extensions"]) for k in erased],
                      item["keeping_each_deleted_law"], "omitted-law counts in each full private extension")
    return current, falls


def original_certificates(candidate, case, current, falls, live, totals):
    target = tuple(candidate["axes"])
    slot = candidate["slot"]
    g, h = case["retained_grown"], target[slot]
    before = current[:-1]
    for s, row in candidate["signed"].items():
        for source in row["intact_siblings"]["rows"]:
            old = as_state(source["before"], before, target, s)
            ident = source["original_input"]
            require(old & ORIGINAL_MASK == ident, "An issued pre-loss model names a different complete original")
            totals["models"] += 1
            if source["after"] is not None:
                paired = as_state(source["after"], current)
                require(paired & ORIGINAL_MASK == ident, "An issued surviving model changes a complete original")
                if source["class"] == "sibling":
                    require(word(paired, target) == row["intact_siblings"]["sibling"], "A purported sibling changes one of the retained values")
                totals["models"] += 1
        for label, printed in row["original_restorations"].items():
            literal = falls["immediate" if label == "bare_K" else label]
            for ident, text in printed.items():
                u = as_state(text, literal[0], target, s)
                require(u & ORIGINAL_MASK == int(ident, 16) and not obeys(u, (mask(literal[1][0]),)), "A return with full original violates the wrong removed law")
                totals["models"] += 1
        for source in row["restored_works_intact"]["rows"]:
            ident = int(source["original_input"], 16)
            raw = as_state(source["restoration"], falls["immediate"][0], target, s)
            require(raw & ORIGINAL_MASK == ident, "An immediate return points to a different complete original")
            originals = {"matched_null_lift": ("framed_neutral", raw)}
            for pair, nonce in source["intact_options_g_then_h"].items():
                c = as_state(nonce, current, (g, h), pair)
                require(c & ORIGINAL_MASK == ident, "A changed earlier distinction loses the named complete original")
                if pair[1] == s[slot]:
                    require(pair[0] != s[target.index(g)], "Same-original, same-holder completion fails to reverse retained 29")
                    originals["matched_true_lift"] = ("framed_true", c)
                totals["models"] += 1
            for field, (label, state) in originals.items():
                if field not in source:
                    continue
                layout = live[label]
                private = as_state(source[field], layout.paid)
                old_names = sorted(names(current))
                require(word(private, layout.names(old_names)) == word(state, old_names),
                        "An issued private lift changes the complete old state")
                totals["models"] += 1


def attest(case, release, group, verified, totals):
    physical = read_at(release, path(group, "physical"))
    issued = read_at(release, path(group, "readings"))
    current = {key: clock.arm for key, clock in case["roots"].items()}
    require(all(gate(arm.paid)["passes"] for arm in current.values()), "A comparison reaches the fork with a failed whole-stage gate")
    equal({k: digest(current[NATIVE.get(k, k)].paid) for k in issued["initial_paid_stage_sha256"]},
          issued["initial_paid_stage_sha256"], "initial paid roster IDs")
    selected = {r["birth"]: [] for r in issued["losses"]}
    for r in issued["losses"]:
        selected[r["birth"]].append(r)
    suffix = tuple(map(tuple, physical["births"]))
    independent = verified["measured"]["same_actual_payer_by_birth"]
    for i, (age, state, traced) in enumerate(zip(range(MARK + 1, MARK + 1 + len(suffix)), issued["retained_steps"], independent, strict=True), 1):
        previous = dict(current)
        law = suffix[i - 1]
        for label, receipt in state["arms"].items():
            role = NATIVE.get(label, label)
            outcome = traced["paid"][role]
            if role not in current:
                require(not receipt["passes"] and not outcome["passes"], "A stopped comparison restarts")
                continue
            arm = current[role]
            mapped = arm.names(law)
            choices = sorted(set(combinations(mapped, 2)) & native_pairs(arm.paid))
            aliases = [{"held_pair": pair, "third": next(iter(set(mapped) - set(pair))),
                        "donors": [{"index": j, "knot": k} for j, k in enumerate(arm.paid) if set(pair) < set(k)]}
                       for pair in choices]
            equal(aliases, receipt["aliases"], "all actual payer aliases in a comparison")
            donors = [j for j, prior in enumerate(arm.paid) if set(outcome["payer"]) < set(prior)]
            equal(donors, outcome["donors"], "exact retained payer roster indices")
            if receipt["passes"]:
                current[role] = arm.append(law)
                equal(digest(current[role].paid), receipt["gate"]["ordered_stage_sha256"], "whole-stage paid gate roster hash")
            else:
                del current[role]
            totals["live_paid_moves_checked"] += 1
        cont = case["births"] + suffix[:i]
        for candidate in selected.get(age, []):
            target, lost = tuple(candidate["axes"]), tuple(candidate["words"])
            evid = candidate["paid_and_literal_tables"]
            signed_tables(evid["before"], previous, case, cont[:-1], target, lost, totals)
            roster, drops = signed_tables(evid["after"], current, case, cont, target, lost, totals)
            original_certificates(candidate, case, roster, drops, current, totals)
            totals["exact_loss_candidates"] += 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seal", required=True)
    args = parser.parse_args()
    receipt = json.loads((HERE / "replay_referee.json").read_bytes())
    require(receipt["science_seal"] == args.seal, "The independent replay belongs to different sealed evidence")
    case = origin()
    counts = Counter()
    verified_files = []
    for row in receipt["reached"]:
        archive = HERE / row["evidence"]["file"]
        data = archive.read_bytes()
        require(sha256(data).hexdigest() == row["evidence"]["sha256"], "An independent stopped tape changes its expected hash")
        outcome = json.loads(gzip.decompress(data))
        attest(case, args.seal, row["group"], outcome, counts)
        verified_files.append(row["evidence"])
    print(save("issued_witness_referee.json", {"science_seal": args.seal, "counts": counts,
                                                "checked_tapes": verified_files, "exact_gate_at_fork_all_11_arms": True}))
    print(dict(counts))
