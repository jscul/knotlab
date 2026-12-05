"""Replay the historical physical genealogy through the current stopping offer."""

from collections import Counter
from itertools import combinations
from random import Random

from pysat.solvers import Minisat22

from physical import J, clauses, held, require, read_at
from private_control import append_check, whole_stage


FREE_23 = "8e7b0dc56a014e5ccb82543681983cabec91cb13"
HISTORY = ("artifacts/REPEAT-FREE-USE-20261204-001/"
           "REPEAT-FREE-USE-20261204-001-E001_independent_history/growth/history.json")


def restore_actual_genealogy(base, through_24, new, last_pair):
    data = read_at(FREE_23, HISTORY)
    inherited = tuple(tuple(k) for k in data["births"])
    require(tuple(tuple(k) for k in data["base"]) == base and inherited == through_24[:-1],
            "The archived free history is not the literal antecedent")
    raw = read_at(FREE_23, data["raw_trace"]["file"], data["raw_trace"]["sha256"])
    rejected = read_at(FREE_23, data["refusals"]["file"], data["refusals"]["sha256"])
    refusal = {r["raw_draw"]: r for r in rejected["records"]}
    initial = whole_stage(base)
    require(initial["passes"], "The inherited starting gate fails")
    running = base
    held_pairs = {pair for knot in base for pair in combinations(knot, 2)}
    rng = Random(data["seed"])
    actual = []
    observations = Counter()
    for draw, proposal in enumerate(raw["rows"], 1):
        width = 1 + max(map(max, running))
        pay = rng.choice(sorted(held_pairs))
        third = rng.randrange(width) if rng.random() < data["old_probability"] else width
        offer = tuple(sorted((*pay, third)))
        repeat = third in pay or offer in running
        reported = "repeat" if repeat else "accepted" if offer == inherited[len(actual)] else "rejected"
        require(proposal[:6] == [draw, len(actual) + 1, list(pay), third, list(offer), reported],
                "The historical RNG proposal diverges before the saved first 23 births")
        observations[reported] += 1
        if repeat:
            require(draw not in refusal, "A repeated law has an actual gate refusal")
        elif reported == "rejected":
            row = refusal[draw]
            target = row["missing_triple"]
            value = row["missing_word"]
            conditions = held(target, value)
            require(row["offer"] == list(offer) and row["next_birth"] == len(actual) + 1
                    and (tuple(target) not in running + (offer,) or value not in ("000", "111")),
                    "The recorded refusal does not concern a required word at its actual prefix")
            with Minisat22(bootstrap_with=clauses(running)) as before, Minisat22(bootstrap_with=clauses(running + (offer,))) as after:
                require(before.solve(assumptions=conditions) and not after.solve(assumptions=conditions),
                        "An earlier refused proposal does not remove its recorded gate word")
        else:
            verdict = append_check(running, offer, pay, third == width, "actual", "free_draw")
            require(verdict["passes"] and draw not in refusal, "A historical funded birth fails its complete unpinned gate")
            actual.append({"birth": len(actual) + 1, "raw_draw": draw, **verdict})
            running += (offer,)
            held_pairs.update(combinations(offer, 2))
    require(len(actual) == 23 and observations["rejected"] == len(refusal), "The inherited seeded chronology is incomplete")
    for birth, law, pair in ((24, through_24[-1], (5, 22)), (25, J, (5, 30)), (26, new, tuple(last_pair))):
        independent = append_check(running, law, pair, False, "actual", "selected_old_name_offer")
        require(independent["passes"], "A selected ancestor does not independently pass its exact actual gate")
        actual.append({"birth": birth, **independent})
        running += (law,)
    return {"older_free_history_seal": FREE_23, "older_raw_draw_counts": dict(observations),
            "checked_initial_gate": initial, "actual_births": actual}
