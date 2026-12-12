"""Independent four-holder contraction using the supplied signed local table."""

import importlib.util
from itertools import product
from math import prod
from pathlib import Path

from incidence import checked_insert, seed


def supplied_basis():
    path = Path(__file__).resolve().parents[1] / "signed" / "check.py"
    spec = importlib.util.spec_from_file_location("signed_basis_witness", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return tuple(module.basis(100 + i) for i in range(4))


def potential_word(values):
    labels = []
    for omitted in range(4):
        first, second, third = (values[i] for i in range(4) if i != omitted)
        labels.append(3 * ((second - first) % 3) + (third - first) % 3)
    return tuple(labels)


def pair_matrix(table, column):
    groups = [dict() for _ in range(9)]
    for word, weight in table.items():
        groups[word[column]][word[:column] + word[column + 1:]] = weight
    contractions = {}
    for a, b in product(range(9), repeat=2):
        terms = tuple(weight * groups[b][remaining] for remaining, weight in groups[a].items()
                      if weight and groups[b].get(remaining))
        contractions[a, b] = (sum(terms), len(terms), any(t > 0 for t in terms) and any(t < 0 for t in terms))
    return contractions


def signed_checks():
    bases = supplied_basis()
    for scale, matrix in bases:
        columns = tuple(zip(*matrix))
        for i, j in product(range(9), repeat=2):
            assert sum(x * y for x, y in zip(columns[i], columns[j])) == scale**2 * (i == j)
    original = {potential_word(potentials): 1 for potentials in product(range(3), repeat=4)}
    assert len(original) == 27
    weights = {word: sum(prod(matrix[a][b] for (_, matrix), a, b in zip(bases, word, row)) for row in original)
               for word in product(range(9), repeat=4)}
    assert all(bool(w) == (sum(x != 0 for x in word) != 1) for word, w in weights.items())
    scale = prod(d for d, _ in bases)
    tests = []
    for color in range(4):
        flat = pair_matrix(original, color)
        signed = pair_matrix(weights, color)
        normalized = sum(total**2 for total, _, _ in signed.values()) // scale**4
        assert sum(total**2 for total, _, _ in signed.values()) == 81 * scale**4
        assert normalized == sum(total**2 for total, _, _ in flat.values()) == 81
        canceled = sum(total == 0 and support > 0 and both for total, support, both in signed.values())
        assert canceled == 72
        graph = checked_insert(seed(4), set(range(4)) - {color}, {color: 0})
        completed = 0
        for word, value in weights.items():
            if value:
                background = int(any(word))
                for v in range(1, 4):
                    physical = tuple(word[c] if graph[c][v] == 0 else background for c in range(4))
                    assert weights[physical]
                completed += 1
        assert completed == 6529
        tests.append({"split_color": color, "allowed_local_words_with_a_nonzero_physical_extension": completed,
                      "normalized_signed_sum": normalized, "literal_flat_count": 81,
                      "supported_assignments_without_summing_signs": sum(support**2 for _, support, _ in signed.values()),
                      "two_holder_boundary_pairs_canceled_despite_support": canceled})
    return tests
