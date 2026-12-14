"""Reconstruct the missing-word rule in EIGHT-MAKERS, proof/identities.md.

Each block records a Boolean relation over ordinary letters and the parity of
mixed groups. The blocks in a part share one total parity. A BDD stores each
Boolean relation, with no cutoff in the number of variables checked for products.
The integer used for a group parity is the first name of that group.
"""

from functools import cached_property, lru_cache
from itertools import chain


class _Decisions:
    """Reduced ordered Boolean decision diagrams, with 0 and 1 as terminals."""

    def __init__(self):
        terminal = (float("inf"), 0, 0)
        self.nodes = [terminal, terminal]
        self.index = {}

    def node(self, symbol, zero, one):
        if zero == one:
            return zero
        key = (symbol, zero, one)
        result = self.index.get(key)
        if result is None:
            result = len(self.nodes)
            self.index[key] = result
            self.nodes.append(key)
        return result

    def bit(self, symbol):
        return self.node(symbol, 0, 1)

    @lru_cache(maxsize=131_072)
    def choose(self, condition, when_one, when_zero):
        if condition == 1 or when_one == when_zero:
            return when_one
        if condition == 0:
            return when_zero
        if when_one == 1 and when_zero == 0:
            return condition
        args = (condition, when_one, when_zero)
        symbol = min(self.nodes[arg][0] for arg in args)
        zero = self.choose(*(self.branch(arg, symbol, 0) for arg in args))
        one = self.choose(*(self.branch(arg, symbol, 1) for arg in args))
        return self.node(symbol, zero, one)

    def branch(self, root, symbol, value):
        this_symbol, zero, one = self.nodes[root]
        if this_symbol == symbol:
            return one if value else zero
        return root

    def and_(self, left, right):
        return self.choose(left, right, 0)

    def or_(self, left, right):
        return self.choose(left, 1, right)

    def xor(self, left, right):
        return self.choose(left, self.not_(right), right)

    def not_(self, root):
        return self.choose(root, 0, 1)

    def parity(self, symbols, value):
        even, odd = 1, 0
        for symbol in sorted(symbols, reverse=True):
            even, odd = self.node(symbol, even, odd), self.node(symbol, odd, even)
        return odd if value else even

    def substitute(self, root, formulas):
        """Simultaneously replace some symbols by Boolean formulas."""
        if not formulas or root < 2:
            return root

        @lru_cache(maxsize=None)
        def visit(current):
            if current < 2:
                return current
            symbol, zero, one = self.nodes[current]
            if symbol in formulas:
                test = formulas[symbol]
                if test < 2:
                    return visit(one if test else zero)
            else:
                test = self.bit(symbol)
            return self.choose(test, visit(one), visit(zero))

        return visit(root)

    def restrict(self, root, values):
        return self.substitute(root, values)

    def forget(self, root, symbols):
        symbols = frozenset(symbols)
        if not symbols or root < 2:
            return root

        @lru_cache(maxsize=None)
        def visit(current):
            if current < 2:
                return current
            symbol, zero, one = self.nodes[current]
            zero, one = visit(zero), visit(one)
            if symbol in symbols:
                return self.or_(zero, one)
            return self.node(symbol, zero, one)

        return visit(root)

    @lru_cache(maxsize=131_072)
    def support(self, root):
        if root < 2:
            return frozenset()
        symbol, zero, one = self.nodes[root]
        return self.support(zero) | self.support(one) | {symbol}

    @lru_cache(maxsize=131_072)
    def factors(self, root):
        """Find the finest product on the symbols in a nonempty relation.

        At a decision on x, every product factor outside x must appear in
        both restricted relations. Conversely, every common factor can be
        pulled out. The remaining relation contains x and is indecomposable.
        An empty branch instead fixes x and leaves the other branch unchanged.
        """
        if root == 1:
            return frozenset()
        assert root != 0
        symbol, zero, one = self.nodes[root]
        if zero == 0:
            return self.factors(one) | {self.bit(symbol)}
        if one == 0:
            return self.factors(zero) | {self.not_(self.bit(symbol))}
        zero_factors, one_factors = self.factors(zero), self.factors(one)
        common = zero_factors & one_factors
        if not common:
            return frozenset((root,))

        def conjunction(factors):
            result = 1
            for factor in sorted(factors):
                result = self.and_(result, factor)
            return result

        remaining = self.node(symbol, conjunction(zero_factors - common),
                              conjunction(one_factors - common))
        return common | {remaining}

    def parity_counts(self, root, fibers):
        """Count both total parities using each symbol's zero/one multiplicities."""
        symbols = sorted(fibers)
        suffix = [(1, 0)] * (len(symbols) + 1)
        indices = {symbol: i for i, symbol in enumerate(symbols)}
        for i in range(len(symbols) - 1, -1, -1):
            even, odd = suffix[i + 1]
            z, o = fibers[symbols[i]]
            suffix[i] = (z * even + o * odd, z * odd + o * even)

        @lru_cache(maxsize=None)
        def visit(current, start):
            if current == 0:
                return 0, 0
            if current == 1:
                return suffix[start]
            symbol, zero, one = self.nodes[current]
            i = indices[symbol]
            ze, zo = visit(zero, i + 1)
            oe, oo = visit(one, i + 1)
            z, o = fibers[symbol]
            even = z * ze + o * oo
            odd = z * zo + o * oe
            for j in range(i - 1, start - 1, -1):
                z, o = fibers[symbols[j]]
                even, odd = z * even + o * odd, z * odd + o * even
            return even, odd

        return visit(root, 0)


BDD = _Decisions()


def _mixed_counts(size):
    base = 1 << (size - 1)
    return (base - 1 - (size % 2 == 0), base - (size % 2 == 1))


class _Words:
    """Lazy compressed words, with group 0 occupying the low bit."""

    def __init__(self, block):
        self.block = block

    def __contains__(self, word):
        if not isinstance(word, int) or not (0 <= word < (1 << len(self.block.groups))):
            return False
        root = self.block.root
        while root >= 2:
            symbol, zero, one = BDD.nodes[root]
            root = one if word & self.block._word_bits[symbol] else zero
        return bool(root)

    def __len__(self):
        return self.block.word_count

    def __iter__(self):
        layout = sorted(self.block._word_bits.items())

        def visit(root, i, word):
            if not root:
                return
            if i == len(layout):
                yield word
                return
            symbol, bit = layout[i]
            yield from visit(BDD.branch(root, symbol, 0), i + 1, word)
            yield from visit(BDD.branch(root, symbol, 1), i + 1, word | bit)

        return visit(self.block.root, 0, 0)


class Block:
    def __init__(self, groups, root):
        self.groups = tuple(groups)
        self.root = root
        self.names = tuple(chain.from_iterable(self.groups))

    @cached_property
    def _word_bits(self):
        return {group[0]: 1 << i for i, group in enumerate(self.groups)}

    @cached_property
    def words(self):
        return _Words(self)

    @cached_property
    def _counts(self):
        if self.root == 1 and len(self.groups) == 1:
            return 1, 1
        return BDD.parity_counts(self.root, dict.fromkeys(self._word_bits, (1, 1)))

    @property
    def word_count(self):
        return sum(self._counts)

    @cached_property
    def parities(self):
        return tuple(i for i, count in enumerate(self._counts) if count)

    @cached_property
    def physical_counts(self):
        fibers = {g[0]: _mixed_counts(len(g)) if len(g) > 1 else (1, 1) for g in self.groups}
        return BDD.parity_counts(self.root, fibers)

    @cached_property
    def plain_mixed(self):
        """Is the block exactly all mixed words of its supported parities?"""
        if len(self.names) < 2 or not self.root:
            return False
        if len(self.groups) == 1:
            return len(self.groups[0]) > 1
        if all(len(g) == 1 for g in self.groups):
            if 0 in self.words or (1 << len(self.groups)) - 1 in self.words:
                return False
        expected = _mixed_counts(len(self.names))
        return all(count in (0, limit) for count, limit in zip(self.physical_counts, expected))

    @property
    def joint(self):
        return len(self.groups) > 1 and not self.plain_mixed

    def reordered(self, groups):
        groups = tuple(groups)
        if groups == self.groups:
            return self
        old = {frozenset(g): g for g in self.groups}
        if set(map(frozenset, groups)) != old.keys():
            raise ValueError("Group membership changed during reordering")
        formulas = {old[frozenset(g)][0]: BDD.bit(g[0]) for g in groups
                    if old[frozenset(g)][0] != g[0]}
        return Block(groups, BDD.substitute(self.root, formulas))

    def project(self, kept_groups):
        kept_groups = tuple(kept_groups)
        kept = set(kept_groups)
        if not kept.issubset(self.groups):
            raise ValueError("Projection must retain whole groups")
        forgotten = [g[0] for g in self.groups if g not in kept]
        return Block(kept_groups, BDD.forget(self.root, forgotten))

    def restrict_parity(self, parity):
        condition = BDD.parity(self._word_bits, parity)
        root = BDD.and_(self.root, condition)
        return self if root == self.root else Block(self.groups, root)

    def can_flip(self, mask):
        """Can two compressed words differ by exactly this bit mask?"""
        formulas = {symbol: BDD.not_(BDD.bit(symbol))
                    for symbol, bit in self._word_bits.items() if mask & bit}
        return bool(BDD.and_(self.root, BDD.substitute(self.root, formulas)))

    @cached_property
    def _factors(self):
        roots = BDD.factors(self.root)
        lookup = {symbol: root for root in roots for symbol in BDD.support(root)}
        factors = {}
        for group in self.groups:
            root = lookup.get(group[0], 1)
            key = (root, group[0] if root == 1 else None)
            factors.setdefault(key, []).append(group)
        if len(factors) == 1:
            return (self,)
        return tuple(Block(groups, root) for (root, _), groups in factors.items())

    def factor(self):
        if not self.root:
            raise ValueError("Cannot factor an empty relation")
        return (self,) if len(self.groups) == 1 else self._factors

    @cached_property
    def _compressed(self):
        if not self.plain_mixed:
            return self
        ps = self.parities
        root = 1 if len(ps) == 2 else BDD.parity((self.names[0],), ps[0])
        return Block((self.names,), root)

    def compress_mixed(self):
        if len(self.names) < 3 or len(self.groups) <= 1:
            return self
        return self._compressed

    def physical_root(self):
        """Expand group parity and mixing into a decision diagram on letters."""
        substitutions = {g[0]: BDD.parity(g, 1) for g in self.groups if len(g) > 1}
        root = BDD.substitute(self.root, substitutions)
        for group in self.groups:
            if len(group) > 1:
                root = BDD.and_(root, _mixed(group))
        return root


class Part:
    def __init__(self, blocks, parity):
        self.blocks = tuple(blocks)
        self.parity = parity
        self.names = tuple(chain.from_iterable(block.names for block in self.blocks))

    @cached_property
    def _by_name(self):
        return {name: i for i, block in enumerate(self.blocks) for name in block.names}


def seed_part():
    """The excluded words of the eight-name primitive are the mixed even ones."""
    names = tuple(range(1, 9))
    return Part((Block((names,), BDD.parity((names[0],), 0)),), 0)


def _mixed(names):
    seen_zero, seen_one = 0, 0
    for name in names:
        bit = BDD.bit(name)
        seen_zero = BDD.or_(seen_zero, BDD.not_(bit))
        seen_one = BDD.or_(seen_one, bit)
    return BDD.and_(seen_zero, seen_one)


def _opposite_pair(names):
    return Block(((names[0],), (names[1],)), BDD.parity(names, 1))


def _removed(block, payments):
    """Pay at most one name in each of the groups named here.

    Both values of each paid letter are required. A touched mixed group must
    therefore retain a mixed remainder, and its old parity is the remainder
    parity plus the paid letter. A mixed two has fixed parity and stands alone.
    """
    groups, extra, bindings = [], [], {}
    for group in block.groups:
        paid = next((name for name in payments if name in group), None)
        if paid is None:
            groups.append(group)
            continue
        rest = tuple(name for name in group if name != paid)
        if len(rest) == 2:
            extra.append((payments.index(paid), _opposite_pair(rest)))
            parity = 1
        elif rest:
            groups.append(rest)
            parity = BDD.bit(rest[0])
        else:
            parity = 0
        bindings[paid] = (group[0], parity)

    def completed(word):
        values = {}
        for i, paid in enumerate(payments):
            symbol, parity = bindings[paid]
            values[symbol] = BDD.not_(parity) if word >> i & 1 else parity
        return BDD.substitute(block.root, values)

    extra.sort(key=lambda row: row[0])
    return tuple(groups), [pair for _, pair in extra], completed


def _same_group(block, group, x, y, fresh):
    remainder = tuple(name for name in group if name not in (x, y))
    groups = tuple(chain.from_iterable(((name,) for name in remainder) if g == group else (g,)
                                       for g in block.groups))
    fresh_odd = BDD.bit(fresh[0])
    old_parity = BDD.xor(BDD.parity(remainder, 1), BDD.not_(fresh_odd))
    previous = BDD.substitute(block.root, {group[0]: old_parity})
    completion_exists = BDD.or_(BDD.not_(fresh_odd), _mixed(remainder))
    return Block(groups + (fresh,), BDD.and_(previous, completion_exists))


def raw_step(part, x, y, fresh, *, separate_fresh=False):
    """Apply the local two-completion identity before product normalization."""
    fresh = tuple(fresh)
    if x == y or len(fresh) != 6 or len(set(fresh)) != 6:
        raise ValueError("A birth pays two distinct names and introduces six distinct names")
    if any(name in part._by_name for name in fresh):
        raise ValueError("Fresh names are already in the part")
    xidx, yidx = part._by_name[x], part._by_name[y]
    xb, yb = part.blocks[xidx], part.blocks[yidx]
    untouched = [block for i, block in enumerate(part.blocks) if i not in (xidx, yidx)]
    if xidx != yidx:
        xgroups, xextra, xcomplete = _removed(xb, (x,))
        ygroups, yextra, ycomplete = _removed(yb, (y,))
        changed = [Block(xgroups, BDD.and_(xcomplete(0), xcomplete(1))),
                   Block(ygroups, BDD.and_(ycomplete(0), ycomplete(1))), Block((fresh,), 1)]
        return tuple(untouched + xextra + yextra + changed), part.parity ^ 1

    xgroup = next(group for group in xb.groups if x in group)
    extra = []
    if y in xgroup:
        changed = _same_group(xb, xgroup, x, y, fresh)
    else:
        groups, extra, complete = _removed(xb, (x, y))
        same = BDD.and_(complete(0), complete(3))
        opposite = BDD.and_(complete(1), complete(2))
        changed = Block(groups + (fresh,), BDD.choose(BDD.bit(fresh[0]), same, opposite))

    if untouched or not separate_fresh:
        return tuple(untouched + extra + [changed]), part.parity ^ 1

    # In a sealed part the old total already determines the two required
    # input assignments from the surviving old letters alone. Substitute the
    # fresh parity required by the new total, and keep the fresh six mixed.
    remainder = changed.groups[:-1]
    required = BDD.parity((g[0] for g in remainder), part.parity ^ (len(extra) & 1))
    old_test = BDD.substitute(changed.root, {fresh[0]: required})
    return tuple(extra + [Block(remainder, old_test), Block((fresh,), 1)]), part.parity ^ 1


def normalize(raw, parity):
    """Split all products, placing only the parity-coupled blocks together."""
    parts, flexible = [], []
    for block in reversed(raw):
        if not block.root:
            return []
        if not block.groups:
            continue
        for factor in block.factor():
            factor = factor.compress_mixed()
            if len(factor.parities) == 1:
                (fixed,) = factor.parities
                parts.append(Part((factor,), fixed))
                parity ^= fixed
            else:
                flexible.append(factor)
    if len(flexible) > 1:
        parts.append(Part(flexible, parity))
    elif flexible:
        restricted = flexible[0].restrict_parity(parity)
        for factor in restricted.factor():
            parts.append(Part((factor.compress_mixed(),), factor.parities[0]))
    elif parity:
        return []
    return parts


def step(part, x, y, fresh):
    """Return the separated parts of the successor, or [] for a refused pair."""
    raw, parity = raw_step(part, x, y, fresh, separate_fresh=True)
    return normalize(raw, parity)
