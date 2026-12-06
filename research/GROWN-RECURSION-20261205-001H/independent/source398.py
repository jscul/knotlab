"""Rebuild the six authorized writes and twenty paid histories on the closed birth-64 source."""

from argparse import ArgumentParser
from functools import cache
import gzip
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = HERE.parent.name
D_TICKET = "GROWN-RECURSION-20261205-001D"
D_CLOSE = "4605b02a6563c327ec794da38647d3f912d1f107"
D_SCIENCE = "9dcec69ca7c06da7056d8542fc7c4105355b9df0"
D_LEDGER = f"artifacts/{D_TICKET}/{D_TICKET}-E001_shortest/six"
ROOT_RANK, FRESH_RANK = 109, 16
FIRST, MARK, CAP = 58, 64, 47
W_PORTS, W_WORDS = (45, 47, 44, 46), ("0100", "1011")
W_LAW, W_PAYER, W_THIRD = (4, 26, 47), (4, 26), 47
W_SLOT, RETAINED = 1, (45, 44, 46)
NEW_ROLES = {"omit_64": "omit_N", "fresh_true_64": "fresh_true", "fresh_null_64": "fresh_null"}
EXPECTED_COUNTS = {"omit_64": 26, "omit_use_two": 21, "omit_mark": 85, "bare_K": 8, "omit_D": 1, "omit_J": 1}

sys.path.append(str(ROOT / "research" / D_TICKET / "independent"))

import six_replay394 as d
import third394
from chronology370 import names, native_pairs
from origin387 import origin as origin58
from original_domain import originals
from payment381 import audit_layout, matched_N
from relations370 import FLIP, Project, blocked, digest, git_bytes, held, read_at, require, word
from retained_originals import Comparison, gate


ROUTES = {"omit_64": "W", **third394.ROUTES}
ROUTE_ROLES = {"literal_64": "omit_64", "omit_third": "omit_64", "fresh_true_third": "fresh_true_64", "fresh_null_third": "fresh_null_64", **d.INVERT}


def file_ref(revision, locator):
    data = git_bytes(revision, locator)
    return data, {"revision": revision, "path": locator, "sha256": sha256(data).hexdigest()}


def output(name, evidence, timing=None):
    file = HERE / name
    text = json.dumps({"evidence": evidence, "timing": timing}, separators=(",", ":"), allow_nan=False).encode("ascii") + b"\n"
    raw = gzip.compress(text, mtime=0) if file.suffix == ".gz" else text
    if file.exists():
        saved = json.loads(gzip.decompress(file.read_bytes()) if file.suffix == ".gz" else file.read_bytes())
        require(saved["evidence"] == json.loads(text)["evidence"], f"The independent record changed at {file}")
    else:
        partial = file.with_suffix(".tmp")
        partial.write_bytes(raw)
        partial.replace(file)
    return {"path": str(file), "sha256": sha256(file.read_bytes()).hexdigest()}


def mapped(label):
    return ROUTE_ROLES.get(label, label)


def pair_occurrences(stage):
    pairs = {}
    for index, law in enumerate(stage):
        for pair in combinations(law, 2):
            pairs.setdefault(pair, []).append(index)
    return pairs


def old_overlap(stage):
    held_pairs = {}
    for law in stage:
        for pair in combinations(law, 2):
            held_pairs.setdefault(pair, []).append(next(i for i in law if i not in pair))
    return set(held_pairs), {p for thirds in held_pairs.values() for p in combinations(sorted(thirds), 2)}


def fresh_support(arms):
    indexes = {k: old_overlap(a.arm.paid) for k, a in arms.items()}
    supported = {}
    for p in sorted(indexes["physical"][0]):
        decisions = {}
        for k, a in arms.items():
            alias = a.arm.names(p)
            donors, blockers = indexes[k]
            decisions[k] = alias in donors and alias not in blockers
        supported[p] = decisions
    return supported


def replay_archived_tip(case, header, proof, before, arms):
    final = proof["witness"]
    truth = (proof["introduction"]["offer"], final["closing_offer"])
    original_arms = {k: a.clone() for k, a in arms.items()}
    chronology = []
    for record, issued in zip(truth, final["native_receipts"]["retained_steps"], strict=True):
        age, law, payer, third = record["birth"], tuple(record["knot"]), tuple(record["held_pair"]), record["third"]
        d.check_event(record, before, age, law, payer, third)
        require(len(arms) == 17 and set(arms) == {d.INVERT.get(n, n) for n in issued["arms"]}, "An older paid arm is missing")
        steps = {k: a.write(age, law, payer, exact=True) for k, a in arms.items()}
        for name, receipt in issued["arms"].items():
            label = d.INVERT.get(name, name)
            seen = steps[label]
            require(receipt["passes"] == seen["passes"] and seen["uses_recorded_payer"] and receipt["drawn_used"]
                    and receipt["before_sha256"] == seen["before_sha256"] and receipt["gate"]["ordered_stage_sha256"] == digest(arms[label].arm.paid),
                    "The actual recorded payer fails on a reconstructed licensed write")
        chronology.append(steps)
        before += (law,)
    licensed = tuple(header["licensed_offers"]) + truth
    return before, licensed, original_arms, chronology


def verify_source_words(stage, arms, spec):
    checks = {}
    for sign in W_WORDS:
        row = {}
        cohorts = {}
        for role, route in ROUTES.items():
            layout = arms[role].arm
            read = spec["axes"][route]
            designated = spec["alignment"][sign][route]
            with Project(layout.bare) as board, Project(layout.bare, blocked(read, (designated,))) as barred:
                returned = originals(board, W_PORTS, sign)
                require(len(returned) == EXPECTED_COUNTS[role] and barred.obtain(W_PORTS, sign) is None
                        and all(word(u, read) == designated for u in returned.values()), "The birth-64 source lacks a registered fixed signed return")
            with Project(layout.paid) as board:
                paid = originals(board, layout.names(W_PORTS), sign)
            require(returned.keys() == paid.keys(), "A paid source changes the complete original return set")
            row[role] = {"aligned_word": designated, "originals": tuple(hex(u) for u in sorted(returned)), "count": len(returned)}
            cohorts[role] = set(returned)
        expected = cohorts["omit_64"]
        other = sign[:W_SLOT] + sign[W_SLOT].translate(FLIP) + sign[W_SLOT + 1:]
        with Project(stage) as intact, Project(arms["fresh_null_64"].arm.paid) as neutral, Project(arms["fresh_true_64"].arm.paid) as true:
            both = originals(intact, W_PORTS, other)
            null = originals(neutral, arms["fresh_null_64"].arm.names(W_PORTS), sign)
            observed = originals(true, arms["fresh_true_64"].arm.names(W_PORTS), sign)
            require(expected <= both.keys() and expected == null.keys() and not observed, "The new matched controls fail the fixed-original sibling check")
        require(all(a.isdisjoint(b) for a, b in combinations(cohorts.values(), 2)), "Distinct source omissions share what should be separate original cohorts")
        checks[sign] = {"returns": row, "same_original_flip_47": len(expected & both.keys()), "matched_neutral": len(null)}
    return checks


@cache
def fixed():
    """Open only immutable D source records, never an H proposal or future branch."""
    data, terminal = file_ref(D_SCIENCE, f"{D_LEDGER}/stop.json")
    stopped = json.loads(data)
    hit = stopped["full_witness"]
    require((hit["root_rank"], hit["fresh_intro_rank"], hit["mark"]["birth"], tuple(hit["mark"]["knot"]), tuple(hit["mark"]["payer"]), hit["mark"]["observed_draw"])
            == (ROOT_RANK, FRESH_RANK, MARK, W_LAW, W_PAYER, False), "The H source is not the sealed six-law witness")
    ref = stopped["seals"]["four_birth_receipt"]
    previous = read_at(ref["commit"], ref["path"], ref["sha256"])
    root = f"{D_LEDGER}/prefix-{ROOT_RANK:03d}"
    header_raw, header_ref = file_ref(D_SCIENCE, f"{root}/source.json")
    journal, journal_ref = file_ref(D_SCIENCE, f"{root}/stages.jsonl")
    rows = journal.splitlines()
    header, proving = json.loads(header_raw), json.loads(rows[FRESH_RANK - 1])
    require(len(rows) == FRESH_RANK and proving["ordinal"] == FRESH_RANK and proving["witness"]["mark"] == hit["mark"],
            "The fixed source opens beyond the first proven D witness")
    case = origin58()
    key, first_path, second_path = d.branches(previous)[ROOT_RANK - 1]
    start, arms, spec, weight = d.age62_source(case, previous, key, first_path, second_path, header)
    stage, recorded, _, chronology = replay_archived_tip(case, header, proving, start, arms)
    require(len(stage) == 34 + MARK and stage[-1] == W_LAW and names(stage) == set(range(48)) and len(arms) == 17,
            "The authenticated history has an incorrect width, sequence or paid inventory")
    prep, trials = matched_N(stage[:-1], W_LAW, W_PAYER, case["source"], case["repeated"], W_PORTS)
    selected = trials["first_success"]
    require(prep is not None and len(trials["ranked"]) == 50 and selected["rank"] == 2 and selected["anchors"] == (0, 10),
            "The fourth-source preparation changes the ordered eligible anchor")
    arms.update({k: Comparison(prep[v]) for k, v in NEW_ROLES.items()})
    require(len(arms) == 20 and all(not b.first_failure and gate(b.arm.paid)["passes"] for b in arms.values()), "A birth-64 comparison starts unpaid")
    layouts = {k: audit_layout(b.arm) for k, b in arms.items()}
    spec = {"axes": {**spec["axes"], "W": W_PORTS}, "alignment": {w: {**spec["alignment"][w[0] * 4], "W": w} for w in W_WORDS},
            "words": W_WORDS, "slot": W_SLOT, "retained": RETAINED, "movers": {"omit_use_two": 46, "omit_mark": 45, "bare_K": 44}}
    evidence = verify_source_words(stage, arms, spec)
    fresh = fresh_support(arms)
    require(len(fresh) == 188 and sum(x["physical"] for x in fresh.values()) == 185 and sum(all(x.values()) for x in fresh.values()) == 174,
            "The source-only next-fresh payer support differs")
    summary = {"stage_sha256": digest(stage), "recorded_actual_births_through_58": FIRST, "licensed_births": recorded, "width": 48,
               "held_pairs": len(fresh), "physically_payable_first_fresh": 185, "all_twenty_fresh": 174, "new_anchor": selected,
               "layouts": layouts, "signed": evidence, "closed_D": D_CLOSE, "source_receipts": [terminal, header_ref, journal_ref, ref]}
    return {"base": case["base"], "births": stage[len(case["base"]):], "stage": stage, "arms": arms, "configuration": spec,
            "evidence": summary, "signed_assignment_clock": evidence, "archive_payments_63_64": chronology}


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--source-pilot", action="store_true", required=True)
    parser.parse_args()
    began = perf_counter()
    opened = fixed()
    print(output("source_calibration.json.gz", opened["evidence"], {"elapsed_s": perf_counter() - began}))
