"""Check the birth-46 fork and two closed histories with the new scoring rules."""

from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = HERE.parent.name
CODE = ROOT / "experiments" / TICKET / f"{TICKET}-E001_free"


def load(name):
    spec = spec_from_file_location(f"b385_archived_{name}", CODE / f"{name}.py")
    result = module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


reading, physical = load("reading"), load("physical")
record = reading.source.request.recorded


def summarized(loss):
    return {"birth": loss["birth"], "knot": loss["knot"], "payer": loss["payer"], "holder": loss["holder"],
            "slot": loss["slot"], "axes": loss["axes"], "words": loss["words"], "gates": loss["gates"],
            "primary": loss["primary"], "signed": {word: {"intact_siblings": row["intact_siblings"]["signed_counts"],
                                                             "fixed_input_counts": row["restored_works_intact"]["counts"],
                                                             "literal_modes": row["literal_modes"]}
                                                        for word, row in loss["signed"].items()}}


def closed_after46():
    fixed = physical.fixed()
    reader = reading.start(fixed["base"], fixed["births"], fixed["events"])
    data, ref = record(reading.CLOSURE, f"{reading.ARCHIVE}/N.json")
    stage = fixed["stage"]
    for event in data["accepted_events"][46 - 24:77 - 24]:
        age, law = event["absolute_birth"], tuple(event["knot"])
        stage += (law,)
        reading.require(reader.observe(age, law, stage, offer=event) is None,
                        "A closed birth-46 calibration exceeded its cycle or crossed the fork obstruction")
    receipt = reader.receipts()
    losses = [summarized(row) for row in receipt["losses"]]
    reading.require(len(losses) == 3 and [row["slot"] for row in losses] == [0, 1, 3]
                    and all(row["birth"] == 77 and row["holder"] == 44 and row["gates"]["primary_paid"] for row in losses)
                    and receipt["tally"]["paid_births"] == receipt["tally"]["physical_births"] == 31
                    and not receipt["fork"]["any_primary_overlap"], "The archived sequence of half cases changed")
    local, old = losses[2], losses[0]
    reading.require(local["gates"]["immediate_only_R"] and not local["gates"]["all_intact_siblings"]
                    and all(item["fixed_input_counts"]["same_original_and_h_forces_g_flip"] == 13 for item in local["signed"].values())
                    and not local["gates"]["older_both_only_Q"] and old["gates"]["older_both_only_Q"]
                    and old["gates"]["all_intact_siblings"] and not old["gates"]["immediate_only_R"],
                    "The known local and old causal routes no longer separate by slot")
    return {"reference": ref, "last_birth": receipt["end"], "tally": receipt["tally"], "losses": losses}


def closed_before114():
    ticket = "FREE-TWO-GENERATION-20261205-001"
    seal = "893320812319eeeca43a27f781730c11c1330d80"
    source, source_ref = record(seal, f"research/{ticket}/source/group-6-b99.json.gz")
    branch, branch_ref = record(seal, f"artifacts/{ticket}/{ticket}-E001_free/physical/group-1.json")
    def labels(name):
        return "bare_K" if name == "omit_51" else name

    init = {labels(name): dict(zip(("roster", "shifts", "private_bits"), row, strict=True))
            for name, row in source["phases"]["after"]["layout"].items()}
    cuts = {labels(name): tuple(cut) for name, cut in source["cuts"].items()}
    reader = reading.Reader({"birth": 99, "stage": source["stage"], "configuration": source["source"], "paid": init,
                             "cuts": cuts, "primary_paid": reading.PRIMARY})
    stage = tuple(map(tuple, source["stage"]))
    passes = []
    for event in branch["new_accepted_events"]:
        birth, knot = event["absolute_birth"], tuple(event["knot"])
        stage += (knot,)
        if chosen := reader.observe(birth, knot, stage, offer={**event, "birth": birth}):
            passes.append(chosen)
            # The old tape was already sampled to 114. Continue only this closed fixture.
            reader.decision = None
    result = reader.receipts()
    reading.require(result["end"] == 114 and result["fork"]["any_primary_overlap"]
                    and [p["birth"] for p in passes][:1] == [107] and not any(result["first_failures"].values()),
                    "The adopted criteria do not reproduce their positive historical calibration")
    return {"references": (source_ref, branch_ref), "last_birth": result["end"], "complete_decisions": passes,
            "readings_at_107_or_114": [summarized(row) for row in result["losses"] if row["birth"] in (107, 114)]}


if __name__ == "__main__":
    started = perf_counter()
    fork, after46, before114 = reading.fork_certificate(), closed_after46(), closed_before114()
    (HERE / "fork.json").write_text(json.dumps(fork, indent=2) + "\n")
    result = {"archived_only": True, "new_draws": 0, "all_fork_intersections_empty": not fork["overlap"]["any_primary_overlap"],
              "closed_after46": after46, "closed_through114": before114, "seconds": round(perf_counter() - started, 3)}
    (HERE / "calibration.json").write_text(json.dumps(result, indent=2) + "\n")
    print("Closed after 46 through",after46["last_birth"], "distinct half cases", len(after46["losses"]))
    print("Separate positive fixture reaches", before114["last_birth"], "first primary", before114["complete_decisions"][0]["birth"])
    print("Seconds",result["seconds"])
