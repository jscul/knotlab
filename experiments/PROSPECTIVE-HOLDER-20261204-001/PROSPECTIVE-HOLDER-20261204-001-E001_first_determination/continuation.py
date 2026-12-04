"""Follow the committed chosen prefix to its first free use, on the registered independent stream."""

import argparse
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT / "artifacts" / HERE.parent.name / HERE.name
SELECTED = OUT / "selection/selected.json"
GROWTH = ROOT / "experiments/REUSE-GROWN-20261203-001/REUSE-GROWN-20261203-001-E001_free_births/growth.py"
FOLLOWUP_SEED = 202612040700000
LIMIT = 600


def read_committed(path, revision):
    frozen = subprocess.check_output(["git", "show", f"{revision}:{path.relative_to(ROOT)}"], cwd=ROOT)
    if path.read_bytes() != frozen:
        raise ValueError(f"working copy differs from {revision} for {path}")
    return json.loads(frozen), sha256(frozen).hexdigest()


def load_growth():
    spec = importlib.util.spec_from_file_location("registered_free_growth", GROWTH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def follow(selection, seed=FOLLOWUP_SEED, limit=LIMIT):
    base, prefix = selection["base"], selection["births"]
    holder = selection["holder"]
    stage = base + prefix
    if len(prefix) != selection["determining_birth"] or holder not in {x for t in prefix for x in t}:
        raise ValueError("the selection must end at determination of an existing grown name")
    generate = load_growth().generate
    accepted = []

    class FirstUse(Exception):
        pass

    def observe(batch, ok, reason):
        if len(batch) != 1:
            raise AssertionError("the follow-up requires a read at each birth")
        if ok:
            accepted.append(batch[0])
            if holder in batch[0]:
                raise FirstUse

    try:
        births, counts = generate(stage, "pair", 1, 0.9, seed, limit, trace=observe)
    except FirstUse:
        # Replay only to the observed stopping event to recover the proposer's
        # raw-offer counters, including repeats that its callback omits.
        births, counts = generate(stage, "pair", 1, 0.9, seed, len(accepted))
    if list(births) != accepted or any(holder in law for law in accepted[:-1]):
        raise ValueError("continuation does not end at its first actual occurrence or cap")
    found = bool(accepted and holder in accepted[-1])
    if not found and len(accepted) != limit:
        raise ValueError("follow-up exhausted without accounting for every birth")
    counts.pop("seconds", None)
    return {
        "case": f"history-{selection['history_index']}",
        "base": base, "births": prefix + [list(t) for t in accepted], "holder": holder,
        "determined_at": len(prefix), "use": len(prefix) + len(accepted) if found else None,
        "using_knot": list(accepted[-1]) if found else None, "selection_seed": selection["seed"],
        "continuation_seed": seed, "continuation_horizon": limit,
        "observed_followup_births": len(accepted), "registered_counts": counts,
        "weighting": "held pair", "old_third_probability": 0.9, "read_every": 1,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("selection_commit")
    args = parser.parse_args()
    selection, digest = read_committed(SELECTED, args.selection_commit)
    result = follow(selection)
    result.update(selection_commit=args.selection_commit, selection_sha256=digest)
    path = OUT / "continuation/first_use.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    data = json.dumps(result, indent=2) + "\n"
    if path.exists() and path.read_text() != data:
        raise ValueError("existing first-use record disagrees with exact replay")
    path.write_text(data)
    print(json.dumps({k: result[k] for k in ("case", "holder", "determined_at", "use", "using_knot", "observed_followup_births")}))
    print("sha256", sha256(path.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
