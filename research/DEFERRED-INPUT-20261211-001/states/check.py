"""Decode written triples from the full allowed states of finite intact prefixes."""

import argparse
import json
import random
from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations
from time import monotonic


@lru_cache(maxsize=8)
def cube(width):
    """Bit j is row j of the full Boolean table, in numerical order."""
    rows = 1 << width
    patterns = []
    for position in range(width):
        stride = 1 << position
        one = ((1 << stride) - 1) << stride
        span = stride * 2
        while span < rows:
            one |= one << span
            span *= 2
        patterns.append(one)
    return (1 << rows) - 1, tuple(patterns)


@dataclass(frozen=True)
class Table:
    names: tuple
    allowed: int

    @classmethod
    def from_written(cls, names, written):
        allowed, masks = cube(len(names))
        mask = dict(zip(names, masks))
        for triple in written:
            a, b, c = (mask[name] for name in triple)
            allowed &= (a | b | c) & ~(a & b & c)
        return cls(names, allowed)

    def single_use(self):
        """Read the flip identity on all rows, with no written triples as input."""
        _, masks = cube(len(self.names))
        pair_words = {
            (y, z): self.allowed & (masks[y] ^ masks[z])
            for y, z in combinations(range(len(self.names)), 2)
        }
        candidates = {}
        for x, mask in enumerate(masks):
            stride = 1 << x
            flipped = ((self.allowed & ~mask) << stride) | ((self.allowed & mask) >> stride)
            shared_rows = self.allowed & flipped
            partners = frozenset(frozenset((self.names[y], self.names[z]))
                                 for (y, z), words in pair_words.items()
                                 if x not in (y, z) and words == shared_rows)
            if partners:
                candidates[self.names[x]] = partners
        return candidates

    def forget(self, name):
        """Existentially forget one input and pack the projected rows."""
        x = self.names.index(name)
        _, masks = cube(len(self.names))
        allowed = (self.allowed | (self.allowed >> (1 << x))) & ~masks[x]
        for high in range(x + 1, len(masks)):
            on = allowed & masks[high]
            allowed = (allowed ^ on) | (on >> (1 << (high - 1)))
        return Table(self.names[:x] + self.names[x + 1:], allowed)


def truth_oracle(table, written):
    """Check the packed implementation by direct row enumeration on small pieces."""
    width = len(table.names)
    positions = {name: i for i, name in enumerate(table.names)}
    allowed = {row for row in range(1 << width)
               if all(len({(row >> positions[name]) & 1 for name in triple}) > 1 for triple in written)}
    assert table.allowed == sum(1 << row for row in allowed)
    inferred = table.single_use()
    for x, name in enumerate(table.names):
        others = tuple(n for n in table.names if n != name)
        assert table.forget(name) == Table(
            others,
            sum(1 << row for row in {
                (value & ((1 << x) - 1)) | ((value >> (x + 1)) << x) for value in allowed
            }),
        )
        found = inferred.get(name, frozenset())
        brute = frozenset(frozenset((y, z)) for y, z in combinations(others, 2)
                          if all(
                              ((row ^ (1 << x)) in allowed)
                              == bool(((row >> positions[y]) ^ (row >> positions[z])) & 1)
                              for row in allowed
                          ))
        assert found == brute
    return len(allowed)


def written_partners(names, written):
    expected = {}
    for name in names:
        holding = [triple for triple in written if name in triple]
        if len(holding) == 1:
            expected[name] = frozenset((holding[0] - {name},))
    return expected


def check_candidates(table, written):
    inferred = table.single_use()
    assert inferred == written_partners(table.names, written), (table.names, inferred, written)
    return inferred


def peel(table, original, choose):
    """Use the decoder's identities and partners to forget names and recover triples."""
    written = set(original)
    recovered = set()
    stages = 0
    while True:
        inferred = check_candidates(table, written)
        stages += 1
        if not inferred:
            assert not written
            assert table.allowed == cube(len(table.names))[0]
            assert recovered == original
            return stages
        name = choose(inferred)
        partners, = inferred[name]
        triple = partners | {name}
        recovered.add(triple)
        table = table.forget(name)
        written.remove(triple)
        assert table == Table.from_written(table.names, written)


def all_peels(table, original):
    """Explore every choice on one small interleaving, merging equal projections."""
    work = [(table, original)]
    seen = set()
    choices = 0
    while work:
        current, written = work.pop()
        key = (current, frozenset(written))
        if key in seen:
            continue
        seen.add(key)
        candidates = check_candidates(current, written)
        if not candidates:
            assert not written and current.allowed == cube(len(current.names))[0]
        for name, picks in candidates.items():
            choices += 1
            partners, = picks
            left = written - {partners | {name}}
            projected = current.forget(name)
            assert projected == Table.from_written(projected.names, left)
            work.append((projected, left))
    return {"distinct_projected_tables": len(seen), "checked_forget_choices": choices}


def fixture(*triples):
    written = {frozenset(triple) for triple in triples}
    names = tuple(sorted(set().union(*written)))
    assert len(written) == len(triples)
    assert len(names) == len(written) + 2
    return Table.from_written(names, written), written


CORE = tuple((1, 2, leg) for leg in range(3, 9))
# Here H,V,A,G0,G1,e are the six legs in order. Each integer beyond the
# core first occurs in its own write, including during pending claims.
INTERLEAVED = CORE + (
    (4, 8, 9), (5, 8, 10), (9, 1, 11), (11, 8, 12),
    (10, 1, 13), (3, 8, 14), (12, 1, 15), (14, 1, 16),
)
BINARY = CORE + (
    (4, 8, 9), (9, 1, 10), (10, 8, 11), (11, 1, 12), (12, 8, 13),
    (13, 1, 14), (14, 8, 15), (15, 1, 16), (16, 8, 17), (17, 1, 18),
    (18, 5, 19), (6, 18, 20), (19, 1, 21), (20, 1, 22),
)


def controls():
    base = (*CORE, (4, 8, 9), (9, 1, 10))
    table, written = fixture(*base)
    implied = frozenset((1, 2, 10))
    assert implied not in written
    extra = written | {implied}
    assert Table.from_written(table.names, extra) == table
    decoded = check_candidates(table, written)
    assert 10 in decoded and 10 not in written_partners(table.names, extra)
    peel(table, written, min)

    # Drop the helper and new private name. A different unary input and a
    # different legal start then give exactly the same visible truth table.
    alternative, _ = fixture(*CORE, (5, 8, 9), (9, 1, 10))
    assert alternative != table
    shortcut, short_written = fixture(*CORE[:-1], tuple(implied))
    projected = table.forget(8).forget(9)
    assert projected == table.forget(9).forget(8) == alternative.forget(8).forget(9) == shortcut
    check_candidates(projected, short_written)
    return {"same_state_extra_written_triple": sorted(implied),
            "different_full_tables_equal_after_hiding": [8, 9],
            "visible_projection_equals_another_intact_start": True}


def replay():
    chronologies = {"interleaved_advances": INTERLEAVED, "overlapping_binary_claims": BINARY}
    seen = set()
    summary = {}
    for label, steps in chronologies.items():
        checked = 0
        for count in range(1, len(steps) + 1):
            prefix = steps[:count]
            if prefix in seen:
                continue
            seen.add(prefix)
            table, written = fixture(*prefix)
            checked += peel(table, written, min)
        table, written = fixture(*steps)
        order = random.Random(20261211).sample(table.names, len(table.names))
        mapping = dict(zip(table.names, order))
        renamed = {frozenset(mapping[name] for name in triple) for triple in written}
        renamed_table = Table.from_written(tuple(sorted(order)), renamed)
        summary[label] = {"largest_width": len(table.names),
                          "prefix_and_forget_checks": checked,
                          "largest_prefix_allowed_states": table.allowed.bit_count(),
                          "reverse_forget_checks": peel(table, written, max),
                          "permuted_name_checks": peel(renamed_table, renamed, min)}
    table, written = fixture(*INTERLEAVED[:9])
    return {"chronologies": summary, "distinct_written_prefixes": len(seen),
            "every_forget_order_on_small_interleaving": all_peels(table, written)}


def main():
    options = argparse.ArgumentParser(description=__doc__)
    options.add_argument("--smoke", action="store_true")
    args = options.parse_args()
    started = monotonic()
    result = {}
    for count in (1, 4, 8):
        table, written = fixture(*INTERLEAVED[:count])
        result[f"allowed_rows_in_{count}_knot_oracle"] = truth_oracle(table, written)
    result["negative_controls"] = controls()
    if not args.smoke:
        result["recovery"] = replay()
    result["seconds"] = round(monotonic() - started, 3)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
