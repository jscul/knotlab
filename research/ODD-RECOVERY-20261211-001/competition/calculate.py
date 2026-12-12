"""Print exact finite certificates for pair costs in the two odd harmonies."""

import json
from collections import Counter

from pysat.solvers import Solver


def compatible_words(p, t, omissions=()):
    clauses = [[-1]]
    for step in (1, t, 2, 2 * t):
        for start in range(p):
            row = [1 + (start + j * step) % p for j in range(3)]
            if (start, step) in omissions:
                a, b, c = row
                clauses.extend(([-a, b], [a, -b], [-b, c], [b, -c]))
            else:
                clauses.extend((row, [-letter for letter in row]))
    with Solver(name="cadical153", bootstrap_with=clauses) as solver:
        while solver.solve():
            assignment = solver.get_model()[:p]
            yield "".join("1" if a > 0 else "0" for a in assignment)
            solver.add_clause([-a for a in assignment])


def orbit_name(word):
    opposite = word.translate(str.maketrans("01", "10"))
    return min(
        v[i:] + v[:i] for v in (word, opposite) for i in range(len(v))
    )


def equalities(word, step):
    return [int(a == word[(i + step) % len(word)]) for i, a in enumerate(word)]


def lower_row(word, t):
    return equalities(word, 1) + equalities(word, t)


def counts(word, t):
    return [sum(equalities(word, s)) for s in (1, t, 2, 2 * t, 4, 4 * t)]


def bad_triples(word, t):
    p = len(word)
    return [
        sum(word[i] == word[(i + s) % p] == word[(i + 2 * s) % p] for i in range(p))
        for s in (1, t, 2, 2 * t)
    ]


def rank_mod(rows, modulus):
    pivots = {}
    for row in rows:
        current = [a % modulus for a in row]
        for i, a in enumerate(current):
            if a == 0:
                continue
            if i not in pivots:
                scale = pow(a, -1, modulus)
                pivots[i] = [v * scale % modulus for v in current]
                break
            other = pivots[i]
            for j in range(i, len(current)):
                current[j] = (current[j] - a * other[j]) % modulus
    return len(pivots)


def study(p, t):
    words = sorted(compatible_words(p, t))
    roster = []
    for rep in sorted({orbit_name(w) for w in words}):
        moments = [
            sum(i * a for i, a in enumerate(equalities(rep, s))) % p for s in (1, t)
        ]
        roster.append({"word": rep, "counts": counts(rep, t), "first_moments": moments})
    reference = lower_row(words[0], t)
    differences = [
        [a - b for a, b in zip(lower_row(w, t), reference)] for w in words[1:]
    ]
    isolated = {}
    for s in (1, t, 2, 2 * t):
        histogram = Counter()
        witnesses = {}
        for word in compatible_words(p, t, {(0, s)}):
            difference = sum(equalities(word, 1)) - sum(equalities(word, t))
            histogram[difference] += 1
            witnesses[difference] = min(word, witnesses.get(difference, word))
        isolated[str(s)] = {
            "difference_counts_with_triple_zero": dict(sorted(histogram.items())),
            "one_word_per_difference": dict(sorted(witnesses.items())),
        }
    return {
        "period": p,
        "second_step": t,
        "words_modulo_complement": len(words),
        "roster_modulo_rotations_and_complement": roster,
        "rank_of_lower_differences_mod_period": rank_mod(differences, p),
        "single_violated_triple_at_zero": isolated,
    }


def report():
    competitor = "".join("1" if 26 * x % 73 < 34 else "0" for x in range(73))
    competitor_61 = "".join("1" if 20 * x % 61 < 26 else "0" for x in range(61))
    several = "1101101101101101101101101101101101010010010101001001010010010101001001010"
    controls = {}
    for name, word in (("unit_pair_competitor", competitor), ("several_violations", several)):
        controls[name] = {
            "word": word,
            "counts": counts(word, 27),
            "violations": bad_triples(word, 27),
        }
    joint = []
    for starts in ((0, 1), (0, 2), (0, 8), (0, 1, 2)):
        histogram = Counter()
        witnesses = {}
        for word in compatible_words(73, 27, {(x, 2) for x in starts}):
            difference = sum(equalities(word, 1)) - sum(equalities(word, 27))
            histogram[difference] += 1
            witnesses[difference] = min(word, witnesses.get(difference, word))
        joint.append({
            "starts_at_step_two": list(starts),
            "difference_counts_modulo_complement": dict(sorted(histogram.items())),
            "one_word_per_difference": dict(sorted(witnesses.items())),
        })
    return {
        "periods": [study(61, 11), study(73, 27)],
        "controls_at_73": controls,
        "unit_cost_control_at_61": {"word": competitor_61, "counts": counts(competitor_61,11)},
        "simultaneous_violations_at_73": joint,
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True))
