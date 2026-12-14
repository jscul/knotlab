"""A named two-role recurrence, with literal predecessor and phase controls."""

import argparse
import json

from advance import BASE, R, READER, Cut, legal, literal_watch, lost_pairs, pair


def plan(n, renewed=False):
    rows = []

    def pay(role, inputs):
        birth = R.step(role, inputs, 9 + 6 * len(rows))
        rows.append(birth)
        return birth.output

    left = (3, 4, 5, 6, 7, 8)
    right = pay("seed double", (1, 2))
    z = pay("first preparation", (left[0], right[0]))
    pay("second preparation", (left[1], z[0]))
    watched = {}
    k = {-1: left, 0: right}
    for i in range(1, n + 1):
        k[i] = pay(f"d{i}", k[i-2][2:4])
        pay(f"f{i}", (k[i][0], k[i-1][1]))
        watched[f"f{i}"] = pair(k[i-2][4], k[i][5] if renewed else z[1])
    assert z[1] == 16
    return tuple(rows), watched


def interleave(rows, n, phase):
    result = list(rows)
    for j in range(2, n + 1):
        if j % 4 == phase:
            slot_d = next(i for i, row in enumerate(result) if row.role == f"d{j}")
            double = result.pop(slot_d)
            slot_f = next(i for i, row in enumerate(result) if row.role == f"f{j-1}")
            assert set(double.row).isdisjoint(result[slot_f].row)
            result.insert(slot_f, double)
    return tuple(result)


def swap_adjacent_losses(rows, i):
    prior = next(j for j, r in enumerate(rows) if r.role == f"f{i-1}")
    following = next(j for j, r in enumerate(rows) if r.role == f"f{i}")
    assert following == prior+1
    assert set(rows[prior].row).isdisjoint(rows[following].row)
    return rows[:prior] + (rows[following], rows[prior]) + rows[following+1:]


def retire(rows, n):
    receipts = {r.role: r.output for r in rows}
    spends = {}
    for j in range(1, n-1):
        spends[f"f{j+2}"] = R.step(f"retire f{j}", receipts[f"f{j}"][:2], 9+6*(len(rows)+j-1))
    result = []
    for row in rows:
        result.append(row)
        if row.role in spends:
            result.append(spends[row.role])
    return tuple(result)


def aligned(actual, rows, omitted, cut):
    erased = {row.row for row in rows if row.role in omitted}
    return tuple(row for row in actual[cut].roster if row not in erased)


def trial(cuts, position, watch):
    return [literal_watch(s, watch) for s in cuts[position-1:position+1]]


def tape(seed, rows, omissions):
    return BASE.turn(seed, rows, omissions)


def view(before, after, actual_lost, watch):
    possible = actual_lost & before.offers & after.offers
    return {"watched_before_after": [literal_watch(x.state, watch) for x in (before, after)],
            "restored_pairs": len(possible), "restored_the_watch": watch in possible,
            "lost_pairs_on_this_tape": len(lost_pairs(before, after))}


def inspect(seed, rows, watches, require_regular_pattern=True):
    actual, receipts = legal(seed, rows)
    slots = {r.role: i for i, r in enumerate(rows, 1)}
    live = [Cut.of(state) for state in actual]
    omitted_tapes, omitted_menus = {}, {}

    def get(omissions):
        key = tuple(sorted(omissions))
        if key not in omitted_tapes:
            states, checked = tape(seed, rows, omissions)
            omitted_tapes[key] = (states, checked)
            omitted_menus[key] = {}
        return omitted_tapes[key], omitted_menus[key]

    def omitted_view(omissions, slot, actual_lost, watch):
        (states, checked), cuts = get(omissions)
        if len(states) <= slot:
            return {"blocked": checked[-1], "last_legal_cut": len(states)-1}
        assert states[slot].roster == aligned(actual, rows, omissions, slot)
        for j in (slot-1, slot):
            if j not in cuts:
                cuts[j] = Cut.of(states[j])
        return view(cuts[slot-1], cuts[slot], actual_lost, watch)

    answers = {}
    for label, watch in watches.items():
        slot = slots[label]
        all_lost = lost_pairs(live[slot-1], live[slot])
        answer = {"slot": slot, "watch": watch, "real_before_after": trial(actual, slot, watch),
                  "lost_pairs": sorted(all_lost), "each_earlier_loss_omitted": {}}
        if require_regular_pattern:
            assert watch in all_lost
        for earlier in watches:
            if slots[earlier] < slot:
                earlier_answer = omitted_view((earlier,), slot, all_lost, watch)
                answer["each_earlier_loss_omitted"][earlier] = earlier_answer
        i = int(label[1:])
        if i >= 3:
            own, other = f"f{i-2}", f"f{i-1}"
            if slots[own] < slots[other] < slot:
                answer["both_omitted"] = omitted_view((own, other), slot, all_lost, watch)
                own_removed = answer["each_earlier_loss_omitted"][own]
                other_removed = answer["each_earlier_loss_omitted"][other]
                (without_own, _), _ = get((own,))
                (without_other, _), _ = get((other,))
                answer["when_own_omitted_other_stays_a_loss"] = {
                    "retained": other, "measured_at_slot": slots[other],
                    "usual_watch_before_after": trial(without_own, slots[other], watches[other]),
                    "older_watch_before_after": trial(without_own, slots[other], watches[own])}
                answer["when_other_omitted_own_stays_a_loss"] = {
                    "retained": own, "measured_at_slot": slots[own],
                    "usual_watch_before_after": trial(without_other, slots[own], watches[own])}
                if require_regular_pattern:
                    for restored in (own_removed, other_removed, answer["both_omitted"]):
                        assert restored["restored_the_watch"] and restored["watched_before_after"] == ["written", "written"]
                    assert answer["when_own_omitted_other_stays_a_loss"]["older_watch_before_after"] == ["written", "refused"]
                    assert answer["when_own_omitted_other_stays_a_loss"]["usual_watch_before_after"] == ["written", "written"]
                    assert answer["when_other_omitted_own_stays_a_loss"]["usual_watch_before_after"] == ["written", "refused"]
                    assert all(not res.get("restored_the_watch") for old, res in answer["each_earlier_loss_omitted"].items()
                               if old not in (own, other))
        answers[label] = answer
    deadlines = {}
    for row in rows:
        if not row.role.startswith("retire "):
            continue
        source = row.role.split()[1]
        slot = slots[row.role]
        assert not lost_pairs(live[slot-1], live[slot])
        assert set(row.pair) <= set(rows[slots[source]-1].output)
        (other, tried), _ = get((source,))
        assert len(other) == slot and tried[-1]["status"] == "unavailable" and tried[-1]["role"] == row.role
        deadlines[source] = {"first_use_at_slot": slot, "old_pairs_lost": 0, "blocked_omission": tried[-1]}
    return actual, omitted_tapes, {"named_order": [r.role for r in rows], "all_writes_pass_K1_K2_K3": len(receipts),
                                   "odd_loss_slots": [slots[x] for x in watches if int(x[1:]) % 2],
                                   "even_loss_slots": [slots[x] for x in watches if int(x[1:]) % 2 == 0], "losses": answers,
                                   "actual_receipt_spends": deadlines}


def full_match(a, b):
    return READER.REPLAY.compare_whole(a, b)


def comparisons(rows_a, rows_b, states_a, states_b, omitted_a, omitted_b):
    prefix_b = {frozenset(r.role for r in rows_b[:i]): i for i in range(len(rows_b)+1)}
    matching = {i: prefix_b[roles] for i in range(3, len(rows_a)+1)
                if (roles := frozenset(r.role for r in rows_a[:i])) in prefix_b}
    actual = {i: full_match(states_a[i], states_b[j]) for i, j in matching.items()}
    omitted = {}
    for k in omitted_a.keys() & omitted_b.keys():
        a, _ = omitted_a[k]
        b, _ = omitted_b[k]
        if len(a) == len(rows_a)+1 and len(b) == len(rows_b)+1:
            omitted["+".join(k)] = full_match(a[-1], b[-1])
    return {"actual_matching_cuts": actual, "omission_relations_at_final_cut": dict(sorted(omitted.items()))}


def run(n, pilot):
    seed = R.POLICY.seed()
    rows, watches = plan(n)
    regular, omitted, default = inspect(seed, rows, watches)
    answer = {"rows_by_role": {r.role: r.row for r in rows}, "equal_intervals": default}
    if pilot:
        return answer
    for label, phase in (("odd_role_unequal", 0), ("even_role_unequal", 1), ("nearby_loss_swap", 0)):
        changed = interleave(rows, n, phase)
        if label == "nearby_loss_swap":
            changed = swap_adjacent_losses(changed, 4)
        states, omissions, rendition = inspect(seed, changed, watches, label != "nearby_loss_swap")
        rendition["matching_with_equal_intervals"] = comparisons(rows, changed, regular, states, omitted, omissions)
        answer[label] = rendition
    extra_n = min(n, 7)
    renewed_rows, renewed_watches = plan(extra_n, renewed=True)
    renewed = interleave(renewed_rows, extra_n, 0)
    _, _, answer["renewed_watches"] = inspect(seed, renewed, renewed_watches)
    expired = retire(renewed, extra_n)
    _, _, answer["renewed_watches_and_actual_expiries"] = inspect(seed, expired, renewed_watches)
    answer["expiry_rows_by_role"] = {r.role: r.row for r in expired if r.role.startswith("retire ")}
    return answer


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(3 if args.pilot else 9, args.pilot), indent=2))
