"""Read the five holder knots after the stop, with the original inputs held fixed."""

from collections import Counter
from hashlib import sha256
from itertools import product
import json

from pysat.solvers import Glucose4

from signed_history import HOLDER, OUT, TERMINAL, allows, clauses, literal, pins

SOURCE_BIRTHS = [23, 73, 59, 88, 104]
NAMES = [5, 22, 10, 37, 55]
OUTPUT = OUT / "five_knot_reading.json"


def five_laws(births):
    pairs = list(zip(NAMES, NAMES[1:] + NAMES[:1]))
    knots = [births[i - 1] for i in SOURCE_BIRTHS]
    assert all(set(knot) == {HOLDER, a, b} for (a, b), knot in zip(pairs, knots))
    return knots


def local_read(knots):
    permitted = []
    for digits in product((0, 1), repeat=len(NAMES)):
        context = sum(value << name for name, value in zip(NAMES, digits))
        signs = [h for h in (0, 1) if all(allows(context | (h << HOLDER), law) for law in knots)]
        assert len(signs) <= 1
        b, middle, last_original, x, y = digits
        if b == last_original and b != middle:
            expected = b if x == y == 1 - b else 1 - b
            assert signs == [expected]
        permitted.append(["".join(map(str, digits)), signs])
    even_and_odd = {}
    for length in (3, 4, 5, 6):
        contexts = product((0, 1), repeat=length)
        count = sum(all(v[i] != v[(i + 1) % length] for i in range(length)) for v in contexts)
        assert count == (2 if length % 2 == 0 else 0)
        even_and_odd[length] = count
    return {"names": NAMES, "truth_table_columns": ["input_in_listed_order", "allowed_holder_values"],
            "truth_table": permitted, "contexts_allowing_both_holder_values_on_closed_lists": even_and_odd}


def cases(stage, words):
    rows, sufficiency, pattern_counts = [], Counter(), Counter()
    with Glucose4(bootstrap_with=clauses(stage)) as solver:
        for word in words:
            b = (word >> 5) & 1
            assert (word >> 10) & 1 == b and (word >> 22) & 1 == 1 - b
            possible = set()
            for h, x, y in product((0, 1), repeat=3):
                fixed = pins(word) + [literal(HOLDER, h), literal(37, x), literal(55, y)]
                if solver.solve(assumptions=fixed):
                    expected = b if x == y == 1 - b else 1 - b
                    assert h == expected
                    possible.add((h, x, y))
            assert {r[0] for r in possible} == {0, 1}
            single_reads = []
            for index, name in ((1, 37), (2, 55)):
                if all(len({row[0] for row in possible if row[index] == v}) <= 1 for v in (0, 1)):
                    single_reads.append(name)
            category = {(37, 55): "either_alone", (37,): "37_alone_only",
                        (55,): "55_alone_only", (): "both_needed_among_these_two"}[tuple(single_reads)]
            sufficiency[category] += 1
            signed_patterns = sorted("".join(str(i ^ b) for i in row) for row in possible)
            pattern_counts[",".join(signed_patterns)] += 1
            rows.append([word, b, sorted(possible), single_reads])
    return {"open_original_inputs": len(words), "single_name_sufficiency_counts": dict(sufficiency),
            "normalized_patterns": dict(pattern_counts),
            "normalized_bits": "Holder, 37 and 55, each exclusive-or with original name 5 for counting complementary words together.",
            "word_columns": ["original_input", "bit_5", "allowed_holder_37_55_triples", "names_individually_sufficient_with_this_input"],
            "words": rows}


def compute():
    raw = TERMINAL.read_bytes()
    terminal = json.loads(raw)
    assert terminal["terminal_birth"] == 798 and terminal["reason"] == "cap_open"
    ordered = json.loads((OUT / "signed_history.json").read_bytes())["ordered_signed_inputs"]
    base, births = terminal["base"], terminal["births"]
    knots = five_laws(births)
    results = {"evidence_role": "Explanatory analysis of the sealed record, chosen after detecting the five knots.",
               "terminal_sha256": sha256(raw).hexdigest(), "births": SOURCE_BIRTHS, "knots": knots,
               "local_reading": local_read(knots), "stages": {}}
    for age, column in [(198, 1), (798, 2)]:
        words = [row[0] for row in ordered if row[column] == 3]
        results["stages"][str(age)] = cases(base + births[:age], words)
    return results


if __name__ == "__main__":
    result = compute()
    encoded = (json.dumps(result, sort_keys=True, separators=(",", ":")) + "\n").encode()
    if OUTPUT.exists():
        assert OUTPUT.read_bytes() == encoded
    else:
        with OUTPUT.open("xb") as f:
            f.write(encoded)
    for age, record in result["stages"].items():
        print(age, record["single_name_sufficiency_counts"], record["normalized_patterns"])
