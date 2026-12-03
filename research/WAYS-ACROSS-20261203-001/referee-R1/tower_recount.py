"""Recount the three-group towers and compare with the two saved Part C tables.

Run from the repository root with .venv/bin/python -B and this file's path.
The inputs are the first cover, the tied layer and the seven-knot cover.
The old results are opened only after the independent counts are complete.
"""

import itertools
import json
import math
import os
from pathlib import Path
import resource
import sys
from time import perf_counter

for setting in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[setting] = "1"
resource.setrlimit(resource.RLIMIT_AS, (2 * 1024**3, 2 * 1024**3))

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import shortest_path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
sys.path.insert(0, str(STUDY.parent / "TIE-EVERY-20261203-001"))
import tieevery
from rules import product as recorded_product

GROUPS = range(3)
RAW_STAGES = {
    ("P6",): "P6 height 1",
    ("S2",): "S2 height 2 (the 48-knot tied layer)",
    ("T7F",): "T7F height 1 (the seven-knot cover)",
    ("S2", "P6"): "S2 (x) P6, height 3 (the written substitution)",
    ("P6", "S2"): "P6 (x) S2, height 3 (the paper's form)",
    ("S2", "S2"): "S2 (x) S2, height 4 (rule B)",
    ("P6",) * 2: "P6^2, height 2 (plain substitution)",
    ("P6",) * 3: "P6^3, height 3 (plain substitution)",
    ("P6",) * 4: "P6^4, height 4 (plain substitution)",
    ("T7F",) * 2: "T7F^2, height 2",
    ("T7F",) * 3: "T7F^3, height 3",
}
RAW_WORDS = {
    (("P6",), 3): "P11 P6, L = 3: groups with a common sequence",
    (("S2",), 4): "P11 S2, L = 4: groups with a common sequence",
    (("P6", "S2"), 4): "P11 P6 and S2 together, L = 4: groups with a sequence common to both",
    (("T7F",), 3): "T7F, L = 3: groups with a common sequence",
    (("T7F",), 4): "T7F, L = 4: groups with a common sequence",
    (("P6", "S2", "T7F"), 4): "T7F, P6 and S2 together, L = 4: groups with a sequence common to all three",
}


def factors():
    return {
        "P6": (1, list(tieevery.H.T)),
        "S2": (2, tieevery.R.advisor_stage()),
        "T7F": (1, [tuple(3 * g + k[g] for g in GROUPS) for k in tieevery.T7F]),
    }


def inventory(knots, width):
    """Count each holding knot once. One step needs at least one shared knot."""
    n = 3 * width
    assert len(set(knots)) == len(knots)
    by_place = np.array(knots, dtype=np.int64)
    assert np.all(by_place // width == np.arange(3))
    counts = np.bincount(by_place.ravel(), minlength=n)
    assert len(counts) == n and np.min(counts) > 0
    moves = np.zeros((n, n), dtype=bool)
    for g, h in itertools.permutations(GROUPS, 2):
        moves[by_place[:, g], by_place[:, h]] = True
    return moves, counts


def build_stage(names, seeds):
    """Number tuples of factor distinctions within each group in list order."""
    heights, lists = zip(*(seeds[name] for name in names))
    widths = [3**h for h in heights]
    width = math.prod(widths)
    names_of = []
    for g in GROUPS:
        members = [range(g * w, (g + 1) * w) for w in widths]
        names_of.append({xs: g * width + i for i, xs in enumerate(itertools.product(*members))})
    knots = [
        tuple(names_of[g][tuple(k[g] for k in ks)] for g in GROUPS)
        for ks in itertools.product(*lists)
    ]
    expected = lists[0]
    height = heights[0]
    for h, next_list in zip(heights[1:], lists[1:]):
        # The product's list of crossings has no effect on its list of knots.
        expected, _ = recorded_product(expected, height, {}, next_list, h, {})
        height += h
    assert set(expected) == set(knots)
    return width, knots


def group_block(moves, g, h):
    w = moves.shape[0] // 3
    return moves[g * w : (g + 1) * w, h * w : (h + 1) * w]


def factor_check(names, readings, moves, counts):
    """Check each holder count, including products where the factor maxima differ by group."""
    width = len(counts) // 3
    for g in GROUPS:
        holder_product = np.ones(1, dtype=np.int64)
        for name in names:
            factor_holders = np.split(readings[name][1], 3)[g]
            holder_product = np.multiply.outer(holder_product, factor_holders).ravel()
        assert np.array_equal(counts[g * width : (g + 1) * width], holder_product)
        for h in GROUPS:
            joint_moves = np.ones((1, 1), dtype=bool)
            for name in names:
                joint_moves = np.kron(joint_moves, group_block(readings[name][0], g, h))
            assert np.array_equal(group_block(moves, g, h), joint_moves)


def word_matrices(moves, length):
    """Boolean matrix multiplication along each legal group sequence."""
    for word in itertools.product(GROUPS, repeat=length + 1):
        if any(g == h for g, h in zip(word, word[1:])):
            continue
        ends = group_block(moves, word[0], word[1])
        for g, h in zip(word[1:], word[2:]):
            ends = ends @ group_block(moves, g, h)
        yield word, ends


def word_text(word):
    return "".join(map(str, word))


def count_words(moves, length):
    w = moves.shape[0] // 3
    good = set()
    failures = total = equal_total = equal_failures = 0
    first_missing = None
    for word, ends in word_matrices(moves, length):
        total += ends.size
        missed = ends.size - int(np.count_nonzero(ends))
        failures += missed
        if word[0] == word[-1]:
            equal_total += w
            equal_failures += w - int(np.count_nonzero(ends.diagonal()))
        if not missed:
            good.add(word)
        elif first_missing is None:
            i, j = np.argwhere(~ends)[0]
            first_missing = [word_text(word), int(word[0] * w + i), int(word[-1] * w + j)]
    return good, {
        "missing and tested word-endpoint choices": [failures, total],
        "missing and tested equal-endpoint choices": [equal_failures, equal_total],
        "first missing choice [groups, from, to]": first_missing,
    }


def measure_stage(names, seeds, readings, source_limit=None):
    width, knots = build_stage(names, seeds)
    moves, holders = inventory(knots, width)
    factor_check(names, readings, moves, holders)
    n = 3 * width
    sources = list(range(n if source_limit is None else min(n, source_limit)))
    distances = shortest_path(csr_matrix(moves), directed=False, indices=sources, unweighted=True)
    assert np.isfinite(distances).all()
    counts = np.bincount(distances.astype(np.int64).ravel()).tolist()
    greatest = len(counts) - 1
    i, j = np.argwhere(distances == greatest)[0]
    degree = np.count_nonzero(moves, axis=1)
    return {
        "distinctions": n,
        "knots": len(knots),
        "greatest steps apart": greatest,
        "holders of a distinction (least, greatest)": [int(holders.min()), int(holders.max())],
        "ordered pairs by steps, beginning at zero": counts,
        "example attaining the greatest steps": [sources[i], int(j)],
        "members exactly one step away (least, greatest)": [int(degree.min()), int(degree.max())],
        "sources read": len(sources),
    }


def seven_knot_witness(seeds, readings):
    """Compare the unrestricted graph direct product with the requested stage product."""
    base = readings["T7F"][0]
    # The two coordinates reach opposite third-group distinctions.
    u, v = 6, 7
    base_words = {}
    for a, b in ((u, v), (v, u)):
        lists = []
        for length in range(1, 4):
            lists.append([
                word_text(word) for word, ends in word_matrices(base, length)
                if (word[0], word[-1]) == (a // 3, b // 3) and ends[a % 3, b % 3]
            ])
        base_words[f"{a} to {b}"] = lists
    width, knots = build_stage(("T7F", "T7F"), seeds)
    product_moves, _ = inventory(knots, width)
    # Product vertices 19=(6,7) and 21=(7,6) in the square's third group.
    row = [19, 3, 26, 1, 21]
    assert all(product_moves[a, b] for a, b in zip(row, row[1:]))
    restricted = shortest_path(csr_matrix(product_moves), directed=False, indices=19, unweighted=True)
    ordinary = csr_matrix(np.kron(base, base))
    unrestricted = shortest_path(ordinary, directed=False, indices=9 * u + v, unweighted=True)
    return {
        "base words joining endpoints by length 1, 2, 3": base_words,
        "product endpoints as base distinctions": [[u, v], [v, u]],
        "ordinary graph direct product, distinctions": ordinary.shape[0],
        "ordinary graph direct product, steps": int(unrestricted[9 * v + u]),
        "same-group product, distinctions": 3 * width,
        "same-group product, steps": int(restricted[21]),
        "one shortest row in the same-group product": row,
        "groups of that row": [x // width for x in row],
    }


def run():
    started = perf_counter()
    seeds = factors()
    readings = {name: inventory(knots, 3**h) for name, (h, knots) in seeds.items()}
    stages = dict.fromkeys([*RAW_STAGES, *itertools.product(seeds, repeat=2), tuple(seeds), ("P6",) * 5])

    # Time actual builds, checks and shortest rows at the eventual memory/thread settings.
    # The five-cover product is the largest vertex set. It also has the most knots.
    t = perf_counter()
    pilot_stage = measure_stage(("P6",) * 5, seeds, readings, source_limit=3)
    stage_seconds = perf_counter() - t
    t = perf_counter()
    count_words(readings["S2"][0], 3)
    word_seconds = perf_counter() - t
    source_count = sum(3 ** (1 + sum(seeds[name][0] for name in names)) for names in stages)
    estimates = {
        "stages": round(stage_seconds * source_count / pilot_stage["sources read"], 4),
        "words": round(3 * (1 + 2 + 4) * word_seconds, 4),
    }
    pilot = {
        "largest stage, sources read": pilot_stage["sources read"],
        "largest stage, distinctions": pilot_stage["distinctions"],
        "largest stage, seconds": round(stage_seconds, 6),
        "tied layer, 24 words of three steps, seconds": round(word_seconds, 6),
        "conservative full estimates in seconds": estimates,
    }
    print("Pilot", json.dumps(pilot), flush=True)
    if "--pilot-only" in sys.argv:
        return
    t = perf_counter()
    measured = {names: measure_stage(names, seeds, readings) for names in stages}
    full_stage_seconds = perf_counter() - t
    t = perf_counter()
    universal = {}
    words = {}
    for name in seeds:
        for length in (3, 4, 5):
            universal[name, length], words[name, length] = count_words(readings[name][0], length)
    certificates = {}
    raw = {}
    for (types, length), key in RAW_WORDS.items():
        common = set.intersection(*(universal[name, length] for name in types))
        by_groups = {
            f"{g} to {h}": sorted(word_text(word) for word in common if word[0] == g and word[-1] == h)
            for g, h in itertools.product(GROUPS, repeat=2)
        }
        certificates[f"{' '.join(types)} at {length}"] = by_groups
        raw[key] = sum(bool(options) for options in by_groups.values())
    for name, label in (("P6", "P6 height 1"), ("S2", "S2 height 2")):
        for length in (3, 4, 5):
            raw[f"{label}: R_{length} fails / sequences"] = words[name, length]["missing and tested word-endpoint choices"]
    for names, key in RAW_STAGES.items():
        raw[key] = {field: measured[names][field] for field in (
            "distinctions", "knots", "greatest steps apart", "holders of a distinction (least, greatest)"
        )}
    full_word_seconds = perf_counter() - t
    witness = seven_knot_witness(seeds, readings)
    target_tables = {
        "towers.json": json.loads((STUDY / "towers.json").read_text()),
        "summary.json Part C": json.loads((STUDY / "summary.json").read_text())["Part C"],
    }
    mismatches = {
        path: {
            key: {"recount": raw.get(key), "saved": saved.get(key)}
            for key in sorted(raw.keys() | saved.keys()) if raw.get(key) != saved.get(key)
        }
        for path, saved in target_tables.items()
    }
    result = {
        "inputs": {"P6": "first cover", "S2": "48-knot tied layer", "T7F": "seven-knot cover"},
        "step": "Two distinct distinctions are one step apart when at least one knot holds both. A row may revisit a distinction or a knot.",
        "enumeration": "Distinct ordered endpoints are counted separately in both orders. Equal endpoints are included.",
        "independent product checks": "Every tuple of knots, every distinction's holder count, and every same-group and cross-group step block checked on every listed product.",
        "saved table comparison": {"keys recounted": len(raw), "mismatches": mismatches},
        "stages": {" ".join(names): rec for names, rec in measured.items()},
        "group words": {f"{name} at {l}": counts for (name, l), counts in words.items()},
        "all common words indexed by factor types, steps, endpoint groups": certificates,
        "comparison on the seven-knot square": witness,
        "runtime": {
            "processes": 1, "threads": 1, "address space limit in GiB": 2,
            "pilot": pilot, "whole-stage reads in seconds": round(full_stage_seconds, 6),
            "word reads in seconds": round(full_word_seconds, 6),
            "total after imports in seconds": round(perf_counter() - started, 6),
            "peak resident memory in KiB": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        },
    }
    output = HERE / "tower_counts.json"
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result["saved table comparison"]), flush=True)
    if any(mismatches.values()):
        raise SystemExit("Differences recorded in tower_counts.json")


if __name__ == "__main__":
    run()
