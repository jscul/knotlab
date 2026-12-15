"""Reprice the reviewer's short witness through direct hidden assignments."""
from tape import CROSS, WITHIN, Counter, Fraction, new_part, next_classes, physical_projection
import json


def measure(opening):
    levels = [(opening, 1)]
    for n in (16, 20, 24):
        histogram = Counter()
        children = []
        for schedule, mass in levels:
            roster, _, _ = physical_projection(schedule)
            for _, choices, child in next_classes(schedule, roster):
                _, sizes, h = physical_projection(child)
                histogram[new_part(sizes, h)] += mass * choices
                children.append((child, mass * choices))
        if n < 24:
            assert set(histogram) == {n + 4}
        levels = children
    assert sum(histogram.values()) == 120*190*276
    price = sum(Fraction(30 * p, 28*(s-1)) for s, p in histogram.items()) / sum(histogram.values())
    return dict(fifth_issue_size_distribution=sorted(histogram.items()), probability=str(price))


if __name__ == '__main__':
    print(json.dumps({name: measure(q) for name, q in [('within', WITHIN), ('cross', CROSS)]},
                     indent=2))
