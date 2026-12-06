"""Observe all chronological four-grown projections using a dynamic model cover."""

from collections import Counter
from itertools import combinations

from pysat.solvers import Glucose4


LOWER_WIDTH = 27
FULL = 255
CANONICAL = tuple(f"0{i:03b}" for i in range(8))
FLIP = str.maketrans("01", "10")


def bits(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask -= bit


def words(mask):
    half = [CANONICAL[i] for i in bits(mask)]
    return tuple(half + [w.translate(FLIP) for w in reversed(half)])


def pins(axes, value):
    return [v + 1 if b == "1" else -v - 1 for v, b in zip(axes, value, strict=True)]


def word(state, axes):
    return "".join("1" if state & (1 << v) else "0" for v in axes)


def cnf(roster):
    clauses = []
    for a, b, c in roster:
        clauses.extend(((a + 1, b + 1, c + 1), (-a - 1, -b - 1, -c - 1)))
    return clauses


def witness(solver, width):
    return sum(1 << (v - 1) for v in solver.get_model() if 0 < v <= width)


class Cover:
    """Column bitsets certify all reported words represented by current full states."""

    def __init__(self, width):
        self.width = width
        self.index = set()
        self.rows = []
        self.columns = [0] * width
        self.population = 0

    def add(self, state):
        # Global complementation makes one representative per pair of states enough.
        if state & 1:
            state ^= (1 << self.width) - 1
        if state in self.index:
            return
        bit = 1 << len(self.rows)
        self.population |= bit
        for v in bits(state):
            self.columns[v] |= bit
        self.index.add(state)
        self.rows.append(state)

    def possible(self, axes):
        # In a normalized model either orientation may have the least read value zero.
        # Read both orientations without storing duplicate models in the bank.
        a, b, c, d = (self.columns[v] for v in axes)
        b, c, d = a ^ b, a ^ c, a ^ d
        b0 = self.population ^ b
        c0, d0 = self.population ^ c, self.population ^ d
        first, second, third, fourth = b0 & c0, b0 & c, b & c0, b & c
        return (bool(first & d0) | bool(first & d) << 1 | bool(second & d0) << 2 | bool(second & d) << 3
                | bool(third & d0) << 4 | bool(third & d) << 5 | bool(fourth & d0) << 6 | bool(fourth & d) << 7)

    def restrict(self, law):
        a, b, c = (self.columns[v] for v in law)
        rejected = self.population ^ ((a ^ b) | (a ^ c))
        if rejected == 0:
            return
        # Keep the sample bit indices until rebuilding is materially cheaper.
        keep = self.population ^ rejected
        if keep.bit_count() * 2 > len(self.rows):
            self.population = keep
            self.columns = [v & keep for v in self.columns]
            for i in bits(rejected):
                self.index.remove(self.rows[i])
        else:
            rows = self.rows
            self.__init__(self.width)
            for i in bits(keep):
                self.add(rows[i])

    def introduce(self, payer):
        # Choosing the complement of the first payer always extends the old model.
        # More representatives can be added by any as-yet-uncovered query.
        component = self.population ^ self.columns[payer[0]]
        fresh = 1 << self.width
        self.width += 1
        self.columns.append(component)
        for i in bits(component):
            self.index.remove(self.rows[i])
            self.rows[i] |= fresh
            self.index.add(self.rows[i])


class Tables:
    def __init__(self, solver, names, exact_direct=False):
        self.solver = solver
        self.cover = Cover(names)
        self.exact_direct = exact_direct
        self.queries = Counter()

    def mask(self, axes, previous=FULL):
        support = 0 if self.exact_direct else self.cover.possible(axes)
        if support & ~previous:
            raise ValueError("A complete witness reopens an earlier impossible word")
        for i in bits(previous & ~support):
            bit = 1 << i
            if not self.exact_direct and self.cover.possible(axes) & bit:
                support |= bit
                continue
            self.queries["solver_queries"] += 1
            if self.solver.solve(assumptions=pins(axes, CANONICAL[i])):
                support |= bit
                self.queries["positive_queries"] += 1
                if not self.exact_direct:
                    self.cover.add(witness(self.solver, self.cover.width))
            else:
                self.queries["negative_queries"] += 1
        self.queries["panels_read"] += 1
        return support


def history(base, events, digest, lower_width=LOWER_WIDTH):
    """Read real accepted event identities and exact paying positions from an immutable tape."""
    stage = tuple(map(tuple, base))
    original = set(range(lower_width))
    if len(stage) != len(set(stage)) or original != {v for k in stage for v in k}:
        raise ValueError("The enrolled paired lower roster has invalid original distinctions")
    born, holdings = {}, {}
    for i, knot in enumerate(stage):
        for pair in combinations(knot, 2):
            holdings.setdefault(pair, []).append(i)
    for age, row in enumerate(events, 1):
        knot, payer, third = tuple(row["knot"]), tuple(row["held_pair"]), row["third"]
        width = lower_width + len(born)
        if (row["birth"] != age or row["verdict"] != "accepted" or knot != tuple(sorted((*payer, third)))
                or len(set(knot)) != 3 or knot in stage or not 0 <= third <= width
                or holdings.get(payer) != row["payer_roster_indices"] or not holdings.get(payer)):
            raise ValueError(f"Birth {age} loses its real paid event or chronological name")
        if third == width:
            born[third] = age
        for spell in combinations(knot, 2):
            holdings.setdefault(spell, []).append(len(stage))
        stage += (knot,)
        if digest(stage) != row["stage_sha256"]:
            raise ValueError(f"Birth {age} substitutes a real stage after its physical offer")
    return stage, born


def scan(base, events, digest, *, start=0, exact_direct=False, keep_stage_digests=True, lower_width=LOWER_WIDTH):
    """At every stable stage follow every quartet that was already grown or just formed."""
    stage, born = history(base, events, digest, lower_width)
    if not 0 <= start <= len(events):
        raise ValueError("The initial measurement stage is outside the real history")
    age_width = lower_width + sum(age <= start for age in born.values())
    setup = stage[:len(base) + start]
    rows = {k: [] for k in ("initial_14", "same_birth_14", "older_16_to_14")}
    stages = []

    def loss(axes, before, after, birth, kind):
        event = events[birth - 1] if birth else None
        marks = tuple((v, born[v]) for v in axes if born[v] < birth and event and v in event["knot"])
        return {"kind": kind, "birth": birth, "axes": axes, "words": words(FULL ^ after),
                "before_mask": before, "after_mask": after, "introductions": {v: born[v] for v in axes},
                "actual": None if not event else {key: event[key] for key in ("knot", "held_pair", "third", "raw_draw", "stage_sha256")},
                "available_earlier_holders_in_knot": marks,
                "writing_participants_all_grown": bool(event and min(event["knot"]) >= lower_width)}

    with Glucose4(bootstrap_with=cnf(setup)) as solver:
        reader = Tables(solver, age_width, exact_direct=exact_direct)
        masks = {axes: reader.mask(axes) for axes in combinations(range(lower_width, age_width), 4)}
        for axes, actual in masks.items():
            if actual.bit_count() == 7:
                rows["initial_14"].append(loss(axes, None, actual, start, "initial_14"))

        def trace(age):
            return {"birth": age, "eligible_axes": len(masks), "masks_sha256": digest(sorted(masks.items()))}

        if keep_stage_digests:
            stages.append(trace(start))
        for birth in range(start + 1, len(events) + 1):
            knot = stage[len(base) + birth - 1]
            for clause in cnf((knot,)):
                solver.add_clause(clause)
            if born.get(age_width) == birth:
                if exact_direct:
                    for axes, earlier in masks.items():
                        if reader.mask(axes) != earlier:
                            raise ValueError(f"A fresh third removes an existing word at birth {birth}")
                payer = events[birth - 1]["held_pair"]
                reader.cover.introduce(payer)
                axes_with_newest = (axes + (age_width,) for axes in combinations(range(lower_width, age_width), 3))
                for axes in axes_with_newest:
                    actual = reader.mask(axes)
                    masks[axes] = actual
                    if actual.bit_count() == 7:
                        rows["same_birth_14"].append(loss(axes, None, actual, birth, "same_birth_14"))
                age_width += 1
            else:
                reader.cover.restrict(knot)
                for axes, prior in masks.items():
                    actual = reader.mask(axes, FULL if exact_direct else prior)
                    if actual & ~prior:
                        raise ValueError(f"Already present quartet opens a word after birth {birth}")
                    if prior == FULL and actual.bit_count() == 7:
                        rows["older_16_to_14"].append(loss(axes, prior, actual, birth, "older_16_to_14"))
                    masks[axes] = actual
            if keep_stage_digests:
                stages.append(trace(birth))
        counts = {}
        for kind, events_found in rows.items():
            counts[kind] = {"all": len(events_found), "all_grown_knot": 0, "transient": 0}
            for loss_row in events_found:
                final = masks[loss_row["axes"]]
                loss_row["terminal_mask"] = final
                loss_row["transient"] = final.bit_count() < 7
                counts[kind]["all_grown_knot"] += loss_row["writing_participants_all_grown"]
                counts[kind]["transient"] += loss_row["transient"]
    return {"start": start, "stop": len(events), "accepted_observed": len(events) - start,
            "grown_names_at_start": sum(a <= start for a in born.values()), "grown_names_at_stop": len(born),
            "end_stage_sha256": digest(stage), "counts": counts, "losses": rows,
            "scanning": {"solver_trace": dict(reader.queries), "mode": "every_word" if exact_direct else "incremental_cover",
                         "stage_digests": stages}}
