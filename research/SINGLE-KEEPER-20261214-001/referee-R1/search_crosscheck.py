"""Check legality and the final partition independently for every closed withholding."""

import argparse
from collections import Counter
from hashlib import sha256
import json
from resource import RUSAGE_SELF, getrusage
from time import perf_counter

from search_least import HERE, LOSS_BIRTH, closed_sets, physical_inputs, rt, save


def check(candidates, inside, tape, pairs, expected, dry=False):
    """Replays that share earlier decisions share their unchanged payment prefix."""
    total_steps = 0
    outcomes = Counter()
    checked = set()
    cuts = inside + [LOSS_BIRTH + 1]

    def advance(state, left, right):
        nonlocal total_steps
        total_steps += right - left
        if not dry:
            for t in range(left, right):
                x, y, *names = tape[t]
                state.step(x, y, names)

    def visit(state, index, applies, left):
        t = cuts[index]
        if t > LOSS_BIRTH:
            assert len(applies) == 1
            advance(state, left, LOSS_BIRTH)
            if not dry:
                before = tuple(state.can_meet(*p) for p in pairs)
            advance(state, LOSS_BIRTH, t)
            if not dry:
                mask, = applies
                after = tuple(state.can_meet(*p) for p in pairs)
                assert after == expected.get(mask, (False,) * len(pairs)), (mask, after)
                assert all(before), (mask, before)
                checked.add(mask)
                outcomes[str(after)] += 1
            return
        advance(state, left, t)
        keep, drop = [], []
        for mask in applies:
            (drop if mask & (1 << index) else keep).append(mask)
        if drop:
            fork = state.copy() if keep and not dry else state
            visit(fork, index + 1, drop, t + 1)
        if keep:
            advance(state, t, t + 1)
            visit(state, index + 1, keep, t + 1)

    visit(None if dry else rt.State.seed(), 0, candidates, 1)
    assert dry or len(checked) == len(candidates)
    return {"state_steps": total_steps, "all_retained_payments_legal": True if not dry else None,
            "outcomes_after": dict(outcomes), "three_meetings_before_every_division": True if not dry else None,
            "outcomes_compared_to_incidence": len(checked)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", type=int)
    args = parser.parse_args()
    start = perf_counter()
    data = json.loads((HERE / "search_tape.json").read_bytes())
    raw = (HERE / "search_all.json").read_bytes()
    census = json.loads(raw)
    tape, inside, parents = physical_inputs(data)
    pairs = data["losses"]
    positions = {t: i for i,t in enumerate(inside)}

    def mask(rows):
        return sum(1 << positions[t] for t in rows)

    all_masks = sorted(mask(s) for s in closed_sets(inside, parents, len(inside)))
    assert len(all_masks) == census["sets_tested"]
    assert not census["any_restoration_but_illegal"]
    expected = {mask(r["omitted"]): tuple(r["literal_incidence_after"]) for r in census["legal_restorations"]}
    candidates = all_masks
    if args.pilot:
        candidates = [all_masks[i * len(all_masks) // args.pilot] for i in range(args.pilot)]
    dry = check(all_masks, inside, tape, pairs, expected, dry=True)
    before_steps = perf_counter()
    result = check(candidates, inside, tape, pairs, expected)
    step_seconds = perf_counter() - before_steps
    result.update({"pilot": args.pilot, "full_expected_state_steps": dry["state_steps"],
                   "replay_seconds": step_seconds,
                   "full_estimated_replay_seconds_at_this_rate": step_seconds * dry["state_steps"] / result["state_steps"],
                   "total_seconds": perf_counter() - start, "peak_rss_kib": getrusage(RUSAGE_SELF).ru_maxrss,
                   "search_all_sha256": sha256(raw).hexdigest()})
    print(json.dumps(result), flush=True)
    save(HERE / ("search_crosscheck_pilot.json" if args.pilot else "search_crosscheck.json"), result)


if __name__ == "__main__":
    main()
