"""Reconstruct the raw held-pair draws and the menu without running a growth proposer."""

from collections import Counter
from dataclasses import dataclass
from itertools import combinations
from random import Random

from semantic_gate import names


HOLDER = 126
OLD_PARTNER = 27
BASE_BIRTH = 875
SHARED_SEED = 202612040700000
FALLBACK_SEED = 202612040800000
FALLBACK_LIMIT = 100_000
MILESTONE_WINDOW = 600
AFTER_WINDOW = 600


@dataclass(frozen=True)
class Offer:
    pair: tuple
    third: int
    knot: tuple
    repeat: bool

    @property
    def omits_27_at_126(self):
        return HOLDER in self.knot and OLD_PARTNER not in self.knot


class Stream:
    def __init__(self, roster, seed):
        self.rng = Random(seed)
        self.roster = list(roster)
        self.written = set(roster)
        self.pairs = {pair for knot in roster for pair in combinations(knot, 2)}
        self.ordered_pairs = sorted(self.pairs)
        self.width = max(names(roster)) + 1

    def draw(self):
        pair = self.rng.choice(self.ordered_pairs)
        third = self.rng.randrange(self.width) if self.rng.random() < 0.9 else self.width
        knot = tuple(sorted((*pair, third)))
        return Offer(pair, third, knot, third in pair or knot in self.written)

    def accept(self, offer):
        if offer.repeat or any(name < 0 or name > self.width for name in offer.knot) or offer.pair not in self.pairs:
            raise ValueError("An accepted draw is a repetition, an unavailable name, or lacks its sampled held pair")
        self.roster.append(offer.knot)
        self.written.add(offer.knot)
        self.pairs.update(combinations(offer.knot, 2))
        self.ordered_pairs = sorted(self.pairs)
        self.width = max(self.width, offer.knot[-1] + 1)


def endpoint_menu(roster):
    """Deduplicate the triples while preserving the possible supporting pairs."""
    scope = names(roster)
    pairs = {p for law in roster for p in combinations(law, 2)}
    seen = set(roster)
    rows = {"old": {}, "fresh": {}}
    for a, b in combinations((x for x in scope if x not in (HOLDER, OLD_PARTNER)), 2):
        knot = tuple(sorted((HOLDER, a, b)))
        if knot in seen:
            continue
        support = tuple(p for p in combinations(knot, 2) if p in pairs)
        if support:
            rows["old"][knot] = support
    for partner in scope:
        if partner in (HOLDER, OLD_PARTNER):
            continue
        pair = tuple(sorted((HOLDER, partner)))
        if pair in pairs:
            rows["fresh"][pair + (scope[-1] + 1,)] = (pair,)
    return {kind: dict(sorted(roster.items())) for kind, roster in rows.items()}


def restore_draws(stream, accepted, raw_count):
    """Consume the exact draws leading to the supplied accepted triples."""
    accepted = tuple(accepted)
    matched = 0
    counters = Counter()
    for i in range(1, raw_count + 1):
        if matched >= len(accepted):
            raise ValueError("The replay consumed draws after its accepted stopping position")
        offer = stream.draw()
        if offer.repeat:
            decision = "repeat"
        elif offer.knot == accepted[matched]:
            decision = "accepted"
            stream.accept(offer)
            matched += 1
        else:
            decision = "rejected"
        counters[decision] += 1
        yield i, offer, decision, matched
    if matched != len(accepted) or counters["accepted"] != len(accepted):
        raise ValueError("The frozen seed and exact raw stopping position do not reproduce the accepted roster")


def first_raw_draws(roster, maximum=FALLBACK_LIMIT):
    """One attempt per seed, with the proposal RNG untouched before its single draw."""
    if not 1 <= maximum <= FALLBACK_LIMIT:
        raise ValueError("The seed filter exceeds its frozen single-draw interval")
    stream = Stream(roster, FALLBACK_SEED)
    for index in range(maximum):
        seed = FALLBACK_SEED + index
        stream.rng.seed(seed)
        yield index, seed, stream.draw()


def first_milestone(births, start):
    return next(((i, law) for i, law in enumerate(births, start + 1) if HOLDER in law and OLD_PARTNER not in law), None)
