"""Exact menus from the original eight-name knot incidences.

This engine rebuilds the physical incidence at each stage. It uses the
single-constant-exception characterization in MANY-MAKERS-WIDTH, without
incremental two-completion updates or any factor inherited from the study.

The all-odd equations extend any exterior word with the matching total
parity. For the opposite parity a word extends exactly when one holder can
take a constant while the other holders are odd. For a solution with several
constant holders, choose one outermost among them in a spanning tree. All
others lie in one component after its removal, and their number is even.
That component and every other component satisfy the all-odd parity test
once the chosen constant is fixed.

For a missing word, each holder-to-block bit records the odd-equation
charge of the corresponding component after deleting the holder. A holder
table allows even parity across its exterior names and its incidence bits,
excluding the rows that would allow either constant at that holder. The
block equations require parity (number of holders minus one) modulo two.
These are the only extra variables, and they are unique for a missing word.
"""

from collections import deque
from dataclasses import dataclass
from functools import cache
from itertools import combinations


SEED = tuple(range(8))


def members(mask):
    """Enumerate the names in a bit mask in ascending order."""
    while mask:
        lowest = mask & -mask
        yield lowest.bit_length() - 1
        mask ^= lowest


def bitmask(names):
    return sum(1 << name for name in names)


def pay(tape, pair):
    start = 8 + 6 * (len(tape) - 1)
    fresh = tuple(range(start, start + 6))
    tape.append(tuple(pair) + fresh)
    return fresh


def physical_incidence(tape):
    """Each paid name links two holders. Multiplicities are kept separately."""
    neighbors = [{} for _ in tape]
    open_names = {}
    for holder, row in enumerate(tape):
        assert len(row) == len(set(row)) == 8
        for name in row:
            issued = open_names.pop(name, None)
            if issued is None:
                open_names[name] = holder
            else:
                count = neighbors[holder].get(issued, 0) + 1
                neighbors[holder][issued] = neighbors[issued][holder] = count
    assert len(open_names) == 8 + 4 * (len(tape) - 1)
    exterior = [[] for _ in tape]
    for name, holder in open_names.items():
        exterior[holder].append(name)
    return neighbors, exterior


def blocks(neighbors):
    """Standard DFS biconnected blocks of the physical incidence graph.

    Parallel physical names can use one DFS adjacency. A two-holder block
    is included even when the underlying simple graph sees a single link.
    """
    discovery = [-1] * len(neighbors)
    pending = []
    result = []
    clock = 0

    def visit(holder, parent):
        nonlocal clock
        low = discovery[holder] = clock
        clock += 1
        for other, multiplicity in neighbors[holder].items():
            if discovery[other] == -1:
                pending.append((holder, other, multiplicity))
                child_low = visit(other, holder)
                low = min(low, child_low)
                if child_low >= discovery[holder]:
                    attachment_parity = {}
                    while True:
                        left, right, count = pending.pop()
                        attachment_parity[left] = attachment_parity.get(left, 0) ^ (count & 1)
                        attachment_parity[right] = attachment_parity.get(right, 0) ^ (count & 1)
                        if left == holder and right == other:
                            break
                    result.append(attachment_parity)
            elif other != parent and discovery[other] < discovery[holder]:
                pending.append((holder, other, multiplicity))
                low = min(low, discovery[other])
        return low

    visit(0, None)
    assert clock == len(neighbors) and not pending
    return result


@dataclass(slots=True)
class Incidence:
    exterior: list
    links: list
    block_holders: list
    end_holders: list
    end_blocks: list
    constant_rows: list


def make_incidence(tape):
    neighbors, exterior = physical_incidence(tape)
    links = [[] for _ in tape]
    block_holders, end_holders, end_blocks = [], [], []
    constant_rows = [(1 << len(names)) - 1 for names in exterior]
    for block, attachments in enumerate(blocks(neighbors)):
        incidences = []
        for holder, parity in attachments.items():
            constant_rows[holder] |= parity << (len(exterior[holder]) + len(links[holder]))
            link = len(end_holders)
            incidences.append(link)
            links[holder].append(link)
            end_holders.append(holder)
            end_blocks.append(block)
        block_holders.append(incidences)
    assert len(end_holders) == len(tape) + len(block_holders) - 1
    return Incidence(exterior, links, block_holders, end_holders, end_blocks, constant_rows)


@cache
def holder_words(arity, constant_row):
    assert arity <= 8 and constant_row.bit_count() % 2 == 0
    return tuple(word for word in range(1, 1 << arity)
                 if word.bit_count() % 2 == 0 and word != constant_row)


@cache
def table_profile(arity, constant_row, fixed_mask, fixed_values):
    rows = {word for word in holder_words(arity, constant_row)
            if word & fixed_mask == fixed_values}
    assert rows, (arity, constant_row, fixed_mask, fixed_values)
    possible_one, always_one = 0, (1 << arity) - 1
    for word in rows:
        possible_one |= word
        always_one &= word
    open_bits = possible_one ^ always_one
    forced_bits = ((1 << arity) - 1) ^ open_bits
    # Test every local two-flip on literal rows. A flip witness can be
    # oriented either way to agree with the next table along the route.
    for first, second in combinations(members(open_bits), 2):
        flip = (1 << first) | (1 << second)
        assert any(word ^ flip in rows for word in rows), (rows, first, second)
    return forced_bits & ~fixed_mask, always_one


def menus(incidence):
    """Compute exact legal partners, represented by a mask including self.

    Propagation conditions fixed incidence bits on both sides of the tree.
    Thereafter each place of each remaining local table takes both values.
    Any pair in a residual component flips along its route using the local
    witnesses checked above. Other branches extend the prescribed shared
    bit by tree induction. Distinct residual components each have a fixed
    exterior parity by summing their equations, so no pair crosses them.
    """
    num_holders = len(incidence.exterior)
    num_tables = num_holders + len(incidence.block_holders)
    fixed = [-1] * len(incidence.end_holders)
    queue = deque(range(num_tables))
    queued = [True] * num_tables
    while queue:
        table = queue.popleft()
        queued[table] = False
        if table < num_holders:
            names = incidence.exterior[table]
            links = incidence.links[table]
            arity = len(names) + len(links)
            known = [((1 << slot), fixed[link])
                     for slot, link in enumerate(links, len(names)) if fixed[link] >= 0]
            mask = sum(bit for bit, _ in known)
            values = sum(bit for bit, value in known if value)
            forced, ones = table_profile(arity, incidence.constant_rows[table], mask, values)
            assert not forced & ((1 << len(names)) - 1), "fixed exterior name"
            for slot in members(forced):
                link = links[slot - len(names)]
                fixed[link] = (ones >> slot) & 1
                other = num_holders + incidence.end_blocks[link]
                if not queued[other]:
                    queue.append(other)
                    queued[other] = True
        else:
            links = incidence.block_holders[table - num_holders]
            open_links = [link for link in links if fixed[link] < 0]
            if len(open_links) < 2:
                needed = (len(links) - 1 - sum(fixed[link] for link in links
                                               if fixed[link] >= 0)) & 1
                if not open_links:
                    assert needed == 0
                    continue
                link = open_links[0]
                fixed[link] = needed
                other = incidence.end_holders[link]
                if not queued[other]:
                    queue.append(other)
                    queued[other] = True

    parent = list(range(num_tables))

    def root(table):
        while parent[table] != table:
            parent[table] = parent[parent[table]]
            table = parent[table]
        return table

    for link, value in enumerate(fixed):
        if value < 0:
            parent[root(incidence.end_holders[link])] = root(num_holders + incidence.end_blocks[link])
    components = {}
    for holder, names in enumerate(incidence.exterior):
        if names:
            component = root(holder)
            components[component] = components.get(component, 0) | bitmask(names)
    assert all(mask.bit_count() >= 2 for mask in components.values())
    return dict(sorted((name, mask) for mask in components.values() for name in members(mask)))


def read_menus(tape):
    return menus(make_incidence(tape))


def traversal(incidence):
    """Root the incidence tree at the seed holder for exact word counts."""
    holder_count = len(incidence.exterior)
    parent_link = [None] * (holder_count + len(incidence.block_holders))
    order = [0]
    for table in order:
        if table < holder_count:
            children = ((holder_count + incidence.end_blocks[link], link)
                        for link in incidence.links[table])
        else:
            children = ((incidence.end_holders[link], link)
                        for link in incidence.block_holders[table - holder_count])
        for child, link in children:
            if link != parent_link[table]:
                parent_link[child] = link
                order.append(child)
    assert len(order) == len(parent_link)
    return order, parent_link


def missing_count(incidence):
    """Count the exact missing exterior words by sum-product on the tree."""
    order, parent_link = traversal(incidence)
    holder_count = len(incidence.exterior)
    messages = {}
    for table in reversed(order):
        outgoing = parent_link[table]
        if table < holder_count:
            links = incidence.links[table]
            slots = tuple(enumerate(links, len(incidence.exterior[table])))
            parent_slot = next((slot for slot, link in slots if link == outgoing), None)
            counts = [0, 0]
            for word in holder_words(len(incidence.exterior[table]) + len(links),
                                     incidence.constant_rows[table]):
                count = 1
                for slot, link in slots:
                    if link != outgoing:
                        count *= messages[link][(word >> slot) & 1]
                count_slot = 0 if parent_slot is None else (word >> parent_slot) & 1
                counts[count_slot] += count
            if outgoing is None:
                return counts[0]
        else:
            links = incidence.block_holders[table - holder_count]
            even, odd = 1, 0
            for link in links:
                if link != outgoing:
                    zero, one = messages[link]
                    even, odd = even * zero + odd * one, odd * zero + even * one
            counts = (odd, even) if (len(links) - 1) & 1 else (even, odd)
        messages[outgoing] = counts
    raise AssertionError("empty incidence")
