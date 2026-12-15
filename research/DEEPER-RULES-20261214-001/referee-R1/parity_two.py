"""Check the two-gadget parity calculation by both old completions per birth.

All names outside the 16-copy interiors of the two gadgets remain explicit.
For each interior we use the exact parity interface in the earlier referee's
derivation. For each fresh mixed six the old pair sees its parity alone. The
target probes touch its first name, for which representatives of both parities
can be chosen to stay mixed under that flip.
"""

from itertools import product
import json
from pathlib import Path
import sys


BASE = (7, 8, 13, 14, 19, 20, 21, 22, 23, 24, 25, 26)
GATES = ((7, 13), (19, 21))
RIVALS = ((22, 23), (24, 25))
SIX = (219, 225)
CANDIDATES = ((20, 219), (26, 219))


def base_missing(word, interior):
    r, b, x, y, t, z = (word[name] for name in BASE[:6])
    spare = tuple(word[name] for name in BASE[6:])
    h, k = interior
    p = sum(spare) % 2
    q = x ^ y ^ h
    s = t ^ z ^ k
    return (
        (h == 1 or x != y)
        and (k == 1 or t != z)
        and len(set(spare)) == 2
        and (r ^ b ^ p ^ q ^ s) == 1
        and not (r == b and p == q == s == 1)
    )


def missing(word, interior, tape, parities):
    if not tape:
        return base_missing(word, interior)
    first, second = tape[-1]
    desired = 1 ^ parities[-1]
    return all(
        missing(word | {first: bit, second: desired ^ bit}, interior, tape[:-1], parities[:-1])
        for bit in (0, 1)
    )


def order_after(tape):
    spent = {name for pair in tape for name in pair}
    assert len(spent) == 2 * len(tape)
    return tuple(name for name in BASE if name not in spent)


def choices(wide, tape):
    names = order_after(tape)
    for interior in product(*(range(option + 1) for option in wide)):
        for values in product((0, 1), repeat=len(names)):
            word = dict(zip(names, values))
            for parities in product((0, 1), repeat=len(tape)):
                yield word, interior, parities


def states(wide, tape):
    for state in choices(wide, tape):
        word, interior, parities = state
        if missing(word, interior, tape, parities):
            yield state


def final_missing(wide, word, interior, parities):
    """Case-by-case reduction after both switched payments."""
    if interior != wide:
        return False
    u, v = parities
    if wide[0]:
        if word[8] ^ word[14] ^ u:
            return False
        if wide[1]:
            spare = [word[n] for n in (22, 23, 24, 25, 26)]
            return len(set(spare)) == 2 and (sum(spare) + word[20] + v) % 2 == 1
        spare = [word[n] for n in (21, 22, 23, 26)]
        return (word[19] != word[20] and (len(set(spare)) == 2 or v == 0)
                and (sum(spare) + v) % 2 == 1)
    if word[7] == word[8] or word[13] == word[14]:
        return False
    if wide[1]:
        spare = [word[n] for n in (24, 25, 26)]
        return ((len(set(spare)) == 2 or u == 0)
                and (sum(spare) + word[20] + u + v) % 2 == 0)
    return (word[19] != word[20] and (u, v) != (1, 1)
            and (word[21] ^ word[26] ^ u ^ v) == 0)


def representative(parity):
    # The first name is zero and can be changed while the six stays mixed.
    return (0, 1, 1, 0, 0, parity)


def twin(state, probe, tape):
    word, interior, parities = state
    other_word = word.copy()
    other_parities = list(parities)
    for name in probe:
        if name in other_word:
            other_word[name] ^= 1
        else:
            other_parities[SIX[:len(tape)].index(name)] ^= 1
    return missing(other_word, interior, tape, tuple(other_parities))


def legal(wide, tape, pair):
    return any(twin(state, pair, tape) for state in states(wide, tape))


def example(state, probe, tape):
    word, interior, parities = state
    sixes = {first: representative(p) for first, p in zip(SIX, parities)}
    for first, six in sixes.items():
        after = tuple(value ^ int(first + i in probe) for i, value in enumerate(six))
        assert len(set(six)) == len(set(after)) == 2
    return {
        "outside_word_in_listed_order": "".join(str(word[n]) for n in order_after(tape)),
        "gadget_interior_parities": interior,
        "fresh_mixed_sixes": {first: "".join(map(str, six)) for first, six in sixes.items()},
    }


def check():
    result = []
    for wide in product((0, 1), repeat=2):
        tape = []
        observations = []
        for index, (gate, rival) in enumerate(zip(GATES, RIVALS)):
            witnesses = {gate: None, rival: None}
            for state in states(wide, tape):
                for pair in witnesses:
                    if witnesses[pair] is None and twin(state, pair, tape):
                        witnesses[pair] = example(state, pair, tape)
                if all(witnesses.values()):
                    break
            assert bool(witnesses[gate]) == bool(wide[index])
            assert witnesses[rival] is not None
            observations.append({
                "queried_names": gate,
                "gate_witness": witnesses[gate],
                "rival_witness": witnesses[rival],
                "outside_order": order_after(tape),
            })
            tape.append(gate if wide[index] else rival)

        final = {pair: None for pair in CANDIDATES}
        # Even parity here forbids flipping 219 together with either 20 or 26.
        separating_parities = set()
        first_six_parities = set()
        compressed_missing_count = 0
        for state in choices(wide, tape):
            word, interior, parities = state
            present = missing(word, interior, tape, parities)
            assert final_missing(wide, word, interior, parities) == present
            if not present:
                continue
            compressed_missing_count += 1
            u, v = parities
            first_six_parities.add(u)
            separating_parities.add(word[8] ^ word[14] ^ u)
            if wide == (0, 1):
                assert u ^ v ^ word[24] ^ word[25] ^ word[26] ^ word[20] == 0
            if wide == (0, 0):
                assert word[19] != word[20]
                assert u ^ v ^ word[21] ^ word[26] == 0
            for pair in final:
                if final[pair] is None and twin(state, pair, tape):
                    final[pair] = example(state, pair, tape)

        assert separating_parities == ({0} if wide[0] else {0, 1})
        assert first_six_parities == {0, 1}
        assert bool(final[CANDIDATES[0]]) == (not wide[0] and bool(wide[1]))
        assert bool(final[CANDIDATES[1]]) == (not wide[0])
        fixed = [RIVALS[0]]
        second_gate = legal(wide, fixed, GATES[1])
        assert second_gate == bool(wide[1])
        fixed.append(GATES[1] if second_gate else RIVALS[1])
        fixed_first_results = [legal(wide, fixed, pair) for pair in CANDIDATES]
        assert fixed_first_results == [second_gate, True]
        result.append({
            "wide_gadgets": wide,
            "payments": tape,
            "gates_and_rivals": observations,
            "after_both_payments": {
                "outside_order": order_after(tape),
                "missing_assignments_to_listed_letters_and_parities": compressed_missing_count,
                "possible_parity_on_8_14_and_219_through_224": sorted(separating_parities),
                "possible_parity_on_219_through_224_alone": sorted(first_six_parities),
                "probe_witnesses": {str(pair): witness for pair, witness in final.items()},
            },
            "after_paying_the_first_rival_in_every_history": {
                "second_gate_legal": second_gate,
                "probe_20_219": fixed_first_results[0],
                "probe_26_219": fixed_first_results[1],
            },
        })
    return result


def check_shared_order():
    counts = {"B_words": 0, "A_words": 0, "B_words_outside_A": 0}
    for bits in product((0, 1), repeat=12):
        first, other = bits[:6], bits[6:]
        p, q = sum(first) % 2, sum(other) % 2
        a_word = len(set(first)) == len(set(other)) == 2 and (p, q) != (1, 1)
        b_word = len(set(first[1:])) == len(set(other)) == 2 and p != q
        counts["A_words"] += a_word
        counts["B_words"] += b_word
        counts["B_words_outside_A"] += b_word and not a_word
    assert counts == {"B_words": 1860, "A_words": 2820, "B_words_outside_A": 0}
    return counts


def check_private_distinction():
    here = Path(__file__).resolve().parent
    earlier = here.parents[1] / "THREE-INPUTS-20261214-001" / "referee-R1"
    sys.path.insert(0, str(earlier))
    from controls import SEED, pay
    from probe_parities import supports
    from sample_engine import make_incidence

    base = json.loads((here.parent / "results" / "gadgets_base_2.json").read_text())
    record = {}
    for history, expected in (("ABAA", [0]), ("BAAA", [1])):
        tape = [SEED]
        issued = [pay(tape, *pair) for pair in base["prelude"]]
        private_words = []
        for step, choice in zip(base["contrib"], history):
            six = issued[step]
            first = pay(tape, six[0], six[1])
            second = pay(tape, six[2], six[3] if choice == "A" else first[0])
            # Under the B matching, the surviving fourth original name
            # occupies the first place in the matched 12-letter word.
            first_name = first[0] if choice == "A" else six[3]
            private_words.append({first_name, *first[1:], *second})
        for pair in (*base["tape"], *GATES):
            pay(tape, *pair)
        incidence = make_incidence(tape)
        actual = supports(incidence, private_words[0], set())
        other = supports(incidence, private_words[1], set())
        assert actual == expected and other == [1 - expected[0]]
        record[history] = {
            "physical_names_of_first_private_word": sorted(private_words[0]),
            "first_private_parities": actual,
            "second_private_parities": other,
        }
    return record


if __name__ == "__main__":
    print(json.dumps({
        "two_gadgets": check(),
        "matched_private_words": check_shared_order(),
        "private_parities_after_actual_payments": check_private_distinction(),
    }, indent=2))
