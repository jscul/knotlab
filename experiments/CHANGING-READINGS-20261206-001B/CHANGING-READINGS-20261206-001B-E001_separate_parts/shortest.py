"""Shortest two-part offer classes and exact projected word prefilter."""

from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations, product

from pysat.solvers import Glucose4

from reading import ALL, ORIGINALS, PAIR_WORDS, compare
from grown_census import cnf, witness
from grown_controls import held_pairs
from grown_inputs import digest, require


N = len(ORIGINALS)
LOWER_NAMES = tuple(range(N))
LOWER_PAIRS = tuple(combinations(LOWER_NAMES, 2))


@dataclass(frozen=True)
class Write:
    payer: tuple
    third: int

    @property
    def knot(self):
        return tuple(sorted((*self.payer, self.third)))


@dataclass(frozen=True)
class Part:
    writes: tuple
    joined: int

    @property
    def names(self):
        return frozenset(v for w in self.writes for v in w.knot)


@dataclass(frozen=True)
class Offer:
    first: Part
    second: Part
    closing: Write
    readings: tuple
    origin: str

    @property
    def parts(self):
        middle = 1 + len(self.first.writes)
        return tuple(range(1, middle)), tuple(range(middle, middle + len(self.second.writes)))

    @property
    def writes(self):
        return self.first.writes + self.second.writes + (self.closing,)


def cuts_to_events(base, writes):
    stage, result = base, []
    for age, w in enumerate(writes, 1):
        payers = held_pairs(stage)
        require(w.payer in payers and w.knot not in stage, "An ordered spelling lacks physical support or repeats")
        stage += (w.knot,)
        result.append({"birth": age, "origin": "enumerated_available_offer", "drawn": False, "raw_draw": None,
                       "knot": list(w.knot), "held_pair": list(w.payer), "third": w.third, "verdict": "accepted",
                       "payer_roster_indices": payers[w.payer], "stage_sha256": digest(stage)})
    return tuple(result)


def first_fresh(anchor, other, holder):
    return Write(tuple(sorted((anchor, other))), holder)


def fresh_twice(anchor, other, first, last, joined):
    return Part((first_fresh(anchor, other, first), Write((anchor, first), last)), joined)


def depth_five(base):
    """All two-fresh parts, normalized to put the closing payer's part first."""
    pairs = tuple(sorted(held_pairs(base)))
    directed = tuple(sorted(pairs + tuple((b, a) for a, b in pairs)))
    a, u, b0, b1 = range(N, N + 4)
    for anchor, c in directed:
        first = fresh_twice(anchor, c, a, u, a)
        for other_anchor, other in directed:
            for b, v in ((b0, b1), (b1, b0)):
                # Otherwise the unmeasured operand can always be set opposite c.
                if other_anchor == c:
                    continue
                second = fresh_twice(other_anchor, other, b0, b1, b)
                yield Offer(first, second, Write((c, a), b), (u, v), "two_private_grown_measurements")


def depth_four(base):
    """All potentially restricting depth-four forms with a single-birth part."""
    lower = tuple(sorted(held_pairs(base)))
    directed = tuple(sorted(lower + tuple((b, a) for a, b in lower)))
    a, u = N, N + 1
    for anchor, c in directed:
        first = fresh_twice(anchor, c, a, u, a)
        for pair in lower:
            b = N + 2
            side = Part((Write(pair, b),), b)
            for observed in sorted(set(pair) - first.names - {c}):
                yield Offer(first, side, Write((c, a), b), (u, observed), "one_private_grown_measurement")
    lower_set = set(lower)
    for first_pair in lower:
        for second_pair in LOWER_PAIRS:
            if first_pair == second_pair:
                continue
            original_pair = (second_pair,) if second_pair in lower_set else ()
            grown_pairs = tuple((v, a) for v in sorted(set(second_pair) & set(first_pair)))
            for payer in sorted((*original_pair, *grown_pairs)):
                remaining, = (set(second_pair) | {a}) - set(payer)
                first = Part((Write(first_pair, a), Write(payer, remaining)), a)
                for c in sorted(set(first_pair) ^ set(second_pair)):
                    for pair in lower:
                        b = N + 1
                        side = Part((Write(pair, b),), b)
                        for r in sorted((first.names & ORIGINALS) - side.names - {c}):
                            for s in sorted(set(pair) - first.names - {c}):
                                yield Offer(first, side, Write((c, a), b), (r, s), "private_original_measurements")


class OriginalBook:
    """Exact original input set cached in integer truth masks for each name."""

    def __init__(self, base):
        originals = []
        with Glucose4(bootstrap_with=cnf(base)) as board:
            while board.solve(assumptions=[-1]):
                on = witness(board, N)
                originals.append(on)
                board.add_clause([(i + 1) * (-1 if (on >> i) & 1 else 1) for i in range(1, N)])
        valid = tuple(sorted(originals))
        limit = (1 << N) - 1
        values = valid + tuple(x ^ limit for x in reversed(valid))
        self.total = len(values)
        self.all = (1 << self.total) - 1
        buffers = [bytearray((self.total + 7) // 8) for _ in LOWER_NAMES]
        for row, model in enumerate(values):
            segment, index = divmod(row, 8)
            hold = 1 << index
            while model:
                value = model & -model
                buffers[value.bit_length() - 1][segment] |= hold
                model ^= value
        self.columns = tuple(int.from_bytes(b, "little") for b in buffers)
        self.contexts = {pair: tuple(self.mask(pair, w) for w in PAIR_WORDS) for pair in LOWER_PAIRS}
        self.coded_part = lru_cache(maxsize=4096)(self._part)

    def mask(self, axes, word):
        active = self.all
        for name, bit in zip(axes, word, strict=True):
            selected = self.columns[name]
            active &= selected if bit in ("1", 1) else self.all ^ selected
        return active

    def _part(self, knots, a, measured):
        names = {v for k in knots for v in k}
        original = tuple(sorted(names & ORIGINALS))
        grown = tuple(sorted(names - ORIGINALS))
        allowed = [[0, 0], [0, 0]]
        names = original + grown
        offsets = {n: i for i, n in enumerate(names)}
        laws = tuple(tuple(offsets[v] for v in k) for k in knots)
        for old in product((0, 1), repeat=len(original)):
            original_mask = self.mask(original, old)
            if not original_mask:
                continue
            for add in product((0, 1), repeat=len(grown)):
                state = old + add
                if any(state[i] == state[j] == state[k] for i, j, k in laws):
                    continue
                allowed[state[offsets[measured]]][state[offsets[a]]] |= original_mask
        return tuple(map(tuple, allowed))

    def read(self, offer):
        first, second = offer.first, offer.second
        f = self.coded_part(tuple(w.knot for w in first.writes), first.joined, offer.readings[0])
        s = self.coded_part(tuple(w.knot for w in second.writes), second.joined, offer.readings[1])
        c, = set(offer.closing.knot) - {first.joined, second.joined}
        one = self.columns[c]
        zero = self.all ^ one
        before, after = [], []
        for (f0, f1), (s0, s1) in product(f, s):
            cover_f, cover_s = f0 | f1, s0 | s1
            before.append(cover_f & cover_s)
            after.append((zero & ((f1 & cover_s) | (s1 & cover_f))) | (one & ((f0 & cover_s) | (s0 & cover_f))))
        return tuple(before), tuple(after)

    def candidates(self, offer, before, after, *, context_limit=None):
        """Emit every exact four-name loss with its complete before and after table."""
        lost_originals = tuple(a ^ b for a, b in zip(before, after, strict=True))
        if not any(lost_originals):
            return
        seen = 0
        for context, original_words in self.contexts.items():
            if set(context).intersection(offer.readings):
                continue
            seen += 1
            if context_limit is not None and seen > context_limit:
                break
            if not any(lost_originals[i] & old and not after[i] & old for i in range(4) for old in original_words[:2]):
                continue
            tables = tuple(tuple(w for w, (context_id, read_id) in zip(ALL, product(range(4), repeat=2), strict=True)
                                 if support[read_id] & original_words[context_id]) for support in (before, after))
            require(tables[0] != tables[1], "The bitset prefilter emitted an unchanged actual reading")
            yield context + offer.readings, tables


def check(base, offer, axes, readings):
    events = cuts_to_events(base, offer.writes)
    return compare(base, events, parts=offer.parts, joined=(offer.first.joined, offer.second.joined), axes=axes,
                   private_outputs=offer.readings, raw_tables=readings)
