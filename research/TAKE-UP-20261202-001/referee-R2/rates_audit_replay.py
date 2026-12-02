"""Replay selected weighting seeds from one knot with independently checked projections."""

import argparse
import json
import random
from collections import Counter
from functools import lru_cache
from itertools import combinations
from pathlib import Path
from time import perf_counter

import numpy as np
from pysat.solvers import Solver


OUT = Path(__file__).resolve().parents[1] / "out"
BASELINE = OUT.parents[1] / "PAIR-TOWER-20261202-001" / "out"
RUN_DIR = {"take-all": "run_rates_take", "take-born": "run_rates_take_born", "take1-all": "run_rates_take1_all"}


def constraints(knots):
    for knot in knots:
        literals = [x + 1 for x in knot]
        yield literals
        yield [-x for x in literals]


@lru_cache(maxsize=None)
def indices(size, arity):
    return np.array(list(combinations(range(size), arity)), dtype=np.int16)


def uncovered(configs, word, masks):
    """A witnessed projection is decided immediately. Use both words in each complement pair."""
    support = masks[word[0]][configs[:, 0]].copy()
    inverse = masks[1 - word[0]][configs[:, 0]].copy()
    for i, bit in enumerate(word[1:], 1):
        support &= masks[bit][configs[:, i]]
        inverse &= masks[1 - bit][configs[:, i]]
    return configs[(support | inverse) == 0]


def witness_masks(solver, size):
    chooser = random.Random(58273 + size)
    masks = [0] * size
    for i in range(64):
        preference = chooser.getrandbits(size)
        solver.set_phases([x + 1 if preference >> x & 1 else -(x + 1) for x in range(size)])
        assert solver.solve()
        for value in solver.get_model():
            if value > 0:
                masks[value - 1] |= 1 << i
    true = np.array(masks, dtype=np.uint64)
    return ~true, true


def permits(solver, distinctions, word):
    return solver.solve(assumptions=[int(x) + 1 if bit else -(int(x) + 1) for x, bit in zip(distinctions, word)])


def projection(size, knots):
    """Exact gate inputs. Global bit exchange gives two pair words and four triple words to check."""
    with Solver(bootstrap_with=list(constraints(knots))) as solver:
        if not solver.solve():
            return "no state", ()
        masks = witness_masks(solver, size)
        for word in ((0, 0), (0, 1)):
            for p in uncovered(indices(size, 2), word, masks):
                if not permits(solver, p, word):
                    return "frozen or tie", ()
        # With all pairs free, a held triple cannot lose any further word.
        # Checking the unequal words first lets an incompatible bond settle the proposal immediately.
        for word in ((0, 0, 1), (0, 1, 0), (0, 1, 1)):
            for t in uncovered(indices(size, 3), word, masks):
                if not permits(solver, t, word):
                    return "bond of another shape", ()
        implied = []
        for t in uncovered(indices(size, 3), (0, 0, 0), masks):
            triple = tuple(int(x) for x in t)
            if triple not in knots and not permits(solver, t, (0, 0, 0)):
                implied.append(triple)
        return "", tuple(implied)


@lru_cache(maxsize=3)
def truth_columns(size):
    """One bit per assignment, with bit i indexing assignment i."""
    all_states = (1 << (1 << size)) - 1
    masks = []
    for x in range(size):
        stride = 1 << x
        masks.append((all_states // ((1 << stride) + 1)) << stride)
    return all_states, masks


def allowed_words(size, knots):
    states, values = truth_columns(size)
    for a, b, c in knots:
        x, y, z = values[a], values[b], values[c]
        states &= (x | y | z) & ~(x & y & z)
    return states


def lay_check(born, held, implied, size, checks):
    checks["uptake events"] += 1
    checks["laws taken up"] += len(implied)
    with Solver(bootstrap_with=list(constraints(born))) as solver:
        checks["implied by born knots"] += sum(not permits(solver, t, (0, 0, 0)) for t in implied)
    if size <= 20:
        checks["brute-force checked"] += 1
        checks["states unchanged (brute force)"] += allowed_words(size, held) == allowed_words(size, held | set(implied))


def replay(bias, run, arm):
    rng = random.Random(20261202 + 1000 * int(10 * bias) + run)
    rule, offering = arm.split("-")
    born = [(0, 1, 2)]
    stage = born.copy()
    held = set(stage)
    pairs = set(combinations(stage[0], 2))
    size = 3
    rejected = 0
    proposals = Counter()
    verdicts = Counter()
    checks = Counter()
    births_by_laid = Counter()
    cache = {}
    histories = []
    prefix_sizes = []
    while len(born) < 49 and rejected < 400:
        rejected += 1
        proposals["all attempts"] += 1
        x, y = rng.choice(sorted(pairs))
        old = rng.random() < bias
        z = rng.randrange(size) if old and size > 3 else size
        next_size = max(size, z + 1)
        candidate = tuple(sorted((x, y, z)))
        if len({x, y, z}) != 3:
            proposals["repeated distinction"] += 1
            continue
        if candidate in held:
            proposals["already held"] += 1
            continue
        if candidate not in cache:
            proposals["distinct evaluated proposals within stages"] += 1
            cache[candidate] = projection(next_size, held | {candidate})
        failure, implied = cache[candidate]
        verdict = failure
        if not verdict and implied and rule == "refuse":
            verdict = "implied relation unheld"
        if not verdict and len(implied) > 1 and rule == "take1":
            verdict = "two or more implied relations"
        if verdict:
            verdicts[verdict] += 1
            continue
        verdicts["kept, implied knots laid" if implied else "kept"] += 1
        born.append(candidate)
        stage.extend((candidate, *implied))
        held.add(candidate)
        if implied:
            lay_check(born, held, implied, next_size, checks)
            histories.append({
                "birth": len(born), "proposal": proposals["all attempts"], "knot": candidate,
                "implied knots": implied, "distinctions": next_size,
            })
        held.update(implied)
        births_by_laid[str(len(implied))] += 1
        offers = (candidate, *implied) if offering == "all" else (candidate,)
        for knot in offers:
            pairs.update(combinations(knot, 2))
        cache.clear()
        size = next_size
        prefix_sizes.append(size)
        rejected = 0
    return {
        "arm": arm, "b": bias, "run": run, "births": len(born), "knots": len(stage),
        "stalled": rejected == 400, "gate verdicts": dict(verdicts), "proposal totals": dict(proposals),
        "births laying k implied knots": dict(births_by_laid), "implied-knot checks": dict(checks),
        "final stage": stage, "final born": born, "laying events": histories,
        "first implied knot at birth": histories[0]["birth"] if histories else None,
        "accepted prefix distinction counts": prefix_sizes,
    }


def archive(arm):
    if arm == "refuse-all":
        return {(r["b"], r["run"]): r for path in BASELINE.glob("rates_b*_*.json") for r in json.loads(path.read_text())}
    path = OUT / RUN_DIR[arm] / "results.jsonl"
    return {(r["b"], r["run"]): r for line in path.read_text().splitlines() if (d := json.loads(line))["status"] == "ok"
            for r in [d["result"]]}


def compare(replayed, observed):
    if observed is None:
        return {"archived checkpoint record": False}
    actual_stage = [list(t) for t in replayed["final stage"]]
    actual_born = [list(t) for t in replayed["final born"]]
    checks = {"ordered stage": actual_stage == observed["final stage"], "stalled": replayed["stalled"] == observed["stalled"]}
    for field in ("births", "knots", "gate verdicts", "births laying k implied knots", "implied-knot checks",
                  "first implied knot at birth"):
        if field in observed:
            checks[field] = replayed[field] == observed[field]
    if "final born" in observed:
        checks["ordered born knots"] = actual_born == observed["final born"]
    return checks


def growth_only_checks(row, other):
    if not other or row["arm"] not in {"take-all", "take1-all"}:
        return {}
    arm = "take" if row["arm"] == "take-all" else "take1"
    checks = {
        "stalled": row["stalled"] == other[f"{arm} stalled"],
        "implied knots": row["knots"] - row["births"] == other[f"{arm} laid"],
    }
    if arm == "take":
        checks["most implied knots"] = max(map(int, row["births laying k implied knots"]), default=0) == other["take most at one birth"]
    else:
        checks["births"] = row["births"] == other["take1 births"]
        checks["gate verdicts"] = row["gate verdicts"] == other["take1 verdicts"]
    return checks


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", action="append", required=True, help="closing bias, run index, arm")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    companion = {(r["b"], r["run"]): r for r in json.loads((OUT / "take1_vs_take.json").read_text())}
    results = []
    for config in args.case:
        b, number, arm = config.split(",")
        key = float(b), int(number)
        start = perf_counter()
        row = replay(*key, arm)
        row["seconds"] = round(perf_counter() - start, 3)
        row["archived comparison"] = compare(row, archive(arm).get(key))
        row["growth-only comparison"] = growth_only_checks(row, companion.get(key))
        results.append(row)
        print(config, row["seconds"], len(row["laying events"]), row["archived comparison"], row["growth-only comparison"], flush=True)
        args.output.write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    main()
