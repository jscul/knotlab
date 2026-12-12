"""Replay exact menu updates and finite parity proof transport."""

import argparse
from itertools import product
import json
from pathlib import Path
from subprocess import run
import sys
from time import monotonic

from menus import A, LAM, WEIGHTS, tapes
from transfer import run_transfer


def canonical_seed():
    names = [f"v{i}" for i in range(1, 9)]
    accepted = set()
    forbidden = []
    for word in product((0, 1), repeat=8):
        if sum(word) in WEIGHTS:
            accepted.add("".join(map(str, word)))
        else:
            forbidden.append(" ".join(("~" if b else "") + n for b, n in zip(word, names)))
    args = [sys.executable, "-B", "-m", "knotlab", "check", "--cnf", "; ".join(forbidden),
            "--loops", *names[:-1], "--contact", names[-1], "--json"]
    answer = json.loads(run(args, capture_output=True, text=True, check=True).stdout)
    assert set(answer["allowed"]) == accepted
    assert all(answer[k] for k in ("binding", "loss_on_erasure", "coexistence"))
    return {"allowed_words": len(accepted), "K1_K2_K3": [True, True, True]}


def execute(pilot):
    start = monotonic()
    menus = tapes(pilot)
    menu_time = monotonic() - start
    transfer = run_transfer(pilot)
    seed = canonical_seed()
    lines = Path("/proc/self/status").read_text().splitlines()
    return {"lambda": str(LAM), "group_weights": {s: str(a) for s, a in A.items()},
            "menus": menus, "parity_transfer": transfer, "canonical_seed": seed,
            "seconds": round(monotonic() - start, 6), "menu_seconds": round(menu_time, 6),
            "peak_kib": int(next(row.split()[1] for row in lines if row.startswith("VmHWM:")))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    print(json.dumps(execute(parser.parse_args().pilot), separators=(",", ":")))


if __name__ == "__main__":
    main()
