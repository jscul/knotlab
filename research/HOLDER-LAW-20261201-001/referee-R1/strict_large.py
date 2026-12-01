"""Exclude strict majority triples by extending two prescribed zeros per block."""

import argparse
from collections import Counter
from functools import lru_cache
from itertools import combinations, product
import json
from pathlib import Path
from time import perf_counter

from growth_replay import FORMS, iter_stages, load_sample


HERE = Path(__file__).resolve().parent
MAX_PINS = 6
MAX_READ = 9
CHOICES = 27


def names(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def bits(places):
    return sum(1 << x for x in places)


def masks_for(supports):
    return tuple(sorted(bits(support) for support in supports))


def private_core(family):
    """A strict roster can pin at most three private members of a law."""
    while family:
        held_once = held_many = 0
        for law in family:
            held_many |= held_once & law
            held_once |= law
        private = held_once & ~held_many
        kept = tuple(law for law in family if (private & law).bit_count() <= 3)
        if family == kept:
            break
        family = kept
    return family


def minimal(candidates):
    """Remove sets containing a smaller candidate."""
    accepted = []
    for mask in sorted(set(candidates), key=lambda m: (m.bit_count(), m)):
        if not any(small & mask == small for small in accepted):
            accepted.append(mask)
    return tuple(accepted)


def once_held(core):
    """List minimal eligible once-held sets directly, for a small core."""
    candidates = []
    for size in range(1, len(core) + 1):
        for subset in combinations(core, size):
            held_once = held_many = 0
            for law in subset:
                held_many |= held_once & law
                held_once |= law
            boundary = held_once & ~held_many
            if boundary.bit_count() <= MAX_PINS and all(
                (law & boundary).bit_count() <= 3 for law in core
            ):
                candidates.append(boundary)
    return minimal(candidates)


def stalled_sets(core):
    """Find small pin sets on which assigning an opposite pair can get stuck.

    At a surviving law, each unpinned x must have a surviving holder
    missing y for each other member y of this law. Otherwise assigning
    x opposite y satisfies all remaining holders of x simultaneously.
    Carry the minimal pin sets of size at most six through this iteration.
    """
    if not core:
        return (), 0
    distinguished = {x for law in core for x in names(law)}
    holders = {x: [k for k, law in enumerate(core) if law & (1 << x)] for x in distinguished}
    separates = {
        (x, y): tuple(k for k in holders[x] if not core[k] & (1 << y))
        for law in core for x in names(law) for y in names(law ^ (1 << x))
    }

    @lru_cache(maxsize=65536)
    def admissible(mask):
        return mask.bit_count() <= MAX_PINS and all((law & mask).bit_count() <= 3 for law in core)

    def combine(first, second):
        return minimal(a | b for a in first for b in second if admissible(a | b))

    previous = [(0,)] * len(core)
    for turn in range(1, len(core) + 2):
        current = []
        for law_index, law in enumerate(core):
            if not previous[law_index]:
                current.append(())
                continue
            obligations = []
            for x in names(law):
                alternatives = (0,)
                for y in names(law ^ (1 << x)):
                    witnesses = minimal(mask for k in separates[x, y] for mask in previous[k])
                    alternatives = combine(alternatives, witnesses)
                    if not alternatives:
                        break
                obligations.append(minimal((*alternatives, 1 << x)))
            pins = (0,)
            for obligation in sorted(obligations, key=len):
                pins = combine(pins, obligation)
                if not pins:
                    break
            current.append(pins)
        if current == previous:
            return minimal(mask for possibilities in current for mask in possibilities), turn
        previous = current
    raise AssertionError("survival did not stabilize within the number of laws")


MAX_COVERAGE = (27, 18, 12, 8, 4, 2, 1)


def upper_bound(obstructions):
    return sum(MAX_COVERAGE[mask.bit_count()] for mask in obstructions)


@lru_cache(maxsize=1)
def partitions():
    """All unlabelled partitions of nine positions into threes."""
    positions = set(range(MAX_READ))
    rosters = []
    for first_rest in combinations(range(1, MAX_READ), 2):
        first = (0, *first_rest)
        remaining = sorted(positions.difference(first))
        for second_rest in combinations(remaining[1:], 2):
            second = (remaining[0], *second_rest)
            third = sorted(set(remaining).difference(second))
            roster = tuple(map(bits, (first, second, third)))
            zeros = tuple(
                ((1 << MAX_READ) - 1) ^ bits(omitted)
                for omitted in product(*(tuple(names(block)) for block in roster))
            )
            rosters.append((roster, zeros))
    assert len(rosters) == 280
    return rosters


def check_padded(union, contained, core):
    """Pad a union to nine unconstrained places and allow each strict partition."""
    places = tuple(names(union))

    def compact(mask):
        return bits(i for i, x in enumerate(places) if mask & (1 << x))

    laws = set(map(compact, core))
    tests = tuple(map(compact, contained))
    for roster, zero_choices in partitions():
        if any((law & block).bit_count() > 1 for law in laws for block in roster):
            continue
        if all(any(z & test == test for test in tests) for z in zero_choices):
            return tuple(tuple(places[i] if i < len(places) else None for i in names(block)) for block in roster)
    return None


def coverage_check(obstructions, core):
    """Any roster must contain the whole union of the obstructions it uses."""
    if upper_bound(obstructions) < CHOICES:
        return 0, 0, None
    unions = {0}
    for obs in obstructions:
        additions = {seen | obs for seen in unions if (seen | obs).bit_count() <= MAX_READ}
        unions.update(additions)
    checked = 0
    for union in sorted(unions, key=lambda m: (m.bit_count(), m)):
        contained = tuple(x for x in obstructions if x & union == x)
        if upper_bound(contained) < CHOICES:
            continue
        checked += 1
        ambiguous = check_padded(union, contained, core)
        if ambiguous is not None:
            return len(unions), checked, ambiguous
    return len(unions), checked, None


def certificate(core):
    if len(core) <= 12:
        direct = once_held(core)
        if upper_bound(direct) < CHOICES:
            return {
                "method": "once-held sets",
                "minimal sets": [list(names(mask)) for mask in direct],
                "sum of maximum choices covered": upper_bound(direct),
                "all strict rosters certified": True,
                "law subfamilies tested": (1 << len(core)) - 1,
            }
    obstructions, depth = stalled_sets(core)
    unions, tested, ambiguity = coverage_check(obstructions, core)
    return {
        "method": "opposite-pair elimination",
        "minimal sets by size": dict(sorted(Counter(m.bit_count() for m in obstructions).items())),
        "elimination rounds including fixed point": depth,
        "sum of maximum choices covered": upper_bound(obstructions),
        "unions inspected": unions,
        "unions needing partitions": tested,
        "unresolved padded roster": ambiguity,
        "all strict rosters certified": ambiguity is None,
    }


G5 = ((1, 4, 7), (2, 5, 8), (0, 4, 8), (0, 5, 7), (0, 3, 6))
C6 = ((0, 3, 6), (1, 3, 6), (1, 4, 8), (1, 5, 7), (2, 4, 8), (2, 5, 7))


def controls():
    results = {}
    for label, laws in (("five-law positive", G5), ("six-law positive", C6)):
        result = certificate(private_core(masks_for(laws)))
        assert not result["all strict rosters certified"]
        results[label] = result
    for label, laws in (
        ("one three-place law", G5[:1]),
        ("nine-place law", (tuple(range(9)),)),
    ):
        result = certificate(private_core(masks_for(laws)))
        assert result["all strict rosters certified"]
        results[label] = result
    results["pin-set cross-check"] = crosscheck_pins()
    return results


def literal_stall(family, pins):
    """Remove actual laws for one fixed pinning, one opposite pair at a time."""
    remaining = [set(names(law)) for law in family]
    while remaining:
        eligible = set.union(*remaining) - set(names(pins))
        for x in sorted(eligible):
            incident = [law for law in remaining if x in law]
            if set.intersection(*incident) - {x}:
                remaining = [law for law in remaining if x not in law]
                break
        else:
            return True
    return False


def crosscheck_pins():
    checks = Counter()
    for supports in (G5, C6, G5[:-2], ((0, 1, 2, 3, 4), (3, 5, 6), (4, 5, 8, 9))):
        family = masks_for(supports)
        blockers, _ = stalled_sets(family)
        width = max(max(law) for law in supports) + 1
        models = [state for state in range(1 << width) if all(
            (state & law) not in (0, law) for law in family
        )]
        for pins in range(1 << width):
            if pins.bit_count() > MAX_PINS or any((pins & law).bit_count() > 3 for law in family):
                continue
            stalled = literal_stall(family, pins)
            assert stalled == any(pins & b == b for b in blockers)
            checks["symbolic and literal pin sets compared"] += 1
            if not stalled:
                assert any(not (state & pins) for state in models)
                checks["constructive extensions checked against all assignments"] += 1
    return dict(checks)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--min-size", type=int, default=60)
    parser.add_argument("--start", type=int, action="append", help="census index to include; may repeat")
    parser.add_argument("--prefix", type=int, help="take this prefix of the sample in increasing census order")
    parser.add_argument("--summary", action="store_true", help="record counts by form and size, retaining each unresolved stage")
    parser.add_argument("--round", type=int)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args()
    begin = perf_counter()
    checks = controls()
    certificates = {}
    rows = []
    core_ids = {}
    cases = load_sample()
    for rank, (index, original) in enumerate(cases.items()):
        if args.prefix is not None and rank >= args.prefix:
            break
        if args.start is not None and index not in args.start:
            continue
        for form in FORMS:
            for step, stage in iter_stages(original, form):
                if not step or (args.round is not None and step != args.round):
                    continue
                size = len({x for law in stage for x in law})
                if size < args.min_size:
                    continue
                core = private_core(masks_for(stage))
                if core not in core_ids:
                    name = str(len(core_ids) + 1)
                    if args.verbose:
                        print("checking", form, index, step, size, len(core), flush=True)
                    core_ids[core] = name
                    certificates[name] = certificate(core)
                name = core_ids[core]
                rows.append({
                    "form": form, "census index": index, "round": step,
                    "distinctions": size, "laws": len(stage), "core laws": len(core),
                    "core distinctions": len({x for law in core for x in names(law)}),
                    "certificate": name,
                })
    result = {
        "minimum distinctions": args.min_size, "controls": checks,
        "stages": rows, "certificates": certificates,
        "certified stages": sum(certificates[row["certificate"]]["all strict rosters certified"] for row in rows),
    }
    if args.summary:
        groups = {}
        unresolved = []
        for row in rows:
            form, size = row["form"], row["distinctions"]
            counts = groups.setdefault(form, {}).setdefault(size, {"stages": 0, "certified": 0})
            counts["stages"] += 1
            cert = certificates[row["certificate"]]
            if cert["all strict rosters certified"]:
                counts["certified"] += 1
            else:
                unresolved.append([form, row["census index"], row["round"], size])
        result = {
            "minimum distinctions": args.min_size, "sample prefix": args.prefix,
            "stages": len(rows), "certified stages": result["certified stages"],
            "different cores": len(certificates), "by form and size": groups,
            "unresolved (form, census index, round, distinctions)": unresolved,
        }
    if args.output:
        args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"stages": len(rows), "certified": result["certified stages"],
                      "different cores": len(certificates), "seconds": round(perf_counter() - begin, 4)}))


if __name__ == "__main__":
    main()
