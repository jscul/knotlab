"""Exact raw offer distributions for the held-pair baseline and its guides."""

from bisect import bisect_right
from fractions import Fraction
from itertools import accumulate, combinations
from math import lcm


ORIGINALS = 27
BIAS = Fraction(1, 2)


def require(test, detail):
    if not test:
        raise ValueError(detail)


def encoded(value):
    return [value.numerator, value.denominator]


def key(pair, third):
    return tuple(pair), third


class RawSpace:
    """The baseline includes proposals that repeat syntax or fail the gate."""

    def __init__(self, stage):
        roster = {tuple(law) for law in stage}
        names = {name for law in roster for name in law}
        self.width = max(names) + 1
        self.held = tuple(sorted({p for law in roster for p in combinations(law, 2)}))
        self.held_set, self.written = set(self.held), roster
        require(names == set(range(self.width)) and all(tuple(sorted(set(law))) == law and len(law) == 3 for law in roster),
                "The raw spelling alphabet needs contiguous real names and canonical written knots")
        self.denominator = 10 * self.width * len(self.held)

    def units(self, spelling):
        pair, third = spelling
        require(pair in self.held_set and type(third) is int and 0 <= third <= self.width,
                "A guide spells an offer outside the baseline raw support")
        return self.width if third == self.width else 9

    def baseline(self, rng):
        pair = self.held[rng.randrange(len(self.held))]
        third = rng.randrange(self.width) if rng.randrange(10) < 9 else self.width
        return pair, third

    def baseline_mass(self, spelling):
        return Fraction(self.units(spelling), self.denominator)

    def spellings(self):
        return ((pair, third) for pair in self.held for third in range(self.width + 1))

    def first_M_priming(self, originals=ORIGINALS):
        """A necessary all-old/grown spelling condition, with no true M lookahead."""
        if self.width <= originals:
            return Stratum(self, (), "M_priming_superset")
        # A fresh real name can always extend any old state, and the source
        # nomination requires an earlier grown operand with an introducing birth.
        proposals = []
        for pair in self.held:
            for third in range(0 if pair[1] >= originals else originals, self.width):
                if third not in pair and tuple(sorted((*pair, third))) not in self.written:
                    proposals.append((pair, third))
        return Stratum(self, proposals, "M_priming_superset")

    def exact_menu_stratum(self, menu):
        rows = menu.get("qualified", ())
        require(menu.get("kind", "exact") == "exact" or not rows, "An uncertified menu was supplied as the exact hit stratum")
        group = Stratum(self, (key(row["payer"], row["third"]) for row in rows), "qualified_menu")
        require(all(tuple(row["knot"]) == tuple(sorted((*row["payer"], row["third"])))
                    and len(set(row["knot"])) == 3 and tuple(row["knot"]) not in self.written for row in rows),
                "A guide's exact-menu law does not match its real spelling")
        if "exact_raw_mass" in menu:
            require(group.mass == Fraction(*menu["exact_raw_mass"]), "The guide's menu mass differs from the baseline mass")
        return group


class Stratum:
    """A finite set of distinct exact raw spellings, with its baseline mass."""

    def __init__(self, space, spellings, description):
        self.space = space
        self.rows = tuple(sorted(set(spellings)))
        self.members = set(self.rows)
        self.mass = Fraction(sum(map(space.units, self.rows)), space.denominator)
        self.description = description

    def conditioned(self, rng, inside):
        require(self.mass > 0 if inside else self.mass < 1, "A conditioned draw was requested from an empty stratum")
        rows = self.rows if inside else tuple(row for row in self.space.spellings() if row not in self.members)
        edges = list(accumulate(map(self.space.units, rows)))
        return rows[bisect_right(edges, rng.randrange(edges[-1]))]


def boosted_offer(space, stratum, rng, bias=BIAS):
    """One full-support mixture draw, including an exact P/Q correction."""
    require(0 <= bias < 1, "The raw bias must leave full baseline support")
    guided = bool(stratum.mass) and rng.randrange(bias.denominator) < bias.numerator
    spelling = stratum.conditioned(rng, True) if guided else space.baseline(rng)
    inside = spelling in stratum.members
    baseline = space.baseline_mass(spelling)
    if stratum.mass:
        proposal = baseline * (1 - bias + (bias / stratum.mass if inside else 0))
    else:
        proposal = baseline
    return spelling, baseline / proposal, {"kernel": "boosted_once", "stratum": stratum.description,
            "stratum_mass": encoded(stratum.mass), "stratum_spellings": len(stratum.rows), "inside_stratum": inside,
            "guide_component_chosen": guided, "baseline_mass": encoded(baseline), "proposal_mass": encoded(proposal)}


def stratified_offers(space, stratum, rngs):
    """One conditional draw of each positive-mass category, including its root mass."""
    result = []
    for inside, mass in ((True, stratum.mass), (False, 1 - stratum.mass)):
        if not mass:
            continue
        spelling = stratum.conditioned(rngs[inside], inside)
        baseline = space.baseline_mass(spelling)
        result.append((inside, spelling, mass, {"kernel": "stratified_once", "stratum": stratum.description,
                        "stratum_mass": encoded(stratum.mass), "stratum_spellings": len(stratum.rows),
                        "inside_stratum": inside, "baseline_mass": encoded(baseline), "proposal_mass": encoded(baseline / mass)}))
    return result


def resample_indices(weights, count, rng):
    """Draw independent parent indices with exact rational categorical probabilities."""
    require(count > 0 and weights and min(weights) > 0, "Resampling needs positive survived masses")
    scale = lcm(*(weight.denominator for weight in weights))
    cumul = list(accumulate(weight.numerator * (scale // weight.denominator) for weight in weights))
    return [bisect_right(cumul, rng.randrange(cumul[-1])) for _ in range(count)]
