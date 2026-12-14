"""Exact direct links, live receipts and one further paid three-high return."""

import argparse
import json
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations, count
from pathlib import Path


PREVIOUS = Path(__file__).resolve().parents[2] / "DELAYED-VISITS-20261213-001/advanced/check.py"
SPEC = spec_from_file_location("previous_advanced_tape", PREVIOUS)
ADV = module_from_spec(SPEC)
SPEC.loader.exec_module(ADV)
BASE, R, Cut, MissingQuery = ADV.BASE, ADV.R, ADV.Cut, ADV.MissingQuery
WATCH, PAIR = ADV.literal_watch, ADV.pair
HIGHS = ("h1", "h2", "h3")


def replay(seed, rows, omitted=()):
    states, receipts = BASE.turn(seed, rows, omitted)
    retained = []
    for slot, row in enumerate(rows, 1):
        if row.role in omitted:
            continue
        raw = MissingQuery(retained)
        available = set(row.pair) <= raw.live
        if slot == len(states):
            assert not available or not raw.offered(row.pair)
            assert receipts[-1]["status"] == ("refused" if available else "unavailable")
            break
        assert available and raw.offered(row.pair), (slot, omitted)
        retained.append(row)
    return states, receipts


def restoration(rows, slot, actual_losses, omitted, tape, memo, watched=None):
    cuts, receipts = tape
    if len(cuts) <= slot:
        return {"first_blocked_slot": len(cuts), "blocked_payment": receipts[-1]}
    kept_rows = [row for row in rows[:slot] if row.role not in omitted]
    assert cuts[slot].roster == (tuple(range(1, 9)), *(row.row for row in kept_rows))
    for cut in (slot-1, slot):
        if cut not in memo:
            memo[cut] = Cut.of(cuts[cut])
    restored = actual_losses & memo[slot-1].offers & memo[slot].offers
    result = {"restored": len(restored)}
    witness = watched if watched is not None else min(restored) if restored else None
    if witness is not None:
        statuses = [WATCH(state, witness) for state in cuts[slot-1:slot+1]]
        raw = [MissingQuery(kept).offered(witness) for kept in (kept_rows[:-1], kept_rows)]
        assert statuses == ["written" if bit else "refused" for bit in raw]
        assert (witness in restored) == (statuses == ["written", "written"])
        result.update(watch=witness, watch_before_after=statuses)
    return result


def scan_prefix(seed, rows, first, watches):
    actual, _ = replay(seed, rows)
    assert len(actual) == len(rows)+1
    all_cuts = list(map(Cut.of, actual))
    events = {i: ADV.lost_pairs(*all_cuts[i-1:i+1]) for i in range(first, len(actual))}
    active = [slot for slot, losses in events.items() if losses]
    compared = {}
    for source in active[:-1]:
        label = rows[source-1].role
        actual_watch = watches.get(label, min(events[source]))
        assert [WATCH(state, actual_watch) for state in actual[source-1:source+1]] == ["written", "refused"]
        memo, omitted = {}, (label,)
        alt = replay(seed, rows, omitted)
        compared[source] = {target: restoration(rows, target, events[target], omitted, alt, memo,
                                                watches.get(rows[target-1].role))
                            for target in active if target > source}
    return actual, events, {"rows": {row.role: row.row for row in rows},
                            "actual_losses_by_slot": {slot: len(losses) for slot, losses in events.items()},
                            "all_actual_loss_slots": active, "earlier_omission_matrix": compared}


def extend(rows, last, exterior):
    source_rows = {row.role: row for row in rows}
    result = list(rows)
    fresh = count(9 + 6*len(rows), 6)

    def pay(label, inputs):
        row = R.step(label, inputs, next(fresh))
        result.append(row)
        return row.output

    pair_from_f = last["ten"]["remainder"][2:]
    q = pay("redeem pair", pair_from_f)
    # Keep the names of the three common probe payments in every exterior order.
    first_probe = len(result)
    a = pay("probe first double", q[:2])
    b = pay("probe second double", q[2:4])
    pay("g", (a[0], b[0]))

    extra = []
    for j, label in enumerate(HIGHS, 1):
        if exterior == "old receipt spends":
            inputs = source_rows[label].output[:2]
        elif exterior in ("S crosses", "T crosses"):
            inputs = (source_rows[f"{exterior[0]}{j}"].output[1], source_rows[f"W{j}"].output[1])
        else:
            continue
        extra.append(R.step(f"{exterior} {j}", inputs, next(fresh)))
    if exterior == "f receipt spend":
        extra.append(R.step(exterior, source_rows["f"].output[:2], next(fresh)))
    return tuple(result[:first_probe] + extra + result[first_probe:]), q, PAIR(q[4], a[1])


def parity_read(state, group):
    d, root = R.missing_diagram(state)
    result = []
    for p in (0, 1):
        section = d.both(root, d.parity(group, p))
        if not section:
            continue
        local, inside = R.FIRST.project(d, section, group)
        outside, rest = R.FIRST.project(d, section, state.live - set(group))
        assert inside == local.both(local.weight(group, (1, 2, 3, 4, 5)), local.parity(group, p))
        assert section == d.both(local.copy_to(inside, d), outside.copy_to(rest, d))
        result.append(p)
    return result


def audit_suffix(seed, prefix, last, control, pilot=False):
    rows, q, watch = extend(prefix, last, control)
    redeem = ADV.slot_of(rows, "redeem pair")
    if pilot:
        rows = rows[:redeem]
    actual, receipts = replay(seed, rows)
    assert len(actual) == len(rows)+1
    probe = len(rows)
    entrance_cuts = list(range(redeem, probe-2)) if not pilot else [redeem]
    report = {"extra_rows": {row.role: row.row for row in rows[len(prefix):]}, "redeemed_six": q,
              "parity_cuts": entrance_cuts, "parities": {"actual": []},
              "all_actual_births_pass_K1_K2_K3": all(r["whole_K1_K2_K3"] == [True, True, True] for r in receipts)}
    for slot in entrance_cuts:
        assert BASE.FAN.mixed_factor(actual[slot], (q,), 0) == 30
        report["parities"]["actual"].append([0])
    if not pilot:
        states = list(map(Cut.of, actual[len(prefix):]))
        counts = [len(ADV.lost_pairs(a, b)) for a, b in zip(states, states[1:])]
        assert counts == [0]*(len(counts)-1) + [20]
        report["actual_losses_after_f35"] = dict(zip((row.role for row in rows[len(prefix):]), counts, strict=True))
        report["probe"] = {"slot": probe, "watch": watch, "actual_watch": [WATCH(state, watch) for state in actual[-2:]],
                           "omissions": {}}
        assert report["probe"]["actual_watch"] == ["written", "refused"]
        all_probe_losses = ADV.lost_pairs(*states[-2:])

    masks = [(tag,) for tag in (*HIGHS, "f")]
    if not pilot and control in ("none", "S crosses"):
        masks.extend(omitted for size in (2, 3) for omitted in combinations(HIGHS, size))
    for omitted in masks:
        alt = replay(seed, rows, omitted)
        name = " + ".join(omitted)
        cuts, _ = alt
        parities = [parity_read(cuts[slot], q) for slot in entrance_cuts if slot < len(cuts)]
        report["parities"][name] = parities
        assert parities and parities[0] == [0, 1], (control, name, parities)
        if not pilot:
            answer = restoration(rows, probe, all_probe_losses, omitted, alt, {}, watch)
            report["probe"]["omissions"][name] = answer
            if "restored" in answer:
                assert answer["restored"] == (20 if 1 in parities[-1] else 0), (control, omitted, answer)
    report["old_receipts_unspent_at_end"] = [tag for tag in (*HIGHS, "f")
                                             if set(rows[ADV.slot_of(rows, tag)-1].output) <= actual[-1].live]
    return report


def recharge_plan(prefix, last):
    rows = list(prefix)
    numbers = count(9+6*len(rows), 6)
    charges, produced = {}, {row.role: row.output for row in prefix}

    def pay(role, inputs):
        row = R.step(role, inputs, next(numbers))
        rows.append(row)
        produced[role] = row.output
        return row.output

    def retire(source):
        role = f"retire {source}"
        pay(role, produced[source][:2])
        charges[role] = source

    for slot in (16, 17, 22, 25, 26, 31, 32):
        retire(prefix[slot-1].role)
    q = pay("recharge redeem pair", last["ten"]["remainder"][2:])
    names = dict(zip(range(33, 39), q, strict=True))
    for source in prefix[5:]:
        if source.role == "last first double":
            retire("f")
            for i in range(1, 4):
                retire(f"new C{i}")
                retire(f"new J{i}")
        receipt = pay(f"new {source.role}", tuple(names[x] for x in source.pair))
        names.update(zip(source.output, receipt, strict=True))
    for source in HIGHS:
        retire(f"new {source}")
    return tuple(rows), q, names, charges


def units(d, missing, names):
    menu = ADV.READER.meeting_pairs(d, missing, names)
    parts = [frozenset(part) for part in ADV.READER.components(names, menu)]
    result = [(part, *R.FIRST.project(d, missing, part)) for part in parts]
    assert missing == d.all(local.copy_to(word, d) for _, local, word in result)
    return result, menu


def factor_updates(state, tail, first):
    diagram, missing = R.missing_diagram(state)
    factors, _ = units(diagram, missing, state.live)
    losses, sizes, children, local_sixes = {}, {}, {}, {}
    for slot, row in enumerate(tail, first):
        ix = next(i for i, (names, _, _) in enumerate(factors) if set(row.pair) <= names)
        names, d, word = factors.pop(ix)
        before = ADV.READER.meeting_pairs(d, word, names)
        assert PAIR(*row.pair) in before
        phases = [p for p in (0, 1) if d.both(word, d.parity(names, p))]
        assert len(phases) == 1
        next_names = (names - set(row.pair)) | set(row.output)
        next_word = R.reverse_write(d, word, row.pair, row.output)
        assert next_word and not d.both(next_word, d.parity(next_names, phases[0]))
        parts, after = units(d, next_word, next_names)
        factors.extend(parts)
        assert any(not d.evaluate(h, dict.fromkeys(n, 0)) for n, d, h in factors)
        losses[slot] = {p for p in before - after if set(p) <= next_names}
        sizes[slot] = len(names)
        if row.role == "new f":
            children[slot] = sorted((tuple(sorted(part)) for part, _, _ in parts), key=len)
        if row.role == "recharge redeem pair":
            assert len(parts) == 1
            n, d, h = parts[0]
            assert n == frozenset(row.output)
            assert h == d.both(d.parity(n, 0), d.weight(n, (1, 2, 3, 4, 5)))
            local_sixes[slot] = row.output
    return losses, sizes, children, local_sixes


def raw_tape(rows, omitted=()):
    retained = []
    cuts = [tuple(retained)]
    stopped = None
    for slot, row in enumerate(rows, 1):
        if row.role not in omitted:
            query = MissingQuery(retained)
            missing = set(row.pair) - query.live
            if missing or not query.offered(row.pair):
                stopped = {"slot": slot, "payment": row.role, "status": "unavailable" if missing else "refused",
                           "missing": sorted(missing)}
                break
            retained.append(row)
        cuts.append(tuple(retained))
    return cuts, stopped


def raw_comparison(raw_tape_result, slot, watch, losing=()):
    cuts, blocked = raw_tape_result
    if slot >= len(cuts):
        return {"blocked": blocked}
    before, after = map(MissingQuery, cuts[slot-1:slot+1])
    result = {"watch_before_after": ["written" if state.offered(watch) else "refused" for state in (before, after)]}
    if losing:
        result["restored"] = sum(before.offered(pair) and after.offered(pair) for pair in losing)
    return result


def audit_recharge(seed, prefix, highs, last, pilot=False):
    rows, q, names, charges = recharge_plan(prefix, last)
    slots = {row.role: slot for slot, row in enumerate(rows, 1)}
    if pilot:
        rows = rows[:slots["new h1"]]
    actual = raw_tape(rows)
    assert actual[1] is None
    earlier, _ = replay(seed, prefix)
    events, sizes, children, even_sixes = factor_updates(earlier[-1], rows[len(prefix):], len(prefix)+1)

    def unspent(cut, exclude_spends=False):
        alive = MissingQuery(actual[0][cut]).live
        return [i for i, row in enumerate(rows[:cut], 1) if i >= 16 and set(row.output) <= alive
                and (not exclude_spends or row.role not in charges)]

    assert unspent(35) == [16, 17, 22, 25, 26, 31, 32, 35]
    assert unspent(42, exclude_spends=True) == [35]
    charge_results = {}
    for charge, source in charges.items():
        slot = slots[charge]
        if slot <= len(rows):
            assert slots[source] in unspent(slot-1)
            assert not events[slot], (charge, sorted(events[slot]))
            charge_results[charge] = {"slot": slot, "source_slot": slots[source], "old_losses": 0}
    entry = slots["recharge redeem pair"]
    assert even_sixes[entry] == q
    prefix_omission, _ = replay(seed, rows[:entry], ("f",))
    assert parity_read(prefix_omission[entry], q) == [0, 1]
    report = {"actual_rows": {row.role: row.row for row in rows}, "charges": charge_results,
              "old_receipts_before_neutralization": unspent(35), "older_receipts_after_first_neutralization": [35],
              "redeemed_six": q, "redeemed_six_on_f_omission": [0, 1],
              "all_actual_births_pass_K1_K2_K3": True, "named_losses": {},
              "all_losses_after_35": {slot: len(pairs) for slot, pairs in events.items()}, "acting_part_sizes": sizes}

    for item in (*highs, last):
        target = f'new {item["high"]}'
        watch = PAIR(*(names[x] for x in item["watch"]))
        slot = slots[target]
        if slot <= len(rows):
            assert watch in events[slot]
            assert raw_comparison(actual, slot, watch)["watch_before_after"] == ["written", "refused"]
            report["named_losses"][target] = {"slot": slot, "watch": watch, "actual_losses": len(events[slot]), "omissions": {}}
    assert {record["slot"] for record in report["named_losses"].values()} == {i for i, lost in events.items() if lost}

    earlier_sources = ("f",) if pilot else ("f", *(f"new {label}" for label in HIGHS))
    for earlier_source in earlier_sources:
        other = raw_tape(rows, (earlier_source,))
        for target, record in report["named_losses"].items():
            slot = record["slot"]
            if slots[earlier_source] < slot:
                trial = raw_comparison(other, slot, record["watch"], events[slot] if target == "new f" else ())
                if earlier_source == "f" and target == "new f":
                    assert trial["blocked"]["slot"] == slots["retire f"]
                else:
                    assert trial["watch_before_after"] == ["written", "written"], (earlier_source, target, trial)
                record["omissions"][earlier_source] = trial
        if not pilot:
            assert other[1]["slot"] == slots[f"retire {earlier_source}"] and other[1]["status"] == "unavailable"
    if pilot:
        return report

    report["older_omission_deadlines"] = {}
    for label in HIGHS:
        _, blocked = raw_tape(rows, (label,))
        assert blocked["slot"] == slots[f"retire {label}"] and blocked["status"] == "unavailable"
        report["older_omission_deadlines"][label] = blocked

    terminal = slots["new f"]
    assert list(map(len, children[terminal])) == [2, 16]
    assert children[terminal][0] == tuple(names[x] for x in last["ten"]["remainder"][2:])
    report["second_terminal_children"] = children[terminal]
    assert report["named_losses"]["new f"]["actual_losses"] == 20
    for source in HIGHS:
        assert report["named_losses"]["new f"]["omissions"][f"new {source}"]["restored"] == 20
    at_terminal = unspent(terminal, exclude_spends=True)
    after_all = unspent(len(rows), exclude_spends=True)
    assert at_terminal == [*(slots[f"new {label}"] for label in HIGHS), terminal]
    assert after_all == [terminal]
    report["receipts_intact_at_second_terminal_excluding_spends"] = at_terminal
    report["receipts_intact_after_last_spends_excluding_spends"] = after_all

    control = tuple(row for row in rows if row.role != "retire f")
    last_slot = ADV.slot_of(control, "new f")
    witness = report["named_losses"]["new f"]["watch"]
    assert raw_comparison(raw_tape(control), last_slot, witness)["watch_before_after"] == ["written", "refused"]
    final = raw_comparison(raw_tape(control, ("f",)), last_slot, witness, events[terminal])
    assert final["restored"] == 20
    report["old_terminal_receipt_spend_held_out"] = final
    return report


def run(options):
    seed = R.POLICY.seed()
    rows, highs, last = ADV.plan(3)
    watches = {item["high"]: item["watch"] for item in (*highs, last)}
    if options.pilot:
        _, _, first = scan_prefix(seed, rows[:25], 16, watches)
        return {"through_25": first, "through_redemption": audit_suffix(seed, rows, last, "none", pilot=True)}
    if options.recharge or options.recharge_pilot:
        return audit_recharge(seed, rows, highs, last, pilot=options.recharge_pilot)
    _, events, prefix = scan_prefix(seed, rows, 16, watches)
    independent_subsets = {}
    for size in (2, 3):
        for omitted in combinations(HIGHS, size):
            alt = replay(seed, rows, omitted)
            answer = restoration(rows, len(rows), events[len(rows)], omitted, alt, {}, last["watch"])
            independent_subsets[" + ".join(omitted)] = answer
    result = {"through_35": prefix, "joint_high_omissions_at_35": independent_subsets}
    result["suffix"] = {kind: audit_suffix(seed, rows, last, kind)
                        for kind in ("none", "old receipt spends", "S crosses", "T crosses", "f receipt spend")}
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--pilot", action="store_true")
    mode.add_argument("--recharge", action="store_true")
    mode.add_argument("--recharge-pilot", action="store_true")
    print(json.dumps(run(parser.parse_args()), indent=2))
