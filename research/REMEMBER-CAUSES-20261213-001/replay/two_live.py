"""One four-origin loss with both the earlier and the new receipts still active."""

import argparse
import json
from itertools import product

from check import BASE, R, legal_tape, seed_check, watch


def setup():
    add = BASE.birth_factory()
    rows = []

    def emit(label, pair):
        birth = add(label, pair)
        rows.append(birth)
        return birth.output

    for i, pair in enumerate(BASE.SHORT_OPEN, 1):
        q = emit(f"opening {i}", pair)
    tip = emit("first Q double", q[:2])
    b = emit("other Q double", q[2:4])
    fours = []
    for i in range(1, 5):
        fours.append(tip[2:])
        tip = emit(f"advance to tip {i}", tip[:2])
    r1, r2, r3, r4 = fours
    d = emit("G", (tip[0], b[0]))
    g_slot = len(rows)
    z1 = emit("cross first two fours", (r1[0], r2[0]))
    z2 = emit("cross last two fours", (r3[0], r4[0]))
    e = emit("e", (r4[1], z1[0]))
    before_parts = tuple(r[1:] for r in fours) + (tip[1:], b[1:], d, z1, z2)
    after_parts = tuple(r[1:] for r in fours[:3]) + (tip[1:], b[1:], d, z1[1:], z2, e)
    names = {"starting_Q": q, "original_pair": q[4:], "separate_pair_at_e": r4[2:], "old_receipt": d,
             "new_receipt": e, "first_watch": (q[4], tip[1]), "g_slot": g_slot,
             "later_watch": (r4[3], b[1]), "other_surviving_watch": (r4[2], b[2]),
             "before_parts": before_parts, "after_parts": after_parts}
    return tuple(rows), names


def complete_part(state, groups, size):
    names = tuple(sorted(sum(groups, ())))
    assert len(names) == size
    count = BASE.FAN.mixed_factor(state, groups, 0)
    parts = BASE.FAN.permission_parts(state)
    assert frozenset(names) in parts
    return {"names": names, "size": size, "missing_words": count, "internal_offers": size * (size - 1) // 2,
            "global_part_sizes": sorted(map(len, parts))}


def actual_losses(before, after):
    def menu(state):
        d, missing = R.missing_diagram(state)
        return R.FIRST.READER.meeting_pairs(d, missing, state.live)

    return sum(set(pair) <= after.live for pair in menu(before) - menu(after))


def run(pilot):
    seed = R.POLICY.seed()
    rows, p = setup()
    retained = rows[:-1] if pilot else rows
    actual = legal_tape(seed, retained)
    assert BASE.FAN.mixed_factor(actual[5], (p["starting_Q"],), 0) == 30
    assert BASE.FAN.mixed_factor(actual[p["g_slot"]], (p["original_pair"],), 1) == 2
    result = {"physical_seed": seed_check(), "births_checked": len(retained),
              "actual_rows": [r.row for r in retained],
              "first_loss": watch(actual, p["g_slot"], p["first_watch"], "refused"),
              "actual_part_before_e": complete_part(actual[len(rows) - 1], p["before_parts"], 40)}
    if pilot:
        return result

    omit_g = legal_tape(seed, rows, ("G",))
    omit_e = legal_tape(seed, rows, ("e",))
    BASE.row_correspondence(actual[-1], omit_g[-1], (rows[p["g_slot"] - 1],))
    BASE.row_correspondence(actual[-1], omit_e[-1], (rows[-1],))

    slot = len(rows)
    watches = (p["later_watch"], p["other_surviving_watch"])
    d, e = p["old_receipt"], p["new_receipt"]
    assert BASE.FAN.mixed_factor(actual[-1], (p["separate_pair_at_e"],), 1) == 2
    new_part = complete_part(actual[-1], p["after_parts"], 42)
    assert set(d + e) <= set(new_part["names"])
    for pair in product(d, e):
        BASE.read(actual[-1], pair, "written")

    a, b = p["later_watch"]
    fresh = [BASE.read(actual[-1], (e[0], b), "written"), BASE.read(actual[-1], (a, e[0]), "refused")]
    absent = [(label, BASE.read(tape[-1], receipt[:2], "unavailable"))
              for label, tape, receipt in (("G", omit_g, d), ("e", omit_e, e))]
    _, receipts = BASE.turn(seed, rows, ("cross first two fours",))
    blocked = receipts[-1]
    assert blocked["role"] == "e" and blocked["status"] == "unavailable"
    assert blocked["unavailable_names"] == [rows[-3].output[0]]

    omit_two = legal_tape(seed, rows, ("cross last two fours",))
    BASE.row_correspondence(actual[-1], omit_two[-1], (rows[-2],))
    assert actual_losses(actual[-4], actual[-3]) == 0
    assert actual_losses(actual[-3], actual[-2]) == 0

    result.update(actual_part_after_e=new_part, actual_separate_pair_at_e=p["separate_pair_at_e"],
                  read_actual=[watch(actual, slot, pair, "refused") for pair in watches],
                  skipped_G_positive_precondition=watch(omit_g, p["g_slot"], p["first_watch"], "written"),
                  G_omitted=[watch(omit_g, slot, pair, "written") for pair in watches],
                  e_omitted=[watch(omit_e, slot, pair, "written") for pair in watches],
                  earlier_nonlosing_cross_omitted=[watch(omit_two, slot, pair, "written") for pair in watches],
                  actual_lost_offers_at_e=actual_losses(actual[-2], actual[-1]),
                  old_and_new_receipts=[d, e], literal_offers_between_receipts=36,
                  fresh_substitutions_at_e=fresh, absent_receipt_controls=absent, missing_preparation_control=blocked)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true", help="stop after preparing the forty-name part")
    args = parser.parse_args()
    print(json.dumps(run(args.pilot), indent=2))
