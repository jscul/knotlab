"""Independent physical check of the nine-birth choices and their omissions."""

import argparse
import importlib.util
import json
from collections import Counter
from dataclasses import dataclass
from itertools import product
from pathlib import Path


HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("older_two_loss_replay", HERE.parent / "replay/check.py")
BASE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(BASE)
R = BASE.R


@dataclass(frozen=True)
class Block:
    preparation: tuple
    high: object
    low: object
    next_source: tuple
    other_six: tuple


def block(q, number):
    first = 1000 + 100*number

    def make(j, role, pair):
        return R.step(f"block {number} {role}", pair, first+6*j)

    b = make(0, "B", q[:2])
    d = make(1, "D", q[2:4])
    c = make(2, "C", q[4:])
    p = make(3, "P", b.output[:2])
    s = make(4, "S", b.output[2:4])
    t = make(5, "T", p.output[:2])
    w = make(6, "W", (b.output[4], p.output[2]))
    j = make(7, "J", (t.output[0], w.output[0]))
    high = make(8, "high X", (s.output[0], p.output[3]))
    low = make(8, "low L", (j.output[0], p.output[4]))
    return Block((b, d, c, p, s, t, w, j), high, low, d.output, c.output)


def start():
    pair = BASE.SEED.start()
    state = BASE.PHYSICAL.State.initial(pair.tapes[0])
    q = pair.Q
    offers, _ = BASE.complete_menu(state)
    assert all(not (set(p) & set(q)) or set(p) <= set(q) for p in offers)
    d, missing = R.missing_diagram(state)
    local, h = R.FIRST.project(d, missing, set(q))
    assert h == local.weight(q, (2, 4))
    return state, q


def write_all(state, births):
    receipts = []
    for birth in births:
        state, receipt = R.write(state, birth)
        receipts.append(receipt)
    return state, receipts


def both_orders(state, a, b, expected):
    assert len(set(a.pair + b.pair)) == 4 and set(a.output).isdisjoint(b.output)
    endings = []
    verdicts = []
    for first, last in ((a, b), (b, a)):
        child, opened = R.attempt(state, first)
        assert child is not None
        end, following = R.attempt(child, last)
        assert (end is not None) == expected
        endings.append(end)
        verdicts.append([opened["whole_K1_K2_K3"], following["whole_K1_K2_K3"]])
    if expected:
        assert R.exact_equality(*endings)
    return {"pairs": [a.pair, b.pair], "joint": expected, "K1_K2_K3_in_both_orders": verdicts}


def watch(state, shape, expected, literal=False):
    reading = BASE.watch(state, (shape.other_six, shape.next_source), literal_all=literal)
    assert reading["offers"] == expected
    return reading


def pair_control(state, pair, expected=None):
    _, receipt = BASE.try_write(state, R.step("fresh-pair control", pair, 9200))
    if expected is not None:
        assert receipt["status"] == expected
    return receipt


def choice_details(state, q, number, odd, literal):
    assert BASE.parity_support(state, q) == ([0, 1] if odd else [0])
    shape = block(q, number)
    board, prepared = write_all(state, shape.preparation)
    assert not set(q) & board.live
    before = watch(board, shape, 36, literal=literal)
    low_shadow = R.step("other decision's separate output", shape.low.pair, 9000)
    joint_choices = both_orders(board, shape.high, low_shadow, False)
    watched = R.step("pay a representative of C against D", (shape.other_six[0], shape.next_source[0]), 9100)
    joint_with_watch = [both_orders(board, shape.high, watched, odd), both_orders(board, shape.low, watched, True)]

    children, detail = [], []
    for v, birth in enumerate((shape.high, shape.low)):
        child, paid = R.write(board, birth)
        flexible = odd or v == 1
        reading = watch(child, shape, 36 if flexible else 0, literal=literal)
        assert BASE.parity_support(child, shape.next_source) == ([0, 1] if flexible else [0])
        children.append(child)
        detail.append({"paid": paid, "comparison": reading, "D_supports_odd": flexible})
        if literal:
            newborn = birth.output
            detail[-1]["fresh_pairs"] = [pair_control(child, (newborn[0], shape.other_six[0])),
                                          pair_control(child, (newborn[0], shape.next_source[0])),
                                          pair_control(child, newborn[:2], "written")]
            if flexible:
                after_watch, _ = R.write(child, watched)
                next_birth = block(shape.next_source, number+1).preparation[0]
                _, blocked = BASE.try_write(after_watch, next_birth)
                assert blocked["status"] == "unavailable" and blocked["unavailable_names"] == [shape.next_source[0]]
                detail[-1]["paying_watched_pair_then_attempting_next_first_birth"] = blocked

    return children, shape, {"incoming_supports_odd": odd, "preparation": prepared, "before_choice": before,
                            "competing_choices": joint_choices, "choices_with_watched_pair": joint_with_watch,
                            "choices_in_X_L_order": detail}


def census(seed, q, max_depth):
    out = {}
    counts = Counter()

    def explore(state, source, word, earlier_c):
        if len(word) == max_depth:
            return
        number = len(word)+1
        children, shape, receipt = choice_details(state, source, number, "L" in word, literal=len(word) <= 1)
        for label, child in zip("XL", children):
            assert earlier_c <= child.live and set(shape.other_six + shape.next_source) <= child.live
            counts[number] += 1
            explore(child, shape.next_source, word+label, earlier_c | set(shape.other_six))
        out[word or "before_first"] = receipt

    explore(seed, q, "", set())
    assert all(counts[k] == 2**k for k in range(1, max_depth+1))
    return {"completed_words_per_length": dict(sorted(counts.items())), "prefixes_before_choices": out}


def held_history(seed, q, length, change=None, omit_j=None):
    state = seed
    readings = []
    old_c = set()
    for n in range(1, length+1):
        shape = block(q, n)
        preparation = shape.preparation[:-1] if omit_j == n else shape.preparation
        state, _ = write_all(state, preparation)
        watch(state, shape, 36)
        related = change is not None and n >= change[0]
        if change == (n, "omit"):
            pass
        else:
            selected = shape.low if change == (n, "low") else shape.high
            state, _ = R.write(state, selected)
        readings.append(watch(state, shape, 36 if related else 0))
        assert old_c <= state.live and set(shape.next_source) <= state.live
        old_c.update(shape.other_six)
        q = shape.next_source
    return state, readings


def interventions(seed, q, depth):
    out = {}
    for k in range(1, depth+1):
        high, _ = held_history(seed, q, k)
        cases = []
        for j, kind in product(range(1, k+1), ("omit", "low")):
            actual, reads = held_history(seed, q, k, (j, kind))
            place = len(seed.roster) + 9*j-1
            expected = high.roster[:place] + high.roster[place+1:]
            original = high.roster[place]
            if kind == "omit":
                assert actual.roster == expected
                change = None
            else:
                r = actual.roster[place]
                assert r[2:] == original[2:] and r[:2] != original[:2]
                assert actual.roster[:place] + actual.roster[place+1:] == expected
                change = r
            cases.append({"block": j, "change": kind, "original_row": original, "new_row": change,
                          "across_C_D_counts": [r["offers"] for r in reads]})
        out[k] = cases
    return out


def nondecision(seed, q):
    high, _ = held_history(seed, q, 2)
    held, reads = held_history(seed, q, 2, omit_j=1)
    place = len(seed.roster) + 7
    assert held.roster == high.roster[:place] + high.roster[place+1:]
    first = block(q, 1)
    without_j, _ = write_all(seed, first.preparation[:-1])
    low = pair_control(without_j, first.low.pair, "unavailable")
    assert low["unavailable_names"] == [first.preparation[-1].output[0]]
    return {"omitted_nondecision_row": high.roster[place], "all_other_high_rows_kept": True,
            "retained_refusals": [r["offers"] for r in reads], "trying_low_without_its_parent": low}


def run(depth, pilot):
    seed, q = start()
    if pilot:
        return census(seed, q, 1)
    return {"exact_choices": census(seed, q, depth), "matched_interventions": interventions(seed, q, depth),
            "nondecision_omission": nondecision(seed, q)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--depth", type=int, default=5, choices=range(1, 6))
    args = parser.parse_args()
    print(json.dumps(run(args.depth, args.pilot), indent=2))
