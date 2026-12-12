"""Exact common draws using the reduced tree of physical block incidences."""

from collections import defaultdict, deque
from random import Random


Q = tuple(range(39, 45))
SMALL_PARITIES = tuple(tuple(tuple(w for w in range(1 << k) if w.bit_count() % 2 == p)
                              for p in (0, 1)) for k in range(4))


def base_rows():
    prefix = ((1, 2), (3, 9))
    suffix = ((6, 15), (7, 8))
    variants = (((4, 10), (5, 11)), ((4, 5), (10, 11)))
    two = []
    for pairs in variants:
        rows = [tuple(range(1, 9))]
        for i, pair in enumerate((*prefix, *pairs, *suffix)):
            head = 9 + 6 * i
            rows.append((*pair, *range(head, head + 6)))
        two.append(tuple(rows))
    return tuple(two)


class Physical:
    """Maintain the unpruned block tree. Each incidence records its multiplicity."""

    def __init__(self, seed):
        self.ports = [{}]
        self.blocks = {}
        self.visible = [set(seed)]
        self.live = dict.fromkeys(seed, 0)
        self.next_block = 0

    def merge_path(self, first, other):
        pending = [first]
        from_block, from_holder = {first: None}, {}
        for holder in pending:
            for block in self.ports[holder]:
                if block in from_holder:
                    continue
                from_holder[block] = holder
                for target in self.blocks[block]:
                    if target in from_block:
                        continue
                    from_block[target] = block
                    if target == other:
                        path = []
                        while target != first:
                            via = from_block[target]
                            path.append(via)
                            target = from_holder[via]
                        return path
                    pending.append(target)
        raise AssertionError("physical holders disconnected")

    def append(self, pair, fresh):
        x, y = pair
        assert x != y and len(fresh) == len(set(fresh)) == 6
        left, right = self.live.pop(x), self.live.pop(y)
        self.visible[left].remove(x)
        self.visible[right].remove(y)
        new = len(self.ports)
        self.ports.append({})
        self.visible.append(set(fresh))
        self.live.update(dict.fromkeys(fresh, new))

        sizes = defaultdict(int)
        if left != right:
            for block in self.merge_path(left, right):
                for holder in self.blocks.pop(block):
                    sizes[holder] += self.ports[holder].pop(block)
        sizes[left] += 1
        sizes[right] += 1
        sizes[new] += 2
        block_id = self.next_block
        self.next_block += 1
        self.blocks[block_id] = set(sizes)
        for holder, size in sizes.items():
            self.ports[holder][block_id] = size
            assert sum(self.ports[holder].values()) + len(self.visible[holder]) == 8

    def reduced_components(self):
        fixed = {}
        counts_holder = [0] * len(self.ports)
        counts_block = {b: 0 for b in self.blocks}
        parity_block = dict.fromkeys(self.blocks, 0)
        waiting = deque((True, i) for i, links in enumerate(self.ports)
                        if len(links) + len(self.visible[i]) <= 3)

        def mark(holder, block, bit):
            key = (holder, block)
            if key in fixed:
                assert fixed[key] == bit
                return
            fixed[key] = bit
            counts_holder[holder] += 1
            counts_block[block] += 1
            parity_block[block] ^= bit
            if len(self.ports[holder]) + len(self.visible[holder]) - counts_holder[holder] <= 3:
                waiting.append((True, holder))
            if len(self.blocks[block]) - counts_block[block] <= 1:
                waiting.append((False, block))

        while waiting:
            at_holder, i = waiting.popleft()
            if not at_holder:
                pending = len(self.blocks[i]) - counts_block[i]
                need = ((len(self.blocks[i]) - 1) % 2) ^ parity_block[i]
                if pending == 0:
                    assert need == 0
                else:
                    assert pending == 1
                    unset, = (v for v in self.blocks[i] if (v, i) not in fixed)
                    mark(unset, i, need)
                continue

            exposed = len(self.visible[i])
            if len(self.ports[i]) + exposed - counts_holder[i] >= 4:
                continue
            unset = []
            parity = 0
            zero_compatible = True
            one_compatible = True
            for block, multiplicity in self.ports[i].items():
                bit = fixed.get((i, block))
                if bit is None:
                    unset.append((block, multiplicity))
                else:
                    parity ^= bit
                    zero_compatible &= bit == 0
                    one_compatible &= bit == (multiplicity % 2)
            q = len(unset)
            width = q + exposed
            one_pattern = (((1 << exposed) - 1) << q) | sum(
                (k % 2) << index for index, (_, k) in enumerate(unset)
            )
            never_zero = (1 << width) - 1
            sometimes_one = 0
            found = False
            for word in SMALL_PARITIES[width][parity]:
                if (zero_compatible and word == 0) or (one_compatible and word == one_pattern):
                    continue
                found = True
                never_zero &= word
                sometimes_one |= word
            assert found, "physical prefix has no missing word"
            varies = never_zero ^ sometimes_one
            assert varies >> q == (1 << exposed) - 1, "a visible name was fixed"
            for bit, (block, _) in enumerate(unset):
                if not (varies & (1 << bit)):
                    mark(i, block, (never_zero >> bit) & 1)

        # Each remaining complete menu is a component of the reduced tree.
        parent = list(range(len(self.ports)))

        def root(i):
            while i != parent[i]:
                parent[i] = parent[parent[i]]
                i = parent[i]
            return i

        for block, participants in self.blocks.items():
            left = None
            for i in participants:
                if (i, block) not in fixed:
                    if left is None:
                        left = root(i)
                    else:
                        parent[root(i)] = left
        parts = defaultdict(list)
        for i, names in enumerate(self.visible):
            if names:
                parts[root(i)].extend(names)
        assert all(len(names) >= 2 for names in parts.values())
        return tuple(tuple(sorted(names)) for names in sorted(parts.values(), key=min))


def physical_start():
    two = []
    for rows in base_rows():
        state = Physical(rows[0])
        for row in rows[1:]:
            state.append(row[:2], row[2:])
        two.append(state)
    return two


def restricted(parts, permitted):
    return tuple(sorted(group for component in parts
                        if (group := tuple(n for n in component if n in permitted))))


def component_ids(parts):
    return {name: p[0] for p in parts for name in p}


def verify_nesting(even, both, scope):
    assert {n for part in even for n in part} == scope
    ids = component_ids(both)
    assert ids.keys() == scope
    assert all(all(ids[n] == ids[p[0]] for n in p) for p in even)


def choose(parts, rng, weighting):
    eligible = [p for p in parts if len(p) >= 2]
    eligible_count = sum(map(len, eligible))
    offers = sum(len(p) * (len(p) - 1) // 2 for p in eligible)
    assert offers > 0
    if weighting == "uniform_names":
        match = rng.randrange(eligible_count)
        for p in eligible:
            if match < len(p):
                second = rng.randrange(len(p) - 1)
                return (p[match], p[second + (second >= match)]), eligible_count, offers
            match -= len(p)
    else:
        assert weighting == "uniform_pairs"
        match = rng.randrange(offers)
        for p in eligible:
            weight = len(p) * (len(p) - 1) // 2
            if match < weight:
                for i in range(len(p) - 1):
                    others = len(p) - i - 1
                    if match < others:
                        return (p[i], p[i + 1 + match]), eligible_count, offers
                    match -= others
                raise AssertionError("pair index above menu size")
            match -= weight
    raise AssertionError("failed to select a pair")


def set_bits(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def maker(name):
    return 0 if name in Q else (name - 45) // 6 + 1


def fresh_six(birth):
    start = 45 + 6 * (birth - 1)
    return tuple(range(start, start + 6))


def one_menu(ids, names):
    label, = {ids[n] for n in names}
    return label


def offer_count(parts):
    return sum(len(p) * (len(p) - 1) // 2 for p in parts)


def cross_counts(ids, left, right):
    return tuple(36 * (one_menu(m, left) == one_menu(m, right)) for m in ids)


class PairedHistory:
    def __init__(self):
        self.physical = physical_start()
        self.internal = set(Q)
        self.pairs = []
        self.input_makers = []
        self.ancestors = [0]
        self.opportunities = 0
        self.reports = []
        self.before_previous = {}
        self.refresh()

    def refresh(self):
        self.full_parts = tuple(arm.reduced_components() for arm in self.physical)
        self.parts = tuple(restricted(parts, self.internal) for parts in self.full_parts)
        self.ids = tuple(component_ids(parts) for parts in self.parts)
        verify_nesting(*self.parts, self.internal)

    def birth(self, names):
        pair = tuple(sorted(names))
        before = self.ids[0]
        assert len(pair) == 2 and pair[0] != pair[1] and set(pair) <= self.internal
        assert before[pair[0]] == before[pair[1]]
        assert self.ids[1][pair[0]] == self.ids[1][pair[1]]
        self.pairs.append(pair)
        t = len(self.pairs)
        fresh = fresh_six(t)
        previous = fresh_six(t - 1) if t > 1 else ()
        makers = tuple(maker(n) for n in pair)
        self.input_makers.append(makers)
        mask = 0
        for source in makers:
            assert source < t
            mask |= self.ancestors[source] | (1 << source)
        self.ancestors.append(mask)

        self.internal.difference_update(pair)
        self.internal.update(fresh)
        for arm in self.physical:
            arm.append(pair, fresh)
        self.refresh()
        self.compare_outputs(t, previous, fresh, before)
        self.before_previous = before
        return fresh

    def compare_outputs(self, t, previous, fresh, before):
        if t < 2 or not set(previous) <= self.internal:
            return
        self.opportunities += 1
        crossings = cross_counts(self.ids, previous, fresh)
        assert crossings != (36, 0)
        if crossings != (0, 36):
            return
        pair = self.pairs[-1]
        before_previous = self.before_previous
        preceding_input = self.pairs[-2]
        assert not set(pair).intersection(preceding_input)
        # Both current inputs predate the previous output because it is intact.
        same_before_both = one_menu(before_previous, pair) == one_menu(before_previous, preceding_input)
        same_before_second = one_menu(before, previous) == one_menu(before, pair)
        assert same_before_both or not same_before_second
        split = (t if same_before_second else t - 1) if same_before_both else None
        self.reports.append({
            "birth_ids": (t - 1, t), "input_pairs": (preceding_input, pair),
            "fresh_sixes": (previous, fresh), "cross_offers": crossings,
            "before_both_input_pairs_could_cross": same_before_both,
            "before_second_first_output_could_cross_next_inputs": same_before_second,
            "split_birth": split, "kind": "new" if split is not None else "inherited",
            "actual_parent_birth_ids": self.input_makers[-2:],
            "ancestors_of_each_output": [list(set_bits(self.ancestors[j])) for j in (t - 1, t)],
        })

    def result(self):
        new = [r for r in self.reports if r["kind"] == "new"]
        inherited = [r for r in self.reports if r["kind"] == "inherited"]
        disjoint = []
        transfers = []
        for right, latter in enumerate(new):
            a, b = latter["birth_ids"]
            if not disjoint or disjoint[-1][-1] < a:
                disjoint.append((a, b))
            for former in new[:right]:
                if former["birth_ids"][-1] >= a:
                    continue
                carrying = [(i, j) for i in former["birth_ids"] for j in latter["birth_ids"]
                            if self.ancestors[j] & (1 << i)]
                if carrying:
                    transfers.append({"first_report_end": former["birth_ids"][-1],
                                      "second_report_end": b, "ancestor_and_descendant": carrying})
        ends = [r["birth_ids"][-1] for r in self.reports]
        overlapping = [(a, b) for a, b in zip(ends, ends[1:]) if b == a + 1]
        return {
            "internal_input_pairs": self.pairs, "opportunities": self.opportunities,
            "reports": self.reports, "new_count": len(new), "inherited_count": len(inherited),
            "split_at_first_count": sum(r["split_birth"] == r["birth_ids"][0] for r in new),
            "split_at_second_count": sum(r["split_birth"] == r["birth_ids"][1] for r in new),
            "overlapping_report_end_births": overlapping, "maximum_disjoint_new_reports": disjoint,
            "disjoint_new_reports_with_descent": transfers,
        }


def sample(weighting, seed, births):
    rng = Random(seed)
    tape = PairedHistory()
    denominators, first_names = [], []
    for _ in range(births):
        chosen, name_count, pair_count = choose(tape.parts[0], rng, weighting)
        denominators.append((name_count, pair_count, offer_count(tape.parts[1])))
        if weighting == "uniform_names":
            first_names.append(chosen[0])
        tape.birth(chosen)
    return {"weighting": weighting, "seed": seed, "births": births, "boundary_Q": Q,
            "choice_denominators_eligible_names_common_pairs_double_pairs": denominators,
            "uniform_first_names": first_names, **tape.result()}
