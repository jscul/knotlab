"""Check the one-birth cube calculation by literal words and both orientations."""

from argparse import ArgumentParser
from collections import defaultdict
import json


def set_partitions(size):
    """Every unlabelled partition of the labelled positions as masks."""
    partitions = [()]
    for position in range(size):
        bit = 1 << position
        extended = []
        for blocks in partitions:
            extended.append((*blocks, bit))
            for index, block in enumerate(blocks):
                extended.append((*blocks[:index], block | bit, *blocks[index + 1:]))
        partitions = extended
    return partitions


def check(exterior_count):
    issue = (1 << 6) - 1
    old_first = 1 << exterior_count
    old_second = old_first << 1
    exterior_mask = old_first - 1
    new_words = range(1 << (6 + exterior_count))
    old_words = range(1 << (2 + exterior_count))
    checked_cubes = 0
    mixed_cubes = 0
    partitions = set_partitions(6 + exterior_count)
    for blocks in partitions:
        touch = [index for index, block in enumerate(blocks) if block & issue]
        inside = [index for index in touch if not (blocks[index] >> 6)]
        even_inside = [index for index in inside if blocks[index].bit_count() % 2 == 0]
        odd_inside = [index for index in inside if blocks[index].bit_count() % 2]
        untouched = [index for index in range(len(blocks)) if index not in touch]
        outside_old = sum(blocks[index] >> 6 for index in untouched)
        merged = old_first | old_second | (exterior_mask ^ outside_old)
        literal = defaultdict(set)
        constants = set()
        for word in new_words:
            labels = tuple((word & block).bit_count() % 2 for block in blocks)
            fresh = word & issue
            if fresh in (0, issue):
                constants.add(labels)
            paid_sum = 1 ^ (fresh.bit_count() % 2)
            for a in (0, 1):
                old = (word >> 6) | (a * old_first) | ((a ^ paid_sum) * old_second)
                literal[labels].add(old)
        for labels, fillings in literal.items():
            checked_cubes += 1
            guard = any(labels[index] for index in even_inside) or (
                len({labels[index] for index in odd_inside}) == 2
            )
            assert guard == (labels not in constants)
            mixed_cubes += guard
            merged_sum = (1 + sum(labels[index] for index in touch)) % 2
            predicted = {
                old for old in old_words
                if (old & merged).bit_count() % 2 == merged_sum
                and all((old & (blocks[index] >> 6)).bit_count() % 2 == labels[index]
                        for index in untouched)
            }
            assert predicted == fillings
    return {"outside_names": exterior_count, "partitions": len(partitions),
            "labelled_cubes": checked_cubes, "all_words_mix_issue": mixed_cubes}


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--outside", required=True, type=int, choices=(0, 1, 2))
    print(json.dumps(check(parser.parse_args().outside), sort_keys=True))
