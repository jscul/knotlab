"""Explain exactly when 397 restricted 157 on a full original word fixed by 198."""
from collections import Counter
from contextlib import ExitStack
from itertools import product

from pysat.solvers import Cadical195

from source import ALL_ORIGINAL, OUT, ROOT, clauses, keep, lit, load_source, pin, read, satisfies, state, val

STREAM = next((ROOT / "artifacts/FOLLOW-HOLDER-30-20261204-001").glob("*/stream/terminal.json"))
STREAM_SHA = "a40ff425e2c507d37a7b5bfea353cb7c00bc054c8492dadf72de9c8056ccf350"
PORTS = (30, 21, 157)
PARTNERS = (75, 104)


def words(solver, fixed, ports):
    result = {}
    for word in product((0, 1), repeat=len(ports)):
        actual = state(solver, [*fixed, *(lit(n, b) for n, b in zip(ports, word))])
        if actual is not None:
            result["".join(map(str, word))] = hex(actual)
    return result


def first_disagreement(base, births, raw, readers):
    """Adding laws can only remove a homogeneous pair on this surviving original word."""
    born = max(next(k for k, law in enumerate(births, 1) if v in law) for v in PARTNERS)

    def equal_example(step):
        solver = readers(step)
        for bit in (0, 1):
            real = state(solver, pin(raw) + [lit(n, bit) for n in PARTNERS])
            if real is not None:
                assert satisfies(real, base + births[:step]) and real & ALL_ORIGINAL == raw
                return real
        return None

    assert equal_example(396) is None
    low, high = born - 1, 396
    while high > low + 1:
        middle = (high + low) // 2
        if equal_example(middle) is None:
            high = middle
        else:
            low = middle
    before = equal_example(high - 1) if high > born else None
    if high > born:
        assert before is not None and len(set(val(before, births[high - 1]))) == 1
    assert equal_example(high) is None
    return {"birth": high, "knot": births[high - 1], "prior_equal_pair_state": None if before is None else hex(before),
            "prior_pair_word": None if before is None else val(before, PARTNERS),
            "earliest_possible_pair_age": born, "both_equal_words_impossible_at_this_birth": True}


def run():
    base, early, newly = load_source()
    received = read(STREAM, STREAM_SHA)
    births = list(map(tuple, received["births"][:397]))
    assert base == list(map(tuple, received["base"])) and early == births[:198]
    sightings = [(i, k) for i, k in enumerate(births, 1) if 157 in k]
    assert sightings == [(351, (75, 104, 157)), (397, (21, 30, 157))]
    actual_pre = base + births[:396]
    actual_post = base + births
    current_without_198 = base + births[:197] + births[198:]
    counts = Counter()
    rows = []
    with ExitStack() as stack:
        cache = {}

        def at(step):
            if step not in cache:
                cache[step] = stack.enter_context(Cadical195(bootstrap_with=clauses(base + births[:step])))
            return cache[step]

        pre, post, ref = (at(i) for i in (396, 397, 198))
        loss_reader = None
        for raw, sign in sorted(newly.items()):
            fixed = pin(raw)
            assert ref.solve(assumptions=fixed + [lit(30, sign)]) and not ref.solve(assumptions=fixed + [lit(30, 1 - sign)])
            row = {"original": f"0x{raw:07x}", "source_sign": sign, "original_21": raw >> 21 & 1}
            prewords = words(pre, fixed, PORTS)
            postwords = words(post, fixed, PORTS)
            require_after = {text for text in prewords if len(set(text)) > 1}
            assert set(postwords) == require_after
            row.update(pre396_port_words=sorted(prewords), post397_port_words=sorted(postwords))
            target = str(sign) * 3
            if not prewords:
                status = "original erased before use"
            elif row["original_21"] != sign:
                assert target not in prewords and prewords.keys() == postwords.keys()
                status = "different held value at original 21"
            elif target not in prewords:
                status = "equal original 21, incompatible third"
            else:
                status = "same original word exposed"
                assert postwords
                # Only actual overlapping words enter the one historical omission.
                if loss_reader is None:
                    loss_reader = stack.enter_context(Cadical195(bootstrap_with=clauses(current_without_198)))
                joint = words(pre, fixed, PARTNERS)
                assert set(joint) <= {"01", "10"} and joint
                threshold = first_disagreement(base, births, raw, at)
                assert threshold["birth"] < 351
                off = int(prewords[target], 16)
                swap = off ^ (1 << 157)
                assert satisfies(off, actual_pre) and not satisfies(off, actual_post) and satisfies(swap, actual_post)
                assert off & ALL_ORIGINAL == swap & ALL_ORIGINAL == raw and val(swap, PORTS) == str(sign) * 2 + str(1 - sign)
                doomed = state(loss_reader, fixed + [lit(30, 1 - sign), lit(157, sign)])
                reference = state(ref, fixed + [lit(30, sign)])
                assert doomed is not None and reference is not None
                assert satisfies(doomed, current_without_198) and satisfies(reference, base + early)
                assert doomed & ALL_ORIGINAL == reference & ALL_ORIGINAL == raw
                assert val(doomed, births[197]) == str(sign) * 3 and val(doomed, PORTS) == str(1 - sign) + str(sign) * 2
                row.update(partner_table_75_104_before_use=joint, first_obligatory_partner_disagreement=threshold,
                           before_use_equal_state=hex(off), surviving_by_flipping_only_157=hex(swap),
                           without_198_current_state=hex(doomed), independent_reference_state=hex(reference),
                           violated_birth_198_word=val(doomed, births[197]),
                           raw_397_word_with_198_omitted=val(doomed, PORTS),
                           replaced_397_word=val(reference, (30,)) + val(doomed, (21, 157)),
                           physical_75_104_in_restoration=val(doomed, PARTNERS))
            row["outcome"] = status
            counts[status] += 1
            rows.append(row)
    lookup = {int(r["original"], 16): r for r in rows}
    for raw, item in lookup.items():
        other = lookup[raw ^ ALL_ORIGINAL]
        assert item["outcome"] == other["outcome"] and item["source_sign"] == 1 - other["source_sign"]
    selected = [r for r in rows if r["outcome"] == "same original word exposed"]
    chronology = Counter(r["first_obligatory_partner_disagreement"]["birth"] for r in selected)
    return {"history_sha256": STREAM_SHA, "port_order": PORTS, "births_containing_157_through_397": sightings,
            "source_cases": len(rows), "outcomes": counts, "intervention_queried_on": len(selected),
            "earliest_obligatory_disagreement_75_104_counts": dict(sorted(chronology.items())),
            "partner_readings_across_exposed_inputs": dict(Counter("/".join(sorted(r["partner_table_75_104_before_use"]))
                                                              for r in selected)),
            "exposed_named_anchors": [r["original"] for r in selected if int(r["original"], 16) in (0x003a53f,0x7fc5ac0)],
            "before_states_whose_single_157_flip_satisfies_397": len(selected),
            "all_source_inputs": rows}


if __name__ == "__main__":
    keep(OUT / "partners.json", run())
