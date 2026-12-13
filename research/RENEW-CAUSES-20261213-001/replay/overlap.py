"""Three earlier losses on one tape and an expiry on just one receipt."""

import argparse
import json
from dataclasses import dataclass
from itertools import product

from check import BASE, R, READER, Cut, literal_watch, lost_pairs, pair, two_live


@dataclass(frozen=True)
class Round:
    label: str
    slot: int
    entrance: tuple[int, ...]
    c: tuple[int, ...]
    d: tuple[int, ...]
    receipt: tuple[int, ...]

    @property
    def watch(self):
        return pair(self.c[0], self.d[0])


def plan():
    add = BASE.birth_factory()
    rows, rounds = [], []

    def emit(label, inputs):
        birth = add(label, inputs)
        rows.append(birth)
        return birth.output

    for j, inputs in enumerate(BASE.SHORT_OPEN, 1):
        q = emit(f"opening {j}", inputs)
    assert q == tuple(range(33, 39))
    for j in range(1, 4):
        b = emit(f"round {j} B", q[:2])
        d = emit(f"round {j} D", q[2:4])
        c = emit(f"round {j} C", q[4:])
        i = emit(f"round {j} I", b[:2])
        s = emit(f"round {j} S", b[2:4])
        t = emit(f"round {j} T", i[:2])
        w = emit(f"round {j} W", (b[4], i[2]))
        emit(f"round {j} J", (t[0], w[0]))
        h = emit(f"h{j}", (s[0], i[3]))
        rounds.append(Round(f"h{j}", len(rows), q, c, d, h))
        q = d

    a = emit("terminal first double", q[:2])
    b = emit("terminal second double", q[2:4])
    last = emit("terminal cross", (a[0], b[0]))
    external = add("service only H2", rounds[1].receipt[:2])
    final_watch = pair(q[4], a[1])
    fresh = {"written": pair(a[1], last[0]), "refused": pair(q[4], last[0])}
    assert [r.slot for r in rounds] == [14, 23, 32] and len(rows) == 35
    return tuple(rows), tuple(rounds), external, final_watch, fresh


def read_word_projection(state, group):
    diagram, missing = R.missing_diagram(state)
    local, projected = R.FIRST.project(diagram, missing, group)
    result = [k for k in range(len(group) + 1) if local.both(projected, local.weight(group, (k,)))]
    assert projected == local.weight(group, result)
    return result


def parity_support(state, groups):
    diagram, missing = R.missing_diagram(state)
    return ["".join(map(str, bits)) for bits in product((0, 1), repeat=len(groups))
            if diagram.all((missing, *(diagram.parity(g, bit) for g, bit in zip(groups, bits, strict=True))))]


def legal(seed, rows):
    cuts, receipts = BASE.turn(seed, rows)
    assert len(cuts) == len(rows) + 1, receipts[-1]
    return cuts, receipts


def one_omission(actual, rows, source):
    start = source.slot - 1
    cuts, receipts = BASE.turn(actual[start], rows[start:], (source.label,))
    return actual[:start] + cuts, receipts


def high_watch(cuts, mark, expected):
    return two_live.watch(cuts, mark.slot, mark.watch, expected)


def actual_trace(cuts, rounds, end, final_watch, fresh):
    marks = {}
    for r in rounds:
        earlier = cuts[r.slot - 9]
        assert BASE.FAN.mixed_factor(earlier, (r.entrance,), 0) == 30
        assert BASE.FAN.mixed_factor(cuts[r.slot], (r.c,), 0) == 30
        assert BASE.FAN.mixed_factor(cuts[r.slot], (r.d,), 0) == 30
        before, after = (Cut.of(state) for state in cuts[r.slot - 1:r.slot + 1])
        disappearing = lost_pairs(before, after)
        assert {pair(a, b) for a in r.c for b in r.d} <= disappearing
        marks[r.label] = {"loss": high_watch(cuts, r, "refused"),
                          "lost_survivor_meetings": len(disappearing), "all_36_CD_pairs_lost": True,
                          "daughter_parities_before": parity_support(before.state, (r.c, r.d)),
                          "daughter_parities_after": parity_support(after.state, (r.c, r.d))}
    before, after = (Cut.of(state) for state in cuts[end-1:end+1])
    disappearing = lost_pairs(before, after)
    assert final_watch in disappearing
    fresh_readings = {status: literal_watch(after.state, names) for status, names in fresh.items()}
    assert all(want == found for want, found in fresh_readings.items())
    return marks, {"loss": two_live.watch(cuts, end, final_watch, "refused"), "fresh_trials": fresh,
                   "lost_survivor_meetings": sorted(disappearing)}


def omission_answer(rows, actual, rounds, source, final_watch, actual_final_lost, external=None):
    alternate, attempts = one_omission(actual, rows, source)
    if len(alternate) != len(rows) + 1:
        assert external is not None and attempts[-1]["role"] == external.role
        assert source.label == "h2" and attempts[-1]["status"] == "unavailable"
        assert attempts[-1]["unavailable_names"] == sorted(external.pair)
        return {"last_completed_slot": len(alternate) - 1, "blocked": attempts[-1]}

    erased = rows[source.slot - 1]
    BASE.row_correspondence(actual[-1], alternate[-1], (erased,))
    tests = {target.label: high_watch(alternate, target, "written")
             for target in rounds if target.slot > source.slot}
    entrance = read_word_projection(alternate[rounds[-1].slot], rounds[-1].d)
    assert entrance == [1, 2, 3, 4, 5]
    before, after = (Cut.of(state) for state in alternate[-2:])
    restored = set(actual_final_lost) & before.offers & after.offers
    assert final_watch in restored
    return {"later_highs": tests, "terminal_entrance_missing_weights": entrance,
            "terminal": two_live.watch(alternate, len(rows), final_watch, "written"),
            "all_restored_terminal_meetings": sorted(restored),
            "retained_births_through_test": len(rows) - 1}


def run(pilot):
    seed = R.POLICY.seed()
    rows, rounds, external, final_watch, fresh = plan()
    if pilot:
        rounds = rounds[:2]
        prefix = rows[:rounds[-1].slot]
        states, _ = legal(seed, prefix)
        alternative, _ = one_omission(states, prefix, rounds[0])
        return {"first_two_actual_highs": [high_watch(states, r, "refused") for r in rounds],
                "second_high_with_h1_omitted": high_watch(alternative, rounds[-1], "written")}

    actual, paid_receipts = legal(seed, rows)
    assert set().union(*(set(r.receipt) for r in rounds)) <= actual[-1].live
    highs, terminal = actual_trace(actual, rounds, len(rows), final_watch, fresh)
    assert read_word_projection(actual[rounds[-1].slot], rounds[-1].d) == [2, 4]
    entries = {r.label: omission_answer(rows, actual, rounds, r, final_watch, terminal["lost_survivor_meetings"])
               for r in rounds}

    slot = rounds[-1].slot
    outside_before = Cut.of(actual[slot])
    parts = READER.components(outside_before.state.live, outside_before.offers)
    external_part = next(p for p in parts if external.pair[0] in p)
    assert set(external.pair) <= set(external_part) and set(external_part).isdisjoint(rounds[-1].d)
    expired = rows[:slot] + (external,) + rows[slot:]
    expired_actual, expired_receipts = legal(seed, expired)
    assert set(rounds[0].receipt + rounds[2].receipt) <= expired_actual[-1].live
    assert set(rounds[1].receipt) - expired_actual[-1].live == set(external.pair)
    _, expired_terminal = actual_trace(expired_actual, rounds, len(expired), final_watch, fresh)
    assert terminal["lost_survivor_meetings"] == expired_terminal["lost_survivor_meetings"]
    expired_entries = {r.label: omission_answer(expired, expired_actual, rounds, r, final_watch,
                                                expired_terminal["lost_survivor_meetings"], external)
                       for r in rounds}
    assert expired_entries["h1"]["all_restored_terminal_meetings"] == entries["h1"]["all_restored_terminal_meetings"]
    assert expired_entries["h3"]["all_restored_terminal_meetings"] == entries["h3"]["all_restored_terminal_meetings"]
    assert "blocked" in expired_entries["h2"]
    return {"seed": two_live.seed_check(), "actual_rows": [r.row for r in rows],
            "actual_K1_K2_K3": [r["whole_K1_K2_K3"] for r in paid_receipts],
            "actual_highs": highs, "terminal": terminal, "single_omissions": entries,
            "one_private_service": {"slot": slot + 1, "row": external.row,
                                    "separate_part_size": len(external_part), "terminal": expired_terminal,
                                    "service_K1_K2_K3": expired_receipts[slot]["whole_K1_K2_K3"],
                                    "single_omissions": expired_entries}}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(args.pilot), indent=2))
