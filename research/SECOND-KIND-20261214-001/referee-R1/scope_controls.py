"""Check crossed descendant sets and distinguish them from arbitrary inside readings."""
import json
import sys
from collections import Counter, defaultdict
from itertools import combinations_with_replacement
from math import comb
from time import monotonic

from archive_replay import after_payment, count_small, first_birth, fresh_six, parity_classes
from law import Block, Part, seed_part


def issue(n):
    return (n - 9) // 6 + 1 if n > 8 else 0


def small_representatives(depth):
    counts = Counter()
    histories = Counter()
    multiplicities = Counter()

    def visit(parts, descendants, crossed, k, mult):
        histories[k] += 1
        multiplicities[k] += mult
        for i, inside in enumerate(descendants):
            state = "crossed" if i in crossed else "closed"
            for part in parts:
                if inside.isdisjoint(part.names) or inside.issuperset(part.names):
                    continue
                # Surviving names from one issue can be interchanged; check the
                # independence of each group from the chosen reading explicitly.
                for b in part.blocks:
                    for g in b.groups:
                        assert set(g) <= inside or inside.isdisjoint(g)
                classes = parity_classes(part, inside)
                counts[f"{state}_parity_test_{classes}"] += 1
                expanded = count_small(part, inside)
                if expanded is not None:
                    counts[f"{state}_expanded_{expanded}"] += 1
                assert classes == 2 and expanded in (2, None)
        if k == depth:
            return
        receipt = fresh_six(k + 1)
        for part in parts:
            groups = defaultdict(list)
            for n in sorted(part.names):
                groups[issue(n)].append(n)
            for a, b in combinations_with_replacement(groups, 2):
                if a == b and len(groups[a]) == 1:
                    continue
                x, y = groups[a][0], groups[b][int(a == b)]
                copies = comb(len(groups[a]), 2) if a == b else len(groups[a]) * len(groups[b])
                future = []
                new_crossed = set(crossed)
                for i, old in enumerate(descendants):
                    hits = int(x in old) + int(y in old)
                    new = old.difference((x, y))
                    if hits == 2:
                        new.update(receipt)
                    if hits == 1:
                        new_crossed.add(i)
                    future.append(new)
                future.append(set(receipt))
                visit(after_payment(parts, part, x, y, k+1), future, new_crossed, k+1, mult*copies)

    visit((seed_part(),), [], set(), 0, 1)
    return {"representative_histories_by_birth": histories,
            "labelled_histories_by_birth": multiplicities, "readings_of_representatives": counts}


def part_in_physical_names(part):
    return Part([Block(tuple((n,) for n in b.names), b.physical_root()) for b in part.blocks],
                part.parity)


def physical_controls():
    seed = part_in_physical_names(seed_part())
    one, = first_birth()
    three, = after_payment((one,), one, 9, 10, 2)
    interior = set(range(11, 15))
    three = part_in_physical_names(three)
    scores = {}
    for label, part, chosen in [("arbitrary_two_seed_names", seed, {1, 2}),
                                ("four_remaining_issued_names", three, interior),
                                ("whole_descendant_set", three, set(range(11, 21)))]:
        scores[label] = [count_small(part, chosen), parity_classes(part, chosen)]
    assert scores == {"arbitrary_two_seed_names": [3, None],
                      "four_remaining_issued_names": [3, None],
                      "whole_descendant_set": [2, 2]}

    # Fixed physical names in increasing order within each of O, R, W. Literal
    # eight-name knots are evaluated independently of the recurrence and BDD.
    # Tabulate the two bits paid by each birth as (number of ones, all-zero, all-one).
    def accepts(ones):
        return ones in (0, 8) or ones % 2 == 1

    hidden = [(a.bit_count(), b.bit_count()) for a in range(4) for b in range(4)]
    missing = {(o, r, w): not any(accepts(o+a) and accepts(a+r+b) and accepts(b+w)
                                  for a, b in hidden)
               for o in range(7) for r in range(5) for w in range(7)}
    fibers = []
    for r in range(16):
        fibers.append(frozenset((o, w) for o in range(64) for w in range(64)
                                if missing[o.bit_count(), r.bit_count(), w.bit_count()]))
    assert len(set(fibers)) == 3 and sorted(map(len, set(fibers))) == [900, 1920, 1924]
    return {"distinct_nonempty_and_parity_product_test": scores,
            "literal_outside_word_counts_for_R_zero_even_mixed_odd": [len(fibers[r]) for r in (0, 3, 1)]}


if __name__ == "__main__":
    start = monotonic()
    print(json.dumps(dict(controls=physical_controls(), descendants=small_representatives(int(sys.argv[1])),
                          seconds=round(monotonic() - start, 3)), indent=2))
