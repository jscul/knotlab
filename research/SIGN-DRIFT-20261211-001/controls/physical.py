"""Independent literal calculations on the archived eight physical rows."""

from collections import Counter
from fractions import Fraction
from functools import cache
from itertools import combinations
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[3]
ARCHIVE = ROOT / "proofs/CLAMP-LEARN-20261112-001A/CLAMP-LEARN-20261112-001A-P001_a_clamped_phase"
sys.path.insert(0, str(ARCHIVE))
import clamp_lib as archive


BASE = archive.J.Space(1)
ROWS = tuple(tuple(row) for row in BASE.K.pt)
HELD = tuple(BASE.ports)
FREE = tuple(p for p in range(8) if p not in HELD)
PARAMS = archive.C.PARAMS
assert len(ROWS) == 8 and HELD == (0, 1, 4, 5)
assert PARAMS["T_hot"] == 2 and PARAMS["envelope"] == 4
assert archive.I.near_lines(BASE.K, HELD, PARAMS["rmax"]) == set(range(8))


def bits(word, width):
    return [word >> i & 1 for i in range(width)]


def projection(word):
    return sum(((word >> p) & 1) << (3 - i) for i, p in enumerate(HELD))


def lift(word):
    return sum(((word >> (3 - i)) & 1) << p for i, p in enumerate(HELD))


def sites(row, positions):
    return sum(1 << (3 * row + position) for position in positions)


NAME_SITES = tuple(sum(sites(i, (k,)) for i, row in enumerate(ROWS)
                       for k, name in enumerate(row) if name == p) for p in range(8))
NAME_GAUGES = tuple(sum(NAME_SITES[p] for p in range(8) if word >> p & 1) for word in range(256))
HELD_MASK = lift(15)


def physical_cycles():
    cycles = []
    for i, j in combinations(range(8), 2):
        overlap = sorted(set(ROWS[i]) & set(ROWS[j]))
        for chosen in combinations(overlap, 2):
            cycles.append(sites(i, (ROWS[i].index(p) for p in chosen)) |
                          sites(j, (ROWS[j].index(p) for p in chosen)))
    assert cycles
    return tuple(sorted(cycles))


CYCLES = physical_cycles()


def canonical(literals):
    word = 0
    for i in range(8):
        row = literals >> (3 * i) & 7
        first = row & 1
        code = ((row >> 1 & 1) ^ first) | (((row >> 2 & 1) ^ first) << 1)
        word |= code << (2 * i)
    return word


@cache
def physical_word(q):
    return sum(((q >> (2 * i)) & 3) << (3 * i + 1) for i in range(8))


GAUGES_Q = tuple(canonical(mask) for mask in NAME_GAUGES)


def floor(literals):
    return all((literals >> (3 * i)) & 7 not in (0, 7) for i in range(8))


def grade(literals):
    violated = tuple(i for i in range(8) if (literals >> (3 * i)) & 7 in (0, 7))
    cycles = tuple((literals & mask).bit_count() % 2 for mask in CYCLES)
    minority = min(sum(cycles), len(cycles) - sum(cycles))
    eligible = sum(sites(i, (0, 1, 2)) for i in violated)
    for mask, value in zip(CYCLES, cycles):
        if minority and cycles.count(value) == minority:
            eligible |= mask
    return 2 * (len(violated) + minority), eligible, cycles


@cache
def energy(q):
    return grade(physical_word(q))[0]


@cache
def proposals(q, sign):
    """Return accepted destinations, their rational proposal shares, and exponents of exp(-1)."""
    literals = physical_word(q)
    before, eligible, _ = grade(literals)
    masks = tuple(1 << at for at in range(24) if eligible >> at & 1) if sign else tuple(NAME_SITES[p] for p in FREE)
    good = []
    for mask in masks:
        altered = literals ^ mask
        destination = canonical(altered)
        after = energy(destination)
        if after <= PARAMS["envelope"]:
            assert (after - before) % 2 == 0
            exponent = max(0, (after - before) // 2)
            assert exponent <= 2
            good.append((destination, Fraction(1, len(masks)), exponent))
    return tuple(good)


def orbit_index():
    bases = [-1] * 65536
    gauges = [-1] * 65536
    for q, base in enumerate(bases):
        if base >= 0:
            continue
        for g in range(128):
            equivalent = q ^ GAUGES_Q[g]
            assert bases[equivalent] in (-1, q)
            bases[equivalent] = q
            gauges[equivalent] = projection(g)
    representatives = tuple(q for q, root in enumerate(bases) if root == q)
    assert len(representatives) == 512 and len(set(GAUGES_Q[:128])) == 128
    return bases, gauges, representatives


def floor_states(signs):
    return tuple(word for word, names in enumerate(NAME_GAUGES) if floor(signs ^ names))


def rest_representatives(representatives):
    laws = {}
    for q in representatives:
        signs = physical_word(q)
        values = {(signs & mask).bit_count() % 2 for mask in CYCLES}
        if len(values) == 1:
            solutions = floor_states(signs)
            if solutions:
                laws[q] = solutions
    assert len(laws) == 64
    return laws


def start_physical(laws, clamp, all_gauges=False):
    """Draw uniform rest law, uniform assignment of its floor, and uniform name flips."""
    probability = Counter()
    gauges = range(256) if all_gauges else tuple(lift(g) for g in range(16))
    held = lift(clamp)
    for q, sols in laws.items():
        signs = physical_word(q)
        share = Fraction(1, len(laws) * len(gauges) * len(sols))
        for g in gauges:
            flipped_signs = signs ^ NAME_GAUGES[g]
            for x in sols:
                physical = ((x ^ g) & ~HELD_MASK) | held
                literal = flipped_signs ^ NAME_GAUGES[physical]
                probability[canonical(literal)] += share
    assert sum(probability.values()) == 1
    return probability


def switch(q, source, target):
    physical = physical_word(q)
    return canonical(physical ^ NAME_GAUGES[lift(source ^ target)])


def old_checks(bases, laws):
    old_rest = archive.rest_laws("GE")
    archived_laws = {bases[canonical(sum(b << i for i, b in enumerate(s)))]: s for s in old_rest}
    assert set(archived_laws) == set(laws) and len(old_rest) == len(laws)
    _, archived_sequences = archive.G.N.shortest_sequences(ROWS)
    old_cycles = {sum(1 << (3 * i + ROWS[i].index(word)) for i, word in cy) for cy in archived_sequences}
    assert old_cycles == set(CYCLES)
    examples = (0, 1, 0x5555, 12345, 65535, *list(laws)[:8])
    comparisons = 0
    for q in examples:
        for x in (0, 37, 254):
            literals = physical_word(q)
            engine = archive.G.GradeEngine(BASE.K, BASE.S, bits(literals ^ NAME_GAUGES[x], 24), bits(x, 8))
            expected, eligible, _ = grade(literals)
            assert engine.W == expected
            assert sum(1 << (3 * i + j) for i, j in engine.learn_sites()) == eligible
            for name in FREE:
                change = NAME_SITES[name]
                assert engine.delta(engine.sites_of_point[name])[0] == grade(literals ^ change)[0] - expected
                comparisons += 1
            for at in range(24):
                assert engine.delta([divmod(at, 3)])[0] == grade(literals ^ (1 << at))[0] - expected
                comparisons += 1
    return {"archived_rest_laws": len(old_rest), "full_grade_and_site_checks": len(examples) * 3,
            "archived_delta_checks": comparisons}
