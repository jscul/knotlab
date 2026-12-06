"""Exact original-input screen for two independent four-write joins."""

from collections import Counter
from dataclasses import dataclass
from itertools import combinations, product
from math import comb


FLIP = str.maketrans("01", "10")


def word_values(axes, word):
    return tuple(zip(axes, map(int, word), strict=True))


def words(width):
    return tuple(f"{value:0{width}b}" for value in range(1 << width))


def signature_table(book, axes, population):
    return tuple(word for word in words(len(axes)) if book.mask(word_values(axes, word)) & population)


def proper_gaps(axes, allowed):
    all_shorter = set(words(len(axes) - 1))
    return {name: missing for index, name in enumerate(axes)
            if (missing := sorted(all_shorter - {w[:index] + w[index + 1:] for w in allowed}))}


def prime_losses(allowed, losses):
    allowed = set(allowed)
    return {w: tuple(i for i in range(len(w)) if w[:i] + w[i].translate(FLIP) + w[i + 1:] not in allowed)
            for w in losses}


@dataclass(frozen=True, order=True)
class Feed:
    measured: int
    hidden: int

    @property
    def pair(self):
        return tuple(sorted((self.measured, self.hidden)))


@dataclass(frozen=True, order=True)
class Source:
    public: tuple
    setting: str
    feeds: tuple
    cuts: tuple
    before: tuple
    after: tuple

    @property
    def measured(self):
        return tuple(feed.measured for feed in self.feeds)

    @property
    def operands(self):
        return tuple(name for f in self.feeds for name in (f.measured, f.hidden))


@dataclass(frozen=True)
class Pair:
    left: Source
    right: Source
    pins: tuple
    mode: str


def source_table(book, public, feeds):
    """At a fixed original, the output admits exactly the values among its four operands."""
    axes = public + tuple(feed.measured for feed in feeds)
    operands = tuple(name for f in feeds for name in (f.measured, f.hidden))
    possible = tuple(book.all ^ book.mask(tuple((name, 1 - value) for name in operands)) for value in (0, 1))
    before, after = [], []
    for word in words(4):
        sector = book.mask(word_values(axes, word))
        if not sector:
            continue
        before.extend((word + "0", word + "1"))
        after.extend(word + str(v) for v in (0, 1) if sector & possible[v])
    return tuple(before), tuple(after)


def sources(frame, side_rows, *, direct_only=False):
    """Use every old implication in the side index, searching all 31 lower cuts."""
    held, base, intact = frame.held(), frame.base, frame.book()
    counts, sectors = Counter(), {}
    for row in side_rows:
        public, setting = tuple(row["public_names"]), row["public_word"]
        if public not in held:
            continue
        context = word_values(public, setting)
        viable = []
        for side in row["sides"]:
            feed = Feed(side["measured"], side["hidden"])
            counts["forced_feeders_in_held_settings"] += 1
            release = context + ((feed.measured, 1), (feed.hidden, 0))
            choices = tuple(i for i, law in enumerate(base)
                            if (not direct_only or set(law) == {*public, feed.hidden})
                            and feed.pair in frame.held(i) and frame.book(i).mask(release))
            if choices:
                viable.append((feed, choices))
        result = []
        for (one, first), (two, second) in combinations(viable, 2):
            if not set(one.pair).isdisjoint(two.pair):
                continue
            if not intact.mask(context + ((one.measured, 1), (two.measured, 1))):
                continue
            counts["two_forced_feeders"] += 1
            pre, post = source_table(intact, public, (one, two))
            if len(pre) != 32 or len(post) == 32 or proper_gaps(range(5), post):
                continue
            counts["proper_source_reading"] += 1
            per_side = []
            for own, other, candidates in ((one, two, first), (two, one, second)):
                fixed = context + ((own.measured, 1), (own.hidden, 0), (other.measured, 1), (other.hidden, 1))
                bypass = context + ((other.measured, 1), (other.hidden, 0))
                per_side.append(tuple(i for i in candidates if other.pair in frame.held(i)
                                      and not frame.book(i).mask(bypass) and frame.book(i).mask(fixed)))
            matching = tuple((i, j) for i, j in product(*per_side) if i != j)
            if matching:
                counts["two_crossed_lower_cuts"] += 1
                counts["source_cut_assignments"] += len(matching)
                result.append(Source(public, setting, (one, two), matching, pre, post))
        if result:
            sectors[public, setting] = tuple(result)
    return sectors, counts


def paired_sources(sectors, *, strict):
    if strict:
        groups = ((rows, rows) for rows in sectors.values())
    else:
        keys = sorted(sectors)
        groups = ((sectors[a], sectors[b]) for a, b in combinations(keys, 2)
                  if len(set(a[0]).intersection(b[0])) == 1)
    for lefts, rights in groups:
        pairs = combinations(lefts, 2) if strict else product(lefts, rights)
        for left, right in pairs:
            public = dict(word_values(left.public, left.setting))
            right_public = dict(word_values(right.public, right.setting))
            if any(public.get(n, b) != b for n, b in right_public.items()):
                continue
            public.update(right_public)
            measured = set(left.measured + right.measured)
            if len(measured) not in ((4,) if strict else (3, 4)) or measured.intersection(public):
                continue
            pins = tuple(sorted(public.items())) + tuple((v, 1) for v in sorted(measured))
            hidden = {f.hidden for s in (left, right) for f in s.feeds}
            if hidden.intersection(dict(pins)):
                continue
            yield Pair(left, right, pins, "same_pair" if strict else "one_shared_name")


def exact_top_table(book, pair, third, measure_third):
    axes = tuple(v for v, _ in pair.pins)
    if measure_third:
        axes += (third,)
    joined = set(pair.left.operands + pair.right.operands + (third,))
    removed = book.mask(tuple((v, 1) for v in sorted(joined))) | book.mask(tuple((v, 0) for v in sorted(joined)))
    before = signature_table(book, axes, book.all)
    after = signature_table(book, axes, book.all ^ removed)
    first = "".join(str(b) for _, b in pair.pins) + ("1" if measure_third else "")
    lost = tuple(w for w in before if w not in after)
    wanted = (first, first.translate(FLIP))
    loss = set(wanted).issubset(lost)
    return {"axes": axes, "before": before, "after": after, "lost": lost, "wanted": wanted, "is_loss": loss,
            "proper_gaps": proper_gaps(axes, after), "missing_neighbours": prime_losses(after, wanted) if loss else {}}


def lower_cut_assignments(frame, pair, third):
    """Keep the target and top third fixed on four separate original interventions."""
    fixed = dict(pair.pins)
    if fixed.get(third, 1) != 1 or not frame.book().mask(tuple((fixed | {third: 1}).items())):
        return
    feeds = pair.left.feeds + pair.right.feeds
    if third in {f.hidden for f in feeds}:
        return
    for left, right in product(pair.left.cuts, pair.right.cuts):
        candidate = left + right
        if len(set(candidate)) != 4 or not all(f.pair in frame.held(d) for f, d in product(feeds, candidate)):
            continue
        witnesses = []
        for index, (cut, feed) in enumerate(zip(candidate, feeds, strict=True)):
            same_source_other = feeds[index ^ 1]
            request = fixed | {third: 1, feed.hidden: 0, same_source_other.hidden: 1}
            witness = frame.book(cut).first(frame.book(cut).mask(tuple(request.items())))
            if witness is None:
                break
            witnesses.append(witness)
        if len(witnesses) == 4:
            yield candidate, tuple(witnesses)


def size_bound(held, original_count=27):
    shapes = []
    for pair in sorted(held):
        external = tuple(p for p in held if set(pair).isdisjoint(p))
        disjoint = sum(set(a).isdisjoint(b) for a, b in combinations(external, 2))
        # Two measured endpoints per feeder and four physical choices for the two roles of the feeders.
        marked_sources = 16 * disjoint
        shapes.append({"public_pair": pair, "disjoint_unordered_feeder_pairs": disjoint,
                       "source_role_and_physical_choices": marked_sources,
                       "paired_source_upper_bound_four_settings": 4 * comb(marked_sources, 2)})
    paired = sum(row["paired_source_upper_bound_four_settings"] for row in shapes)
    orders = 3 * 3 * comb(8, 4)
    return {"held_pairs": len(held), "shared_pairs": shapes, "source_pair_upper_bound": paired,
            "separate_source_orders": orders, "nine_spelling_upper_bound": 2 * orders * paired,
            "ten_spelling_upper_bound": 2 * original_count * 2 * orders * paired,
            "ten_spelling_and_reading_upper_bound": 2 * 2 * original_count * 2 * orders * paired}
