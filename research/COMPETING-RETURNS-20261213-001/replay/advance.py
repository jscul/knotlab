"""Named tests of two successors of the same advanced loss."""

import argparse
import json
import sys
from pathlib import Path


PRIOR = Path(__file__).resolve().parents[2] / "PAY-RETURNS-20261213-001/replay"
sys.path.insert(0, str(PRIOR))
try:
    from another import layout
    from replay import BASE, R, READER, Cut, audit_loss, legal, literal_watch, lost_pairs, pair, plan, two_live
finally:
    sys.path.pop(0)


def fixture():
    first, _, _ = plan(0)
    rows = list(first[:14])
    q = tuple(range(45, 51))

    def pay(role, inputs):
        birth = R.step(role, inputs, 9 + 6 * len(rows))
        rows.append(birth)
        return birth.output

    a = pay("Q first double", q[:2])
    b = pay("Q second double", q[2:4])
    w = pay("G", (a[0], b[0]))
    up = pay("first double on A's five", a[1:3])
    vp = pay("second double on A's five", a[3:5])
    u = pay("first advance double", up[1:3])
    v = pay("second advance double", up[3:5])
    fresh = pay("advanced loss", (up[0], vp[0]))
    ready = len(rows)
    passive = vp[1:]
    t = up[5]
    c = pay("C", (u[0], v[0]))
    i = pay("I", passive[:2])
    j = pay("J", passive[2:4])
    d = pay("D", (i[0], j[0]))
    same_cut = len(rows)

    def next_loss(role, five):
        r = pay(f"{role} first double", five[:2])
        s = pay(f"{role} second double", five[2:4])
        fresh_output = pay(role, (r[0], s[0]))
        return pair(r[1], five[4]), pair(r[1], fresh_output[0])

    watch_c, positive_c = next_loss("C return", u[1:])
    watch_d, positive_d = next_loss("D return", i[1:])
    watches = {"h": (45, 51), "G": pair(q[4], a[1]), "advanced loss": pair(t, a[5]),
               "C": pair(t, u[1]), "D": pair(passive[4], i[1]), "C return": watch_c, "D return": watch_d}
    named = {"ready": ready, "matched": same_cut, "B": passive, "t": t, "U": u, "V": v,
             "F": fresh, "twelve": (a[5], b[1:], w), "C sixteen": (u[1:], v[1:], c),
             "D sixteen": (i[1:], j[1:], d),
             "fresh_controls": {"C": pair(c[0], u[1]), "D": pair(d[0], i[1])},
             "later_controls": (positive_c, positive_d)}
    return tuple(rows), watches, named


def parity_factor(state, names, parity, mixed_groups, not_both_odd=None):
    d, missing = BASE.FAN.local_factor(state, names)
    terms = [d.parity(names, parity)]
    terms.extend(d.weight(g, range(1, len(g))) for g in mixed_groups)
    if not_both_odd is not None:
        a, b = not_both_odd
        terms.append(d.negate(d.both(d.parity(a, 1), d.parity(b, 1))))
    assert missing == d.all(terms)
    return d.count(missing, names)


def inspect_order(seed, ordered, watches, named, end_at_match=False):
    actual, _ = legal(seed, ordered)
    slots = {r.role: i for i, r in enumerate(ordered, 1)}
    ready = actual[named["ready"]]
    u, v, b, f = (named[key] for key in ("U", "V", "B", "F"))
    part_24 = (named["t"],) + u + v + b + f
    s, b0, w0 = named["twelve"]
    assert len(part_24) == 24
    factors = {"ready_24": parity_factor(ready, part_24, 0, (u, v, b, f), (u, v)),
               "separated_12": parity_factor(ready, (s,) + b0 + w0, 1, (b0, w0))}
    active_labels = tuple(label for label in watches if label in slots)
    losses = {}
    for label in active_labels:
        slot = slots[label]
        before, after = (Cut.of(s) for s in actual[slot-1:slot+1])
        old_losses = lost_pairs(before, after)
        assert watches[label] in old_losses, (label, watches[label])
        losses[label] = {"actual": two_live.watch(actual, slot, watches[label], "refused"),
                         "all_lost_pairs": sorted(old_losses),
                         "actual_before_part_sizes": sorted(map(len, READER.components(before.state.live, before.offers))),
                         "actual_after_part_sizes": sorted(map(len, READER.components(after.state.live, after.offers))),
                         "earlier_omissions": {}}
    for omitted in active_labels:
        start = slots[omitted]
        tail, receipts = BASE.turn(actual[start-1], ordered[start-1:], (omitted,))
        other = actual[:start-1] + tail
        for label in active_labels:
            slot = slots[label]
            if slot <= start:
                continue
            restoring = audit_loss(actual, ordered, start, other, receipts, (slot, watches[label]),
                                   set(losses[label]["all_lost_pairs"]))
            losses[label]["earlier_omissions"][omitted] = restoring
    for source in ("C", "D"):
        assert losses[source]["earlier_omissions"]["advanced loss"]["watched_meeting_restored"]
        for earlier, result in losses[source]["earlier_omissions"].items():
            if earlier != "advanced loss":
                assert not result["restored_survivor_meetings"]
                assert result["watch_before_after"] == ["written", "refused"]
        if not end_at_match:
            responses = losses[f"{source} return"]["earlier_omissions"]
            assert responses[source]["watched_meeting_restored"]
            assert all(not response["restored_survivor_meetings"]
                       for other, response in responses.items() if other != source)
    at_match = actual[named["matched"]]
    for key in ("C sixteen", "D sixteen"):
        factors[key] = BASE.FAN.mixed_factor(at_match, named[key], 0)
    if not end_at_match:
        assert all(literal_watch(actual[-1], x) == "written" for x in named["later_controls"])
    fresh = {label: {"meeting": meeting, "at_its_birth": literal_watch(actual[slots[label]], meeting),
                     "after_both": literal_watch(at_match, meeting)}
             for label, meeting in named["fresh_controls"].items()}
    assert all(x["at_its_birth"] == x["after_both"] == "written" for x in fresh.values())
    return actual, {"ordered_rows": {r.role: r.row for r in ordered}, "factors": factors,
                    "fresh_controls": fresh, "losses": losses}


def independent_control(seed):
    rows, nodes, splits, _ = layout()
    root, side, principal, *_ = nodes
    expiries = {f"expire {side.name}", f"expire {principal.name}"}
    held = tuple(row for row in rows if row.role not in expiries)
    actual, _ = legal(seed, held)
    slots = {r.role: i for i, r in enumerate(held, 1)}
    matrix = {}
    for source in (side, principal):
        other = two_live.legal_tape(seed, held, (source.name,))
        for owner in (side, principal):
            for target in splits[owner.name]:
                slot = slots[target.name]
                assert two_live.watch(actual, slot, target.watch, "refused")
                wanted = "written" if source == owner else "refused"
                answer = two_live.watch(other, slot, target.watch, wanted)
                matrix.setdefault(source.name, {})[target.name] = answer
    assert root.receipt[:2] == held[slots[f"expire {root.name}"]-1].pair
    return {"results": matrix, "original_common_cause_actually_spent_at": slots[f"expire {root.name}"]}


def run(pilot):
    seed = R.POLICY.seed()
    rows, watches, named = fixture()
    ready, matched = named["ready"], named["matched"]
    if pilot:
        _, first = inspect_order(seed, rows[:matched], watches, named, end_at_match=True)
        return {label: first["losses"][label]["earlier_omissions"] for label in ("C", "D")}
    c_first = rows
    d_first = rows[:ready] + rows[ready+1:matched] + (rows[ready],) + rows[matched:]
    first, results_c = inspect_order(seed, c_first, watches, named)
    second, results_d = inspect_order(seed, d_first, watches, named)
    compare = READER.REPLAY.compare_whole
    return {"C_before_D": results_c, "D_before_C": results_d,
            "actual_equality_after_both": compare(first[matched], second[matched]),
            "actual_equality_after_both_returns": compare(first[-1], second[-1]),
            "independent_branches": independent_control(seed)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(args.pilot), indent=2))
