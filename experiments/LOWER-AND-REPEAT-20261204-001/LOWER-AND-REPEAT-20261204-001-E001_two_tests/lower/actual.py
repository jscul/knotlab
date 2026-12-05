"""Read intact support bins and individual lower-law deletions on the real stage."""

from hashlib import sha256
from itertools import product
import json

from pysat.solvers import MinisatGH


PRE_MASKS = [3, 3]
POST_MASKS = [1, 2]


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def digest(rows):
    return sha256(json.dumps(rows, separators=(",", ":")).encode()).hexdigest()


def _stage(base, previous, join, holder, targets):
    base = tuple(tuple(knot) for knot in base)
    previous = tuple(tuple(knot) for knot in previous)
    join = tuple(join)
    prior = base + previous
    extended = prior + (join,)
    require(bool(base) and all(len(knot) == 3 and len(set(knot)) == 3
                              and all(type(x) is int and x >= 0 for x in knot) for knot in extended),
            "expected unsigned NAE knots on distinct nonnegative names")
    require(len({tuple(sorted(knot)) for knot in extended}) == len(extended), "duplicate archived knot")
    originals = tuple(sorted({x for knot in base for x in knot}))
    require(type(holder) is int and holder not in originals and holder not in join
            and any(holder in knot for knot in previous), "holder and joining ports must be four distinct live names")
    old_mask = sum(1 << x for x in originals)
    targets = tuple(int(word, 16) if isinstance(word, str) and word.startswith("0x") else word for word in targets)
    require(len(targets) == 2 and all(type(word) is int and word >= 0 and (word & old_mask) == word for word in targets)
            and targets[0] ^ targets[1] == old_mask, "expected two complementary original input masks")
    return base, prior, extended, originals, targets


def _pin(name, bit):
    return name + 1 if bit else -name - 1


def _bin_pins(support, target):
    return [_pin(x, (target >> x) & 1) for x in support]


def _word(state, names):
    return "".join(str((state >> x) & 1) for x in names)


class _Reader:
    def __init__(self, laws, *, deletable=0, width=None):
        self.width = width if width is not None else max(x for knot in laws for x in knot) + 1
        self.law_masks = [sum(1 << x for x in knot) for knot in laws]
        self.guards = tuple(range(self.width + 1, self.width + 1 + deletable))
        cnf = []
        for i, knot in enumerate(laws):
            guard = (-self.guards[i],) if i < deletable else ()
            for sign in (1, -1):
                cnf.append((*guard, *(sign * (x + 1) for x in knot)))
        self.solver = MinisatGH(bootstrap_with=cnf)

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        self.solver.delete()

    def query(self, pins, *, removed=None, witness=False):
        active = [guard if i != removed else -guard for i, guard in enumerate(self.guards)]
        if not self.solver.solve(assumptions=active + pins):
            return None
        if not witness:
            return True
        state = sum(1 << (lit - 1) for lit in self.solver.get_model() if 0 < lit <= self.width)
        require(all(((state >> (abs(lit) - 1)) & 1) == (lit > 0) for lit in pins)
                and all(i == removed or (state & mask) not in (0, mask)
                        for i, mask in enumerate(self.law_masks)),
                "a conditional state fails raw replay")
        return state

    def bins(self, support, targets, holder, *, removed=None, witness=False):
        masks, states = [], []
        for target in targets:
            boundary = _bin_pins(support, target)
            signs = [self.query([*boundary, _pin(holder, bit)], removed=removed, witness=witness)
                     for bit in (0, 1)]
            masks.append(sum(1 << bit for bit, sample in enumerate(signs) if sample is not None))
            if witness:
                states.append([None if sample is None else hex(sample) for sample in signs])
        result = {"holder_masks": masks}
        if witness:
            result["states_by_bin_then_holder"] = states
        return result

    def truth_tables(self, support, targets, ports, *, removed=None):
        tables = []
        for target in targets:
            boundary = _bin_pins(support, target)
            words = ["".join(map(str, bits)) for bits in product((0, 1), repeat=len(ports))
                     if self.query([*boundary, *(_pin(x, bit) for x, bit in zip(ports, bits, strict=True))],
                                   removed=removed)
                     is not None]
            tables.append(words)
        return tables


def _intact(before, after, support, targets, holder, *, witness=False):
    return {"before": before.bins(support, targets, holder, witness=witness),
            "after": after.bins(support, targets, holder, witness=witness)}


def _preserves(rows):
    return rows["before"]["holder_masks"] == PRE_MASKS and rows["after"]["holder_masks"] == POST_MASKS


def choose_supports(base, previous, join, holder, targets):
    """Use intact support-bin tests to replay both greedy deletion orders."""
    _, prior, extended, originals, targets = _stage(base, previous, join, holder, targets)
    orders = {}
    with _Reader(prior) as before, _Reader(extended) as after:
        full = _intact(before, after, originals, targets, holder, witness=True)
        require(_preserves(full), "the full original words do not give the requested intact resolution")
        for order in ("ascending", "descending"):
            selected = list(originals)
            path = [{"omitted": None, "support": selected[:], **full}]
            attempts = []
            for name in sorted(originals, reverse=order == "descending"):
                candidate = [x for x in selected if x != name]
                probe = _intact(before, after, candidate, targets, holder)
                accepted = _preserves(probe)
                attempts.append({"omitted": name, "support": candidate, "accepted": accepted, **probe})
                if accepted:
                    selected = candidate
                    path.append({"omitted": name, "support": selected, **probe})
            minimality = []
            for name in selected:
                candidate = [x for x in selected if x != name]
                probe = _intact(before, after, candidate, targets, holder, witness=True)
                require(probe["before"]["holder_masks"] == PRE_MASKS
                        and probe["after"]["holder_masks"] == [3, 3],
                        ("a final support omission did not restore a complementary wrong sign", order, name))
                minimality.append({"omitted": name, "support": candidate, **probe})
            final = _intact(before, after, selected, targets, holder, witness=True)
            require(_preserves(final), "the final support fails replay")
            orders[order] = {"support": selected, "path": path, "attempts": attempts,
                             "minimality": minimality, "final": final}
    candidates = sorted((drops, order, tuple(row["support"]))
                        for order, data in orders.items() for drops, row in enumerate(data["path"]))
    seen, scoring_order = set(), []
    for drops, order, support in candidates:
        if support not in seen:
            seen.add(support)
            scoring_order.append({"rank": len(scoring_order) + 1, "drops": drops,
                                  "order": order, "support": list(support)})
    return {"originals": list(originals), "targets_hex": [hex(word) for word in targets],
            "stage_before_sha256": digest(prior), "stage_after_sha256": digest(extended),
            "orders": orders, "scoring_order": scoring_order}


def actual_panel(base, previous, join, holder, targets, support):
    """Delete only the named starting law, retaining all genuine later laws."""
    base, prior, extended, originals, targets = _stage(base, previous, join, holder, targets)
    support = tuple(support)
    require(support == tuple(sorted(set(support))) and set(support) <= set(originals),
            "support must be a sorted set of original names")
    ports = (holder, *extended[-1])
    width = max(x for knot in extended for x in knot) + 1
    with _Reader(prior, width=width) as before, _Reader(extended) as after:
        intact = _intact(before, after, support, targets, holder, witness=True)
        require(_preserves(intact), "lower deletion requires a fixed intact support bin")
        before_words = before.truth_tables(support, targets, ports)
        after_words = after.truth_tables(support, targets, ports)
    require(after_words == [[word for word in table if len(set(word[1:])) == 2] for table in before_words],
            "the intact four-place projection disagrees with addition of the last knot")
    for tables in (before_words, after_words):
        require(sorted(word.translate(str.maketrans("01", "10")) for word in tables[0]) == tables[1],
                "the four-place tables are not complementary")

    released = [[], []]
    deletions = []
    release_witnesses = []
    original_mask = sum(1 << x for x in originals)
    with _Reader(extended, deletable=len(base)) as reader:
        for index, knot in enumerate(base):
            row = reader.bins(support, targets, holder, removed=index, witness=True)
            for i, mask in enumerate(row["holder_masks"]):
                require(mask & (1 << i), ("a correct sign vanished under deletion", index, i))
                if mask == 3:
                    state_hex = row["states_by_bin_then_holder"][i][1 - i]
                    wrong = int(state_hex, 16)
                    require((wrong & reader.law_masks[index]) in (0, reader.law_masks[index]),
                            ("a restored wrong sign still obeys its omitted law", index, i))
                    released[i].append(index)
                    release_witnesses.append({
                        "lower_index": index, "bin_index": i, "holder_value": 1 - i,
                        "full_state_hex": state_hex, "original_word_hex": hex(wrong & original_mask),
                        "join_word": _word(wrong, extended[-1]),
                        "full_original_word_feasible_intact": False,
                    })
            deletions.append({"index": index, "knot": list(knot), **row})
    require(released[0] == released[1], "the complementary lower-law releases differ")
    return {
        "support": list(support), "targets_hex": [hex(word) for word in targets],
        "stage_before_sha256": digest(prior), "stage_after_sha256": digest(extended),
        "ports_in_order": list(ports), "intact": intact,
        "bins": [{"bin_index": i, "target_hex": hex(target), "licensed_holder": i,
                  "support_word": _word(target, support)} for i, target in enumerate(targets)],
        "intact_four_place_words": {"before": before_words, "after": after_words},
        "deletions": deletions, "released_start_by_bin": released,
        "release_witnesses": release_witnesses,
    }


def lower_projection(base, previous, join, holder, targets, support, removed, ports):
    """Compare the chosen raw ports at the first actual lower-law release."""
    base, _, extended, originals, targets = _stage(base, previous, join, holder, targets)
    require(0 <= removed < len(base) and set(support) <= set(originals)
            and len(set(ports)) == len(ports) and set(ports) <= {x for knot in extended for x in knot},
            "invalid lower-law projection request")
    with _Reader(extended, deletable=len(base)) as reader:
        intact = reader.truth_tables(support, targets, ports)
        deleted = reader.truth_tables(support, targets, ports, removed=removed)
    require(all(set(before) <= set(after) for before, after in zip(intact, deleted, strict=True)),
            "withdrawing a law cannot remove a word")
    return {"lower_index": removed, "ports_in_order": list(ports),
            "intact": intact, "omitted": deleted,
            "gained_by_bin": [sorted(set(after) - set(before)) for before, after in zip(intact, deleted, strict=True)]}
