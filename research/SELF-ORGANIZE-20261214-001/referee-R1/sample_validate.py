"""Seed and short-tape controls using the literal eight-place relation."""

import argparse
import json
from itertools import combinations
from resource import RUSAGE_SELF, getrusage
from time import perf_counter

from sample_engine import SEED, bitmask, make_incidence, menus, missing_count, pay, traversal


def word_columns(width):
    size = 1 << width
    columns = []
    for slot in range(width):
        period = 1 << slot
        column = ((1 << period) - 1) << period
        length = 2 * period
        while length < size:
            column |= column << length
            length *= 2
        columns.append(column)
    return (1 << size) - 1, columns


def physical_missing(tape, exterior, universe, columns):
    """Quantify paid names by trying every one of their binary assignments."""
    paid = sorted(set().union(*map(set, tape)) - set(exterior))
    hidden_slot = {name: slot for slot, name in enumerate(paid)}
    column = dict(zip(exterior, columns))
    local_choices = []
    for row in tape:
        external = [column[name] for name in row if name in column]
        internal = [hidden_slot[name] for name in row if name in hidden_slot]
        parity = 0
        all_zero = all_one = universe
        for name_column in external:
            parity ^= name_column
            all_zero &= universe ^ name_column
            all_one &= name_column
        local_choices.append((internal, parity, all_zero, all_one))
    present = 0
    for hidden_word in range(1 << len(paid)):
        joint = universe
        for internal, parity, all_zero, all_one in local_choices:
            ones = sum((hidden_word >> slot) & 1 for slot in internal)
            odd = universe ^ parity if ones & 1 else parity
            local = odd
            if ones == 0:
                local |= all_zero
            if ones == len(internal):
                local |= all_one
            joint &= local
        present |= joint
    return universe ^ present


def incidence_missing(incidence, exterior, universe, columns):
    """Project the derived incidence equations, retaining all exterior words."""
    column = dict(zip(exterior, columns))
    order, parent_link = traversal(incidence)
    holder_count = len(incidence.exterior)
    shared = {}
    for table in reversed(order):
        outgoing = parent_link[table]
        if table < holder_count:
            links = incidence.links[table]
            parity = 0
            for name in incidence.exterior[table]:
                parity ^= column[name]
        else:
            links = incidence.block_holders[table - holder_count]
            parity = universe if (len(links) - 1) & 1 else 0
        for link in links:
            if link != outgoing:
                parity ^= shared[link]
        if outgoing is not None:
            shared[outgoing] = parity
    missing = universe ^ parity
    for names, links, constant_row in zip(incidence.exterior, incidence.links,
                                           incidence.constant_rows):
        slots = [column[name] for name in names] + [shared[link] for link in links]
        all_zero = second_constant = universe
        for slot, mask in enumerate(slots):
            all_zero &= universe ^ mask
            second_constant &= mask if (constant_row >> slot) & 1 else universe ^ mask
        missing &= universe ^ (all_zero | second_constant)
    return missing


def literal_menus(missing, names, universe, columns):
    def flip(words, slot):
        step = 1 << slot
        column = columns[slot]
        return ((words & column) >> step) | ((words & (universe ^ column)) << step)

    result = {name: 1 << name for name in names}
    for first, second in combinations(range(len(names)), 2):
        if missing & flip(flip(missing, first), second):
            result[names[first]] |= 1 << names[second]
            result[names[second]] |= 1 << names[first]
    return result


def validate(split):
    early_fixtures = (
        (),
        ((0, 1),),
        ((0, 1), (2, 3)),
        ((0, 1), (2, 8)),
        ((0, 1), (2, 8), (3, 9)),
        ((0, 1), (2, 3), (8, 9)),
        ((0, 1), (8, 9), (10, 14)),
        ((0, 1), (2, 8), (3, 14)),
        ((0, 1), (2, 3), (4, 5)),
    )
    split_fixture = (((0, 1), (2, 8), (3, 9), (4, 10), (5, 11)),)
    fixtures = split_fixture if split else early_fixtures
    checks = []
    start = perf_counter()
    for sequence in fixtures:
        tape = [SEED]
        for pair in sequence:
            current = menus(make_incidence(tape))
            assert current[pair[0]] & (1 << pair[1])
            pay(tape, pair)
        incidence = make_incidence(tape)
        names = sorted(name for row in incidence.exterior for name in row)
        universe, columns = word_columns(len(names))
        literal = physical_missing(tape, names, universe, columns)
        projected = incidence_missing(incidence, names, universe, columns)
        assert projected == literal, sequence
        count = literal.bit_count()
        assert count == missing_count(incidence), sequence
        physical_menus = literal_menus(literal, names, universe, columns)
        computed_menus = menus(incidence)
        assert physical_menus == computed_menus, sequence
        checks.append({"paid_pairs": sequence, "exterior_words": 1 << len(names),
                       "pairs": len(names) * (len(names) - 1) // 2, "missing_words": count,
                       "menu_sizes": sorted(part.bit_count() for part in set(computed_menus.values())),
                       "covered_names": bitmask(names).bit_count()})
    return {"checks": checks, "elapsed_seconds": perf_counter() - start,
            "peak_kib": getrusage(RUSAGE_SELF).ru_maxrss}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", action="store_true")
    print(json.dumps(validate(parser.parse_args().split), indent=2))
