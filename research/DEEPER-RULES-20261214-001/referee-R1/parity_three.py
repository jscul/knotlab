"""Check the three-gadget parity certificate on the specified hand tape.

The eight-place primitive accepts odd or constant words. No growth engine is
used. The compressed base check works back through the four divergent births.
The physical check uses the one-constant criterion on the full named copies.
"""

from collections import Counter
from itertools import product
import json
from pathlib import Path


RESULTS = Path(__file__).resolve().parents[1] / "results"
FIRST = (327, 333, 339, 345)


def six(first):
    return tuple(range(first, first + 6))


def parity(bits):
    return sum(bits) % 2


def mixed(bits):
    return len(set(bits)) == 2


def outer_witness(third_gate):
    by_name = {7: 0, 8: 1, 13: 0, 14: 1, 36: 0, 37: 0, 38: 1}
    if third_gate:
        by_name.update({26: 0, 32: 0})
        leftover = (range(328, 333), "00100")
        last_word = "100000"
    else:
        by_name.update({25: 0, 26: 1, 31: 0, 32: 1})
        leftover = (range(330, 333), "100")
        last_word = "110000"
    for names, pattern in (leftover, (six(333), "110000"),
                           (six(339), "110000"), (six(345), last_word)):
        by_name.update(zip(names, map(int, pattern)))
    return by_name


def flip(word, *names):
    changed = word.copy()
    for name in names:
        changed[name] ^= 1
    return changed


def compressed_base(w, h):
    """Exact pre-gate restrictions with the three interior parities fixed."""
    held = tuple(w[x] ^ w[y] for x, y in ((13, 14), (19, 20), (31, 32)))
    q1, q2, q3 = (a ^ b for a, b in zip(held, h))
    seed = w[7] ^ w[8]
    middle = w[25] ^ w[26]
    untouched = tuple(w[i] for i in range(33, 39))
    w_parity = parity(untouched)
    qt = middle ^ q3 ^ w_parity
    return (all(a or b for a, b in zip(held, h)) and mixed(untouched)
            and (middle or not q3 or not w_parity)
            and (seed or not q1 or not q2 or not qt)
            and (seed ^ q1 ^ q2 ^ qt) == 1)


def steps(third_gate):
    third_payment = (25, 31) if third_gate else (328, 329)
    return ((34, 35), (19, 33), third_payment, (20, 327))


def old_completions(word, third_gate):
    """Every old orientation for a missing word on a mixed receipt."""
    words = [word]
    for (left, right), first in reversed(tuple(zip(steps(third_gate), FIRST))):
        older = []
        for new in words:
            receipt = six(first)
            letters = [new[n] for n in receipt]
            assert mixed(letters)
            kept = {n: bit for n, bit in new.items() if n not in receipt}
            old_pair_sum = 1 ^ parity(letters)
            for value in (0, 1):
                older.append({**kept, left: value, right: value ^ old_pair_sum})
        words = older
    return words


def all_true_cut():
    """The four old orientations at G1 and G2 on seed and group parities."""
    possible = set()
    for s, q1, q2, qt in product(range(2), repeat=4):
        feasible = True
        for change1, change2 in product(range(2), repeat=2):
            a, b = s ^ change1, q1 ^ change1
            c, d = q2 ^ change2, qt ^ change2
            feasible &= (a ^ b ^ c ^ d) == 1 and (a or not (b and c and d))
        if feasible:
            possible.add(s ^ q1)
    assert possible == {0}
    return sorted(possible)


def make_physical(ways, base, third_gate):
    """Issue the literal names. A B contribution's matching moves only private names."""
    tape = [tuple(range(1, 9))]
    live = set(tape[0])

    def pay(pair):
        assert len(set(pair)) == 2 and set(pair) <= live
        fresh = six(9 + 6 * (len(tape) - 1))
        tape.append(tuple(pair) + fresh)
        live.difference_update(pair)
        live.update(fresh)
        return fresh

    def put_mixed(word, names, desired):
        for n, bit in zip(names, (1, 1 ^ desired) + (0,) * (len(names) - 2)):
            word[n] = bit

    prelude = [pay(pair) for pair in base["prelude"]]
    inside = {}
    # Two finished joins contribute odd plus odd to each interior.
    for i, wanted in enumerate((0, 1, int(third_gate))):
        both = ways[2*i:2*i+2]
        local = [int(w == "B") for w in both]
        if parity(local) != wanted:
            local[both.index("A")] = 1
        for j, (way, weight) in enumerate(zip(both, local)):
            names = prelude[base["contrib"][2*i+j]]
            older = pay(names[:2])
            if way == "A":
                newer = pay(names[2:4])
                put_mixed(inside, older, 0)
                put_mixed(inside, newer, weight)
            else:
                assert weight == 1
                newer = pay((names[2], older[0]))
                inside[names[3]] = 1
                put_mixed(inside, older[1:], 0)
                put_mixed(inside, newer, 0)
    for pair in base["tape"][:6]:
        pay(pair)
    for start in range(6, 30, 4):
        a, b, c, d = [pay(pair) for pair in base["tape"][start:start+4]]
        put_mixed(inside, a[1:], 0)
        put_mixed(inside, b[1:], 0)
        put_mixed(inside, c, 0)
        put_mixed(inside, d, 1)
    assert len(tape) == 54
    for pair, first in zip(steps(third_gate), FIRST):
        assert pay(pair) == six(first)
    return tape, live, inside


def physical_missing(tape, w):
    """Exclude an all-odd filling and a single-constant filling at each copy."""
    owners = {}
    neighbors = [Counter() for _ in tape]
    for copy, names in enumerate(tape):
        for n in names:
            if n in owners:
                other = owners.pop(n)
                neighbors[copy][other] += 1
                neighbors[other][copy] += 1
            else:
                owners[n] = copy
    assert set(owners) == set(w)
    if parity(w.values()) == (len(tape) % 2):
        return False
    visible = [[] for _ in tape]
    for n, owner in owners.items():
        visible[owner].append(w[n])
    for removed in range(len(tape)):
        for b in (0, 1):
            if any(value != b for value in visible[removed]):
                continue
            seen = {removed}
            impossible = False
            for first in neighbors[removed]:
                if first in seen:
                    continue
                todo = [first]
                seen.add(first)
                component_sum = 0
                while todo:
                    holder = todo.pop()
                    component_sum ^= 1 ^ parity(visible[holder]) ^ (b * neighbors[holder][removed] % 2)
                    for other in neighbors[holder]:
                        if other not in seen:
                            seen.add(other)
                            todo.append(other)
                if component_sum:
                    impossible = True
                    break
            if not impossible:
                return False
    return True


def check_three_free_names():
    """Fix two surviving names opposite, balancing the third, at one primitive."""
    def primitive(bits):
        return bool(parity(bits) or not mixed(bits))

    for old in product(range(2), repeat=3):
        third = 1 ^ parity(old)
        for new in ((0, 1, third), (1, 0, third)):
            for rest in product(range(2), repeat=5):
                assert not primitive(new + rest) or primitive(old + rest)


def main():
    base = json.loads((RESULTS / "gadgets_base_3.json").read_text())
    word = outer_witness(True)
    alternatives = (word, flip(word, 328, 36), flip(word, 328, 8))
    leaf_counts = [sum(bool(compressed_base(w, (0, 1, 1))) for w in old_completions(v, True))
                   for v in alternatives]
    assert leaf_counts[:2] == [16, 16] and leaf_counts[2] < 16
    third_rival = outer_witness(False)
    assert all(compressed_base(w, (0, 1, 0)) for w in old_completions(third_rival, False))
    r_labels, q_third_rival_labels = [], []
    for ways in product("AB", repeat=6):
        if ways[:2] != ("B", "B") or "A" not in ways[2:4]:
            continue
        third_gate = "A" in ways[4:]
        tape, live, inside = make_physical(ways, base, third_gate)
        if third_gate:
            assert not (set(inside) & set(word)) and set(inside) | set(word) == live
            assert [physical_missing(tape, {**inside, **v}) for v in alternatives] == [True, True, False]
            r_labels.append("".join(ways))
        else:
            assert not (set(inside) & set(third_rival)) and set(inside) | set(third_rival) == live
            assert physical_missing(tape, {**inside, **third_rival})
            q_third_rival_labels.append("".join(ways))
    assert len(r_labels) == 9 and len(q_third_rival_labels) == 3
    check_three_free_names()
    print(json.dumps({"G1_and_G2_cut_parities": all_true_cut(),
                      "compressed_orientations_passing_out_of_16": leaf_counts,
                      "physical_R_witnesses_checked_per_history": 2,
                      "equal_parity_controls_rejected_per_history": 1,
                      "R_accepting_contributions": r_labels,
                      "Q_with_G3_false_extra_histories": q_third_rival_labels,
                      "three_live_names_primitive_replacements_checked": 8 * 2 * 32}, indent=2))


if __name__ == "__main__":
    main()
