"""Exact projection gate for finite stages of unsigned NAE knots.

Each knot forbids its two constant words. Every state has a complementary
state, so after satisfiability, single distinctions are free. For a pair or
triple it suffices to consider the words beginning with zero. If two different
complement classes were absent on a triple, absent representatives could be
chosen differing in one place. Their shared pair would then have a missing
word. Thus among triples with free pairs, a laid knot has exactly its stated
relation, and an unlaid triple has at most one missing representative.
"""

from dataclasses import dataclass
from itertools import combinations
from operator import index

from pysat.solvers import Solver


@dataclass(frozen=True)
class GateResult:
    allowed: bool = True
    ties: tuple = ()
    invalid_laid: tuple = ()
    missing: tuple = ()
    bonds: tuple = ()
    complete: bool = True

    @property
    def forced(self):
        return self.missing

    @property
    def passed(self):
        return self.allowed and not (self.ties or self.invalid_laid or self.missing or self.bonds)

    @property
    def reason(self):
        if not self.allowed:
            return "no allowed state"
        if self.ties:
            return "tied pair"
        if self.missing:
            return "implied not-all-equal relation unheld"
        if self.bonds:
            return "bond of another shape"
        return "kept"


def _triples(knots):
    result = []
    for knot in knots:
        members = tuple(sorted(map(index, knot)))
        if len(members) != 3 or len(set(members)) != 3:
            raise ValueError("a knot must hold three distinct integer distinctions")
        result.append(members)
    return tuple(result)


def _names(knots):
    names = sorted({v for knot in knots for v in knot})
    return names, {v: sat_var for sat_var, v in enumerate(names, 1)}


def _clauses(knots, encoding):
    for knot in knots:
        row = [encoding[v] for v in knot]
        yield row
        yield [-v for v in row]


def _ones(solver, bits):
    # One bit per distinction set to 1 by this actual extension.
    return sum(bits[lit] for lit in solver.get_model() if lit > 0)


def _missing_thirds(solver, pins, eligible, witness, bits):
    need_zero = eligible & witness
    need_one = eligible & ~witness
    while need_zero or need_one:
        value = int(not need_zero)
        need = need_one if value else need_zero
        bit = need & -need
        var = bit.bit_length()
        if solver.solve(assumptions=[*pins, var if value else -var]):
            witness = _ones(solver, bits)
            need_zero &= witness
            need_one &= ~witness
        else:
            yield var, value, bit
            if value:
                need_one ^= bit
            else:
                need_zero ^= bit


def check_gate(triples, *, stop_on_failure=False):
    """Return the exact verdict and diagnostics in the input's distinction IDs.

    Missing entries are unlaid NAE triples. Ties and other-shape bonds contain
    (distinctions, forbidden representative) entries. Each representative
    begins with zero. With early exit, one witness is enough for the verdict
    and complete=False marks an incomplete inventory of diagnostics.
    """
    laid = set(_triples(triples))
    names, encoding = _names(laid)
    n = len(names)
    bits = [0] + [1 << i for i in range(n)]
    all_bits = (1 << n) - 1
    ties = []
    forbidden = [0] * (n + 1)
    known_thirds = {}
    for a, b, c in laid:
        pair = encoding[a], encoding[b]
        known_thirds[pair] = known_thirds.get(pair, 0) | bits[encoding[c]]

    with Solver(bootstrap_with=list(_clauses(sorted(laid), encoding))) as solver:
        if not solver.solve():
            return GateResult(allowed=False)

        # Retain one extension per allowed pair word to seed its triple tests.
        # A single new extension may answer many remaining third-value queries.
        seeds = []
        for a, b in combinations(range(1, n + 1), 2):
            models = []
            for value in (0, 1):
                if solver.solve(assumptions=[-a, b if value else -b]):
                    models.append(_ones(solver, bits))
                else:
                    ties.append(((names[a - 1], names[b - 1]), (0, value)))
                    if stop_on_failure:
                        return GateResult(ties=tuple(ties), complete=False)
                    forbidden[a] |= bits[b]
                    forbidden[b] |= bits[a]
            if len(models) == 2:
                seeds.append((a, b, models))

        invalid = tuple(sorted(
            knot for knot in laid
            if any(forbidden[encoding[a]] & bits[encoding[b]] for a, b in combinations(knot, 2))
        ))
        missing, bonds = [], []
        for a, b, models in seeds:
            # Packed flags encode which larger distinctions complete a triple
            # with free pairs whose full relation has yet to be established.
            candidates = all_bits ^ ((1 << b) - 1)
            candidates &= ~(forbidden[a] | forbidden[b] | known_thirds.get((a, b), 0))
            for value, model in enumerate(models):
                pins = (-a, b if value else -b)
                for c, last_value, bit in _missing_thirds(solver, pins, candidates, model, bits):
                    knot = names[a - 1], names[b - 1], names[c - 1]
                    if value or last_value:
                        bonds.append((knot, (0, value, last_value)))
                    else:
                        missing.append(knot)
                    if stop_on_failure:
                        return GateResult(missing=tuple(missing), bonds=tuple(bonds), complete=False)
                    candidates ^= bit  # No second representative can be absent here.
        return GateResult(ties=tuple(ties), invalid_laid=invalid,
                          missing=tuple(sorted(missing)), bonds=tuple(sorted(bonds)))


def prefix_gates(base, births, *, stop_on_failure=False):
    """Yield one exact diagnostic per cumulative birth, starting after base.

    If the endpoint is satisfiable with free pairs, so is each prefix. Any
    triple word absent at a prefix also is absent at the endpoint, which
    identifies all possible absences. Over successive prefixes an absence
    persists. Search for its first occurrence, from the first prefix holding
    all its distinctions through the last one where the triple is unlaid.
    If the endpoint is unsatisfiable or has a tied pair, read prefixes by the
    direct test. An early exit yields through the first refused prefix.
    """
    base = _triples(base)
    births = _triples(births)
    if not births:
        return
    full = base + births
    endpoint = check_gate(full)
    if not endpoint.allowed or endpoint.ties:
        for count in range(1, len(births) + 1):
            result = endpoint if count == len(births) else check_gate(base + births[:count])
            yield result
            if stop_on_failure and not result.passed:
                return
        return

    names, encoding = _names(full)
    clauses = list(_clauses(base, encoding))
    placed_at, held_at = {}, {}
    for knot in base:
        placed_at[knot] = 0
        held_at.update(dict.fromkeys(knot, 0))
    for step, knot in enumerate(births, 1):
        placed_at.setdefault(knot, step)
        for v in knot:
            held_at.setdefault(v, step)
        enable = len(names) + step
        clauses.extend([[-enable, *row] for row in _clauses([knot], encoding)])
        if step > 1:
            clauses.append([-enable, enable - 1])

    final_step = len(births)
    missing = [[] for _ in range(final_step + 1)]
    bonds = [[] for _ in range(final_step + 1)]
    candidates = [(knot, (0, 0, 0)) for knot in sorted(placed_at.keys() | set(endpoint.missing))]
    candidates.extend(endpoint.bonds)

    with Solver(bootstrap_with=clauses) as solver:
        def extends(step, pins):
            active = [len(names) + step]
            if step < final_step:
                active.append(-(len(names) + step + 1))
            return solver.solve(assumptions=active + pins)

        for knot, word in candidates:
            start = max(1, *(held_at[v] for v in knot))
            end = placed_at.get(knot, final_step + 1) - 1
            if end < start:
                continue
            pins = [encoding[v] if value else -encoding[v] for v, value in zip(knot, word)]
            if end < final_step and extends(end, pins):
                continue
            left, right = start, end
            while left < right:
                mid = (left + right) // 2
                if extends(mid, pins):
                    left = mid + 1
                else:
                    right = mid
            for step in range(left, end + 1):
                if any(word):
                    bonds[step].append((knot, word))
                else:
                    missing[step].append(knot)

    for step in range(1, final_step + 1):
        result = GateResult(missing=tuple(missing[step]), bonds=tuple(bonds[step]))
        yield result
        if stop_on_failure and not result.passed:
            return
