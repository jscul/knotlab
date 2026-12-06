"""Audit prior six-stage journal coverage without rescoring skipped menus."""

import argparse
import json
from fractions import Fraction
from subprocess import PIPE, Popen

from pilot394 import ROOT, exact_fraction, output
from six_replay394 import branches
from chronology370 import names, native_pairs
from origin387 import origin
from relations370 import digest, read_at, require
from replay385 import equal


def git_blobs(revision, locations):
    with Popen(["git", "cat-file", "--batch"], cwd=ROOT, stdin=PIPE, stdout=PIPE) as proc:
        for path in locations:
            proc.stdin.write(f"{revision}:{path}\n".encode("ascii"))
            proc.stdin.flush()
            header = proc.stdout.readline().split()
            require(len(header) == 3 and header[1] == b"blob", "An ordered source or journal is absent from the scientific seal")
            length = int(header[2])
            data = proc.stdout.read(length)
            require(len(data) == length and proc.stdout.read(1) == b"\n", "A sealed journal is truncated")
            yield data
        proc.stdin.close()
        require(proc.wait() == 0, "Could not read the exact sealed stage journals")


def subtree(case, first, second):
    stage = case["stage"]
    for second_pair in (first, second):
        p, clos = second_pair
        law, _, _ = clos
        stage += ((*p, len(names(stage))), law)
    return stage


def audit(seal, folder):
    stop = read_at(seal, f"{folder}/stop.json")
    old = stop["seals"]["four_birth_receipt"]
    previous = read_at(old["commit"], old["path"], old["sha256"])
    require(stop["full_witness"] is not None and stop["new_draws"] == 0, "The submitted sealed stop lacks its recorded witness")
    order = branches(previous)
    issued = stop["scanned_roots"]
    target = stop["full_witness"]["root_rank"]
    require(target == len(issued), "The producer advanced to a later root beyond its recorded first witness")
    case = origin()
    targets = [f"{folder}/prefix-{i:03d}/{label}" for i in range(1, target + 1) for label in ("source.json", "stages.jsonl")]
    bodies = git_blobs(seal, targets)
    summary = []
    exact_total = Fraction()
    for i, record in enumerate(issued, 1):
        separate, first, second = order[i - 1]
        header, rows = json.loads(next(bodies)), (json.loads(line) for line in next(bodies).splitlines())
        stage = subtree(case, first, second)
        payers = sorted(native_pairs(stage))
        equal((record["rank"], record["candidate_shortest_prefix"], header["prepared_prefix_key"],
               header["base_stage_sha256"], header["fresh_payers"]), (i, separate, separate, digest(stage), payers),
              "every earlier physical predecessor, planned payer order and identity")
        observed = physical = fully = earlier = qualified = eligible_old_spellings = 0
        total = Fraction()
        for row in rows:
            intro = row["introduction"]
            require(observed < len(payers), "A journal has more raw introductions than possible payer spellings")
            expected = row["ordinal"] == observed + 1
            equal(intro["offer"]["held_pair"], payers[observed], "the ordinal's independently indexed raw payer")
            require(expected and row["introduction"]["offer"]["drawn"] is False and intro["offer"]["raw_draw"] is None,
                    "A deterministic branch changed raw provenance or recreated a payer ordinal")
            observed += 1
            physical += intro["physical_legal"]
            fully += intro["all_paid"]
            menu = row["next_use_menu"]
            if i != target:
                require(row["witness"] is None, "An earlier immutable receipt contains a marked stop")
            if menu is None:
                require(not intro["all_paid"], "A fully paid earlier predecessor lacks its menu record")
            else:
                require(intro["all_paid"], "A required comparison refuses before its recorded analysis")
                k = tuple(intro["offer"]["knot"])
                nxt = stage + (k,)
                p, n = len(native_pairs(nxt)), len(names(nxt))
                valid_spelling_count = p * (n - 2) - 3 * len(nxt)
                choices = {(tuple(q["knot"]), tuple(q["payer"]), q["third"]) for q in menu["qualified"]}
                equal((menu["pre_stage_sha256"], menu["old_payable_aliases"], menu["exact_raw_mass"]),
                      (digest(nxt), valid_spelling_count, exact_fraction(Fraction(9 * len(choices), 10 * p * n))),
                      "every already-issued predecessor, declared exposure length and raw normalization")
                require(len(choices) == len(menu["qualified"]), "A menu lists an accepted raw spelling more than once")
                if observed != stop["full_witness"]["fresh_intro_rank"] or i != target:
                    require(not choices, "The earlier issued menu lists a qualification before the recorded stop")
                else:
                    require(row["witness"] is not None and choices, "The last scanned ordinal lacks the marked witness")
                eligible_old_spellings += valid_spelling_count
                qualified += len(choices)
            total += Fraction(*row["qualified_menu_raw_mass"])
        equal((observed, physical, fully, qualified, eligible_old_spellings),
              (record["offered_fresh_payers"], record["physical_fresh_payers"], record["fully_paid_fresh_payers"],
               record["paid_qualified_closings_in_reached_menus"], record["old_spelling_aliases_in_reached_paid_menus"]),
              "recorded journal lengths, eligibility and exposures at each licensed earlier root")
        equal(observed == len(payers), record["complete"], "exact ordered completeness")
        require(observed == len(payers) if i != target else observed == stop["full_witness"]["fresh_intro_rank"],
                "The sealed earlier root is partial or the terminal root overruns its witness")
        summary.append({"root": i, "reached_fresh_payers": observed, "possible_fresh_payers": len(payers),
                        "physical_fresh": physical, "all_paid_fresh": fully, "reached_old_name_spelling_exposures": eligible_old_spellings,
                        "issued_qualified_spelling_count": qualified})
        exact_total += total
    equal(exact_fraction(exact_total), stop["qualified_raw_mass_in_reached_menus"], "the declared qualifying menu mass over the ordered journals")
    return {"seal": seal, "new_random_draws": 0, "scored_independently_in_this_file": "journal coverage and raw denominators",
            "not_recomputed": "scientific gate/SAT outcomes of earlier menus", "roots": summary,
            "earlier_complete_roots": target - 1, "recorded_stop": stop["full_witness"]}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seal", required=True)
    p.add_argument("--folder", required=True)
    a = p.parse_args()
    result = audit(a.seal, a.folder)
    print(output("journal_referee.json", result))
    print(len(result["roots"]), sum(r["reached_fresh_payers"] for r in result["roots"]),
          sum(r["all_paid_fresh"] for r in result["roots"]))
