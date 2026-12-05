"""Exact old-name offer enumeration and all-triple gate replay."""

from collections import defaultdict
from itertools import combinations
from random import Random

from pysat.solvers import Minisat22


def require(condition, message):
    if not condition:
        raise ValueError(message)


def held(axes, word):
    return [(v + 1) * (1 if value == "1" else -1) for v, value in zip(axes, word, strict=True)]


def clauses(knots):
    return [[s * (v + 1) for v in knot] for knot in knots for s in (-1, 1)]


def word(state, axes):
    return "".join(str((state >> v) & 1) for v in axes)


def mask(knot):
    return sum(1 << v for v in knot)


def obeys(state, roster_masks):
    return all((state & m) not in (0, m) for m in roster_masks)


def solver_state(sat):
    return sum(1 << (v - 1) for v in sat.get_model() if v > 0)


def enumerate_offers(base, births):
    roster = base + births
    known = sorted({v for triple in roster for v in triple})
    written = set(roster)
    funders = defaultdict(list)
    for i, knot in enumerate(roster):
        source = {"law": knot, "index": i if i < len(base) else i - len(base) + 1,
                  "origin": "start" if i < len(base) else "birth"}
        for pair in combinations(knot, 2):
            funders[pair].append(source)
    result = []
    for knot in combinations(known, 3):
        if knot in written:
            continue
        payers = []
        for pair in combinations(knot, 2):
            if pair in funders:
                payers.append({"pair": pair, "third": next(v for v in knot if v not in pair), "donors": funders[pair]})
        if payers:
            result.append({"rank": len(result) + 1, "knot": knot, "payers": payers})
    return result


class ExactGate:
    """Share checked starting models among trials, solving each uncovered word."""

    def __init__(self, roster):
        self.roster = tuple(roster)
        self.written = set(roster)
        self.base_masks = tuple(map(mask, roster))
        self.names = sorted({v for knot in roster for v in knot})
        self.scope = mask(self.names)
        self.triples = tuple((t, t in self.written) for t in combinations(self.names, 3))
        self.signed_formula = clauses(roster)
        self.states = []
        self.seen = set()
        self.columns = dict.fromkeys(self.names, 0)
        generator = Random(183459)
        with Minisat22(bootstrap_with=self.signed_formula) as sat:
            for _ in range(160):
                sat.set_phases([(v + 1) * (1 if generator.getrandbits(1) else -1) for v in self.names])
                require(sat.solve(), "The initial roster has no complete model")
                self.retain(solver_state(sat))
        result = self.probe()
        require(result["passes"], "The unmodified starting gate does not pass")
        self.baseline = result

    def retain(self, state):
        require(0 <= state <= self.scope and not state & ~self.scope and obeys(state, self.base_masks),
                "A model-bank state violates a written starting knot")
        if state in self.seen:
            return 0
        bit = 1 << len(self.states)
        self.seen.add(state)
        self.states.append(state)
        for v in self.names:
            if state >> v & 1:
                self.columns[v] |= bit
        return bit

    def probe(self, knot=None):
        new = mask(knot) if knot is not None else 0
        full_domain = (1 << len(self.states)) - 1
        if knot is not None:
            a, b, c = knot
            permitted = (self.columns[a] ^ self.columns[b]) | (self.columns[a] ^ self.columns[c])
        else:
            permitted = full_domain
        exact_calls = 0
        gates_reached = 0
        formula = self.signed_formula + clauses((knot,)) if knot is not None else self.signed_formula
        with Minisat22(bootstrap_with=formula) as sat:
            for axes, written in self.triples:
                gates_reached += 1
                a, b, c = axes
                for value in ("000", "001", "010", "011"):
                    if value == "000" and (written or axes == knot):
                        continue
                    ab, ac = self.columns[a] ^ self.columns[b], self.columns[a] ^ self.columns[c]
                    matches = (ab if value[1] == "1" else ~ab) & (ac if value[2] == "1" else ~ac)
                    if permitted & matches:
                        continue
                    exact_calls += 1
                    if sat.solve(assumptions=held(axes, value)):
                        state = solver_state(sat)
                        require(word(state, axes) == value and (not new or obeys(state, (new,))),
                                "The gate query returned a model for another proposed law or projected word")
                        slot = self.retain(state)
                        require(slot, "A direct query duplicated an already covering model")
                        permitted |= slot
                    else:
                        earlier = matches & ((1 << len(self.states)) - 1)
                        require(knot is not None and earlier, "An exact refusal lacks its previously checked open word")
                        state = self.states[(earlier & -earlier).bit_length() - 1]
                        if state >> a & 1:
                            state ^= self.scope
                        require(word(state, axes) == value and not obeys(state, (new,)),
                                "A preceding state does not witness the exact newly forbidden word")
                        return {"passes": False, "queried_triples": gates_reached, "extra_exact_calls": exact_calls,
                                "failed_axes": axes, "missing_word": value, "complete_precursor_state": hex(state)}
        return {"passes": True, "queried_triples": gates_reached, "extra_exact_calls": exact_calls}
