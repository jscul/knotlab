"""Independent truth-table gate for the archived endpoint and its single-birth offers."""

from itertools import combinations
from random import Random

from pysat.solvers import Glucose3


def clauses(roster):
    for law in roster:
        yield tuple(name + 1 for name in law)
        yield tuple(-name - 1 for name in law)


def names(roster):
    return tuple(sorted({name for knot in roster for name in knot}))


def admitted(state, law):
    a, b, c = law
    return bool(((state >> a) ^ (state >> b) | (state >> a) ^ (state >> c)) & 1)


def model(solver):
    return sum(1 << (literal - 1) for literal in solver.get_model() if literal > 0)


def pins(columns, word):
    return tuple(name + 1 if bit == "1" else -name - 1 for name, bit in zip(columns, word, strict=True))


class WordBank:
    """Bit columns mark certified allowed states and their witnesses by negation."""

    def __init__(self, width):
        self.width = width
        self.masks = [0] * width
        self.mask = 0
        self.states = set()
        self.all_names = (1 << width) - 1

    def add(self, state):
        state = min(state, state ^ self.all_names)
        if state in self.states:
            return
        location = 1 << (2 * len(self.states))
        self.states.add(state)
        self.mask |= location | location << 1
        for name in range(self.width):
            self.masks[name] |= location if state >> name & 1 else location << 1


class OfferGate:
    def __init__(self, base, sample_count=196):
        self.base = tuple(base)
        self.width = max(names(base)) + 1
        if names(base) != tuple(range(self.width)):
            raise ValueError("The gate uses the contiguous raw distinction IDs of the actual history")
        self.written = set(base)
        self.known_pairs = {pair for law in base for pair in combinations(law, 2)}
        self.cnf = tuple(clauses(base))
        self.samples = set()
        random = Random(408257)
        with Glucose3(bootstrap_with=self.cnf) as solver:
            for _ in range(sample_count):
                current = random.getrandbits(self.width)
                solver.set_phases([name + 1 if current >> name & 1 else -name - 1 for name in range(self.width)])
                if not solver.solve():
                    raise ValueError("The submitted base does not have allowed states")
                state = model(solver)
                if not all(admitted(state, law) for law in self.base):
                    raise ValueError("An independently recovered base model violates a law")
                self.samples.add(state)

    def inspect(self, offer=None):
        fresh = offer is not None and offer[-1] == self.width
        if offer is not None and (tuple(sorted(set(offer))) != offer or len(offer) != 3 or offer in self.written
                                  or min(offer) < 0 or max(offer) > self.width
                                  or not self.known_pairs.intersection(combinations(offer, 2))):
            raise ValueError(f"The candidate is not a fresh held-pair offer: {offer}")
        bank = WordBank(self.width + fresh)
        for state in sorted(self.samples):
            if fresh:
                a, b, z = offer
                val_a, val_b = (state >> a) & 1, (state >> b) & 1
                if val_a != val_b:
                    bank.add(state)
                    bank.add(state | 1 << z)
                else:
                    bank.add(state | (1 - val_a) << z)
            elif offer is None or admitted(state, offer):
                bank.add(state)
        roster = self.base + ((offer,) if offer is not None else ())
        test = ((a, b, self.width) for a, b in combinations(range(self.width), 2)) if fresh else combinations(range(self.width), 3)
        written = set(roster)
        probes = tested = 0
        with Glucose3(bootstrap_with=tuple(clauses(roster))) as solver:
            if not bank.states and not solver.solve():
                return {"passes": False, "reason": "no allowed state", "triple_tables_examined": tested, "direct_queries": 1}
            for a, b, c in test:
                tested += 1
                positive = bank.masks
                negative_a = bank.mask ^ positive[a]
                negative_b = bank.mask ^ positive[b]
                negative_c = bank.mask ^ positive[c]
                if (negative_a & negative_b & positive[c] and negative_a & positive[b] & negative_c
                        and negative_a & positive[b] & positive[c]
                        and (negative_a & negative_b & negative_c or (a, b, c) in written)):
                    continue
                triple = (a, b, c)
                for word in (("001", "010", "011") if triple in written else ("000", "001", "010", "011")):
                    common = bank.mask
                    for name, sign in zip(triple, word, strict=True):
                        common &= positive[name] if sign == "1" else bank.mask ^ positive[name]
                    if common:
                        continue
                    probes += 1
                    if not solver.solve(assumptions=pins(triple, word)):
                        return {"passes": False, "triple": triple, "missing_word": word, "written_triple": triple in written,
                                "triple_tables_examined": tested, "direct_queries": probes}
                    state = model(solver)
                    if not all(admitted(state, law) for law in roster):
                        raise ValueError("An independently recovered candidate model violates a law")
                    bank.add(state)
        return {"passes": True, "triple_tables_examined": tested, "direct_queries": probes, "saved_complement_pairs": len(bank.states),
                "older_triples_preserved_by_a_fresh_extension": fresh}
