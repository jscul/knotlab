"""Checks of the gate and proposal stream, independent of the scientific histories."""

from collections import Counter
from functools import cache
from itertools import combinations, product
import json
from pathlib import Path
import random
import resource
import sys
from unittest.mock import patch

import numpy as np

import growth
from starts import starts


@cache
def words(n, names):
    """Bit masks of every full assignment realizing each ordinary pinned word."""
    masks = [0] * (1 << len(names))
    for assignment in range(1 << n):
        word = sum(((assignment >> x) & 1) << j for j, x in enumerate(names))
        masks[word] |= 1 << assignment
    return tuple(masks)


def direct(knots):
    held = sorted({x for t in knots for x in t})
    n = max(held) + 1
    allowed = (1 << (1 << n)) - 1
    for t in knots:
        ruled = words(n, t)
        allowed &= ~(ruled[0] | ruled[7])
    if not allowed:
        return False
    for pair in combinations(held, 2):
        if not all(allowed & mask for mask in words(n, pair)):
            return False
    for t in combinations(held, 3):
        if t not in knots and not all(allowed & mask for mask in words(n, t)):
            return False
    return True


def small_stages():
    triples = list(combinations(range(5), 3))
    result = Counter()
    for subset in range(1, 1 << len(triples)):
        stage = [t for i, t in enumerate(triples) if subset & (1 << i)]
        wanted = direct(stage)
        assert growth.faithful(stage) == wanted, stage
        result["whole_stages"] += 1
        if not wanted or {x for t in stage for x in t} != set(range(5)):
            continue
        held = growth.Held(stage)
        offers = [t for t in triples if t not in stage]
        offers += [(a, b, 5) for a, b in combinations(range(5), 2)]
        offers += [(a, 5, 6) for a in range(5)]
        for t in offers:
            held.add(t)
            refused = held.bad_fan([t])
            ok = direct(stage + [t])
            assert not refused or not ok, (stage, t, "false fan refusal")
            if t[-1] >= 5:
                assert ok == (not refused), (stage, t, "fresh shortcut")
            held.undo(5)
            result["offer_controls"] += 1
            result["fresh_controls"] += int(t[-1] >= 5)
            result["fan_refusals"] += int(refused)
    return dict(result)


def batch_controls():
    # All eight group-crossing triples form a faithful stage. Seven already
    # force the eighth. Six remaining laws can pass before the two arrive.
    complete = list(product((0, 1), (2, 3), (4, 5)))
    repair = [(0, 2, 4), (0, 2, 5)]
    six = [t for t in complete if t not in repair]
    assert direct(six) and not direct(six + repair[:1]) and direct(six + repair)
    with patch.object(growth.Held, "draw", side_effect=repair):
        births, result = growth.generate(six, "pair", 2, .7, 12, 2)
    assert births == repair and result["failed_intermediate_prefixes"] == [1]

    base = [(0, 1, 2), (0, 1, 3)]
    refused = [(0, 2, 4), (2, 3, 5)]
    kept = [(0, 2, 4), (0, 4, 5)]
    assert direct(base + refused[:1]) and not direct(base + refused) and direct(base + kept)
    with patch.object(growth.Held, "draw", side_effect=refused + kept):
        births, result = growth.generate(base, "one", 2, .7, 12, 2, witness_count=16)
    assert result["batch_attempts"] == 2 and result["rejected_batches"] == 1
    assert births == kept and result["failed_intermediate_prefixes"] == []
    assert len(result["terminal_states"]) == 16
    for row in result["terminal_states"]:
        assert all(len({(row >> x) & 1 for x in t}) == 2 for t in base + kept)
    return {"jointly_accepted_with_failed_first_prefix": True,
            "rejected_batch_restored_all_names_and_laws": True}


def sparse_witness_control():
    """Force multiple native-reader windows and exact SAT witness additions."""
    # The six disjoint laws allow every word on any two members of each law.
    disjoint = [(i, i + 1, i + 2) for i in range(0, 18, 3)]
    lone = np.asarray([[0, 0, 1] * 6], dtype=np.uint8)
    with patch.object(growth, "WINDOW", 1):
        counts = Counter()
        ok, states = growth.ModelBank(30, lone, len(disjoint)).check(disjoint, 18, counts)
        assert ok and counts["sat_calls"] > 4
        assert all(np.all(np.ptp(states[:, t], axis=1) == 1) for t in disjoint)
        # Add a three-law obstruction on the final names after smaller
        # projections have been certified in earlier windows.
        bad = [*disjoint, (15, 16, 18), (17, 18, 19)]
        lone_bad = np.pad(lone, ((0, 0), (0, 2)))
        lone_bad[0, 18] = 1
        bad_ok, _ = growth.ModelBank(30, lone_bad, len(bad)).check(bad, 20, Counter())
        assert not bad_ok
    return {"accepted_disjoint_laws": True, "late_obstruction_refused": True,
            "singleton_window_sat_queries_for_accepted_stage": counts["sat_calls"]}


def registered_replay():
    root = Path(__file__).resolve().parents[3]
    sys.path.insert(0, str(root / "research/TOWER-AMONG-20261203-001"))
    import among

    result = Counter()
    for base in starts().values():
        for weight, cadence in product(("one", "pair"), (1, 2)):
            independent = random.Random(805812)
            stage = list(base)
            failed = []

            def compare(batch, ok, reason):
                trial = list(stage)
                n = max(max(t) for t in trial) + 1
                proposed = []
                while len(proposed) < len(batch):
                    p = among.propose(trial, .7, weight, independent, n)
                    if p is None or p[0] in trial:
                        continue
                    proposed.append(p[0])
                    trial.append(p[0])
                    n += p[1]
                assert tuple(proposed) == batch
                assert ok == among.faithful(trial, registered=True), (batch, reason)
                if ok:
                    if len(batch) == 2 and not among.faithful(stage + [proposed[0]], registered=True):
                        failed.append(len(stage) - len(base) + 1)
                    stage.extend(proposed)
                result["registered_batch_verdicts"] += 1
                result["registered_refusals"] += int(not ok)

            born, diagnostics = growth.generate(base, weight, cadence, .7, 805812, 4,
                                                 trace=compare, witness_count=16)
            assert born == stage[len(base):]
            assert failed == diagnostics["failed_intermediate_prefixes"]
            for model in diagnostics["terminal_states"]:
                assert all(len({(model >> x) & 1 for x in t}) == 2 for t in stage)
            result["replayed_streams"] += 1
    return dict(result)


def scaling():
    """One disposable seed per cell. No reading or outcome scan runs here."""
    result = []
    for name, base in starts().items():
        for weight, horizon in (("pair", 120), ("pair", 240), ("pair", 600), ("one", 240)):
            for b, cadence in product((.6, .9), (1, 2)):
                _, stats = growth.generate(base, weight, cadence, b, 905886, horizon)
                result.append(dict(start=name, weighting=weight, cadence=cadence, b=b,
                                   horizon=horizon, **{k: stats[k] for k in
                                   ("seconds", "batch_attempts", "word_scans", "sat_calls", "final_names")}))
    return {"purpose": "non-evidence gate timing; no readings inspected",
            "seed": 905886, "peak_process_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            "cells": result}


if __name__ == "__main__":
    report = {"small": small_stages(), "batches": batch_controls(), "sparse": sparse_witness_control(),
              "real_starts": registered_replay()}
    if "--timing" in sys.argv:
        report["timing"] = scaling()
    print(json.dumps(report, indent=2))
