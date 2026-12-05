"""Check the sealed, ordered birth-25 offer prefix independently."""

import argparse
from collections import Counter
import gzip
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from subprocess import run
import sys
from time import perf_counter

from gate_census import ExactGate, clauses, enumerate_offers, held, mask, obeys, require
from paid import ARMS, PaidAudit, control_rosters
from readings import BLOCK_OLD, FLIP, OLD_LOST, Project, Q, WORDS, axes_catalogue, canonical, static_omissions


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = "REUSE-QUARTET-25-20261205-001"
FAMILY = f"{TICKET}/{TICKET}-E001_one_birth"
RESULT_PATH = f"artifacts/{FAMILY}/result.json"


def git_bytes(revision, path):
    return run(["git", "show", f"{revision}:{path}"], cwd=ROOT, capture_output=True, check=True).stdout


def digest(value):
    return sha256(json.dumps(value, separators=(",", ":")).encode()).hexdigest()


def read_at(revision, path, expected_digest=None):
    data = git_bytes(revision, path)
    if expected_digest is not None:
        require(sha256(data).hexdigest() == expected_digest, f"A sealed digest changed for {path}")
    return json.loads(gzip.decompress(data) if path.endswith(".gz") else data)


def input_archive(freeze):
    git_bytes(freeze, f"research/{TICKET}/preregistration.md")
    policy = read_at(freeze, f"experiments/{FAMILY}/contract.json")
    files = {}
    for path, value in policy["input_sha256"].items():
        data = git_bytes(policy["input_revision"], path)
        require(sha256(data).hexdigest() == value, f"A frozen input digest changed for {path}")
        if path.endswith(".json") or path.endswith(".json.gz"):
            files[path] = json.loads(gzip.decompress(data) if path.endswith(".gz") else data)
    raw = next(v for k, v in files.items() if k.endswith("/0001-rank-1206/actual.json"))
    base, births = (tuple(map(tuple, raw[key])) for key in ("base", "births"))
    require(len(base) == 32 and len(births) == 24 and tuple(min(j for j, k in enumerate(births, 1) if v in k) for v in (27, 29, 30))
            == (4, 18, 19), "The archived endpoint or the three grown identities differ")
    source, mapping, real, private = control_rosters(base, births)
    old_funding = next(v for k, v in files.items() if k.endswith("/holder-14.json.gz"))
    layout = old_funding["layout"]
    require(layout["source"] == [list(k) for k in source] and layout["renaming"] == {str(v): w for v, w in mapping.items()}
            and layout["q"] == 43 and layout["h"] == 59 and old_funding["passes"]
            and all(x["checked_supplied"]["prefixes_certified"] == 54 and x["status"] == "passed"
                    and all(y["funding"]["funded"] and y["gate"]["passes"] for y in x["paid"]) for x in old_funding["contexts"].values()),
            "The inherited private construction differs from its sealed chronological checks")
    return base, births, real, private, policy["input_sha256"]


def offered(base, births):
    rows = enumerate_offers(base, births)
    exact_pairs = len({pair for k in base + births for pair in combinations(k, 2)})
    aliases = sum(len(row["payers"]) for row in rows)
    require((len(rows), exact_pairs, aliases) == (2508, 114, 3138), "The frozen syntax-level menu differs")
    return rows, {"offers": len(rows), "held_pairs": exact_pairs, "funding_aliases": aliases, "menu_sha256": digest(rows)}


def sibling_witnesses(before, after, axes, smaller, replaced_slot, offer):
    evidence = {}
    for lost in (smaller, smaller.translate(FLIP)):
        sibling = lost[:replaced_slot] + str(1 - int(lost[replaced_slot])) + lost[replaced_slot + 1:]
        pre = before.obtain(axes, lost)
        retained = after.obtain(axes, sibling)
        require(pre is not None and not obeys(pre, (mask(offer),)) and after.obtain(axes, lost) is None
                and retained is not None, "The new loss is inherited, the offer does not cause it, or the intact sibling is missing")
        evidence[lost] = {"complete_before_hex": hex(pre), "sibling_word": sibling, "sibling_after_hex": hex(retained)}
    return evidence


def physical_donors(row):
    changes = {}
    for alias in row["payers"]:
        for cut, lineage, idx in (("omit24", "birth", 24), ("omit_lower13", "start", 13)):
            remaining = [owner for owner in alias["donors"] if (owner["origin"], owner["index"]) != (lineage, idx)]
            changes.setdefault(cut, []).append({"pair": alias["pair"], "donors_remaining": remaining})
    return changes


def strict_proofs(real, law, axes, smaller):
    sys.path.insert(0, str(ROOT/"research/THREE-AT-446-20261204-001/independent"))
    try:
        from static_three import solve
    finally:
        sys.path.pop(0)
    certificates = {}
    for context, lineage in real.items():
        formula = tuple(clauses(lineage + (law,)))
        if context != "A":
            formula += BLOCK_OLD
        by_sign = {}
        for value in (smaller, smaller.translate(FLIP)):
            negative = solve(formula, held(axes, value), prove=True)
            require("unsat" in negative, "An independent proof replay admits the purported strict loss")
            by_sign[value] = negative["unsat"]
        certificates[context] = by_sign
    return certificates


def replay(freeze, seal, rank_cap):
    start = perf_counter()
    issued = read_at(seal, RESULT_PATH)
    base, births, real, private, hashed_inputs = input_archive(freeze)
    roster = real["A"]
    menu, menu_summary = offered(base, births)
    require(0 < rank_cap <= len(menu), "The supplied stop is outside the frozen menu")
    axes = axes_catalogue()
    trial_gate = ExactGate(roster)
    with Project(roster) as baseline:
        before = {axis: list(baseline.table(axis)) for axis in axes}
        require(tuple(baseline.table(Q)) == tuple(w for w in WORDS if w not in OLD_LOST), "The intact old quartet differs")
    for cut in ("C", "L"):
        with Project(real[cut]) as first:
            require(tuple(first.table(Q)) == WORDS, "A real omission no longer restores the old quartet")
    paid = None
    cases = []
    losses = []
    total = Counter()
    winner = None
    for row in menu[:rank_cap]:
        law = row["knot"]
        score = trial_gate.probe(law)
        cases.append({**row, "gate": score})
        total["tested"] += 1
        total["tested_paying_aliases"] += len(row["payers"])
        if not score["passes"]:
            total["gate_refusal"] += 1
            continue
        total["gate_legal"] += 1
        total["legal_paying_aliases"] += len(row["payers"])
        after = roster + (law,)
        tables = []
        no_post_knot = True
        with Project(after) as observed, Project(roster) as original:
            for i, axis in enumerate(axes):
                words = observed.table(axis)
                tables.append(sum(1 << int(w, 2) for w in words))
                total["actual_quartet_tables"] += 1
                total["pre_free_quartet_tables"] += tuple(before[axis]) == WORDS
                if tuple(before[axis]) != WORDS or not canonical(words):
                    continue
                total["new_canonical_tables"] += 1
                no_post_knot = False
                for wanted in (v for v in WORDS if v.startswith("0") and v not in words):
                    total["new_canonical_lost_word_pairs"] += 1
                    candidate = {"rank": row["rank"], "knot": law, "reading_index": i, "axes": axis,
                                 "holder": (27, 29, 30)[i // 4], "replaced_slot": i % 4,
                                 "post": list(words), "smaller_lost": wanted,
                                 "witnesses": sibling_witnesses(original, observed, axis, wanted, i % 4, law),
                                 "static_donor_effects": physical_donors(row)}
                    actual = static_omissions(roster, base, births, law, axis, wanted)
                    candidate["causal"] = actual
                    losses.append(candidate)
                    total[f"restoring_cuts_{actual['restoring_static_cuts']}"] += 1
                    total[f"all_restorations_through_old_q_on_cuts_{actual['all_restorations_use_old_q_on_cuts']}"] += 1
                    if not actual["qualifies_for_paid_check"]:
                        continue
                    total["strict_physical_candidates"] += 1
                    candidate["checked_strict_exclusions"] = strict_proofs(real, law, axis, wanted)
                    if paid is None:
                        paid = PaidAudit(base, births)
                        require(paid.controls == private and tuple(paid.controls) == ARMS, "Paid replay changed the copied source or switches")
                    result = paid.compare(row, axis, wanted)
                    candidate["paid"] = result
                    total["paid_passing_both" if result["passes"] else "paid_refused"] += 1
                    if result["passes"]:
                        winner = candidate
                        break
                if winner is not None:
                    break
        cases[-1]["exact_reading_masks"] = tables
        if no_post_knot:
            total["legal_offers_without_new_canonical_quartet"] += 1
        if winner is not None:
            break
    return {"design_revision": freeze, "science_revision": seal, "primary_result_canonical_sha256": digest(issued),
            "supplied_terminal_rank_cap": rank_cap, "scientific_input_sha256": hashed_inputs, "menu": menu_summary,
            "baseline_axes": [{"axes": k, "allowed": v} for k, v in before.items()],
            "baseline_gate": trial_gate.baseline, "tallies": dict(total), "terminal_paid_winner": winner,
            "checked_offer_prefix": cases, "canonical_lost_word_cases": losses,
            "checked_parent_state_bank_hex": [hex(s) for s in trial_gate.states], "runtime_s": round(perf_counter() - start, 3)}


if __name__ == "__main__":
    options = argparse.ArgumentParser(description=__doc__)
    options.add_argument("--freeze", required=True)
    options.add_argument("--seal", required=True)
    options.add_argument("--rank", required=True, type=int)
    args = options.parse_args()
    evidence = replay(args.freeze, args.seal, args.rank)
    (HERE / "raw_replay.json").write_text(json.dumps(evidence, separators=(",", ":")) + "\n")
    print(json.dumps({k: evidence[k] for k in ("menu", "baseline_gate", "tallies", "runtime_s")}, indent=2))
