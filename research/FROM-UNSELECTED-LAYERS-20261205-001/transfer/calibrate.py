"""Calibrate the B381 transfer using only a sealed, previously opened B379 tape."""

import gzip
import json
from pathlib import Path
from subprocess import check_output
import sys
from time import monotonic


ROOT = Path(__file__).resolve().parents[3]
TICKET = "FROM-UNSELECTED-LAYERS-20261205-001"
CODE = ROOT / "experiments" / TICKET / f"{TICKET}-E001_free"
sys.path.insert(0, str(CODE))
import transfer


PRIOR = transfer.PRIOR
SEAL = "893320812319eeeca43a27f781730c11c1330d80"
SOURCE = f"research/{PRIOR}/source/group-6-b99.json.gz"
BRANCH = f"artifacts/{PRIOR}/{PRIOR}-E001_free"


def record(path):
    binary = check_output(["git", "show", f"{SEAL}:{path}"], cwd=ROOT)
    return json.loads(gzip.decompress(binary) if path.endswith(".gz") else binary)


def plain(value):
    return json.loads(json.dumps(value))


def first_trial(try_row):
    return {"rank": try_row["rank"], "anchors": try_row["anchors"],
            "sponsor_passes": [row["passes"] for row in try_row["writes"]],
            "fork_passes": {key: row["passes"] for key, row in try_row["forks"].items()}}


def main():
    start = monotonic()
    raw = ((0, 1, 2),)
    unmapped = transfer.Arm("omit_D", raw, (), ())
    projection = transfer.layout_proof(unmapped, raw + ((0, 1, 3),), raw)
    assert projection["unwritten_real_names"] == [3] and projection["full_projection_exact"]
    origin = record(SOURCE)
    source = origin["source"]
    local = transfer.prepare_local(origin["base"], origin["births"], source, origin["events"][-1])
    assert local["passes"] and local["selection"]["rank"] == 6 and local["selection"]["anchors"] == (4, 8)
    assert local["selection"]["null_knot"] == (11, 58, 59)
    assert len(local["attempts"]) == 6 and all(not row["forks"]["fresh_null"]["passes"] for row in local["attempts"][:-1])
    layout_keys = ("roster", "shifts", "private_bits")
    origin["paid_layouts"] = {label: dict(zip(layout_keys, layout, strict=True))
                              for label, layout in origin["phases"]["after"]["layout"].items()}
    assert all(plain(layout) == origin["paid_layouts"][label] for label, layout in local["layouts"].items())
    scorer = transfer.observer(origin)
    stage = transfer.exact.laws_of(origin["stage"])
    physical = record(f"{BRANCH}/physical/group-1.json")
    for law, event in zip(physical["births"], physical["new_accepted_events"], strict=True):
        stage += (tuple(law),)
        age = event["absolute_birth"]
        received = {key: value for key, value in event.items() if key != "absolute_birth"}
        stop = scorer.observe(age, law, stage, offer=received)
        assert bool(stop) == (age == 114)
    receipts = scorer.receipts()
    previous = record(f"{BRANCH}/readings/group-1.json.gz")
    assert plain(receipts["decision"]) == previous["decision"]
    assert receipts["tally"] == previous["tally"] and not any(receipts["first_paid_failures"].values())
    exact = ("birth", "axes", "words", "raw_local", "raw_ancestral", "both_paid", "primary", "first_failed")
    losses = [{key: row[key] for key in exact} for row in receipts["losses"]]
    assert plain(losses) == [{key: row[key] for key in exact} for row in previous["losses"]]
    winner = next(row for row in receipts["losses"] if row["primary"])
    assert winner["returning_original_inputs"] == previous["losses"][-1]["returning_original_inputs"]
    assert [cohort["cohort"] for cohort in winner["intact_originals"]] == [24, 24]
    assert winner["paid_check"]["paid_both"]
    retention = receipts["source_word_return"]
    assert [row["birth"] for row in retention["prefixes"]] == list(range(99, 115))
    assert retention["first_closed"] == {}
    return {"archive": SEAL, "archived_source": SOURCE, "archived_branch": f"{BRANCH}/physical/group-1.json",
            "source_pair": local["selection"], "source_trials": list(map(first_trial, local["attempts"])),
            "decision": receipts["decision"], "losses": losses, "tally": receipts["tally"],
            "paid_histories_at_winner": winner["reached_paid_controls"],
            "intact_originals_per_sign": [cohort["cohort"] for cohort in winner["intact_originals"]],
            "returning_originals": {label: {word: cohort["count"] for word, cohort in signs.items()}
                                    for label, signs in winner["returning_original_inputs"].items()},
            "first_source_word_closures": retention["first_closed"],
            "unwritten_declared_name_preserved": projection["unwritten_real_names"],
            "elapsed_seconds": round(monotonic() - start, 3), "fresh_draws": 0}


if __name__ == "__main__":
    print(json.dumps(main(), indent=2, sort_keys=True))
