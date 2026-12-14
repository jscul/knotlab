"""Enumerate switched payments on the fixed named 53-birth history."""

import argparse
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
import json
from math import comb
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parent.parent
OLD = RESEARCH / "PAYING-TWENTY-TWO-20261214-001"
TAPE = OLD / "reaches/second/results.json"
PRICES = OLD / "price/prices.txt"
sys.path.insert(0, str(RESEARCH / "KEPT-CHANGES-20261214-001/referee-R1"))
from law import State
from short_tapes import Row, physical_parts


def tape():
    source = json.loads(TAPE.read_text())
    rows = list(source["seed_history_through_35"])
    case = source["cases"]["2"]
    for item in sorted(case["rows"].values(), key=lambda item: item["birth"]):
        assert item["birth"] == len(rows) + 1
        rows.append(item)
    named = tuple(Row.read([(*row["paid"], row["issued"]) for row in rows]))
    watches = {item["birth"]: tuple(sorted(item["watch"])) for item in case["physical_checks"].values()}
    return (None, *named), watches


def owners(state):
    return {name: part for part in state.parts for name in part.names}


def status(mapping, pair):
    x, y = pair
    if x not in mapping or y not in mapping:
        return "absent"
    return "offered" if mapping[x] is mapping[y] else "apart"


def checked(state, rows):
    assert {part.names for part in state.parts} == physical_parts(rows)


def lost_pairs(move, fresh):
    issued = set(fresh)
    sides = [part.names - issued for part in move.parts]
    return [tuple(sorted((x, y))) for left, right in combinations(sides, 2) for x in left for y in right]


def restored(pairs, before, after):
    hits = {pair for pair in pairs if status(after, pair) == "offered"}
    assert all(status(before, pair) == "offered" for pair in hits)
    return hits


def original(rows, watches):
    states = [State.seed()]
    losses = {}
    for index, row in enumerate(rows[1:], 1):
        state = states[-1].copy()
        move = row.pay(state)
        checked(state, rows[1:index + 1])
        states.append(state)
        losses[index] = lost_pairs(move, row.fresh)
        if index in watches:
            assert watches[index] in losses[index]
    assert [len(losses[k]) for k in (35, 49, 50, 53)] == [20, 64, 180, 20]
    return states, losses


@dataclass(frozen=True)
class Future:
    row: Row
    losses: tuple
    sizes: tuple
    inside: bool
    rate: F


def next_services(actual, cut, family_names, actor, audit):
    futures = []
    parts = [part for part in actual[cut].parts if part.names & family_names]
    assert all(part.names <= family_names for part in parts)
    for part in parts:
        inside = actor in part.names
        for x, y in part.pairs():
            row, = Row.read([(x, y, range(400, 406))])
            losses, sizes = (), ()
            if inside:
                state = actual[cut].copy()
                move = row.pay(state)
                losses = tuple(lost_pairs(move, row.fresh))
                sizes = tuple(sorted(map(len, move.parts)))
                if audit is not None:
                    checked(state, (*audit, row))
            futures.append(Future(row, losses, sizes, inside, F(2, len(part) - 1)))
    width = len(actual[cut].part_of(actor))
    mass = sum(map(len, parts))
    assert sum(f.rate for f in futures) == mass
    assert sum(f.rate for f in futures if f.inside) == width
    return width, mass, futures


def read_prices():
    values = {k: int(v) for k, v in (l.split() for l in PRICES.read_text().splitlines())}
    unit = values["C"]
    def exterior(size):
        return F(values[f"U{size}"], unit) if size < 36 else F(size)
    return exterior


def cut_record(state, survey, exterior, count_all, audit, physical_path):
    width, mass, futures = survey
    before = owners(state)
    endings = Counter()
    payout = F()
    positive = physical_losses = rescued = 0
    for step in futures:
        pair = step.row.x, step.row.y
        present = status(before, pair)
        location = "inside" if step.inside else "outside"
        if present != "offered":
            endings[location, present] += step.rate
        if not step.inside:
            continue
        physical_losses += bool(step.losses)
        if present != "offered":
            continue
        payout += step.rate * sum(exterior(n) for n in step.sizes)
        if count_all and step.losses:
            alternative = state.copy()
            step.row.pay(alternative)
            if audit:
                checked(alternative, (*physical_path, step.row))
            hits = restored(step.losses, before, owners(alternative))
            positive += bool(hits)
            rescued += len(hits)
    k_out = endings["outside", "absent"] + endings["outside", "apart"]
    k_in = endings["inside", "absent"] + endings["inside", "apart"]
    margin = ((width + k_out) * exterior(width) - payout) / width
    return {
        "rate_missing_inside": endings["inside", "absent"],
        "rate_illegal_inside": endings["inside", "apart"],
        "rate_missing_outside": endings["outside", "absent"],
        "rate_illegal_outside": endings["outside", "apart"],
        "total_ending_rate": k_out + k_in,
        "family_ending_probability": (k_out + k_in) / mass,
        "local_continuation_in_C_per_local_draw": payout / width,
        "margin_in_C_per_local_draw": margin,
        "physical_loss_choices": physical_losses,
        "switched_or_omitted_restoring_choices": positive,
        "total_restored_pairs_over_local_choices": rescued,
    }


def compact(records, keep_names=False):
    groups = {}
    for rival, results in records:
        key = json.dumps(results, sort_keys=True, default=str)
        if key not in groups:
            groups[key] = {"example": rival, "multiplicity": 0, "result": results}
            if keep_names:
                groups[key]["rivals"] = []
        groups[key]["multiplicity"] += 1
        if keep_names:
            groups[key]["rivals"].append(rival)
    return list(groups.values())


def averages(records):
    return {k: sum(v[k] for _, v in records) / F(len(records)) for k in records[0][1]}


def target_totals(records, k):
    totals = Counter()
    for _, result in records:
        target = result.get(str(k))
        if target is None:
            assert result["first_ended"][0] <= k
            totals["ended before payment"] += 1
        else:
            totals["replayed payment"] += 1
            totals["any restored meeting"] += bool(target["restored"])
            totals["named meeting restored"] += target["named_after"] == "offered"
            totals["named meeting absent"] += target["named_after"] == "absent"
            totals["any restored meeting using source six"] += bool(target["restored_using_source_six"])
    return dict(totals)


def run(pilot):
    rows, watches = tape()
    actual, losses = original(rows, watches)
    exterior = read_prices()
    root = actual[34].part_of(201)
    assert root.names == {151, 152, *range(201, 213)}
    family_names = root.names | {n for row in rows[35:] for n in row.fresh}
    surveys = {
        cut: next_services(actual, cut, family_names, actor, rows[1:cut + 1])
        for cut, actor in ((35, 151), (48, 222))
    }
    report = {
        "tape_sha256": sha256(TAPE.read_bytes()).hexdigest(),
        "price_sha256": sha256(PRICES.read_bytes()).hexdigest(),
        "pilot": pilot,
        "original_losses": {k: len(losses[k]) for k in (35, *watches)},
        "by_source": {},
    }
    for h in (35, 49, 50):
        row = rows[h]
        paid = tuple(sorted((row.x, row.y)))
        legal = list(actual[h - 1].part_of(row.x).pairs())
        assert paid in legal
        rivals = [p for p in legal if p != paid]
        if pilot:
            picks = [0, len(rivals) // 2, len(rivals) - 1]
            rivals = [rivals[i] for i in picks]
        by_cut = {k: [] for k in surveys}
        by_path = []
        controls = {}
        first_receipt_double = Counter()
        audited_cut_shapes = set()
        for candidate in [None, paid, *rivals]:
            literal = candidate is None
            self_control = candidate == paid
            state = actual[h - 1].copy()
            physical_path = list(rows[1:h])
            result = {}
            if not literal:
                replacement, = Row.read([(*candidate, row.fresh)])
                alternative_move = replacement.pay(state)
                result["source_losses_between_old_survivors"] = len(lost_pairs(alternative_move, row.fresh))
                physical_path.append(replacement)
            checked(state, physical_path)
            if h == 35:
                receipt_control, = Row.read([(*row.fresh[:2], range(400, 406))])
                eligibility = status(owners(state), (receipt_control.x, receipt_control.y))
                if not literal and not self_control:
                    first_receipt_double[eligibility] += 1
                if literal:
                    assert eligibility == "absent"
                else:
                    assert eligibility == "offered"
                    probe = state.copy()
                    receipt_control.pay(probe)
                    checked(probe, (*physical_path, receipt_control))
            end = None
            for cut in range(h, 54):
                if h == 35 and cut in surveys and not self_control:
                    # Independently reconstruct future loss outcomes from one
                    # representative per original symmetry class and control.
                    if literal:
                        role = ("omitted",)
                    else:
                        role = tuple(sorted(
                            (n in (151, 152), n in paid, 201 <= n <= 206, 207 <= n <= 212)
                            for n in candidate))
                    key = cut, role
                    audit = key not in audited_cut_shapes and (not pilot or len(audited_cut_shapes) < 1)
                    audited_cut_shapes.add(key)
                    reading = cut_record(state, surveys[cut], exterior, True, audit, physical_path)
                    if literal:
                        result[f"cut {cut}"] = reading
                    else:
                        by_cut[cut].append((candidate, reading))
                if cut == 53:
                    break
                k = cut + 1
                retained = rows[k]
                before = owners(state)
                validity = status(before, (retained.x, retained.y))
                if validity != "offered":
                    end = (k, validity)
                    break
                move = retained.pay(state)
                physical_path.append(retained)
                checked(state, physical_path)
                if losses[k]:
                    after = owners(state)
                    hits = restored(losses[k], before, after)
                    result[str(k)] = {
                        "restored": len(hits),
                        "restored_using_source_six": sum(bool(set(pair) & set(row.fresh)) for pair in hits),
                        "losses_on_replay": len(lost_pairs(move, retained.fresh)),
                    }
                    if k in watches:
                        result[str(k)].update(named_before=status(before, watches[k]),
                                              named_after=status(after, watches[k]))
                    if self_control:
                        assert not hits
            result["first_ended"] = end
            if literal or self_control:
                controls["literal" if literal else "same paid pair"] = result
            else:
                by_path.append((candidate, result))
        entry = {
            "payer": paid, "all_rivals": len(legal) - 1, "tested_rivals": len(rivals),
            "controls": controls, "path_results": compact(by_path, keep_names=h == 35),
            "targets": {str(k): target_totals(by_path, k) for k in watches if h < k},
        }
        if h == 35:
            entry["immediate_receipt_double_213_214"] = {
                "rivals": dict(first_receipt_double), "literal": "absent",
            }
            entry["cuts"] = {
                str(k): {
                    "acting_size": survey[0], "whole_family": survey[1],
                    "compatible": len(by_cut[k]),
                    "actual_daughter_sizes_by_local_pair": dict(
                        Counter("+".join(map(str, step.sizes)) for step in survey[2] if step.inside)),
                    "mean_given_compatible": averages(by_cut[k]),
                    "literal_margin_at_generic_eight": (
                        (survey[0] + 8) * exterior(survey[0]) / survey[0]
                        - controls["literal"][f"cut {k}"]["local_continuation_in_C_per_local_draw"]),
                    "individual_result_groups": compact(by_cut[k]),
                } for k, survey in surveys.items() if by_cut[k]
            }
        report["by_source"][str(h)] = entry
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    print(json.dumps(run(parser.parse_args().pilot), default=str, indent=2))
