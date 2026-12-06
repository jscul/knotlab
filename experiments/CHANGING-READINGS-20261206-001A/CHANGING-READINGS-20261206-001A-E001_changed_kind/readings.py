"""Exact four-distinction reads on a fixed chronological prefix."""

from collections import defaultdict
from contextlib import ExitStack
from functools import lru_cache
from itertools import combinations, permutations

from pysat.solvers import Minisat22


WORDS = tuple(f"{i:04b}" for i in range(16))
FULL = (1 << len(WORDS)) - 1


def clauses(stage):
    return tuple(values for knot in stage for values in
                 (tuple(n + 1 for n in knot), tuple(-n - 1 for n in knot)))


def solver(stack, stage):
    return stack.enter_context(Minisat22(bootstrap_with=clauses(stage)))


def pins(names, word):
    return tuple(n + 1 if bit == "1" else -n - 1 for n, bit in zip(names, word, strict=True))


def complement(word):
    return "".join("1" if bit == "0" else "0" for bit in word)


def turn(word, slot):
    return word[:slot] + complement(word[slot]) + word[slot + 1:]


def table(board, axes):
    return sum(1 << i for i, word in enumerate(WORDS) if board.solve(assumptions=pins(axes, word)))


def word_set(mask):
    return tuple(word for i, word in enumerate(WORDS) if mask & (1 << i))


def knot_test(mask):
    """Every proper marginal is full precisely when every triple is full."""
    if mask in (0, FULL):
        return False
    return all(len(projection) == 8 for projection in marginals(mask))


def marginals(mask):
    allowed = word_set(mask)
    return tuple(tuple(sorted({word[:i] + word[i + 1:] for word in allowed})) for i in range(4))


@lru_cache(maxsize=512)
def signed_type(mask):
    """Canonical table under all 24 name permutations and 16 independent sign choices."""
    allowed = word_set(mask)
    tables = (tuple(int("".join(word[i] for i in order), 2) for word in allowed)
              for order in permutations(range(4)))
    return min(sum(1 << (row ^ bias) for row in table) for table in tables for bias in range(16))


def held_pairs(stage):
    return {pair for law in stage for pair in combinations(law, 2)}


def forced_companions(board, axes, word, slot, width):
    """Return every old distinction forced to share the proposed holder value."""
    assumptions = pins(axes, word)
    if not board.solve(assumptions=assumptions):
        raise ValueError("The structural screen needs a word present before the close")
    assignment = board.get_model()
    bit = word[slot] == "1"
    return tuple(i for i in range(width) if i != axes[slot] and (assignment[i] > 0) == bit
                 and not board.solve(assumptions=(*assumptions, -assignment[i])))


def scan(stage, source_axes, holders, slots=range(4)):
    """Enumerate all direct, paid closing laws that can remove a present word.

    This screen neither appends a growth law nor calls the whole-stage gate.
    A four-letter word fixes its holder h. Given that word, NAE(h,a,b)
    removes every old completion if and only if both a and b are forced to h's
    value. Global sign complementation supplies the other signed test.
    """
    stage = tuple(stage)
    width, written = 1 + max(map(max, stage)), set(stage)
    original = tuple(source_axes)
    held = held_pairs(stage)
    if set().union(*stage) != set(range(width)) or len(set(original)) != 4:
        raise ValueError("A chronological stage needs four distinct axes and contiguous names")
    slots = tuple(slots)
    watched = sorted({(holder, slot) for holder in holders for slot in slots})
    if any(not (27 <= holder < width and holder not in original and 0 <= slot < 4) for holder, slot in watched):
        raise ValueError("A watched holder must be an existing grown name outside the source reading")
    before, axes_by, options = {}, {}, defaultdict(dict)
    with ExitStack() as stack:
        board = solver(stack, stage)
        for holder, slot in watched:
            target = original[:slot] + (holder,) + original[slot + 1:]
            indices = holder, slot
            axes_by[indices] = target
            observed = before[indices] = table(board, target)
            if not observed or any(((observed >> i) & 1) != ((observed >> (15 - i)) & 1) for i in range(8)):
                raise ValueError("The measured NAE relation violates sign complementation")
            for sector in range(8):
                if not observed & (1 << sector):
                    continue
                forced = forced_companions(board, target, WORDS[sector], slot, width)
                for other in combinations(forced, 2):
                    law = tuple(sorted((*other, holder)))
                    if law in written:
                        raise ValueError("A present word cannot violate a law already written")
                    if any(pair in held for pair in combinations(law, 2)):
                        hits = options[law]
                        hits[indices] = hits.get(indices, 0) | (1 << sector) | (1 << (15 - sector))
    return {"held": held, "width": width, "watch": axes_by, "before": before, "options": dict(options)}


def classifiers(prefix, source_table):
    """Find changed kinds and preserve the exact broader and cumulative scopes."""
    baseline = signed_type(source_table)
    for knot, options in sorted(prefix["options"].items()):
        for (holder, slot), gone in sorted(options.items()):
            before = prefix["before"][holder, slot]
            after = before ^ gone
            if not knot_test(after) or after.bit_count() == source_table.bit_count() == 14:
                continue
            recoded = signed_type(after)
            if recoded in (baseline, signed_type(before)):
                continue
            yield {"knot": knot, "holder": holder, "slot": slot, "axes": prefix["watch"][holder, slot],
                   "before": before, "after": after, "source": source_table,
                   "before_words": word_set(before), "after_words": word_set(after), "source_words": word_set(source_table),
                   "newly_lost": word_set(gone), "old_absent": word_set(FULL ^ before),
                   "newly_lost_pairs": gone.bit_count() // 2,
                   "before_was_free": before == FULL, "output_kind": recoded}
