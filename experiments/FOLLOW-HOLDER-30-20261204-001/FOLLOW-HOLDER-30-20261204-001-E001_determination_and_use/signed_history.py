"""Trace each feasible (original input, holder sign) to its first lost birth."""

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys
from time import perf_counter

from pysat.solvers import Minisat22

FAMILY = Path(__file__).resolve().parent
ROOT = FAMILY.parents[2]
PREDECESSOR = "LOWER-AND-REPEAT-20261204-001"
PREVIOUS_FAMILY = Path(PREDECESSOR, PREDECESSOR + "-E001_two_tests", "replication")
sys.path.insert(0, str(ROOT / "experiments" / PREVIOUS_FAMILY))
from endpoint_census import words_with_blocking
from prospective import allows, clauses, literal, packed, pins

OLD = ROOT / "artifacts" / PREVIOUS_FAMILY / "followup.json"
OUT = ROOT / "artifacts" / FAMILY.parent.name / FAMILY.name
TERMINAL = OUT / "stream" / "terminal.json"
OUTPUT = OUT / "signed_history.json"
HOLDER = 30
ORIGINAL_MASK = (1 << 27) - 1
LABELS = ("absent", "fixed_0", "fixed_1", "open")


def trace_lifetimes(base, births, start):
    end = len(births)
    fixed_stage = base + births[:start]
    masks, signed_count, complete = words_with_blocking(fixed_stage, HOLDER)
    assert complete and signed_count == sum(m.bit_count() for m in masks.values())
    width = max(map(max, base + births)) + 1
    selectors = list(range(width + 1, width + 1 + end - start))
    lifetimes, witnesses = {}, []
    solve_count = 0
    with Minisat22(bootstrap_with=clauses(fixed_stage)) as sat:
        for index, knot in enumerate(births[start:]):
            enabled = selectors[index]
            for clause in clauses([knot]):
                sat.add_clause([-enabled, *clause])
            if index:
                sat.add_clause([-enabled, selectors[index - 1]])

        def feasible(word, sign, age):
            nonlocal solve_count
            count = age - start
            assumptions = pins(word) + [literal(HOLDER, sign)]
            if count:
                assumptions.append(selectors[count - 1])
            if count < len(selectors):
                assumptions.append(-selectors[count])
            solve_count += 1
            return sat.solve(assumptions=assumptions)

        for word, mask in sorted(masks.items()):
            for sign in (0, 1):
                if not mask & (1 << sign):
                    continue
                if feasible(word, sign, end):
                    lifetimes[word, sign] = None
                    continue
                lo, hi = start, end
                while hi - lo > 1:
                    mid = (lo + hi) // 2
                    if feasible(word, sign, mid):
                        lo = mid
                    else:
                        hi = mid
                assert feasible(word, sign, hi - 1)
                state = packed(sat, width)
                assert state & ORIGINAL_MASK == word and ((state >> HOLDER) & 1) == sign
                assert all(allows(state, k) for k in base + births[:hi - 1])
                assert not allows(state, births[hi - 1])
                assert not feasible(word, sign, hi)
                lifetimes[word, sign] = hi
                previous_width = 1 + max(map(max, base + births[:hi - 1]))
                witnesses.append([word, sign, hi, hex(state & ((1 << previous_width) - 1))])

    for (word, sign), age in lifetimes.items():
        assert lifetimes[ORIGINAL_MASK ^ word, 1 - sign] == age
    return masks, lifetimes, witnesses, solve_count


def summarize(base, births, start):
    masks, lifetimes, witnesses, checks = trace_lifetimes(base, births, start)
    active = masks.copy()
    losses = {}
    for (word, sign), age in lifetimes.items():
        if age is not None:
            losses.setdefault(age, []).append((word, sign))
    event_rows, incidence_rows = [], []
    for age, knot in enumerate(births[start:], start + 1):
        before = Counter(active.values())
        transitions = Counter()
        survivors = {}
        for word, sign in losses.get(age, []):
            survivors[word] = survivors.get(word, active[word]) & ~(1 << sign)
        for word, after in survivors.items():
            transitions[(active[word], after)] += 1
            active[word] = after
        after_counts = Counter(active.values())
        if survivors or HOLDER in knot:
            row = {"birth": age, "knot": knot, "contains_holder": HOLDER in knot,
                   "signed_cases_lost": len(losses.get(age, [])),
                   "feasible_before": len(masks) - before[0], "feasible_after": len(masks) - after_counts[0],
                   "open_before": before[3], "open_after": after_counts[3],
                   "open_to_fixed": transitions[3, 1] + transitions[3, 2],
                   "open_to_absent": transitions[3, 0],
                   "fixed_to_absent": transitions[1, 0] + transitions[2, 0]}
            event_rows.append(row)
            if HOLDER in knot:
                incidence_rows.append(row)
    transitions = Counter((masks[word], active[word]) for word in masks)
    cohort = {LABELS[x]: {LABELS[y]: transitions[x, y] for y in range(4)} for x in (1, 2, 3)}
    rows = []
    for word in sorted(masks):
        rows.append([word, masks[word], active[word], lifetimes.get((word, 0)), lifetimes.get((word, 1))])
    assert sum(row["signed_cases_lost"] for row in event_rows) == len(witnesses)
    return {"from": start, "through": len(births), "baseline_signed": len(lifetimes),
            "signed_cases_lost": len(witnesses), "signed_cases_still_feasible": len(lifetimes) - len(witnesses),
            "cohort_transitions": cohort, "change_or_incidence_events": event_rows, "holder_incidences": incidence_rows,
            "ordered_signed_input_columns": ["original_word", "initial_mask", "final_mask", "first_loss_0", "first_loss_1"],
            "mask_convention": "bit 0 permits holder value 0, bit 1 permits holder value 1. A null age means the initial mask answers whether that sign was always absent or survived to the stop.",
            "ordered_signed_inputs": rows, "last_feasible_state_columns": ["original_word", "holder_sign", "birth_first_absent", "state_at_previous_birth"],
            "last_feasible_states": witnesses, "prefix_assumption_queries": checks}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("pilot", "run", "verify"))
    mode = parser.parse_args().mode
    old_bytes = OLD.read_bytes()
    assert sha256(old_bytes).hexdigest() == "ab256c6415f8364be2fba11608ec1a1f4cc4f60756ac1da01f58c4f901c61511"
    prior = json.loads(old_bytes)
    base, past = prior["base"], prior["births"]
    t = perf_counter()
    if mode == "pilot":
        pilot = summarize(base, past, 197)
        assert pilot["signed_cases_lost"] == 54 and pilot["signed_cases_still_feasible"] == 874
        print(json.dumps({"inputs": len(pilot["ordered_signed_inputs"]), "lost_at_198": 54, "seconds": perf_counter() - t}))
        return
    raw = TERMINAL.read_bytes()
    history = json.loads(raw)
    births = history["births"]
    assert history["base"] == base and births[:198] == past and history["terminal_birth"] == len(births)
    result = summarize(base, births, 198)
    assert result["baseline_signed"] == 874 and len(result["ordered_signed_inputs"]) == 754
    assert [r["birth"] for r in result["holder_incidences"]] == [r["birth"] for r in history["holder_incidences"]]
    result["selected_originals"] = [r for r in result["ordered_signed_inputs"] if r[0] in prior["targets"]]
    result["terminal_sha256"] = sha256(raw).hexdigest()
    result["method"] = "Enumerate the initial signed table to exhaustion. Add one prefix selector per later knot. For every originally feasible word/sign, search for its first failure by monotonicity. At each loss, save a complete preceding witness, verify its every knot and verify it violates the new knot; check absence immediately afterward. Complementary signs on complementary words have identical loss ages."
    if mode == "run":
        with OUTPUT.open("x") as f:
            json.dump(result, f, separators=(",", ":"))
            f.write("\n")
    else:
        assert result == json.loads(OUTPUT.read_bytes())
    print(json.dumps({k: result[k] for k in ("cohort_transitions", "selected_originals", "holder_incidences", "signed_cases_lost", "prefix_assumption_queries")}))
    print(json.dumps({"seconds": perf_counter() - t}))


if __name__ == "__main__":
    main()
