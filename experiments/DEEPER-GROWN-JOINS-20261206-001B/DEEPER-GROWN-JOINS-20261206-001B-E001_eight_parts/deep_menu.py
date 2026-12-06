"""Finite top spellings on independently verified, disjoint grown histories."""

from dataclasses import dataclass
from itertools import combinations


ORIGINALS = tuple(range(27))
FLIP = str.maketrans("01", "10")


def require(condition, message):
    if not condition:
        raise ValueError(message)


@dataclass(frozen=True)
class Cause:
    index: int
    knot: tuple
    leaf_axes: tuple = ()
    leaf_lost: tuple = ()
    leaf_output: int | None = None
    operand: int | None = None
    hidden_original: int | None = None


@dataclass(frozen=True)
class Parent:
    label: str
    family: str
    events: tuple
    axes: tuple
    lost: tuple
    output: int
    public: tuple
    causes: tuple
    mark: int
    earlier_marks: tuple = ()
    source_reference: str = ""

    @property
    def original_axes(self):
        return tuple(n for n in self.axes if n in ORIGINALS)

    @property
    def original_roles(self):
        all_roles = set(self.original_axes) | set(self.public)
        all_roles.update(n for e in self.events for n in e["knot"] if n in ORIGINALS)
        for cause in self.causes:
            all_roles.update(cause.knot)
            all_roles.update(n for n in cause.leaf_axes if n in ORIGINALS)
        return frozenset(all_roles)

    @property
    def original_setting_at_high_output(self):
        selected = next(w for w in self.lost if w[self.axes.index(self.output)] == "0")
        return {n: int(b) for n, b in zip(self.axes, selected, strict=True) if n in ORIGINALS}


def load_parent(base, definition):
    """Read a physical parent definition emitted by A or C, including original causes."""
    result = Parent(definition["label"], definition["family"], tuple(definition["events"]), tuple(definition["axes"]),
                    tuple(definition["lost"]), definition["output"], tuple(definition["public"]),
                    tuple(Cause(c["index"], tuple(c["knot"]), tuple(c.get("leaf_axes", ())), tuple(c.get("leaf_lost", ())),
                                c.get("leaf_output"), c.get("operand"), c.get("hidden_original")) for c in definition["causes"]),
                    definition["mark"], tuple(definition.get("earlier_marks", ())), definition.get("source_reference", ""))
    require(result.family in ("A", "C", "calibration"), "Unknown depth-two formation family")
    require(result.output not in ORIGINALS and tuple(n for n in result.axes if n not in ORIGINALS) == (result.output,),
            "The source reading must keep exactly one grown output")
    require(len(set(result.axes)) == len(result.axes) and set(result.public) <= set(result.original_axes),
            "The parent uses a malformed reading or public setting")
    require(len(result.lost) == 2 and result.lost[0].translate(FLIP) == result.lost[1]
            and all(len(w) == len(result.axes) and set(w) <= {"0", "1"} for w in result.lost), "Expected two signed source words")
    require(len(result.causes) == len({c.index for c in result.causes}) == 4
            and all(0 <= c.index < len(base) and c.knot == base[c.index] for c in result.causes),
            "Each parent needs four distinct physical lower knots")
    original = set(ORIGINALS)
    for i, birth in enumerate(result.events, 1):
        fresh = birth["third"] not in original
        require(i == birth["birth"] and fresh == birth["fresh"] and set(birth["held_pair"]) <= original,
                "Parent loses its actual chronological spelling")
        require(tuple(sorted(set(birth["held_pair"]) | {birth["third"]})) == tuple(birth["knot"])
                and len(birth["knot"]) == 3 and (not fresh or birth["third"] == max(original) + 1), "Malformed native offer")
        original.add(birth["third"])
    require(result.output in original and 0 < result.mark <= len(result.events)
            and all(0 < age < result.mark for age in result.earlier_marks), "Missing physical source or ancestral closing")
    return result


def overlaps(left, right):
    public = set(left.public) & set(right.public)
    measured = set(left.original_axes) & set(right.original_axes)
    physical = left.original_roles & right.original_roles
    all_cuts = {c.index for c in left.causes} & {c.index for c in right.causes}
    return {"public": tuple(sorted(public)), "measured_originals": tuple(sorted(measured)),
            "all_original_roles": tuple(sorted(physical)), "common_lower_knots": tuple(sorted(all_cuts)),
            "one_entire_source_name": len(physical) == len(public) == 1, "one_measured_original": len(measured) == 1}


def compatible_pairs(parents, *, require_entire_overlap=False):
    """Do not label or choose lower causes after seeing the compatible other source."""
    for left, right in combinations(parents, 2):
        sharing = overlaps(left, right)
        if sharing["common_lower_knots"] or not sharing["one_measured_original"] or sharing["public"] != sharing["measured_originals"]:
            continue
        if not sharing["one_entire_source_name"] and require_entire_overlap:
            continue
        pins_l, pins_r = left.original_setting_at_high_output, right.original_setting_at_high_output
        if any(pins_l[n] != pins_r[n] for n in pins_l.keys() & pins_r.keys()):
            continue
        yield (left, right), (pins_l | pins_r), sharing


def event(steps, pair, third, fresh, designation):
    pair = tuple(sorted(pair))
    return {"birth": len(steps) + 1, "held_pair": pair, "third": third, "fresh": fresh,
            "knot": tuple(sorted((*pair, third))), "role": designation}


def meld(parents, order):
    """Use both serial orders, preserving within-parent physical birth order and payer identity."""
    steps, roles = [], [None, None]
    next_name = len(ORIGINALS)
    for side in order:
        parent = parents[side]
        mapping = {name: name for name in ORIGINALS}
        age_map = {}
        for original in parent.events:
            if original["fresh"]:
                mapping[original["third"]] = next_name
                next_name += 1
            actual = event(steps, (mapping[n] for n in original["held_pair"]), mapping[original["third"]], original["fresh"], (side, original["birth"]))
            age_map[original["birth"]] = actual["birth"]
            steps.append(actual)
        roles[side] = {"name_map": mapping, "age_map": age_map, "output": mapping[parent.output],
                       "axes": tuple(mapping[n] for n in parent.axes), "mark": age_map[parent.mark],
                       "earlier_marks": tuple(age_map[age] for age in parent.earlier_marks)}
    return tuple(steps), tuple(roles)


def holdings(base, steps):
    return {pair for law in tuple(base) + tuple(e["knot"] for e in steps) for pair in combinations(law, 2)}


def top_menus(base, parents, pins, sharing, *, modes=("direct_old", "sponsored_old", "fresh_output")):
    """Each emitted event is a precise chronological offer, not a tested outcome."""
    for order in ((0, 1), (1, 0)):
        pre, mapped = meld(parents, order)
        left, right = (m["output"] for m in mapped)
        held = holdings(base, pre)
        written = {*base, *(e["knot"] for e in pre)}
        require(tuple(sorted((left, right))) not in held, "The proposed independent outputs already share a payer")
        axes = tuple(sorted(pins))
        for side, own, other in ((0, left, right), (1, right, left)):
            neighbors = sorted(next(n for n in pair if n != own) for pair in held if own in pair)
            for partner in neighbors:
                pair = tuple(sorted((own, partner)))
                if "direct_old" in modes and pins.get(partner, 1) == 1:
                    close = event(pre, pair, other, False, "top")
                    yield from top_axes(pre + (close,), mapped, axes, pins, sharing, partner, order, side, "direct_old")
                if "sponsored_old" in modes:
                    for third in ORIGINALS:
                        if third == partner or pins.get(third, 1) != 1:
                            continue
                        sponsor = event(pre, pair, third, False, "top_sponsor")
                        if sponsor["knot"] in written:
                            continue
                        sponsored = pre + (sponsor,)
                        close = event(sponsored, (own, third), other, False, "top")
                        yield from top_axes(sponsored + (close,), mapped, axes, pins, sharing, third, order, side, "sponsored_old")
                        # The other output might already have this same original paying neighbor.
                        if tuple(sorted((other, third))) in held:
                            alternate = event(sponsored, (other, third), own, False, "top")
                            yield from top_axes(sponsored + (alternate,), mapped, axes, pins, sharing, third, order, 1 - side, "sponsored_old")
                if "fresh_output" in modes:
                    grown = max(v for e in pre for v in e["knot"]) + 1
                    fresh = event(pre, pair, grown, True, "top_introduce_output")
                    introduced = pre + (fresh,)
                    close = event(introduced, (own, grown), other, False, "top")
                    yield from top_axes(introduced + (close,), mapped, axes, pins, sharing, grown, order, side, "fresh_output")


def top_axes(events, mapped, originals, pins, sharing, third, order, side, mode):
    if mode == "fresh_output":
        readings = (originals + (third,),)
    elif third in pins:
        readings = (originals,)
    else:
        readings = (originals, originals + (third,))
    for axes in readings:
        word = "".join(str(pins.get(v, 1)) for v in axes)
        yield {"mode": mode, "upper_births": len(events), "original_width": len(originals), "width": len(axes),
               "axes": axes, "wanted": (word, word.translate(FLIP)), "third_participant": third,
               "output_names": tuple(p["output"] for p in mapped), "parent_maps": mapped, "events": events,
               "parent_serial_order": order, "top_paying_parent": side, "overlap": sharing}
