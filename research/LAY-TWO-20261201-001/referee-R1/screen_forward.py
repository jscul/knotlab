"""Count earlier stage readings with enough ternary holdings even to test a given target."""
import argparse
from collections import Counter
from itertools import islice
import gzip
import json
from pathlib import Path
from time import monotonic

from target_data import target

HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
TARGETS = ("0000", "24", "27", "36")


def requirements(laws):
    counts = Counter(x for law in laws if len(law) == 3 for x in law)
    return [sum(len(law) == 3 for law in laws)] + [
        sum(h >= threshold for h in counts.values()) for threshold in range(1, 5)]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--pilot", action="store_true")
    args = p.parse_args()
    fixed = RESEARCH / "OUTSIDE-TAKE-20261201-001/referee-R1"
    branch = RESEARCH / "EVERY-TAKE-20261201-001/referee-R1"
    sources = [fixed / "stages.jsonl.gz"] + [branch / f"replay_stages_{name}.jsonl.gz"
               for name in ("other", "signs", "stored")]
    needs = {n: requirements(target(n)) for n in TARGETS}
    results = {}
    clock = monotonic()
    for path in sources:
        with gzip.open(path, "rt") as f:
            for line in (islice(f, 128) if args.pilot else f):
                row = json.loads(line)
                if path.parent == fixed:
                    counts = {"five forms / " + row["origin"]:1}
                else:
                    counts = Counter("branching / "+r[0] for r in row["refs"])
                have = requirements(row["stage"])
                for panel, weight in counts.items():
                    bucket = results.setdefault(panel, Counter())
                    bucket["readings"] += weight
                    for n, need in needs.items():
                        if all(a >= b for a,b in zip(have, need)):
                            bucket[n] += weight
    output = {"screen": ["ternary laws", "distinctions occurring in at least one ternary law",
        "at least two", "at least three", "at least four"],
        "named_16_law_representative": "0000 (all 16 share this holder profile)",
        "target_requirements": needs, "prior_stage_readings_passing_screen":
            {name:{k:counts[k] for k in ("readings", *TARGETS)} for name,counts in sorted(results.items())}}
    if not args.pilot:
        (HERE / "screen_forward.json").write_text(json.dumps(output,indent=2)+"\n")
    print(round(monotonic()-clock,3),"s", output["prior_stage_readings_passing_screen"])


if __name__ == "__main__":
    main()
