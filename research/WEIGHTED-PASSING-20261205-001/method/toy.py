"""Enumerate a synthetic raw-offer tree with exact rational probabilities."""

from argparse import ArgumentParser
from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path


HORIZON = 3
DEFENSIVE_FRACTION = Fraction(1, 4)
NOVELTY = frozenset(("new-first", "new-second"))
METRICS = ("first_pass", "second_pass", "first_pass_in_novelty_class", "second_pass_in_novelty_class")


@dataclass(frozen=True)
class Offer:
    spelling: str
    law: str
    native: Fraction
    next_state: str
    passes: bool = False


OFFERS = {
    "start": (
        Offer("old-a", "old-first", Fraction(1, 24), "one-open", True),
        Offer("old-b", "old-first", Fraction(1, 16), "one-open", True),
        Offer("new", "new-first", Fraction(7, 48), "one-open", True),
        Offer("prepare", "preparation", Fraction(1, 2), "ready"),
        Offer("refuse", "refused", Fraction(1, 4), "start"),
    ),
    "ready": (Offer("prepared-first", "old-first", Fraction(1), "one-ready", True),),
    "one-open": (
        Offer("ordinary-window-pass", "new-second", Fraction(1, 5), "done", True),
        Offer("close-window", "closure", Fraction(4, 5), "done"),
    ),
    "one-ready": (
        Offer("prepared-old-second", "old-second", Fraction(1, 4), "done", True),
        Offer("prepared-new-second", "new-second", Fraction(3, 4), "done", True),
    ),
    "done": (Offer("idle", "idle", Fraction(1), "done"),),
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def strata(offers):
    """Keep the native mass as well as its conditional sampling law."""
    for passing in (False, True):
        members = tuple(rule for rule in offers if rule.passes == passing)
        mass = sum((rule.native for rule in members), Fraction())
        if members:
            yield members, mass


def native(offers):
    for offer in offers:
        yield offer, offer.native, Fraction(1)


def split(offers):
    """One conditional sample per nonempty stratum, credited with its mass."""
    for members, mass in strata(offers):
        for offer in members:
            yield offer, offer.native / mass, mass


def passing_mass(offers):
    return sum((offer.native for offer in offers if offer.passes), Fraction())


def defensive(offers, *, correct=True):
    mass = passing_mass(offers)
    for offer in offers:
        if mass:
            conditional = offer.native / mass if offer.passes else Fraction()
            proposal = (DEFENSIVE_FRACTION * offer.native
                        + (1 - DEFENSIVE_FRACTION) * conditional)
        else:
            proposal = offer.native
        require(proposal >= DEFENSIVE_FRACTION * offer.native > 0, "Defensive support was lost")
        yield offer, proposal, offer.native / proposal if correct else Fraction(1)


def force_passing(offers):
    mass = passing_mass(offers)
    if not mass:
        yield from native(offers)
        return
    for offer in offers:
        if offer.passes:
            yield offer, offer.native / mass, Fraction(1)


def flat_passing(offers):
    passing = sum(offer.passes for offer in offers)
    mass = passing_mass(offers)
    for offer in offers:
        yield offer, mass / passing if offer.passes else offer.native, Fraction(1)


def flat_raw(offers):
    for offer in offers:
        yield offer, Fraction(1, len(offers)), Fraction(1)


def paths(step):
    """Return the expected credited mass of each complete raw spelling path."""
    result = {}

    def visit(state, spelling, passes, mass):
        if len(spelling) == HORIZON:
            require(spelling not in result, "Raw path is ambiguous")
            result[spelling] = (mass, passes)
            return
        for offer, draw_probability, credit in step(OFFERS[state]):
            visit(offer.next_state, (*spelling, offer.spelling), passes + (offer.law,) * offer.passes,
                  mass * draw_probability * credit)

    visit("start", (), (), Fraction(1))
    require(sum(mass for mass, _ in result.values()) == 1, "Path weights do not conserve total mass")
    return result


def outcomes(path_rows):
    probabilities = dict.fromkeys(METRICS, Fraction())
    for mass, passes in path_rows.values():
        first = len(passes) >= 1
        second = len(passes) >= 2
        values = (first, second, first and passes[0] in NOVELTY, second and passes[1] in NOVELTY)
        for event, happens in zip(METRICS, values, strict=True):
            probabilities[event] += mass * happens
    return probabilities


def preparation_gate():
    """An explicit held and faithful write can be accepted without scoring a pass."""
    prep = next(offer for offer in OFFERS["start"] if offer.spelling == "prepare")
    require(not prep.passes and prep.next_state == "ready", "Preparation must make progress outside the passing set")
    base, payer, preparation = ((0, 1, 2),), (0, 1), (0, 1, 3)
    require(any(set(payer) < set(knot) for knot in base), "Preparation has no held payer")
    admissible = []
    for roster, width in ((base, 3), (base + (preparation,), 4)):
        states = [bits for bits in product((0, 1), repeat=width)
                  if all(len({bits[v] for v in knot}) == 2 for knot in roster)]
        for triple in combinations(range(width), 3):
            expected = {bits for bits in product((0, 1), repeat=3)
                        if triple not in roster or len(set(bits)) == 2}
            observed = {tuple(bits[v] for v in triple) for bits in states}
            require(observed == expected, f"Preparation fails the literal gate at {triple}")
        admissible.append(len(states))
    return {"starting_roster": base, "knot": preparation, "earlier_held_pair": payer,
            "admissible_full_states": admissible, "native_raw_mass": str(prep.native), "passes": prep.passes}


def check():
    for state, offers in OFFERS.items():
        require(sum(offer.native for offer in offers) == 1 and all(offer.native > 0 for offer in offers)
                and len({offer.spelling for offer in offers}) == len(offers),
                f"Invalid synthetic raw law at {state}")
        require(sum(q for _, q, _ in defensive(offers)) == 1, f"Proposal is not normalized at {state}")
        require(sum(q * w for _, q, w in split(offers)) == 1, f"Split lost mass at {state}")
    native_rows = paths(native)
    split_rows = paths(split)
    defensive_rows = paths(defensive)
    require(native_rows == split_rows == defensive_rows, "The methods disagree on a complete raw spelling path")
    measured = {
        "native": outcomes(native_rows),
        "split_credited": outcomes(split_rows),
        "defensive_likelihood_credited": outcomes(defensive_rows),
        "defensive_unweighted": outcomes(paths(lambda offers: defensive(offers, correct=False))),
        "force_passing_unweighted": outcomes(paths(force_passing)),
        "flat_passing_unweighted": outcomes(paths(flat_passing)),
        "flat_raw_unweighted": outcomes(paths(flat_raw)),
    }
    expected = dict(zip(METRICS, map(Fraction, ("61/64", "9/16", "49/256", "7/16")), strict=True))
    require(measured["native"] == expected, "The enumerator differs from the hand calculation")
    require(measured["force_passing_unweighted"]["second_pass"] == 1
            and measured["flat_passing_unweighted"]["second_pass"] == expected["second_pass"]
            and measured["flat_passing_unweighted"]["second_pass_in_novelty_class"] == Fraction(5, 16),
            "A negative control no longer shows its expected bias")
    root = OFFERS["start"]
    aliased = [offer for offer in root if offer.law == "old-first"]
    require(len(aliased) == 2 and aliased[0].native != aliased[1].native,
            "The toy has lost its unequal raw aliases")
    return {
        "scope": "Synthetic raw weighting over three offer opportunities",
        "horizon_raw_draws": HORIZON,
        "novelty_law_labels": sorted(NOVELTY),
        "defensive_native_mixture": str(DEFENSIVE_FRACTION),
        "native_passing_mass_by_state": {state: str(passing_mass(offers)) for state, offers in OFFERS.items()},
        "root_spellings": {offer.spelling: {"law": offer.law, "native_mass": str(offer.native),
                                           "passes": offer.passes, "next": offer.next_state} for offer in root},
        "preparation": preparation_gate(),
        "native_terminal_raw_paths": len(native_rows),
        "estimates": {method: {event: str(value) for event, value in row.items()} for method, row in measured.items()},
    }


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Write the deterministic toy receipt")
    args = parser.parse_args()
    raw = (json.dumps(check(), indent=2) + "\n").encode("ascii")
    path = Path(__file__).with_name("toy.json")
    if args.write:
        path.write_bytes(raw)
    else:
        require(path.read_bytes() == raw, "The saved toy receipt differs from exact replay")
    print(sha256(raw).hexdigest())


if __name__ == "__main__":
    main()
