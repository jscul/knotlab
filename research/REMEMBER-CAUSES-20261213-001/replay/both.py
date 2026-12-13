"""Two expansions on both sides of one daughter, with named omission tests."""

import argparse
import json
import sys
from dataclasses import dataclass
from itertools import combinations

from check import BASE, R, parity_support, seed_check


@dataclass(frozen=True)
class Cell:
    left: tuple
    pair: tuple
    a_fours: tuple
    b_fours: tuple
    a_tip: tuple
    b_tip: tuple
    e_slot: int
    g_slot: int
    g_receipt: tuple
    q_return: tuple = ()
    q_slot: int | None = None

    @property
    def right_names(self):
        return self.pair + self.a_tip + self.b_tip + sum(self.a_fours + self.b_fours, ())

    @property
    def remaining_after_g(self):
        return self.a_fours[:2] + self.b_fours[:2] + (self.a_fours[2][1:], self.b_fours[2][1:])


def schedule(generations):
    add = BASE.birth_factory()
    rows, watched, cells = [], {}, []

    def emit(label, pair):
        birth = add(label, pair)
        rows.append(birth)
        return birth.output

    for i, pair in enumerate(BASE.SHORT_OPEN, 1):
        q = emit(f"seed opening {i}", pair)

    def nested_doubles(tip, label):
        fours = []
        for j in range(1, 4):
            fours.append(tip[2:])
            tip = emit(f"{label}{j}", tip[:2])
        return tuple(fours), tip

    for i in range(1, generations + 1):
        p = f"cell {i}"
        b = emit(f"{p} B", q[:2])
        left = emit(f"{p} L", q[2:4])
        right = emit(f"{p} R", q[4:])
        k = emit(f"{p} K", b[:2])
        s = emit(f"{p} S", b[2:4])
        t = emit(f"{p} I", k[:2])
        w = emit(f"{p} W", (b[4], k[2]))
        emit(f"{p} J", (t[0], w[0]))

        a0 = emit(f"{p} A0 on R", right[:2])
        b0 = emit(f"{p} B0 on R", right[2:4])
        a_fours, a_tip = nested_doubles(a0, f"{p} A")
        b_fours, b_tip = nested_doubles(b0, f"{p} second B")
        pair = right[4:]
        emit(f"e{i}", (s[0], k[3]))
        e_slot = len(rows)
        watched[f"e{i}"] = (e_slot, (left[0], a_tip[0]))
        receipt = emit(f"G{i}", (a_fours[2][0], b_fours[2][0]))
        g_slot = len(rows)
        watched[f"G{i}"] = (g_slot, (pair[0], a_tip[0]))

        # The pilot also checks the return that would feed the next cell.
        next_q, q_slot = (), None
        if i == 1:
            emit(f"{p} cross first and second fours", (a_fours[1][0], a_fours[0][0]))
            next_q = emit("next Q", a_fours[1][1:3])
            q, q_slot = next_q, len(rows)
        cells.append(Cell(left, pair, a_fours, b_fours, a_tip, b_tip, e_slot, g_slot, receipt, next_q, q_slot))
    return tuple(rows), tuple(cells), watched


def check_body(e_after, g_after, cell):
    assert BASE.FAN.mixed_factor(e_after, (cell.left,), 0) == 30
    right = tuple(sorted(cell.right_names))
    assert len(right) == 38
    BASE.FAN.local_factor(e_after, right)
    assert BASE.FAN.mixed_factor(g_after, (cell.pair,), 1) == 2
    r1, r2, t1, t2, r3, t3 = cell.remaining_after_g
    a_tip, b_tip, receipt = cell.a_tip, cell.b_tip, cell.g_receipt
    ordinary = (r1, r2, t1, t2, a_tip, b_tip, receipt)
    body = tuple(sorted(sum(ordinary, ()) + r3 + t3))
    assert len(body) == 40
    diagram, table = BASE.FAN.local_factor(g_after, body)
    expected = diagram.all((
        *(diagram.weight(g, range(1, len(g))) for g in ordinary),
        diagram.either(diagram.weight(r3, (1, 2)), diagram.parity(a_tip, 0)),
        diagram.either(diagram.weight(t3, (1, 2)), diagram.parity(b_tip, 0)),
        diagram.parity(body, 0),
    ))
    assert table == expected
    assert R.FIRST.READER.meeting_pairs(diagram, table, body) == set(combinations(body, 2))
    return {"right_factor_after_e": right, "left_is_mixed_even_after_e": cell.left,
            "G_releases_opposite_pair": cell.pair, "forty_names_after_G": body,
            "forty_name_missing_words": diagram.count(table, body), "forty_name_offers": 780}


def observe(cuts, watched):
    return {key: {"slot": i, "pair": pair, "before_after": [BASE.read(cuts[i - 1], pair), BASE.read(cuts[i], pair)]}
            for key, (i, pair) in watched.items() if i < len(cuts)}


def omitted_tape(seed, rows, watched, label):
    cuts, receipts = BASE.turn(seed, rows, (label,))
    first_block = None if len(cuts) == len(rows) + 1 else {"slot": len(cuts), **receipts[-1]}
    return cuts, {"through_slot": len(cuts) - 1, "first_block": first_block, "watches": observe(cuts, watched)}


def fresh_controls(rows, actual, omitted, watched):
    result = {}
    for label, (i, (a, b)) in watched.items():
        receipt = rows[i - 1].output
        pairs = ((receipt[0], b), (a, receipt[0]))
        expected = ("refused", "refused") if label.startswith("e") else ("written", "refused")
        substitutions = [BASE.read(actual[i], pair, want) for pair, want in zip(pairs, expected)]
        BASE.read(actual[-1], receipt[:2], "written")
        wrong = R.step("trial using the omitted receipt", receipt[:2], 8100)
        _, missing = omitted[label][-1].attempt(wrong)
        assert missing["status"] == "unavailable" and missing["unavailable_names"] == list(receipt[:2])
        result[label] = {"fresh_substitutions": list(zip(pairs, substitutions)),
                         "internal_receipt_offer_on_actual_tape": receipt[:2], "omission_receipt_trial": missing}
    return result


def return_test(cell, actual, omitted):
    source, slot = cell.q_return, cell.q_slot
    assert BASE.FAN.mixed_factor(actual[slot], (source,), 0) == 30
    assert BASE.FAN.mixed_factor(omitted["e1"][slot], (source,), 0) == 30
    held_g = omitted["G1"][slot]
    d, source_missing = R.missing_diagram(held_g)
    local, projected = R.FIRST.project(d, source_missing, set(source))
    assert projected == local.weight(source, range(1, 6)) and local.count(projected, source) == 62
    assert parity_support(held_g, (source,)) == ["0", "1"]
    return {"independent_even_six_actual_and_e1_omitted": source, "first_cut": slot,
            "missing_words_with_G1_omitted": 62, "parities_with_G1_omitted": [0, 1]}


def run(generations):
    rows, cells, watched = schedule(generations)
    seed = R.POLICY.seed()
    actual, receipts = BASE.turn(seed, rows)
    assert len(actual) == len(rows) + 1, receipts[-1]
    assert BASE.FAN.mixed_factor(actual[5], (R.fresh(33),), 0) == 30
    read_actual = observe(actual, watched)
    assert all(row["before_after"] == ["written", "refused"] for row in read_actual.values())

    omitted, summaries = {}, {}
    for label in watched:
        cuts, info = omitted_tape(seed, rows, watched, label)
        assert info["first_block"] is None, (label, info["first_block"])
        BASE.row_correspondence(actual[-1], cuts[-1], (rows[watched[label][0] - 1],))
        assert all(row["before_after"][0] == "written" for row in info["watches"].values())
        omitted[label], summaries[label] = cuts, info

    adjacent = list(zip(watched, list(watched)[1:]))
    for previous, later in adjacent:
        assert summaries[previous]["watches"][later]["before_after"] == ["written", "written"], (previous, later)
    shortcuts = []
    for i, earlier in enumerate(watched):
        for later in list(watched)[i + 2:]:
            if summaries[earlier]["watches"][later]["before_after"][1] == "written":
                shortcuts.append((earlier, later))
    return_info = return_test(cells[0], actual, omitted)

    block = None
    if generations == 2:
        _, control = omitted_tape(seed, rows, watched, "next Q")
        block = control["first_block"]
        assert block["slot"] == cells[0].q_slot + 1 and block["status"] == "unavailable"
        assert block["unavailable_names"] == list(cells[0].q_return[:2])
    return {"physical_seed": seed_check(), "actual_births": len(rows), "actual_rows": [r.row for r in rows],
            "actual_watches": read_actual, "all_named_single_omissions": summaries,
            "adjacent_restorations": adjacent, "earlier_shortcuts": shortcuts,
            "physical_parts": [check_body(actual[c.e_slot], actual[c.g_slot], c) for c in cells],
            "return_to_Q": return_info, "fresh_controls": fresh_controls(rows, actual, omitted, watched),
            "missing_return_producer_control": block}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true", help="one enlarged daughter, through the new Q")
    args = parser.parse_args()
    sys.setrecursionlimit(max(sys.getrecursionlimit(), 6000))
    print(json.dumps(run(1 if args.pilot else 2), indent=2))
