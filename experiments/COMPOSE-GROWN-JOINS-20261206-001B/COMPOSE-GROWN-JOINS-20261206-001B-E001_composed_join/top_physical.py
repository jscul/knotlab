"""Literal top chronology and exact matched preparation arms."""

from functools import lru_cache
from itertools import combinations, product
from pathlib import Path
import sys

from pysat.solvers import Glucose4

from top_population import FLIP


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "research/GROWN-RECURSION-20261205-001R/independent"))
from grown_controls import held_pairs, local_match, native_gate, read_map

sys.path.insert(0, str(ROOT / "research/CHANGING-READINGS-20261206-001C/observed_replay"))
from physical import clauses, model, pins, relation


ORIGINALS = tuple(range(27))
ALL_ORIGINAL_BITS = (1 << len(ORIGINALS)) - 1
PART_ORDERS = ((0, 1, 2, 3), (0, 2, 1, 3), (1, 0, 2, 3))


def choices(source):
    return tuple((role, anchor) for role in (0, 1) for anchor in source.feeds[role].pair)


def schedules():
    for left, right, positions in product(PART_ORDERS, PART_ORDERS, tuple(combinations(range(8), 4))):
        placed_left = set(positions)
        streams = (iter(left), iter(right))
        schedule = []
        for pos in range(8):
            side = int(pos not in placed_left)
            schedule.append((side, next(streams[side])))
        yield tuple(schedule)


CANONICAL_ORDER = tuple((side, i) for side in (0, 1) for i in range(4))


def source_steps(source, choice, side):
    first, anchor = choice
    a, b, o = range(27 + 3 * side, 30 + 3 * side)
    return ((source.feeds[first].pair, a, True), (source.feeds[1 - first].pair, b, True),
            ((anchor, a), o, True), ((a, o), b, False))


def chronology(pair, variant, third, sponsor, order, top_paying_side):
    parts = tuple(source_steps(s, v, side) for side, (s, v) in enumerate(zip((pair.left, pair.right), variant, strict=True)))
    out = []
    mapped = dict(zip(ORIGINALS, ORIGINALS, strict=True))

    def append(spelling, role):
        held, offered, fresh = spelling
        if fresh:
            mapped[offered] = len(mapped)
        pay = tuple(sorted(mapped[name] for name in held))
        tip = mapped[offered]
        out.append({"birth": len(out) + 1, "role": role, "held_pair": pay, "third": tip,
                    "knot": tuple(sorted((*pay, tip))), "fresh": fresh})

    for side, i in order:
        append(parts[side][i], (side, i))
    if sponsor is not None:
        # This pair is held by the output's introduction even if its own close is omitted.
        append(((27 + 3 * sponsor, 29 + 3 * sponsor), third, False), "prepay_top")
    append(((third, 29 + 3 * top_paying_side), 29 + 3 * (1 - top_paying_side), False), "top")
    metadata = {"outputs": (mapped[29], mapped[32]), "third_participant": third, "symbolic_to_real": mapped,
                "source_closes": tuple(next(e["birth"] for e in out if e["role"] == (side, 3)) for side in (0, 1)),
                "source_steps": parts, "physical_variants": variant, "sponsor": sponsor, "top_paying_side": top_paying_side}
    return tuple(out), metadata


def candidate_variants(pair, third, length):
    for variant in product(choices(pair.left), choices(pair.right)):
        direct_payers = tuple(i for i in (0, 1) if variant[i][1] == third)
        if length == 9:
            for side in direct_payers:
                yield variant, None, side
        else:
            for sponsor in (0, 1):
                if sponsor in direct_payers:
                    continue  # This would repeat the output's introduction.
                for side in sorted(set(direct_payers) | {sponsor}):
                    yield variant, sponsor, side


def sample(stage, units=(), extra=()):
    with Glucose4(bootstrap_with=clauses(stage) + list(extra)) as solver:
        return hex(model(solver)) if solver.solve(assumptions=list(units)) else None


def masked_units(assignment):
    return [(i + 1) * (1 if assignment & 1 << i else -1) for i in ORIGINALS]


def exact_table(stage, axes):
    return relation(stage, axes)


@lru_cache(maxsize=16384)
def ordered_gate(stage, only=()):
    return native_gate(stage, only=only)


def gate(stage, only=()):
    return ordered_gate(tuple(sorted(stage)), tuple(only))


def run(stage, events, *, omit=None, private=(), mapped=None):
    """Pay the exact specified pair and stop at the first unsuccessful write."""
    written = tuple(stage)
    records = []
    initial = gate(written, private)
    if not initial["passes"]:
        return {"passes": False, "first_failure": {"point": "initial", "gate": initial}, "history": records}
    for event in events:
        if event["birth"] == omit:
            continue
        law, pair, third = event["knot"], event["held_pair"], event["third"]
        if mapped:
            pivot, shift = mapped
            law, pair, (third,) = (read_map(t, pivot, shift) for t in (law, pair, (third,)))
        donor = held_pairs(written).get(pair, [])
        active = {v for k in written for v in k}
        correct_type = third == max(active) + 1 if event["fresh"] else third in active
        refusal = "unavailable_actual_pair" if not donor else "different_third_type" if not correct_type else "already_written" if law in written else None
        row = {"birth": event["birth"], "role": event["role"], "law": law, "actual_payer": pair, "third": third,
               "held_at_indices": donor, "refusal": refusal, "whole_stage": None}
        records.append(row)
        if not refusal:
            following = written + (law,)
            row["whole_stage"] = gate(following, private)
            if row["whole_stage"]["passes"]:
                written = following
                continue
            row["refusal"] = "whole_stage_missing_word"
        return {"passes": False, "first_failure": row, "initial_gate": initial, "history": records, "stage": written}
    return {"passes": True, "first_failure": None, "initial_gate": initial, "history": records, "stage": written}


def stage_of(base, events, *, lower=None, omitted=None):
    return tuple(k for i, k in enumerate(base) if i != lower) + tuple(e["knot"] for e in events if e["birth"] != omitted)


def replay_matched(prefix, event, tail, forbidden, *, matched_axes=()):
    prepared = local_match(prefix, event, set(forbidden))
    if not prepared["passes"]:
        return {"passes": False, "first_failure": "private_preparation", "preparation": prepared}
    private = prepared["private"]
    axes = read_map(matched_axes, private[0], 2)
    arms = {role: run(prepared[f"{role}_stage"], tail, private=private, mapped=(private[0], 2))
            for role in ("true", "neutral")}
    for role, result in arms.items():
        if result["passes"]:
            result["real_relation"] = tuple(exact_table(result["stage"], axes))
    return {"passes": all(arm["passes"] for arm in arms.values()), "preparation": prepared, "arms": arms,
            "physical_axes": axes, "real_axes": matched_axes}


def matched_lower(base, index, events, forbidden, axes):
    lower = base[:index] + base[index + 1:]
    law = base[index]
    eligible = tuple(p for p in combinations(law, 2) if p in held_pairs(lower))
    failures = []
    for pair in eligible:
        third, = set(law) - set(pair)
        restored = {"knot": law, "held_pair": pair, "birth": 0, "role": "reinstate_lower", "third": third, "fresh": False}
        trial = replay_matched(lower, restored, events, forbidden, matched_axes=axes)
        if trial["passes"]:
            return trial | {"lower_index": index, "restoring_payer": pair, "available_payers": eligible, "preceding_failures": failures}
        failures.append({"pair": pair, "receipt": trial})
    return {"passes": False, "lower_index": index, "available_payers": eligible, "failed_trials": failures}


def orientation_word(source, sign):
    unsigned = source.setting + "110"
    return unsigned if sign == 1 else unsigned.translate(FLIP)


def traced_parts(pair, events, meta):
    rows = []
    for side, source in enumerate((pair.left, pair.right)):
        output = meta["outputs"][side]
        axes = source.public + source.measured + (output,)
        arms = tuple(meta["symbolic_to_real"][n] for n in (27 + 3 * side, 28 + 3 * side))
        measures = tuple(f.measured for f in source.feeds)
        if meta["physical_variants"][side][0] == 1:
            arms = arms[::-1]
        rows.append({"axes": axes, "source": source, "operands": arms, "measurements": measures, "output": output,
                     "close": meta["source_closes"][side], "history": tuple(e for e in events if type(e["role"]) is tuple and e["role"][0] == side)})
    return tuple(rows)


def fixed_pair_example(base, before, after, pair, outputs, third, sign, sponsor_feeds=()):
    """Use another complete original and ask for all four versus exactly three output pairs."""
    fixed = dict(pair.pins)
    public = {v: fixed[v] if sign == 1 else 1 - fixed[v] for v in {*pair.left.public, *pair.right.public}}
    public[third] = sign
    # Each side must contain both original values; otherwise its own output is fixed.
    extra = [[coef * (v + 1) for v in sorted(set(s.operands))]
             for s, coef in product((pair.left, pair.right), (-1, 1))]
    # A ten-write preparation can prevent o=third if both originals on its payer are opposite third.
    if sponsor_feeds:
        extra.append([(2 * sign - 1) * (v + 1) for v in sponsor_feeds])
    original = sample(base, pins(tuple(sorted(public)), "".join(str(public[n]) for n in sorted(public))), extra)
    if original is None:
        return {"passes": False, "fixed": public, "clauses": extra}
    support = int(original, 16) & ALL_ORIGINAL_BITS
    fixed_read = "".join(str((support >> i) & 1) for i in ORIGINALS)
    old = relation(before, outputs, fixed=ORIGINALS, fixed_word=fixed_read)
    new = relation(after, outputs, fixed=ORIGINALS, fixed_word=fixed_read)
    return {"passes": len(old) == 4 and len(new) == 3 and str(sign) * 2 not in new,
            "original": hex(support), "complete_original_word_0_through_26": fixed_read,
            "before_output_pairs": old, "after_output_pairs": new}
