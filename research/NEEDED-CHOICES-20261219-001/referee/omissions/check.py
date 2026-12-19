"""Literal opening and disjoint-payment checks for the registered small examples."""

import argparse
from fractions import Fraction
from itertools import combinations, product
import json
import resource
from time import perf_counter


def allowed(word, size, constants=True):
    return bool(word.bit_count() % 2 or (constants and word in (0, 2**size - 1)))


def first_opening(size, constants=True):
    """Try all four shared fillings against the two primitive allowed tables."""
    issue = size - 2
    missing = set()
    for old, fresh in product(range(2**issue), repeat=2):
        if not any(allowed((old << 2) | paid, size, constants)
                   and allowed((fresh << 2) | paid, size, constants)
                   for paid in range(4)):
            missing.add(old | (fresh << issue))
    return missing


def pair_mask(pair):
    a, b = pair
    return (1 << a) | (1 << b)


def kept(opening, pairs):
    present = opening
    for pair in pairs:
        change = pair_mask(pair)
        present = {word for word in present if word ^ change in present}
    return present


def direct_pullback(opening, word, pairs, issue, constants):
    """Use one matching mixed fresh word per old parity and the primitive itself."""
    candidates = [word]
    for pair in pairs:
        first, second = pair
        change = pair_mask(pair)
        old_parity = (word & change).bit_count() % 2
        fresh = 1 if old_parity == 0 else 3
        fillings = [(bits % 2) * 2**first + (bits // 2) * 2**second
                    for bits in range(4)
                    if allowed((fresh << 2) | bits, issue + 2, constants)]
        candidates = [(prior & ~change) | filling
                      for prior in candidates for filling in fillings]
    return all(prior in opening for prior in candidates)


def signatures(kept_words, pairs, issue):
    """Keep the actual remaining old letters and each consumed pair's parity."""
    old_count = 2 * issue
    paid = tuple(map(pair_mask, pairs))
    left = (1 << old_count) - 1 - sum(paid)
    assert len(set(n for p in pairs for n in p)) == 2 * len(pairs)
    support = set()
    for word in kept_words:
        signs = sum(((word & m).bit_count() % 2) << k for k, m in enumerate(paid))
        support.add((word & left) | (signs << old_count))
    assert len(support) * 2**len(pairs) == len(kept_words)
    return support, [n for n in range(old_count) if left & (1 << n)]


def new_word_count(support, count, issue, constants=True):
    fresh_counts = [sum(1 for y in range(2**issue)
                        if (not constants or y not in (0, 2**issue - 1))
                        and y.bit_count() % 2 == 1 - s) for s in (0, 1)]
    total = 0
    for key in support:
        signs = key >> (2 * issue)
        weight = 1
        for i in range(count):
            weight *= fresh_counts[(signs >> i) & 1]
        total += weight
    return total


def offer(kept_words, history, attempt, issue):
    """Price a named old pair with every still-living old and new competitor."""
    support, old = signatures(kept_words, history, issue)
    live = {name: 1 << name for name in old}
    for i in range(len(history)):
        flag = 1 << (2 * issue + i)
        for j in range(issue):
            live[2 * issue + issue * i + j] = flag
    degrees = dict.fromkeys(live, 0)
    changes = {}
    for a, b in combinations(live, 2):
        change = live[a] ^ live[b]
        if change not in changes:
            changes[change] = any(x ^ change in support for x in support)
        if changes[change]:
            degrees[a] += 1
            degrees[b] += 1
    a, b = attempt
    eligible = sum(d > 0 for d in degrees.values())
    legal = changes[live[a] ^ live[b]]
    price = ((Fraction(1, degrees[a]) + Fraction(1, degrees[b])) / eligible
             if legal else Fraction(0))
    return dict(eligible=eligible, offers=sum(degrees.values()) // 2,
                payer_degrees=[degrees[a], degrees[b]], price=str(price))


def group_signs(words, issue):
    left = (1 << issue) - 1
    return sorted({str((x & left).bit_count() % 2) + str((x >> issue).bit_count() % 2)
                   for x in words})


def shared_summary(issue, opening, pairs, target):
    path = list(pairs) + [target]
    past = []
    prices = []
    for candidate in path:
        prefix = kept(opening, past)
        row = offer(prefix, past, candidate, issue)
        assert bool(kept(opening, past + [candidate])) == (Fraction(row['price']) > 0)
        prices.append(row)
        past.append(candidate)
    words = kept(opening, pairs)
    support, _ = signatures(words, pairs, issue)
    count = new_word_count(support, len(pairs), issue)
    living = 2 * issue + (issue - 2) * len(pairs)
    return dict(pulled_back=len(words), input_signs=group_signs(words, issue),
                final_missing_words=count, full_word_fraction=str(Fraction(count, 2**living)),
                next_trial=prices[-1], through_next_trial=len(kept(opening, path)),
                previous_draws=prices[:-1])


def case(size):
    issue = size - 2
    k = issue - 2
    opening = first_opening(size)
    pure = first_opening(size, constants=False)
    mask = (1 << issue) - 1
    assert opening == {x for x in range(2**(2 * issue))
                       if x.bit_count() % 2 and x & mask not in (0, mask)
                       and x >> issue not in (0, mask)}
    assert pure == {x for x in range(2**(2 * issue)) if x.bit_count() % 2}
    pairs = [(i, i + issue) for i in range(k)]
    target = (k, k + issue)
    ones = (1 << k) - 1
    witness = ones | ((ones | 1 << (issue - 1)) << issue)
    omit = []
    for i in range(k):
        subset = pairs[:i] + pairs[i + 1:]
        sub = kept(opening, subset)
        assert witness in sub
        omit.append(dict(omitted=i + 1, kept=len(sub), input_signs=group_signs(sub, issue)))
    full = kept(opening, pairs)
    assert full and witness not in full and not kept(opening, pairs + [target])
    assert group_signs(full, issue) == group_signs(opening, issue)
    for selected in [pairs, pairs + [target], *[pairs[:i] + pairs[i+1:] for i in range(k)]]:
        expected = kept(opening, selected)
        for constants in (True, False):
            actual = {x for x in opening if direct_pullback(opening, x, selected, issue, constants)}
            assert actual == expected
        assert kept(pure, selected) == pure

    # Erasing one complete pair or keeping just one orientation changes the test.
    erased = pair_mask(pairs[0])
    projected = {x & ~erased for x in opening}
    assert witness & ~erased in projected
    assert witness in opening
    bad = witness
    for a, b in pairs:
        bad ^= (1 << a) | (1 << b)
    assert bad not in opening
    assert all(witness ^ sum(pair_mask(p) for p in s) in opening
               for n in range(k) for s in combinations(pairs, n))

    # Exchange the two issues and rotate the names within both.
    def rename_name(i):
        return (i % issue + 1) % issue + (1 - i // issue) * issue

    def rename_word(w):
        return sum(1 << rename_name(i) for i in range(2 * issue) if w & (1 << i))

    renamed = {rename_word(w) for w in opening}
    renamed_pairs = [(rename_name(a), rename_name(b)) for a, b in pairs]
    assert renamed == opening
    assert kept(renamed, renamed_pairs) == {rename_word(w) for w in full}
    assert kept(opening, list(reversed(pairs))) == full

    target_after_subsets = {}
    for n in range(k + 1):
        counts = {len(kept(opening, list(subset) + [target]))
                  for subset in combinations(pairs, n)}
        assert min(counts) > 0 if n < k else counts == {0}
        target_after_subsets[str(n)] = sorted(counts)

    summaries = {}
    for choice in product('AW', repeat=k // 2):
        selected = []
        for j, kind in enumerate(choice):
            i = 2 * j
            if kind == 'A':
                selected += [(i, issue + i), (i + 1, issue + i + 1)]
            else:
                selected += [(i, i + 1), (issue + i, issue + i + 1)]
        summary = shared_summary(issue, opening, selected, target)
        assert bool(Fraction(summary['next_trial']['price'])) == ('W' in choice)
        summaries[''.join(choice)] = summary
    return dict(initial_missing=len(opening), pure_initial_missing=len(pure),
                witness_in_name_order=''.join(str((witness >> i) & 1) for i in range(2 * issue)),
                after_all_flips=''.join(str((bad >> i) & 1) for i in range(2 * issue)),
                omissions=omit, target_after_subset_of_size=target_after_subsets,
                rivals=summaries)


def no_legal_remainder():
    pairs = [(0, 1), (2, 3)]
    old = {v for v in range(16) if v.bit_count() % 2 == 0 and (v & 5) != 5}
    assert all(0 in kept(old, [p]) for p in pairs)
    assert not kept(old, pairs)
    return dict(opening_missing=len(old), single_counts=[len(kept(old, [p])) for p in pairs],
                full_count=0, omitted_witness='0000', tested_bits='first payer of each pair')


def projected_losses():
    old = {3 * a + 12 * b + 48 * x + 192 * y
           for a, b, x, y in product(range(2), repeat=4) if not (a and x or b and y)}
    a = kept(old, [(4, 5)])
    b = kept(old, [(6, 7)])
    both = kept(old, [(4, 5), (6, 7)])
    assert both == a & b
    first = (1 << 0) | (1 << 2)
    def read(words):
        return sorted({str((w & first).bit_count() % 2) + str((w & (255 ^ first)).bit_count() % 2)
                       for w in words})
    assert read(a) == read(b) == ['00', '11'] and read(both) == ['00']
    return dict(word_counts=[len(s) for s in (old, a, b, both)],
                lists=[read(s) for s in (old, a, b, both)])


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--pilot', action='store_true')
    options = parser.parse_args()
    limit = 1024**3
    resource.setrlimit(resource.RLIMIT_AS, (limit, limit))
    then = perf_counter()
    sizes = [6] if options.pilot else [6, 8]
    results = {str(size): case(size) for size in sizes}
    results['rank_equal_to_payment_count'] = no_legal_remainder()
    results['joint_list_loss_without_joint_word_loss'] = projected_losses()
    print(json.dumps(results, indent=2))
    import sys
    print(f'{perf_counter() - then:.4f} seconds; peak RSS {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss} KiB',
          file=sys.stderr)
