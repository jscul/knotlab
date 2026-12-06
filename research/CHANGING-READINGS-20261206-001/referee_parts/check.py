"""Truth-table referee for a four-birth conditional two-part control.

This is a prescribed small finite example. No history is drawn. Every active
triple is checked after every paid write, including in the two matched arms.
"""

from functools import cache
from itertools import combinations, product
import json


NAMES = tuple("cpuvhjklzmabPQ")
ORIGINALS = NAMES[:10]
PUBLIC = NAMES[:12]
ROWS = 1 << len(NAMES)
UNIVERSE = (1 << ROWS) - 1


def ones(name):
    half = 1 << NAMES.index(name)
    block = ((1 << half) - 1) << half
    return block * (UNIVERSE // ((1 << (2 * half)) - 1))


COLUMN = {name: ones(name) for name in NAMES}
SIGNED_PAIRS = ("0011", "1100")
AXES = "cpuv"
LOWER = ("cph", "cpj", "uhk", "vjl", "czm")
# Each step states the physical held payer, offered third and its real type.
UPPER = (("cz", "a", True), ("uh", "a", False), ("vj", "b", True), ("ac", "b", False))
SPONSOR = (("zm", "P", True), ("zP", "Q", True))
ALL_PAIR = ["00", "01", "10", "11"]


def pins(names, values):
    result = UNIVERSE
    for name, bit in zip(names, values, strict=True):
        result &= COLUMN[name] if bit == "1" else (UNIVERSE ^ COLUMN[name])
    return result


@cache
def models(roster):
    allowed = UNIVERSE
    for triple in roster:
        allowed &= UNIVERSE ^ (pins(triple, "000") | pins(triple, "111"))
    return allowed


def reading(allowed, names):
    return [word for bits in product("01", repeat=len(names))
            if allowed & pins(names, word := "".join(bits))]


def forget_last(allowed, keep):
    width = 1 << keep
    mask = (1 << width) - 1
    folded = 0
    for shift in range(0, ROWS, width):
        folded |= (allowed >> shift) & mask
    return folded


@cache
def native(roster):
    present = set(map(frozenset, roster))
    assert len(roster) == len(present)
    active = sorted(set("".join(roster)))
    allowed = models(roster)
    for triple in combinations(active, 3):
        found = reading(allowed, triple)
        if frozenset(triple) in present:
            assert found == ["001", "010", "011", "100", "101", "110"], (roster, triple, found)
        else:
            assert len(found) == 8, (roster, triple, found)
    return len(tuple(combinations(active, 3)))


def replay(base, steps):
    roster = base
    records = []
    native(roster)
    for payer, third, is_fresh in steps:
        held = tuple(i for i, law in enumerate(roster) if set(payer) <= set(law))
        active = set("".join(roster))
        assert held and (third not in active) == is_fresh
        law = payer + third
        assert len(set(law)) == 3 and frozenset(law) not in map(frozenset, roster)
        assert models(roster) & pins(law, "000")
        roster += (law,)
        records.append({"write": law, "payer": payer, "donors": held, "checked_triples": native(roster)})
    return roster, records


def controls_at_lower(index):
    # Both lower knots use the actually held public pair (c,p), retained in its
    # other starting knot. Private names inserted here precede real a,b on replay.
    cut = LOWER[:index] + LOWER[index + 1:]
    lower_third = LOWER[index][2]
    true, payments_true = replay(cut, SPONSOR + (("cp", lower_third, False),) + UPPER)
    neutral, payments_neutral = replay(cut, SPONSOR + (("PQ", lower_third, False),) + UPPER)
    intact, _ = replay(LOWER, UPPER)
    omitted, _ = replay(cut, UPPER)
    assert forget_last(models(true), len(PUBLIC)) == forget_last(models(intact), len(PUBLIC))
    assert forget_last(models(neutral), len(PUBLIC)) == forget_last(models(omitted), len(PUBLIC))
    return {"released_lower": LOWER[index], "true_payments": payments_true, "neutral_payments": payments_neutral}


def controls_at_close(base):
    before, _ = replay(base, UPPER[:-1])
    intact, _ = replay(base, UPPER)
    true, pay_true = replay(before, SPONSOR + (UPPER[-1],))
    neutral, pay_neutral = replay(before, SPONSOR + (("PQ", "b", False),))
    assert forget_last(models(true), len(PUBLIC)) == forget_last(models(intact), len(PUBLIC))
    assert forget_last(models(neutral), len(PUBLIC)) == forget_last(models(before), len(PUBLIC))
    return {"true": pay_true, "neutral": pay_neutral}


def signed_rows(before, after, lower_index):
    # Counts are all ten original values, with the two upper names quantified.
    rows = []
    for word in SIGNED_PAIRS:
        t = word[0]
        opp = "1" if t == "0" else "0"
        corner = pins(AXES, word)
        boundary = pins("cp", t * 2)
        pre, post = models(before), models(after)
        pre_pairs = reading(pre & boundary, "ab")
        post_pairs = reading(post & boundary, "ab")
        readings_pre = reading(pre & boundary, "uv")
        readings_post = reading(post & boundary, "uv")
        paired_products = [pair for pair in ALL_PAIR if pre & boundary & pins("ab", pair)
                           & pins("uv", "".join("1" if bit == "0" else "0" for bit in pair))]
        assert pre_pairs == ALL_PAIR and readings_pre == ALL_PAIR and paired_products == ALL_PAIR
        if lower_index is None:
            assert post_pairs == [x for x in ALL_PAIR if x != t * 2]
            assert readings_post == [x for x in ALL_PAIR if x != opp * 2]
            assert reading(pre & corner, "ab") == [t * 2] and not post & corner
        else:
            expected = (opp + t, t + opp)[lower_index]
            assert reading(post & corner, "ab") == [expected]
            assert not post & corner & (UNIVERSE ^ (pins(LOWER[lower_index], "000") | pins(LOWER[lower_index], "111")))
        old_pre = forget_last(pre & corner, len(ORIGINALS))
        old_post = forget_last(post & corner, len(ORIGINALS))
        rows.append({"lost_sign": word, "common": "cp=" + t * 2, "outputs_before": pre_pairs,
                     "outputs_after": post_pairs, "private_reads_before": readings_pre,
                     "private_reads_after": readings_post, "corner_outputs_after": reading(post & corner, "ab"),
                     "complete_original_inputs_before": old_pre.bit_count(), "complete_original_inputs_after": old_post.bit_count(),
                     "least_original_after": (old_post & -old_post).bit_length() - 1 if old_post else None})
    return rows


def run():
    cohorts = []
    receipt = {"names_lsb_first": NAMES, "lower": LOWER, "part_A": UPPER[:2], "part_B": UPPER[2:3], "cases": []}
    for index in (None, 0, 1):
        base = LOWER if index is None else LOWER[:index] + LOWER[index + 1:]
        before, physical = replay(base, UPPER[:-1])
        after, final = replay(before, UPPER[-1:])
        a, first = replay(base, UPPER[:2])
        b, second = replay(base, UPPER[2:3])
        for w in SIGNED_PAIRS:
            t = w[0]
            for role, (stage, private, out) in enumerate(((a, "u", "a"), (b, "v", "b"))):
                cofactor = models(stage) & pins("cp", t * 2) & pins(private, w[AXES.index(private)])
                expected = ["0", "1"] if role == index else [t]
                assert reading(cofactor, out) == expected
        pre_table, post_table = reading(models(before), AXES), reading(models(after), AXES)
        assert len(pre_table) == 16
        assert [x for x in pre_table if x not in post_table] == (list(SIGNED_PAIRS) if index is None else [])
        signed = signed_rows(before, after, index)
        references = models(before) if index is None else models(after)
        cohorts.append([forget_last(references & pins(AXES, w), len(ORIGINALS)) for w in SIGNED_PAIRS])
        receipt["cases"].append({"omitted": None if index is None else LOWER[index], "physical": physical + final,
                                 "isolated": [first, second], "measured_count": [len(pre_table), len(post_table)],
                                 "signed": signed, "closing_true_and_fresh": controls_at_close(base)})
    assert all(not (cohorts[i][s] & cohorts[j][s]) for s in range(2) for i, j in combinations(range(3), 2))
    receipt["both_signed_original_cohorts_pairwise_disjoint"] = True
    receipt["lower_true_and_fresh"] = [controls_at_lower(i) for i in range(2)]
    return receipt


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
