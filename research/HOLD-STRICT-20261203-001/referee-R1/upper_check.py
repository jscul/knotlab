"""Rebuild the three P6^2 towers with their own-pair and fresh-pair holdings.

The recorded order starts with three whole towers. Each intervention builds
the formula from the remaining knots, and the reading constraints express
the two levels of majority by four-distinction certificates.
"""

import argparse
from collections import Counter
from dataclasses import dataclass
from itertools import chain, combinations, product
import json
from pathlib import Path
from time import monotonic

from pysat.solvers import MinisatGH

from gate import check_gate, prefix_gates
from tower import COMPACT_LISTS, chains, groups, tower


WORDS = ["".join(bits) for bits in product("01", repeat=3)]
NAE_WORDS = [word for word in WORDS if len(set(word)) == 2]
SAME = ["00", "11"]


@dataclass(frozen=True)
class Birth:
    kind: str
    knot: tuple[int, int, int]


def row_order(knot, offset):
    """Order by matching pair and then the cyclic choices of the C letters."""
    row = knot[0] - offset
    high, low = divmod(row, 3)
    c_high, c_low = divmod(knot[2] - offset - 18, 3)
    return row, (c_high - high) % 3, (c_low - low) % 3


def one_tower(offset, fresh):
    a, b, c = groups(2, offset)
    laws = sorted(tower(2, offset), key=lambda knot: row_order(knot, offset))
    own_pairs = tuple(zip(a, b))
    if fresh:
        fresh_a = range(c[-1] + 1, c[-1] + 10)
        fresh_b = range(fresh_a.stop, fresh_a.stop + 9)
        reading_pairs = tuple(zip(fresh_a, fresh_b))
        output = fresh_b.stop
        births = [Birth("fresh-pair input knot", (q, *reading_pairs[x - a[0]]))
                  for x, _, q in laws]
        births.extend(Birth("fresh-pair output knot", (*pair, output)) for pair in reading_pairs)
    else:
        reading_pairs = own_pairs
        output = c[-1] + 1
        births = []
    births.extend(Birth("own-pair output knot", (*pair, output)) for pair in own_pairs)
    births.extend(Birth("list knot", knot) for knot in chains(reading_pairs, COMPACT_LISTS, output))
    return laws, births, (a, b, c), output


def assemble(fresh):
    laws, births, inputs, outputs = [], [], [], []
    offset = 0
    for _ in range(3):
        local_laws, holding, local_inputs, output = one_tower(offset, fresh)
        laws.extend(local_laws)
        births.extend(holding)
        inputs.append(local_inputs)
        outputs.append(output)
        offset = output + 1
    births.append(Birth("upper knot", tuple(outputs)))
    return laws, births, inputs, tuple(outputs)


def top_definition(group, top):
    """Each same-valued four-member certificate determines the group reading."""
    blocks = [group[i:i + 3] for i in range(0, len(group), 3)]
    for left, right in combinations(blocks, 2):
        for first, second in product(combinations(left, 2), combinations(right, 2)):
            certificate = tuple(x + 1 for x in (*first, *second))
            yield (*(-x for x in certificate), top)
            yield (*certificate, -top)


def projection(solver, literals):
    words = []
    for bits in product("01", repeat=len(literals)):
        pins = [x if bit == "1" else -x for x, bit in zip(literals, bits)]
        if solver.solve(assumptions=pins):
            words.append("".join(bits))
    return words


def verify_top_definition():
    with MinisatGH(bootstrap_with=list(top_definition(tuple(range(9)), 10))) as solver:
        for word in product((0, 1), repeat=9):
            top = sum(sum(word[i:i + 3]) >= 2 for i in (0, 3, 6)) >= 2
            pins = [i if bit else -i for i, bit in enumerate(word, 1)]
            assert solver.solve(assumptions=[*pins, 10 if top else -10]), word
            assert not solver.solve(assumptions=[*pins, -10 if top else 10]), word
    return 2**9


def raw_clauses(knot):
    positive = tuple(x + 1 for x in knot)
    return positive, tuple(-x for x in positive)


def violate_nae(solver, knot):
    positive, negative = raw_clauses(knot)
    high = solver.solve(assumptions=positive)
    low = solver.solve(assumptions=negative)
    assert high == low, knot
    return high


def birth_routes(laws, births):
    """Compare gate acceptance with availability under the two proposal rules."""
    held = {x for knot in laws for x in knot}
    held_pairs = {pair for knot in laws for pair in combinations(knot, 2)}
    missing_place, missing_pair = [], []
    for i, birth in enumerate(births, 1):
        knot = birth.knot
        pairs = set(combinations(knot, 2))
        if not held.intersection(knot):
            missing_place.append(i)
        if not held_pairs.intersection(pairs):
            missing_pair.append(i)
        held.update(knot)
        held_pairs.update(pairs)
    return {
        "outside births with no previously held distinction": missing_place,
        "outside births with no previously held pair": missing_pair,
    }


def prefix_refusals(knots, *, direct=False):
    results = list(prefix_gates((), knots))
    assert len(results) == len(knots)
    if direct:
        for i, interval in enumerate(results, 1):
            exact = check_gate(knots[:i], stop_on_failure=True)
            assert exact.passed == interval.passed, (i, exact, interval)
    return {i: result.reason for i, result in enumerate(results, 1) if not result.passed}


def all_prefixes(laws, births, *, direct=False):
    knots = [*laws, *(birth.knot for birth in births)]
    failures = prefix_refusals(knots, direct=direct)
    base_failures = {i: reason for i, reason in failures.items() if i <= len(laws)}
    outside_failures = {i - len(laws): reason for i, reason in failures.items() if i > len(laws)}
    return {
        "initial law prefixes checked": len(laws),
        "initial law prefix refusals": base_failures,
        "outside prefixes checked": len(births),
        "outside prefix refusals": outside_failures,
        "direct and interval verdicts compared on prefixes": len(knots) if direct else 0,
        "complete stage distinctions": len({x for knot in knots for x in knot}),
        **birth_routes(laws, births),
    }


def one_founder_check(laws, births):
    """Use the upper knot to supply outputs before starting towers two and three."""
    n_laws = len(laws)
    n_knots = n_laws + len(births)
    n_per_tower = n_laws // 3
    n_per_holding = (len(births) - 1) // 3
    sections = [(0, n_per_tower), (n_laws, n_laws + n_per_holding), (n_knots - 1, n_knots)]
    for t in (1, 2):
        opening = n_laws + t * n_per_holding
        sections.extend(((opening, opening + 1), (t * n_per_tower, (t + 1) * n_per_tower),
                         (opening + 1, opening + n_per_holding)))
    order = [i for start, end in sections for i in range(start, end)]
    assert sorted(order) == list(range(n_knots))
    original = [*(Birth("tower law", law) for law in laws), *births]
    assembly = [original[i] for i in order]
    knots = [birth.knot for birth in assembly]
    refusals = prefix_refusals(knots)
    routes = birth_routes(knots[:1], assembly[1:])
    assert not refusals and not routes["outside births with no previously held distinction"]
    upper = births[-1].knot
    assert all(len(set(upper).intersection(birth.knot)) < 2 for birth in original[:-1])
    return {
        "original knot numbers in re-ordered consecutive ranges, inclusive": [
            [start + 1, end] for start, end in sections
        ],
        "prefixes checked": len(knots),
        "refused prefixes": refusals,
        "post-founder births": len(knots) - 1,
        "births without previously held distinction": routes["outside births with no previously held distinction"],
        "births without previously held pair": routes["outside births with no previously held pair"],
        "upper knot position including founder": order.index(n_knots - 1) + 1,
        "upper knot shares a pair with any other knot in the final stage": False,
    }


def reading_and_deletion_checks(laws, births, inputs, outputs):
    knots = laws + [birth.knot for birth in births]
    assert all(tuple(sorted(knot)) == knot and len(set(knot)) == 3 for knot in knots)
    assert len(set(knots)) == len(knots)
    encoded = tuple(map(raw_clauses, knots))
    next_id = max(outputs) + 2
    local_tops = [tuple(range(i, i + 3)) for i in range(next_id, next_id + 9, 3)]
    c_tops = [triple[2] for triple in local_tops]
    output_ids = [x + 1 for x in outputs]
    reading_clauses = tuple(chain.from_iterable(
        top_definition(group, top) for tower_groups, tops in zip(inputs, local_tops)
        for group, top in zip(tower_groups, tops)
    ))

    def raw_formula(omitted):
        return list(chain.from_iterable(pair for i, pair in enumerate(encoded) if i not in omitted))

    def read_stage(omitted=()):
        formula = raw_formula(set(omitted))
        with MinisatGH(bootstrap_with=formula + list(reading_clauses)) as solver:
            return {
                "three C readings": projection(solver, c_tops),
                "three outputs": projection(solver, output_ids),
                "own A/B/C top readings": [projection(solver, top) for top in local_tops],
                "C reading and output, by tower": [projection(solver, pair)
                                                    for pair in zip(c_tops, output_ids)],
            }

    full = read_stage()
    before_upper = read_stage((len(knots) - 1,))
    without_laws = read_stage(range(len(laws)))
    upper_released = []
    own_released = []
    reading_released = []
    implied = []
    for i, knot in enumerate(knots):
        after = read_stage((i,))
        top_words = after["three C readings"]
        if top_words != full["three C readings"]:
            assert top_words == WORDS, (i, top_words)
            upper_released.append(i)
        if i < len(laws):
            t = i // 36
            local_words = after["own A/B/C top readings"][t]
            if local_words != full["own A/B/C top readings"][t]:
                assert local_words == WORDS, (i, local_words)
                own_released.append(i)
        if after["C reading and output, by tower"] != full["C reading and output, by tower"]:
            reading_released.append(i)
        with MinisatGH(bootstrap_with=raw_formula({i})) as solver:
            if not violate_nae(solver, knot):
                implied.append(i)

    outside_needed = [i - len(laws) + 1 for i in upper_released if i >= len(laws)]
    needed_set = set(outside_needed)
    spare = [{"birth": i, "kind": birth.kind, "distinctions": birth.knot}
             for i, birth in enumerate(births, 1) if i not in needed_set]
    omitted = {len(laws) + item["birth"] - 1 for item in spare}
    with MinisatGH(bootstrap_with=raw_formula(omitted)) as solver:
        jointly_spare = [item["birth"] for item in spare if not violate_nae(solver, item["distinctions"])]
    without_spares = [knot for i, knot in enumerate(knots) if i not in omitted]
    gate_control = check_gate(without_spares, stop_on_failure=True)

    assert full["three C readings"] == full["three outputs"] == NAE_WORDS
    assert full["own A/B/C top readings"] == [NAE_WORDS] * 3
    assert full["C reading and output, by tower"] == [SAME] * 3
    assert before_upper["three C readings"] == before_upper["three outputs"] == WORDS
    assert before_upper["own A/B/C top readings"] == full["own A/B/C top readings"]
    assert before_upper["C reading and output, by tower"] == full["C reading and output, by tower"]
    assert set(implied) == omitted
    assert len(jointly_spare) == len(spare)
    assert not gate_control.passed and gate_control.missing
    assert all(missing in {item["distinctions"] for item in spare} for missing in gate_control.missing)

    law_ranges = [range(t * 36, (t + 1) * 36) for t in range(3)]
    own_counts = [len(set(own_released).intersection(r)) for r in law_ranges]
    spared_kinds = Counter()
    for item in spare:
        knot = item["distinctions"]
        if knot == outputs:
            kind = "upper knot"
        elif set(outputs).intersection(knot):
            kind = "touches an output"
        else:
            kind = "fresh rows"
        spared_kinds[kind] += 1
    fields = {
        "outputs equal the C top readings": [words == SAME for words in full["C reading and output, by tower"]],
        "three C top readings bound": full["three C readings"] == NAE_WORDS,
        "three C top readings bound without the upper knot": before_upper["three C readings"] == NAE_WORDS,
        "tower laws needed for the knot one layer up (of 108)": sum(i < len(laws) for i in upper_released),
        "outside knots needed for the knot one layer up": f"{len(outside_needed)} of {len(births)}",
        "outside knots not needed, by kind": dict(spared_kinds),
        "each tower: laws needed at its own top": own_counts,
        "each tower top bound": [words == NAE_WORDS for words in full["own A/B/C top readings"]],
    }
    return fields, {
        "full projections": full,
        "without upper knot projections": before_upper,
        "without any tower laws projections": without_laws,
        "three-C binding released by tower laws by tower and local law number": [
            [i - r.start + 1 for i in upper_released if i in r] for r in law_ranges
        ],
        "own-top bindings released by local law number": [
            [i - r.start + 1 for i in own_released if i in r] for r in law_ranges
        ],
        "holding equality released by tower laws by tower and local law number": [
            [i - r.start + 1 for i in reading_released if i in r] for r in law_ranges
        ],
        "holding equality released by outside birth number": [
            i - len(laws) + 1 for i in reading_released if i >= len(laws)
        ],
        "outside knots needed by birth number": outside_needed,
        "outside knots needed by kind": dict(Counter(births[i - 1].kind for i in outside_needed)),
        "spare outside knots individually and jointly implied": spare,
        "every spare knot survives simultaneous omission": len(jointly_spare) == len(spare),
        "gate after removing all spare outside knots": {
            "passed": gate_control.passed,
            "reason": gate_control.reason,
            "one implied unlaid knot": gate_control.missing[0],
        },
    }


def trial(direct):
    print("majority of three majorities read on", verify_top_definition(), "words")
    for fresh in (False, True):
        start = monotonic()
        laws, births, _, _ = one_tower(0, fresh)
        prefixes = all_prefixes(laws, births, direct=direct)
        print("fresh" if fresh else "own", prefixes, "seconds", round(monotonic() - start, 3))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trial", action="store_true")
    parser.add_argument("--direct-prefixes", action="store_true", help="compare direct and interval gate verdicts")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.trial:
        trial(args.direct_prefixes)
        return

    result = {"majority definition checked on raw words": verify_top_definition(), "builds": {}}
    for mode, fresh in (("old rows", False), ("fresh rows", True)):
        start = monotonic()
        laws, births, inputs, outputs = assemble(fresh)
        prefixes = all_prefixes(laws, births, direct=args.direct_prefixes)
        fields = {"outside knots": len(births),
                  "first refused outside birth": next(iter(prefixes["outside prefix refusals"]), None)}
        if fields["first refused outside birth"] is not None:
            fields["why"] = prefixes["outside prefix refusals"][fields["first refused outside birth"]]
        reading_fields, detail = reading_and_deletion_checks(laws, births, inputs, outputs)
        fields.update(reading_fields)
        result["builds"][mode] = {"upper.json fields": fields, "prefixes": prefixes, **detail}
        if not fresh:
            result["builds"][mode]["alternative one-founder order"] = one_founder_check(laws, births)
        print(mode, fields, "seconds", round(monotonic() - start, 3), flush=True)

    reference = Path(__file__).resolve().parents[1] / "out" / "upper.json"
    expected = json.loads(reference.read_text())
    observed = {mode: record["upper.json fields"] for mode, record in result["builds"].items()}
    for mode, record in result["builds"].items():
        record["mismatching upper.json fields"] = sorted(
            key for key in expected[mode].keys() | observed[mode].keys()
            if expected[mode].get(key) != observed[mode].get(key) or
            (key in expected[mode]) != (key in observed[mode])
        )
    result["all upper.json fields match"] = expected == observed
    if args.output:
        args.output.write_text(json.dumps(result, indent=2) + "\n")
    assert result["all upper.json fields match"], observed


if __name__ == "__main__":
    main()
