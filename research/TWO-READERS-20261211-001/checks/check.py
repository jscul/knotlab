"""Exact counts on the two named archives and the frozen reader controls."""

import argparse
from collections import Counter
from fractions import Fraction
from functools import lru_cache
import gzip
from hashlib import sha256
from itertools import combinations, permutations, product
import json
import os
from pathlib import Path
import subprocess
import sys
from time import perf_counter


ROOT = Path(__file__).resolve().parents[3]
ARCHIVE = (
    ROOT / "artifacts/FOUR-READINGS-20261120-001C"
    / "FOUR-READINGS-20261120-001C-E001_embodied_settings"
)
ROSTERS = ("tree_4_2_extra", "tree_4_3_extra")
REPEATED = "two_unmarked_in_common"
BITS = (0, 1)
TRIPLES = tuple(product(BITS, repeat=3))
MARK_WORDS = tuple(product(BITS, repeat=6))
ODD_SIGNS = tuple(signs for signs in product((1, -1), repeat=4)
                  if signs.count(-1) in (1, 3))
IDENTITY = tuple(range(6))


def word_index(bits):
    value = 0
    for bit in bits:
        value = 2 * value + bit
    return value


def project(word, marks):
    return word_index((word >> mark) & 1 for mark in marks)


def literal_words(rows, stop=None):
    masks = [sum(1 << position for position in row) for row in rows]
    limit = 1 << (1 + max(map(max, rows)))
    words = []
    for word in range(limit if stop is None else min(stop, limit)):
        for mask in masks:
            local = word & mask
            if local == 0 or local == mask:
                break
        else:
            words.append(word)
    return words


def histogram(words, marks):
    counts = [0] * (1 << len(marks))
    for word in words:
        counts[project(word, marks)] += 1
    return counts


def orientations(correlations):
    return {
        "".join("+" if sign > 0 else "-" for sign in signs):
        sum(sign * value for sign, value in zip(signs, correlations, strict=True))
        for signs in ODD_SIGNS
    }


def score(counts, order=IDENTITY):
    """Scan the same six-word histogram for embodied and independent indices."""
    answers = [[0] * 4 for _ in range(4)]
    independent = [[0] * 4 for _ in range(4)]
    registers = [[[0] * 4 for _ in range(4)] for _ in range(2)]
    for word, weight in zip(MARK_WORDS, counts, strict=True):
        a0, a1, s, b0, b1, t = (word[i] for i in order)
        context = 2 * s + t
        a, b = (a0, a1), (b0, b1)
        answers[context][2 * a[s] + b[t]] += weight
        registers[0][context][2 * a0 + a1] += weight
        registers[1][context][2 * b0 + b1] += weight
        for i, j in product(BITS, repeat=2):
            independent[2 * i + j][2 * a[i] + b[j]] += weight

    def correlations(table):
        return [Fraction(row[0] + row[3] - row[1] - row[2], sum(row))
                for row in table]

    masses = list(map(sum, answers))
    free = correlations(independent)
    free_signed = orientations(free)
    assert max(free_signed.values()) <= 2
    result = {
        "masses": masses,
        "free_correlations": free,
        "free_signed": free_signed,
        "free_maximum": max(free_signed.values()),
        "nonempty": all(masses),
    }
    if not result["nonempty"]:
        return result
    tested_cells = (((0, 1), (2, 3)), ((0, 2), (1, 3)))
    cross_differences = [
        [a * masses[j] - b * masses[i]
         for a, b in zip(by_cell[i], by_cell[j], strict=True)]
        for by_cell, pairs in zip(registers, tested_cells, strict=True)
        for i, j in pairs
    ]
    tv = [
        Fraction(sum(map(abs, differences)), 2 * masses[i] * masses[j])
        for differences, (i, j) in zip(
            cross_differences, sum(tested_cells, ()), strict=True)
    ]
    embodied = correlations(answers)
    signed = orientations(embodied)
    result.update(
        equal_masses=len(set(masses)) == 1,
        hidden=all(difference == 0 for row in cross_differences for difference in row),
        marginal_tv=tv,
        full_register_counts=registers,
        answer_counts=answers,
        correlations=embodied,
        signed=signed,
        maximum=max(signed.values()),
    )
    return result


@lru_cache(maxsize=None)
def knotlab(width, allowed):
    labels = tuple("ABCDE"[:width])
    rejected = sorted(set(range(1 << width)) - set(allowed))
    clauses = [
        " ".join(f"~{label}" if bit == "1" else label
                 for label, bit in zip(labels, f"{word:0{width}b}", strict=True))
        for word in rejected
    ]
    run = subprocess.run(
        [sys.executable, "-B", "-m", "knotlab", "check", "--cnf", "; ".join(clauses),
         "--loops", *labels[:-1], "--contact", labels[-1]],
        env={**os.environ, "PYTHONPATH": str(ROOT / "tools")},
        cwd=ROOT, check=True, capture_output=True, text=True, timeout=10,
    )
    verdicts = ("K1 binding: yes", "K2 loss on erasure: yes", "K3 coexistence: yes")
    assert all(verdict in run.stdout for verdict in verdicts)
    return [True] * 3


def check_roster(sample, age):
    record = sample["laws"]["nae"]["stages"][age]
    rows = tuple(tuple(row) for row in record["supports"])
    holders = Counter(mark for row in rows for mark in row)
    width = len(holders)
    assert set(holders) == set(range(width))
    assert all(count in (1, 2) for count in holders.values())
    assert all(len(row) == len(set(row)) >= 3 for row in rows)
    words = literal_words(rows)
    assert len(words) == record["complete_states"]
    assert set(words) == {(1 << width) - 1 - word for word in words}
    if age == 1:
        old = tuple(tuple(row) for row in sample["old"])
        old_holders = Counter(mark for row in old for mark in row)
        mask = (1 << len(old_holders)) - 1
        assert rows[:len(old)] == old
        assert {word & mask for word in words} == set(literal_words(old))
        births = sample["laws"]["nae"]["growth"]["births"]
        new_rows = rows[len(old):]
        spent = Counter(mark for row in new_rows for mark in row if mark in old_holders)
        assert spent == Counter(mark for mark in old_holders if old_holders[mark] == 1)
        for i, (row, birth) in enumerate(zip(new_rows, births, strict=True), len(old)):
            inherited = set(row) & old_holders.keys()
            fresh = set(row) - inherited
            parents = [j for j, past in enumerate(old) if inherited.intersection(past)]
            assert (i, sorted(inherited), sorted(fresh), parents) == (
                birth["knot"], sorted(birth["consumed"]), sorted(birth["fresh"]), birth["parents"])
            assert all(holders[name] == 1 for name in fresh)
    projections = []
    for row, prior in zip(rows, record["gates"], strict=True):
        allowed = tuple(i for i, count in enumerate(histogram(words, row)) if count)
        assert allowed == tuple(range(1, (1 << len(row)) - 1))
        assert list(allowed) == prior["projected_patterns"]
        projections.append({"allowed": allowed, "k1_k2_k3": knotlab(len(row), allowed)})
    prior_readings = []
    for slot in record["slots"]:
        if (placement := slot["placement"]) is None:
            continue
        marks = tuple(placement["alice"] + placement["bob"])
        counts = histogram(words, marks)
        assert counts == slot["histogram"]
        report = score(counts)
        assert report["hidden"] == slot["embodied"]["full_hidden"]
        assert str(report["maximum"]) == slot["embodied"]["I"]["maximum"]
        prior_readings.append({"marks": marks, "report": report})
    return rows, words, projections, prior_readings


def partitions(rows):
    """List every split once, with support 0 on the first side."""
    indices = tuple(range(len(rows)))
    for pattern in product(BITS, repeat=len(rows) - 1):
        first = (0,) + tuple(i for i, bit in enumerate(pattern, 1) if bit)
        second = tuple(i for i in indices if i not in first)
        if second:
            first_names = set().union(*(rows[i] for i in first))
            second_names = set().union(*(rows[i] for i in second))
            yield first, second, tuple(sorted(first_names & second_names))


def matched_counts(rows, first, second, shared, left, right):
    def side_table(indices, marks):
        names = sorted(set().union(*(rows[i] for i in indices)))
        local = {name: i for i, name in enumerate(names)}
        side_rows = tuple(tuple(local[name] for name in rows[i]) for i in indices)
        read = tuple(local[name] for name in shared + marks)
        allowed = histogram(literal_words(side_rows), read)
        return [allowed[h * 8:(h + 1) * 8] for h in range(4)]

    alice, bob = side_table(first, left), side_table(second, right)
    counts = [
        sum(a[i] * b[j] for a, b in zip(alice, bob, strict=True))
        for i, j in product(range(8), repeat=2)
    ]
    return counts, alice, bob


def census(sample, age):
    rows, words, projections, archival = check_roster(sample, age)
    cuts = list(partitions(rows))
    trials = []
    candidate_count = 0
    one_bit_excluded = 0
    for i, j in combinations(range(len(rows)), 2):
        separating = [
            (first, second, shared) if i in first else (second, first, shared)
            for first, second, shared in cuts if (i in first) != (j in first)
        ]
        minimum = min(len(shared) for _, _, shared in separating)
        for left, right in product(combinations(rows[i], 3), combinations(rows[j], 3)):
            if any(set(left).intersection(row) and set(right).intersection(row) for row in rows):
                continue
            candidate_count += 1
            eligible = [
                (first, second, shared) for first, second, shared in separating
                if len(shared) == 2 and set(shared).isdisjoint(left + right)
            ]
            if eligible and minimum < 2:
                one_bit_excluded += 1
            if not eligible or minimum != 2:
                continue
            counts = histogram(words, left + right)
            assert counts == counts[::-1]
            splits = []
            for first, second, shared in eligible:
                matched, alice, bob = matched_counts(rows, first, second, shared, left, right)
                assert counts == matched
                splits.append({"first": first, "second": second, "shared": shared,
                               "left_side_counts": alice, "right_side_counts": bob})
            readings = []
            for alice_order, bob_order in product(permutations(range(3)), permutations(range(3, 6))):
                order = alice_order + bob_order
                readings.append({"order": order, "report": score(counts, order)})
            trials.append({"reader_supports": [i, j], "left": left, "right": right,
                           "minimum_shared": minimum, "splits": splits,
                           "six_word_counts": counts, "readings": readings})
    summary = {}
    eligible = [(trial, reading) for trial in trials for reading in trial["readings"]]
    for label, are_equal in (("equal_masses", True), ("unequal_masses", False)):
        measured = [(trial, reading) for trial, reading in eligible if
                    reading["report"].get("equal_masses") == are_equal]
        reports = [reading["report"] for _, reading in measured]
        hidden = [report for report in reports if report["hidden"]]
        nearest = min(measured, key=lambda item: max(item[1]["report"]["marginal_tv"]),
                      default=None)
        summary[label] = {
            "readings": len(reports),
            "hidden": len(hidden),
            "max_before_hiding": max((report["maximum"] for report in reports), default=None),
            "max_with_hiding": max((report["maximum"] for report in hidden), default=None),
            "strict_excess_with_hiding": sum(report["maximum"] > 2 for report in hidden),
            "free_max": max((report["free_maximum"] for report in reports), default=None),
            "least_largest_tv": max(nearest[1]["report"]["marginal_tv"]) if nearest else None,
            "closest_ordered_marks": (
                [(nearest[0]["left"] + nearest[0]["right"])[i] for i in nearest[1]["order"]]
                if nearest else None),
        }
    return {
        "name": sample["name"], "age": age, "knots": rows, "complete_words": len(words),
        "knot_projections": projections, "archival_placement_replays": archival,
        "cuts_by_common_names": dict(sorted(Counter(len(cut[2]) for cut in cuts).items())),
        "separated_triples_before_minimum": candidate_count,
        "triples_with_two_name_cut_excluded_by_smaller_cut": one_bit_excluded,
        "qualifying_triples": len(trials),
        "qualifying_splits": sum(len(trial["splits"]) for trial in trials),
        "missing_selector_cell": sum(not reading["report"]["nonempty"] for _, reading in eligible),
        "summary": summary, "trials": trials,
    }


def supplied_factorization():
    hidden_words = ((0, 0), (1, 1), (0, 1), (1, 0))
    relative_pairs = ((1, 0), (1, 1), (0, 1))
    column_weights = ((2, 2, 0), (0, 1, 0), (2, 0, 0), (0, 0, 3))
    weights = {}
    for h, (s, t) in product(range(4), product(BITS, repeat=2)):
        for i, j in product(range(3), repeat=2):
            weight = column_weights[h ^ s][i] * column_weights[h ^ t][j]
            if weight:
                a0, a1 = (bit ^ s for bit in relative_pairs[i])
                b0, b1 = (bit ^ t for bit in relative_pairs[j])
                weights[a0, a1, s, b0, b1, t, *hidden_words[h]] = weight
    assert all(weights[tuple(1 - bit for bit in word)] == weight
               for word, weight in weights.items())
    raw = Counter()
    unweighted = Counter()
    for word, weight in weights.items():
        raw[word[:6]] += weight
        unweighted[word[:6]] += 1
    report = score([raw[word] for word in MARK_WORDS])
    assert report["masses"] == [30, 20, 20, 30]
    assert report["hidden"] and report["maximum"] == Fraction(32, 15)
    assert all({word[start:start + 3] for word in weights} == set(TRIPLES[1:-1])
               for start in (0, 3))
    return {"column_words": hidden_words, "relative_pairs": relative_pairs,
            "column_weights": column_weights, "globally_complement_invariant": True,
            "weighted_words": {"".join(map(str, key)): value for key, value in sorted(weights.items())},
            "report": report, "unit_per_supported_eight_word": score(
                [unweighted[word] for word in MARK_WORDS])}


def prior_positives():
    given = json.loads((ARCHIVE / "abstract_control.json").read_text())
    abstract = score(given["uniform_histogram"])
    assert abstract["hidden"] and abstract["maximum"] == 4
    assert abstract["free_maximum"] == 2
    occupied = Counter()
    unit = Counter()
    for word in product(BITS, repeat=8):
        a0, a1, s, b0, b1, t, pa, pb = word
        if (a0 + a1 + s + pa) % 2 or (b0 + b1 + t + pb) % 2:
            continue
        right_parity = ((a0, a1)[s] ^ (b0, b1)[t]) == s * t
        occupied[word[:6]] += 5 if right_parity else 1
        unit[word[:6]] += 1
    weighted = score([occupied[word] for word in MARK_WORDS])
    uniform = score([unit[word] for word in MARK_WORDS])
    assert weighted["hidden"] and weighted["maximum"] == Fraction(8, 3)
    assert uniform["hidden"] and uniform["maximum"] == 0
    return {"supplied_six_mark_relation": abstract, "five_to_one": weighted,
            "five_to_one_same_roster_unit_weights": uniform}


def packed(obj):
    if isinstance(obj, Fraction):
        return str(obj)
    raise TypeError(type(obj))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    archive = ARCHIVE / "sample_tables.json.gz"
    records = {sample["name"]: sample for sample in json.loads(gzip.decompress(archive.read_bytes()))}
    repeated = census(records[REPEATED], 0)
    assert repeated["qualifying_triples"] == 1
    assert repeated["summary"]["unequal_masses"]["least_largest_tv"] == Fraction(15, 1064)
    supplied = supplied_factorization()
    positives = prior_positives()
    if args.pilot:
        prefix_size = 1 << 14
        rows = records[ROSTERS[0]]["laws"]["nae"]["stages"][1]["supports"]
        started = perf_counter()
        prefix = literal_words(rows, stop=prefix_size)
        elapsed = perf_counter() - started
        print(json.dumps({"prefix_assignments": prefix_size, "prefix_allowed": len(prefix),
                          "prefix_seconds": elapsed, "scaled_two_literal_scans_seconds": 64 * elapsed,
                          "repeated_meeting": repeated["summary"],
                          "supplied_factorized_max": supplied["report"]["maximum"],
                          "old_weighted_max": positives["five_to_one"]["maximum"]}, default=packed))
        return
    result = {"archive_sha256": sha256(archive.read_bytes()).hexdigest(),
              "physical": [census(records[name], 1) for name in ROSTERS],
              "repeated_meeting_control": repeated, "supplied_factorized_control": supplied,
              "prior_positives": positives}
    if args.output:
        args.output.write_text(json.dumps(result, default=packed, separators=(",", ":")) + "\n")
    print(json.dumps({row["name"]: row["summary"] for row in result["physical"]}, default=packed))


if __name__ == "__main__":
    main()
