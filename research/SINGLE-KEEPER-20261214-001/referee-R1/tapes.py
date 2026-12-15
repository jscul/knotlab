"""Recover the actual first-name draws, physical names and sampled losses."""
import argparse
import json
from pathlib import Path
import sys
from time import perf_counter

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parents[1] / "UNAIDED-CONTROL-20261214-001" / "referee-R1"
sys.path.insert(0, str(PRIOR))
import replay_tapes as prior

CASES = {80: (839, 188), 81: (1300, 148)}

def run(seed, stop):
    started = perf_counter()
    tape, losses, _, _, _, inside, narrow, candidates = prior.regrow("first", seed, stop)
    recorded, source, digest = prior.read_record("first", seed, stop)
    assert [(b, p) for b, pairs in losses.items() for p in pairs] == [
        (row["t"], tuple(row["pair"])) for row in recorded
    ]
    birth, closure = CASES[seed]
    if stop == birth:
        selected = [row for row in recorded if row["t"] == birth]
        assert closure in candidates
        assert all(row["k"] == 1 and [k["closure"] for k in row["keepers"]
                   if k["outcome"] == "keeper" and k["dropped_users"] == 0] == [closure] for row in selected)
    return {"seed": seed, "birth": stop, "closure": closure, "inside": inside[closure],
            "narrowed_at": narrow.get(closure), "losses": losses.get(stop, []),
            "prefix_loss_draws": len(recorded), "census_sha256": digest,
            "census_file": source.name, "pairs": [r[:2] for r in tape[1:]],
            "seconds": perf_counter() - started}

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("seed", type=int, choices=CASES)
    parser.add_argument("--pilot", type=int)
    args = parser.parse_args()
    data = run(args.seed, args.pilot or CASES[args.seed][0])
    if not args.pilot:
        path = HERE / f"tape_{args.seed}.json"
        if path.exists():
            saved = json.loads(path.read_bytes())
            observed = json.loads(json.dumps(data))
            assert {k:v for k,v in saved.items() if k != "seconds"} == {
                k:v for k,v in observed.items() if k != "seconds"}
        else:
            path.write_text(json.dumps(data) + "\n")
    print({key: value for key, value in data.items() if key != "pairs"})
