"""Reuse exact chronological prefixes of the bounded C parent menus."""

from functools import lru_cache
from itertools import combinations

from paid_top import Refused, advance, first_fresh_obstruction, held_pairs
from role_menu import law, without


class PrefixChecks:
    """Bind one lower. The only shared states are exact prefixes with the same erasure."""

    def __init__(self, base):
        self.base = base
        self.prefix = lru_cache(maxsize=24000)(self._prefix)

    def _prefix(self, cut, writes):
        if not writes:
            return (self.base if cut is None else without(self.base, cut)), None
        preceding, failure = self.prefix(cut, writes[:-1])
        if failure:
            return None, failure
        age, move = writes[-1]
        try:
            advanced, row = advance(preceding, move, age, "retained_actual_offer")
            obstruction = first_fresh_obstruction(preceding, move)
            if obstruction:
                raise Refused(row | obstruction)
        except Refused as error:
            alternatives = tuple(
                p for p in combinations(law(move), 2)
                if p != move[0] and p in held_pairs(preceding)
            )
            return None, error.row | {"alternative_pairs": alternatives}
        return advanced, None

    def __call__(self, base, tape, interventions):
        if base != self.base:
            raise ValueError("The prefix cache belongs to another lower.")
        writes = tuple(enumerate(tape, 1))
        _, failure = self.prefix(None, writes)
        if failure:
            return {"role": "intact", "first_refusal": failure}
        for role, (lower, birth) in interventions.items():
            retained = writes if birth is None else without(writes, birth - 1)
            _, failure = self.prefix(lower, retained)
            if failure:
                return {"role": role, "first_refusal": failure}
        return None
