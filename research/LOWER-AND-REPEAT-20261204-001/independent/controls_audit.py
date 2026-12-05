"""Reconstruct each qualified fresh-pair comparator and test the collective releases."""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import combinations
import json

from pysat.solvers import Glucose3

from lower import (HERE, HOLDER, ORIGINALS, SEALED_SHA, archived_actual, atomic_record, clauses, exact, four_name_tables,
                   names, pins, private_match, require)
from pair_deletions import matched_pair_preservation
from replication import ARTIFACT


def expected_core(prefix, support, last, order):
    # Since removing clauses cannot erase an admitted word, checking the complement
    # of one exact bin table suffices under complement symmetry for both bins.
    first = four_name_tables(prefix, support, HOLDER, last)[0]
    guard_start = max(names(prefix)) + 2
    guards = [i + guard_start for i in range(len(prefix))]
    active = guards.copy()
    rules = [(-g, *term) for g, law in zip(guards, prefix, strict=True) for term in clauses((law,))]
    rules += [(pin,) for pin in pins(support, exact.as_word(ORIGINALS[0], support))]
    rules += [tuple(-lit for lit in pins((HOLDER, *last), word)) for word in first]
    with Glucose3(bootstrap_with=rules) as solver:
        require(not solver.solve(assumptions=active), "The complete earlier roster admits its own omitted port word")
        for i in sorted(range(len(prefix)), reverse=order == "descending"):
            active[i] = -guards[i]
            if solver.solve(assumptions=active):
                active[i] = guards[i]
    return [i for i, g in enumerate(active) if g > 0]


def read(path):
    return json.loads(path.read_bytes())


def verify_arm(rank, index, certify_gate):
    base, actual = archived_actual()
    pre = base + actual[:-1]
    parent = ARTIFACT / "lower/controls"
    arm_path = parent / f"arm-{rank:02d}-{index:02d}.json"
    arm = read(arm_path)
    require(arm["rank"] == rank and arm["arm"] == index and arm["matched"] and arm["source_sha256"] == SEALED_SHA,
            "The independent checks require a qualified reported arm on exactly this actual source")
    core_path = parent / arm["core_file"]
    core = read(core_path)
    indices = core["source_indices"]
    support = tuple(arm["support"])
    require(indices == expected_core(pre, support, actual[-1], arm["core_order"]) and indices == sorted(set(indices))
            and list(map(list, (pre[i] for i in indices))) == core["source_laws"],
            "The independently contracted earlier roster differs from the exact greedy core")
    rename = {int(x): dest for x, dest in core["fresh_name_map"].items()}
    copy = exact.raw_knots(core["private_laws"])
    require(copy == tuple(tuple(sorted(rename.get(x, x) for x in pre[i])) for i in indices),
            "A declared private law does not have its listed source indices or injective fresh names")
    fresh = set(rename.values())
    repeat = Counter(pair for law in copy for pair in combinations(law, 2) if set(pair) <= fresh)
    require(any(n >= 2 for n in repeat.values()), "The unchanged private core lacks the required independently repeated pair")
    keep = arm["context"] == "full pre-use context"
    require(arm["context"] in ("full pre-use context", "original lower only"), "An unexpected context entered the frozen comparison")
    retained = actual[:-1] if keep else ()
    if arm["sponsorship"] == "already present":
        require(arm["sponsor"] is None and arm["source_of_sponsor"] is None, "The direct private pair has an unlisted paid sponsor")
        paid = ()
    else:
        require(arm["sponsorship"] == "relabeled earliest actual sponsor", "The matched control used an unexpected private funding rule")
        origin = arm["source_of_sponsor"]
        donor = tuple(origin["source_law"])
        private_pair = tuple(origin["paid_private_pair"])
        payment = tuple(arm["sponsor"])
        inverse = {y:x for x,y in rename.items()}
        earlier_pair = {inverse[x] for x in private_pair}
        require(origin["source_index"] == next(i for i, law in enumerate(pre) if earlier_pair <= set(law))
                and pre[origin["source_index"]] == donor and tuple(sorted(rename.get(x,x) for x in donor)) == payment
                and set(private_pair) <= set(payment) and payment not in copy,
                "The added private sponsor does not relabel the first actual law holding the pair")
        paid = (payment,)
    additions = copy + paid
    private_births = retained + additions
    join = tuple(arm["joined_private_names"])
    old_names = set(names(base + actual))
    active = set(names(base + private_births + (join,))) & old_names
    require((exact.stamp(base + private_births), exact.stamp(base + private_births + (join,)), sorted(active), sorted(old_names - active))
            == (arm["prefix_roster_sha256"], arm["final_roster_sha256"], arm["active_old_names"], arm["inactive_old_names"]),
            "The realized diagnostic or identity of its retained old names differs from the record")
    actual_read = read(HERE / "lower_actual.json")["scored_panels"][rank-1]
    require(tuple(actual_read["support"]) == support, "The diagnostic uses a different scored support")
    initial = read(HERE / "pair_deletions.json")["two_final_original_supports"]["ascending" if rank == 46 else "descending"]
    require(tuple(initial["support"]) == support, "The collective test uses a different retained input subset")
    matched = private_match(base, actual, support, actual_read["panel"], private_births, additions, rename, join, keep, check_gate=certify_gate)
    require(list(map(list, matched["literal_prior_held_pairs_for_join"])) == arm["held_pairs_before_use"]
            and arm["all_lower_deletions"]["wrong_sign_laws_by_bin"] == [[], []], "The recorded private sponsorship or individual zeros differ")
    doubled = matched_pair_preservation(base, actual, private_births + (join,), support, initial)
    require(doubled["matched_zero_for_pairs"], "A qualified private core does not preserve the diagnostic collective release assignments")
    return {"original_source_sha256": SEALED_SHA, "qualified_arm_file_sha256": sha256(arm_path.read_bytes()).hexdigest(),
            "thinned_core_file_sha256": sha256(core_path.read_bytes()).hexdigest(), "retained_source_core_laws": len(indices),
            "raw_old_names_preserved_in_every_release_check": len(old_names), "old_names_actually_incident_in_comparator": len(active),
            "rank": rank, "arm": index, "retained_real_pre_context": keep, "paid_private_sponsor": paid, "independent_single_control": matched,
            "independent_collective_control": doubled}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rank",type=int, choices=(46,47))
    parser.add_argument("arm",type=int)
    parser.add_argument("--verify-whole-gate", action="store_true")
    args = parser.parse_args()
    result = verify_arm(args.rank, args.arm, args.verify_whole_gate)
    path = HERE / f"private_pair_{args.rank:02d}_{args.arm:02d}.json"
    atomic_record(path, result)
    print(path)
