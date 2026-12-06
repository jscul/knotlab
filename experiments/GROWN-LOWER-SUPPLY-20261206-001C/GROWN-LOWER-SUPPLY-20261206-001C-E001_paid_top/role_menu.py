"""Transport a signed eight-cause receipt into literal native offer spellings."""

from dataclasses import dataclass
from hashlib import sha256
from itertools import combinations, product
import json


FLIP = str.maketrans("01", "10")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(value):
    return sha256(json.dumps(value, separators=(",", ":")).encode()).hexdigest()


def values(pins):
    result = dict(pins)
    require(len(result) == len(pins) and set(result.values()) <= {0, 1}, "A signed original setting is malformed")
    return result


def signed_word(state, axes):
    return "".join(str(state >> i & 1) for i in axes)


def realizes(stage, state):
    return all(signed_word(state, law) not in ("000", "111") for law in stage)


def holds(stage):
    return {pair for law in stage for pair in combinations(law, 2)}


def offer(payer, third, fresh):
    return tuple(sorted(payer)), third, fresh


def law(move):
    pair, third, _ = move
    return tuple(sorted((*pair, third)))


def laws(moves):
    return tuple(map(law, moves))


def without(stage, index):
    return stage[:index] + stage[index + 1:]


@dataclass(frozen=True)
class Feed:
    measured: int
    hidden: int
    lower_index: int

    @property
    def pair(self):
        return tuple(sorted((self.measured, self.hidden)))


@dataclass(frozen=True)
class Leaf:
    public: tuple
    word: str
    feeds: tuple


@dataclass(frozen=True)
class Source:
    family: str
    parent_id: str
    replaced: int | None
    pins: tuple
    old_pins: tuple
    leaves: tuple

    @property
    def cuts(self):
        return tuple(feed.lower_index for leaf in self.leaves for feed in leaf.feeds)

    @property
    def private(self):
        return tuple(feed.measured for leaf in self.leaves for feed in leaf.feeds)

    @property
    def held_sign(self):
        sign = dict(self.old_pins)[self.replaced if self.replaced is not None else self.private[0]]
        return 1 - sign


def load_source(row, n, base):
    pins, old_pins = values(row["original_pins"]), values(row["old_original_pins"])
    leaves = tuple(Leaf(tuple(leaf["public"]), leaf["word"],
                        tuple(Feed(feed["measured"], feed["hidden"], feed["lower_index"]) for feed in leaf["feeds"]))
                   for leaf in row["first_joins"])
    source = Source(row["family"], str(row["parent_id"]), row["replaced_original"], tuple(sorted(pins.items())), tuple(sorted(old_pins.items())), leaves)
    require(set(old_pins) <= set(range(n)) and len(leaves) == 2 and len(set(source.cuts)) == 4
            and all(0 <= cut < len(base) for cut in source.cuts), "The passed parent has invalid original roles or lower cuts")
    require(set(source.private) <= set(old_pins), "The old word omits an identified private feeder")
    require(len({old_pins[v] for v in source.private}) == 1, "The two first joins must use one actual feeder sign in an enclosing loss")
    old_held = holds(base)
    for leaf in leaves:
        require(len(leaf.feeds) == 2 and len(leaf.public) == len(leaf.word) == 2
                and len(set((*leaf.public, *(n for f in leaf.feeds for n in f.pair)))) == 6,
                "A local join must have two private donor pairs and two distinct public names")
        require(all(f.pair in old_held for f in leaf.feeds), "A nominated source payer is missing from the actual lower")
        require(all(old_pins[n] == int(b) for n, b in zip(leaf.public, leaf.word, strict=True)), "A local public word disagrees with the parent")
    if source.family == "A":
        require(source.replaced in source.private and pins == {n: bit for n, bit in old_pins.items() if n != source.replaced},
                "A must release exactly its nominated old measured private letter")
    else:
        require(source.family == "C" and source.replaced is None and pins == old_pins,
                "C must preserve all old measured original positions")
    require(row.get("output_value_at_canonical_signed_pins", source.held_sign) == source.held_sign,
            "The registered symbolic output sign disagrees with this parent’s offered tape")
    return source


def verify_signed_originals(states, stage, n, pins, omitted=None):
    got = tuple(int(h, 16) if isinstance(h, str) else h for h in states)
    all_bits = (1 << n) - 1
    require(len(got) == 2 and got[0] >= 0 and got[0] <= all_bits and got[1] == (got[0] ^ all_bits), "Missing exact complementary complete originals")
    for i, state in enumerate(got):
        require(realizes(stage, state), "A sealed sign witness violates a retained lower knot")
        require(all(state >> name & 1 == (bit ^ i) for name, bit in pins.items()), "A sealed sign witness moves a measured original")
        if omitted is not None:
            require(not realizes((omitted,), state), "A cut witness also satisfies its supposedly necessary omitted knot")
    return got


def enrollment(document):
    n = document["n"]
    base = tuple(map(tuple, document["base"]))
    require(set(range(n)) == {v for k in base for v in k} and len(base) == len(set(base))
            and all(tuple(sorted(k)) == k and len(set(k)) == 3 for k in base), "Expected the native contiguous original roster")
    require(digest(base) == document["base_sha256"], "The physical lower roster differs from the signer")
    candidates = document["passing_candidates"]
    require(all(a["rank"] < b["rank"] for a, b in zip(candidates, candidates[1:])), "Expected the signer’s strictly chronological raw-eight order")
    return n, base, candidates


def load_case(row, n, base):
    sources = tuple(load_source(p, n, base) for p in row["parents"])
    require(len(sources) == 2 and sources[0].held_sign == sources[1].held_sign and row["relative_sign"] == 1,
            "The two proposed parent outputs are forced to opposite physical signs")
    sign = sources[0].held_sign
    require(row.get("signed_output_values", [[sign, sign], [1 - sign, 1 - sign]]) == [[sign, sign], [1 - sign, 1 - sign]],
            "The signed canonical and complementary output values changed")
    require(row["family"] == "".join(sorted(p.family for p in sources)), "Parent form labels disagree with the signer")
    first, second = (dict(p.pins) for p in sources)
    shared, shared_bit = row["shared_public"]
    common_public = set().union(*(leaf.public for leaf in sources[0].leaves)) & set().union(*(leaf.public for leaf in sources[1].leaves))
    require(set(first) & set(second) == common_public == {shared} and first[shared] == second[shared] == shared_bit,
            "The candidate has a different measured/public overlap or relative sign")
    pins = values(row["signed_original_pins"])
    require(pins == first | second, "The shared signed read differs from the authority")
    cuts = sources[0].cuts + sources[1].cuts
    require(len(set(cuts)) == 8 and set(cuts) == {c["lower_index"] for c in row["cut_originals_hex"]}, "Expected eight independent original interventions")
    original = verify_signed_originals(row["complete_originals_hex"], base, n, pins)
    for entry in row["cut_originals_hex"]:
        i = entry["lower_index"]
        verify_signed_originals(entry["states_hex"], without(base, i), n, pins, base[i])
    return sources, pins, original


@dataclass(frozen=True)
class Branch:
    moves: tuple
    output: int
    axes: tuple
    losses: tuple
    cuts: tuple
    mark: int
    ancestors: tuple
    leaf_checks: tuple
    earlier_top: tuple | None
    family: str


def plan_leaf(leaf, n, first_slot, anchor, start):
    a, b, o = range(n, n + 3)
    p, q = (leaf.feeds[i] for i in (first_slot, 1 - first_slot))
    moves = (offer(p.pair, a, True), offer(q.pair, b, True), offer((anchor, a), o, True), offer((a, o), b, False))
    operand = (a, b) if first_slot == 0 else (b, a)
    carriers = tuple(tuple(sorted((*f.pair, operand[i]))) for i, f in enumerate(leaf.feeds))
    return {"moves": moves, "output": o, "primary_operand": a, "other_operand": b, "anchor": anchor,
            "end": start + len(moves), "carriers": carriers, "before_first": start}


def leaf_choices(leaf):
    return tuple((side, anchor) for side, f in enumerate(leaf.feeds) for anchor in f.pair)


def parent_prefixes(source, n):
    for order, selected in product(((0, 1), (1, 0)), product(*(leaf_choices(leaf) for leaf in source.leaves))):
        moves, local = (), [None, None]
        for i, side in enumerate(order):
            local[side] = plan_leaf(source.leaves[side], n + 3 * i, *selected[side], len(moves))
            moves += local[side]["moves"]
        yield moves, tuple(local)


def certify_axes(source, local):
    old = dict(source.old_pins)
    expected = []
    for leaf, phys in zip(source.leaves, local, strict=True):
        axes = leaf.public + tuple(f.measured for f in leaf.feeds) + (phys["output"],)
        missing = "".join(str(old[n]) for n in axes[:-1]) + str(source.held_sign)
        expected.append((phys["before_first"], phys["end"], axes, (missing, missing.translate(FLIP)), tuple(f.lower_index for f in leaf.feeds)))
    return tuple(expected)


def old_parent_closes(base, moves, local, source, one_extra):
    old = dict(source.old_pins)
    stage = base + laws(moves)
    old_sign = 1 - source.held_sign
    for side in (0, 1):
        a, b = local[side], local[1 - side]
        if not one_extra:
            if old.get(a["anchor"], old_sign) == old_sign:
                yield moves + (offer((a["output"], a["anchor"]), b["output"], False),), a["anchor"]
            continue
        for third in range(max(max(k) for k in base) + 1):
            if old.get(third, old_sign) != old_sign:
                continue
            sponsor = offer((a["output"], a["primary_operand"]), third, False)
            if law(sponsor) in stage:
                continue
            paid = moves + (sponsor,)
            yield paid + (offer((a["output"], third), b["output"], False),), third
            if b["anchor"] == third:
                yield paid + (offer((b["output"], third), a["output"], False),), third


def parent_menu(base, source, n):
    """Exhaust the named serial A/C formation shapes, with no signature trials."""
    fresh = n + 6
    orig = tuple(name for name, _ in source.pins)
    sign = source.held_sign
    lost = "".join(str(b) for _, b in source.pins) + str(1 - sign)
    axes, missing = orig + (fresh,), (lost, lost.translate(FLIP))
    for extra in ((False, True) if source.family == "A" else (False,)):
        for prefix, local in parent_prefixes(source, n):
            earlier = tuple(sorted(x["end"] for x in local))
            labels = certify_axes(source, local)
            if source.family == "C":
                for side, phys in enumerate(local):
                    mates = (phys["primary_operand"], phys["other_operand"], phys["anchor"])
                    for helper in mates:
                        started = prefix + (offer((phys["output"], helper), fresh, True),)
                        end = started + (offer((phys["output"], fresh), local[1 - side]["output"], False),)
                        yield Branch(end, fresh, axes, missing, source.cuts, len(end), earlier, labels, None, "C")
                continue
            for old_tape, third in old_parent_closes(base, prefix, local, source, extra):
                stage = base + laws(old_tape)
                for i, leaf in enumerate(source.leaves):
                    for j, feed in enumerate(leaf.feeds):
                        if feed.measured != source.replaced:
                            continue
                        existing = local[i]["carriers"][j]
                        last_pay = tuple(v for v in existing if v != feed.measured)
                        for donor in stage:
                            if feed.measured not in donor or donor == existing:
                                continue
                            intro = offer((v for v in donor if v != feed.measured), fresh, True)
                            end = old_tape + (intro, offer(last_pay, fresh, False))
                            old_axes = tuple(name for name, _ in source.old_pins)
                            old_word = "".join(str(b) for _, b in source.old_pins)
                            old_panel = (len(old_tape), old_axes, (old_word, old_word.translate(FLIP)), third)
                            yield Branch(end, fresh, axes, missing, source.cuts, len(end), (*earlier, len(old_tape)), labels, old_panel, "A")


def translate(moves, relabel):
    return tuple(offer((relabel(v) for v in payer), relabel(third), fresh) for payer, third, fresh in moves)


def together(parents, order, n):
    tape, infos = (), [None, None]
    for side in order:
        parent = parents[side]
        offset = sum(fresh for _, _, fresh in tape)
        def relabel(v):
            return v + offset if v >= n else v
        real_age = len(tape)
        infos[side] = {"output": relabel(parent.output), "axes": tuple(map(relabel, parent.axes)), "losses": parent.losses,
                       "mark": real_age + parent.mark, "ancestors": tuple(real_age + age for age in parent.ancestors), "cuts": parent.cuts}
        tape += translate(parent.moves, relabel)
    return tape, tuple(infos)


def top_menu(n, base, parents, pins, sign):
    """Both serial orientations of the registered two-write measured fresh top."""
    orig = tuple(sorted(pins))
    for order in ((0, 1), (1, 0)):
        tape, infos = together(parents, order, n)
        stage = base + laws(tape)
        held = holds(stage)
        outputs = tuple(info["output"] for info in infos)
        require(tuple(sorted(outputs)) not in held, "The two parent histories interact before the top")
        z = n + sum(fresh for _, _, fresh in tape)
        axes = orig + (z,)
        first = "".join(str(pins[v]) for v in orig) + str(sign)
        for side in (0, 1):
            x, y = outputs[side], outputs[1 - side]
            for payer in sorted(p for p in held if x in p):
                final = tape + (offer(payer, z, True), offer((x, z), y, False))
                yield {"tape": final, "axes": axes, "losses": (first, first.translate(FLIP)), "third": z, "outputs": outputs,
                       "sign": sign, "parents": infos, "serial_order": order, "mode": "fresh_output"}
