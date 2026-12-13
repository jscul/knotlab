"""Move a fixed loss after its two later preparations on identical names."""

import argparse
import json

from check import BASE, R, READER, Cut, literal_watch, lost_pairs, pair, score, two_live


def reads(cuts, slot, watched):
    return {"slot": slot, "pair": pair(*watched),
            "before_after": [literal_watch(state, watched) for state in cuts[slot-1:slot+1]]}


def run(pilot):
    seed = R.POLICY.seed()
    rows, names = two_live.setup()
    assert names["g_slot"] == 12 and len(rows) == 15
    g, first, second, e = rows[11:]
    moved = rows[:11] + (first, second, g, e)
    assert set(g.row).isdisjoint(first.row + second.row)
    if pilot:
        early, receipts = BASE.turn(seed, moved[:12])
        assert len(early) == 13
        return {"last_row": moved[11].row, "K1_K2_K3": receipts[-1]["whole_K1_K2_K3"]}

    actual = two_live.legal_tape(seed, rows)
    postponed = two_live.legal_tape(seed, moved)
    assert tuple(r for r in rows if r != g) == tuple(r for r in moved if r != g)
    omitted = two_live.legal_tape(seed, moved, ("G",))
    compare = READER.REPLAY.compare_whole
    equal = {slot: compare(actual[slot], postponed[slot]) for slot in (14, 15)}
    g_counts = {}
    watched = pair(*names["first_watch"])
    for label, cuts, slot in (("original", actual, 12), ("postponed", postponed, 14)):
        before, after = (Cut.of(state) for state in cuts[slot-1:slot+1])
        lost = lost_pairs(before, after)
        assert watched in lost
        g_counts[label] = {"watch": two_live.watch(cuts, slot, watched, "refused"),
                           "lost_survivor_meetings": sorted(lost)}

    omit = {"G": (Cut.of(omitted[-2]), g)}
    original_e = score(Cut.of(actual[-2]), omit, e)
    moved_e = score(Cut.of(postponed[-2]), omit, e)
    assert original_e == moved_e
    assert len(moved_e["lost"]) == 72 and len(moved_e["omissions"]["G"]["restored"]) == 60
    assert pair(*names["later_watch"]) in moved_e["omissions"]["G"]["restored"]
    earlier = {}
    for slot, cross in ((12, first), (13, second)):
        previous, after = (Cut.of(state) for state in postponed[slot-1:slot+1])
        held = two_live.legal_tape(seed, moved[:14], (cross.role,))
        held_before, held_after = (Cut.of(state) for state in held[-2:])
        lost_g = set(g_counts["postponed"]["lost_survivor_meetings"])
        earlier[cross.role] = {"rows_slot": slot, "actual_lost_meetings": sorted(lost_pairs(previous, after)),
                               "postponed_G_watch_if_this_cross_is_omitted": reads(held, 14, watched),
                               "G_lost_meetings_restored": sorted(lost_g & held_before.offers & held_after.offers)}
    return {"seed": two_live.seed_check(), "original_last_four_rows": [r.row for r in rows[11:]],
            "postponed_last_four_rows": [r.row for r in moved[11:]], "same_named_relations": equal,
            "G": g_counts, "e_same_named_loss_and_restoration": moved_e, "earlier_crosses": earlier}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(args.pilot), indent=2))
