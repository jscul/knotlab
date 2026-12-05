"""Check the two written laws and exhibit a one-bit toggle of 172 on every registered input."""
from itertools import product

from first_use import Cadical195, HISTORY_SHA, OUT, clauses, first_using_prefix, keep, lit, pin, source, state, satisfies, val


def run():
    base, births, use = first_using_prefix()
    assert use == len(births) == 442 and births[396] == (21, 30, 157) and births[-1] == (21, 157, 172)
    pre, post = base + births[:-1], base + births
    sponsor = [(i, law) for i, law in enumerate(births[:-1], 1) if len(set(law) & set(births[-1])) >= 2]
    old_172 = [(i, law) for i, law in enumerate(births[:-1], 1) if 172 in law]
    assert sponsor == [(397, (21, 30, 157))] and old_172 == [(376, (42, 53, 172))]
    order = (21, 30, 157, 172)
    satisfy_397 = []
    also_442 = []
    for values in product((0, 1), repeat=4):
        words = dict(zip(order, values))
        ok397 = len({words[v] for v in births[396]}) == 2
        ok442 = len({words[v] for v in births[441]}) == 2
        text = "".join(map(str, values))
        if ok397:
            satisfy_397.append(text)
            if ok442:
                also_442.append(text)
            else:
                assert words[30] != words[21] == words[157] == words[172]
        if ok397 and words[30] == words[21]:
            assert ok442 and words[157] != words[21]
    rows = []
    with Cadical195(bootstrap_with=clauses(pre)) as solver:
        for original, held_157 in source():
            anchor = pin(original)
            source_value = original >> 21 & 1
            assert held_157 == 1 - source_value
            assert not solver.solve(assumptions=anchor + [lit(30, 1-source_value)])
            assert not solver.solve(assumptions=anchor + [lit(157, 1-held_157)])
            zero = None
            for bit in (0, 1):
                zero = state(solver, anchor + [lit(42, bit), lit(53, 1-bit), lit(172, 0)])
                if zero is not None:
                    break
            assert zero is not None
            one = zero ^ (1 << 172)
            assert all(satisfies(v, pre) and satisfies(v, post) for v in (zero, one))
            assert all(val(v, (21,30)) == str(source_value)*2 and val(v, (157,)) == str(held_157) for v in (zero,one))
            assert val(zero, (42,53)) in ("01","10")
            rows.append({"original":f"0x{original:07x}", "original21_equals_30":source_value, "held_157":held_157,
                         "both_partner_values_on_one_other_assignment_at_441_and_442":[hex(zero),hex(one)],
                         "older_42_53_word":val(zero,(42,53)),
                         "two_157_21_172_words":[val(zero,(157,21,172)),val(one,(157,21,172))]})
    return {"history_sha256":HISTORY_SHA, "older_knot":sponsor[0], "first_later_knot":[use,births[-1]],
            "shared_pair":[21,157], "sole_earlier_incidence_of_172":old_172[0],
            "local_order":order, "satisfying_birth_397":satisfy_397, "satisfying_both":also_442,
            "excluded_local_words":sorted(set(satisfy_397)-set(also_442)),
            "local_consequence":"A state satisfying 397 can be excluded by 442 only when 21=157=172 and 30 differs from 21. "
                                "On every registered full input, 30 agrees with 21, so 397 already makes 21 and 157 differ.",
            "full_state_checks":rows}


if __name__ == "__main__":
    keep(OUT / "one_pair.json",run())
