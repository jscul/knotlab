"""Independent SAT check of sealed B lower roles, retaining physical original labels."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from functools import lru_cache
import gzip
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path

from pysat.solvers import Cadical195


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
GROWTH = ROOT / "artifacts/GROWN-LOWER-SUPPLY-20261206-001B"
ARTIFACTS = GROWTH / "GROWN-LOWER-SUPPLY-20261206-001B-E001_size_and_supply"
BITS = (0, 1)


def merged(*maps):
    result = {}
    for pins in maps:
        for name, bit in pins:
            if name in result and result[name] != bit:
                return None
            result[name] = bit
    return tuple(sorted(result.items()))


def complement(pins, sign):
    return tuple((name, bit ^ sign) for name, bit in pins)


def naes(rows):
    return [tuple((name + 1) * sign for name in row) for row in rows for sign in (1, -1)]


def state_word(state, names):
    return tuple(state >> name & 1 for name in names)


def satisfied(row, state):
    return len(set(state_word(state, row))) == 2


def literals(pins):
    return [(name + 1) * (2 * bit - 1) for name, bit in pins]


def solve(board, pins, assumptions=()):
    if pins is None or not board.solve(assumptions=[*assumptions, *literals(pins)]):
        return None
    return sum(1 << (v - 1) for v in board.get_model() if v > 0)


def source_rows(feeds, start):
    (m, h), (n, k) = feeds
    a, b, out = range(start, start + 3)
    return ((m, h, a), (n, k, b), (m, a, out), (a, out, b))


def projection(rows, axes):
    with Cadical195(bootstrap_with=naes(rows)) as solver:
        return {word for word in product(BITS, repeat=len(axes))
                if solve(solver, tuple(zip(axes, word, strict=True))) is not None}


class Snapshot:
    def __init__(self, raw):
        self.raw = raw
        self.labels = tuple(raw["physical_name_for_original_index"])
        self.mask = sum(1 << name for name in self.labels)
        self.roster = tuple(self.physical(knot) for knot in raw["roster"])
        assert set(self.labels) == {v for knot in self.roster for v in knot}
        compact = lambda value: json.dumps(value, separators=(",", ":")).encode()
        assert sha256(compact(raw["roster"])).hexdigest() == raw["roster_sha256"]
        assert sha256(compact(self.roster)).hexdigest() == raw["physical_roster_sha256"]
        self.new = max(81, max(self.labels) + 1)
        self.donors = defaultdict(set)
        for index, knot in enumerate(self.roster):
            for pair in combinations(knot, 2):
                self.donors[pair].add(index)
        self.guards = tuple(self.new + 1 + i for i in range(len(self.roster)))
        cnf = [(-guard, *clause) for guard, knot in zip(self.guards, self.roster, strict=True)
               for clause in naes((knot,))]
        self.solver = Cadical195(bootstrap_with=cnf)
        self.witness = lru_cache(maxsize=65536)(self.original_witness)
        self.permits = lru_cache(maxsize=131072)(self.original_permits)
        self.leaf_table = lru_cache(maxsize=8192)(self.first_table)

    def close(self):
        self.solver.delete()

    def physical(self, compact):
        return tuple(self.labels[n] for n in compact)

    def pins(self, compact):
        return tuple(sorted((self.labels[n], bit) for n, bit in compact))

    def original_witness(self, pins, cut=None, violate=False):
        signed = ((0, 1) if violate else (None,))
        active = self.guards if cut is None else tuple(-g if i == cut else g for i, g in enumerate(self.guards))
        for sign in signed:
            givens = pins if sign is None or pins is None else merged(pins, ((n, sign) for n in self.roster[cut]))
            model = solve(self.solver, givens, active)
            if model is not None:
                original = model & self.mask
                violated = [i for i, knot in enumerate(self.roster) if not satisfied(knot, original)]
                assert set(violated) <= {cut} and (not violate or violated == [cut])
                return original
        return None

    def physical_state(self, compact):
        state = int(compact, 16)
        return sum((state >> i & 1) << n for i, n in enumerate(self.labels))

    def holds(self, pair, cut=None):
        return bool(self.donors.get(tuple(sorted(pair)), set()) - {cut})

    def original_permits(self, pins, cut=None):
        return pins is not None and self.solver.solve(assumptions=[
            *(-g if i == cut else g for i, g in enumerate(self.guards)), *literals(pins)
        ])

    def necessary_cuts(self, pins):
        if self.solver.solve(assumptions=[*self.guards, *literals(pins)]):
            return None
        core = set(self.solver.get_core())
        return tuple(i for i, guard in enumerate(self.guards) if guard in core)

    def first_table(self, public, feeds):
        axes = (*public, *(m for m, _ in feeds), self.new + 2)
        tape = source_rows(feeds, self.new)
        before = projection(self.roster + tape[:-1], axes)
        after = projection(self.roster + tape, axes)
        return len(before), tuple(sorted(before - after)), tuple(
            len({word[:i] + word[i+1:] for word in after}) for i in range(5)
        )


def leaf(public, word, feeds):
    return (tuple(public), tuple(word), tuple(tuple(k) for k in feeds))


def leaf_pins(source):
    public, word, feeds = source
    return merged(zip(public, word, strict=True), ((m, 1) for m, _ in feeds))


def leaf_is_proper(snapshot, source):
    public, word, feeds = source
    lost = (*word, 1, 1, 0)
    excluded = tuple(sorted((lost, tuple(1 - bit for bit in lost))))
    return snapshot.leaf_table(public, feeds) == (32, excluded, (16,) * 5)


def make_parent(sources, cuts, kind="C", dropped=None):
    full = merged(*(leaf_pins(source) for source in sources))
    retained = tuple((n, b) for n, b in full if n != dropped)
    return {"sources": sources, "cuts": cuts, "kind": kind, "dropped": dropped,
            "full": full, "pins": retained, "public": frozenset(v for source in sources for v in source[0])}


def all_feeds(parent):
    return tuple(feed for source in parent["sources"] for feed in source[2])


def both_signed(snapshot, pins, parents):
    result = []
    for sign in BITS:
        fixed = complement(pins, sign)
        intact = snapshot.witness(fixed)
        if intact is None:
            return None
        witnesses = []
        for parent in parents:
            feeds = all_feeds(parent)
            for slot, cut in enumerate(parent["cuts"]):
                actual = fixed
                if parent["kind"] == "C":
                    actual = merged(fixed, ((feeds[slot][1], sign), (feeds[slot ^ 1][1], 1 ^ sign)))
                model = snapshot.witness(actual, cut, True)
                if model is None:
                    return None
                witnesses.append({"lower_index": cut, "raw_knot": snapshot.roster[cut], "raw_state_hex": hex(model)})
        result.append({"signed_pins": fixed, "raw_intact_hex": hex(intact), "individual_repairs": witnesses})
    return result


def direct_sources(snapshot, public_window):
    rows = []
    neighbours = defaultdict(set)
    for a, b in snapshot.donors:
        neighbours[a].add(b)
        neighbours[b].add(a)
    for public in public_window:
        feeds = []
        for cut in sorted(snapshot.donors[public]):
            h = next(v for v in snapshot.roster[cut] if v not in public)
            feeds.extend(((m, h), cut) for m in sorted(neighbours[h] - set(public)))
        for ((m, h), left), ((n, k), right) in combinations(feeds, 2):
            if len({m, h, n, k}) != 4:
                continue
            source = leaf(public, (0, 0), ((m, h), (n, k)))
            if not leaf_is_proper(snapshot, source):
                continue
            fixed = leaf_pins(source)
            cuts = (left, right)
            repairs = (merged(fixed, ((h, 0), (k, 1))), merged(fixed, ((h, 1), (k, 0))))
            if all(snapshot.witness(pins, cut, True) is not None for pins, cut in zip(repairs, cuts, strict=True)):
                rows.append((source, cuts))
    return rows


def four_cause_parents(snapshot, rows):
    by_public = defaultdict(list)
    for i, (source, _) in enumerate(rows):
        for name in source[0]:
            by_public[name].append(i)
    parents = []
    for group in by_public.values():
        for i, j in combinations(group, 2):
            a, left = rows[i]
            b, right = rows[j]
            public = set(a[0]) | set(b[0])
            if len(public) != 3 or len(set(left + right)) != 4:
                continue
            roles = a[2] + b[2]
            measured = {m for m, _ in roles}
            if len(measured) not in (3, 4) or measured & public or {h for _, h in roles} & (public | measured):
                continue
            if merged(leaf_pins(a), leaf_pins(b)) is None:
                continue
            parent = make_parent((a, b), left + right)
            if not all(snapshot.holds(pair, cut) for pair, cut in product(roles, parent["cuts"])):
                continue
            if both_signed(snapshot, parent["pins"], (parent,)) is not None:
                parents.append(parent)
    return parents


def direct_pair(snapshot, parents, maximum=20000):
    by_public = defaultdict(list)
    tested = 0
    for i, parent in enumerate(parents):
        for name in sorted(parent["public"]):
            by_public[name].append(i)
    for name, group in sorted(by_public.items()):
        for i, j in combinations(group, 2):
            left, right = parents[i], parents[j]
            if set(dict(left["pins"])) & set(dict(right["pins"])) != {name}:
                continue
            if len(set(left["cuts"] + right["cuts"])) != 8:
                continue
            if tested >= maximum:
                return tested, False, None
            tested += 1
            witness = both_signed(snapshot, merged(left["pins"], right["pins"]), (left, right))
            if witness is not None:
                return tested, False, {"parents": [describe(left), describe(right)], "signs": witness}
    return tested, True, None


def unrestricted_sources(snapshot, public_window):
    """Find all potential single deletions by the solver's assumption proof core."""
    counts, rows = Counter(), []
    for public in public_window:
        feeders = [p for a, b in sorted(snapshot.donors) if {a, b}.isdisjoint(public) for p in ((a, b), (b, a))]
        for word in product(BITS, repeat=2):
            public_pins = tuple(zip(public, word, strict=True))
            forced = {}
            for m, h in feeders:
                oppose = merged(public_pins, ((m, 1), (h, 0)))
                core = snapshot.necessary_cuts(oppose)
                if core is None or not snapshot.permits(merged(public_pins, ((m, 1), (h, 1)))):
                    continue
                choices = tuple(cut for cut in core if snapshot.holds((m, h), cut) and snapshot.permits(oppose, cut))
                if choices:
                    forced[m, h] = choices
            for one, two in combinations(forced, 2):
                if set(one) & set(two):
                    continue
                feeds = one, two
                source = leaf(public, word, feeds)
                fixed = leaf_pins(source)
                if not snapshot.permits(fixed):
                    continue
                counts["two_forced_feeders"] += 1
                # Existentially eliminate the three fresh names in the literal four-write source.
                axes = (*public, one[0], two[0])
                table = []
                for bits in product(BITS, repeat=4):
                    assignment = tuple(sorted(zip(axes, bits, strict=True)))
                    settings = dict(assignment)
                    if snapshot.permits(assignment):
                        for bit in BITS:
                            if bit in (settings[one[0]], settings[two[0]]) or any(
                                    snapshot.permits(merged(assignment, ((f[1], bit),))) for f in feeds):
                                table.append((*bits, bit))
                if len(table) >= 32 or any(len({w[:i] + w[i+1:] for w in table}) != 16 for i in range(5)):
                    continue
                counts["proper_source_reading"] += 1
                each = []
                for (m, h), (n, k) in (feeds, feeds[::-1]):
                    want = merged(fixed, ((h, 0), (k, 1)))
                    bypass = merged(public_pins, ((n, 1), (k, 0)))
                    each.append([c for c in forced[m, h] if snapshot.holds((n, k), c)
                                 and not snapshot.permits(bypass, c) and snapshot.permits(want, c)])
                distinct = [(i, j) for i, j in product(*each) if i != j]
                if distinct:
                    counts["two_crossed_lower_cuts"] += 1
                    counts["source_cut_assignments"] += len(distinct)
                    rows.extend((source, cuts) for cuts in distinct)
    return counts, rows


def opposite_example(snapshot, parents):
    signed = defaultdict(list)
    for parent in parents:
        for name in sorted(parent["public"]):
            signed[name, dict(parent["pins"])[name]].append(parent)
    for (name, bit), lefts in sorted(signed.items()):
        if bit != 0:
            continue
        for left, right in product(lefts, signed.get((name, 1), ())):
            if set(dict(left["pins"])) & set(dict(right["pins"])) != {name}:
                continue
            if len(set(left["cuts"] + right["cuts"])) != 8:
                continue
            common = merged(left["pins"], complement(right["pins"], 1))
            if snapshot.witness(common) is None:
                continue
            return check_opposite_tape(snapshot, common, left, right)
    return None


def compare_families(snapshot, parents, maximum):
    variants = [variant for p in parents for variant in (p, *(make_parent(p["sources"], p["cuts"], "A", m)
                for m in sorted({m for m, _ in all_feeds(p)})))]
    sign_index, name_index, cut_index = defaultdict(int), defaultdict(int), defaultdict(int)
    for i, variant in enumerate(variants):
        for name, bit in variant["pins"]:
            name_index[name] |= 1 << i
            if name in variant["public"]:
                sign_index[name, bit] |= 1 << i
        for cut in variant["cuts"]:
            cut_index[cut] |= 1 << i
    counts = Counter()
    checked, hits, first_hit = 0, 0, None
    opposite_checked, opposite_compatible, opposite_witness = 0, 0, None
    for i, left in enumerate(variants):
        forbidden_cut = 0
        for cut in left["cuts"]:
            forbidden_cut |= cut_index[cut]
        for name, bit in left["pins"]:
            if name not in left["public"]:
                continue
            extra_shared = 0
            for other, _ in left["pins"]:
                if other != name:
                    extra_shared |= name_index[other]
            for sign in BITS:
                eligible = sign_index[name, bit ^ sign] & (-1 << (i + 1))
                sole_shared = eligible & ~extra_shared
                eight = sole_shared & ~forbidden_cut
                counts[sign, "public"] += eligible.bit_count()
                counts[sign, "sole_shared"] += sole_shared.bit_count()
                counts[sign, "raw_eight"] += eight.bit_count()
                if sign:
                    while eight and opposite_checked < maximum:
                        next_bit = eight & -eight
                        eight -= next_bit
                        right = variants[next_bit.bit_length() - 1]
                        fixed = merged(left["pins"], complement(right["pins"], 1))
                        opposite_checked += 1
                        if not snapshot.permits(fixed):
                            continue
                        opposite_compatible += 1
                        if opposite_witness is None:
                            # The literal direct top is then mixed regardless of its third operand.
                            original = snapshot.witness(fixed)
                            other_sign = original ^ snapshot.mask
                            assert all(satisfied(law, other_sign) for law in snapshot.roster)
                            assert all(other_sign >> v & 1 == b for v, b in complement(fixed, 1))
                            opposite_witness = {"parents": [describe(left), describe(right)], "raw_signed_pins": fixed,
                                                "raw_intact_hex": [hex(original), hex(other_sign)],
                                                "parent_outputs_if_forced": [[0, 1], [1, 0]]}
                    continue
                if checked >= maximum:
                    continue
                while eight and checked < maximum:
                    next_bit = eight & -eight
                    eight -= next_bit
                    right = variants[next_bit.bit_length() - 1]
                    fixed = merged(left["pins"], right["pins"])
                    checked += 1
                    if not snapshot.permits(fixed):
                        counts[0, "intact_refused"] += 1
                        continue
                    if not original_repairs_possible(snapshot, fixed, (left, right)):
                        counts[0, "cuts_refused"] += 1
                        continue
                    hits += 1
                    if first_hit is None:
                        signs = both_signed(snapshot, fixed, (left, right))
                        assert signs is not None
                        first_hit = {"parents": [describe(left), describe(right)], "signs": signs}
    return {"raw": [{k: v for (sign, k), v in counts.items() if sign == i} for i in BITS],
            "signed_checks": checked, "signed_unopened": counts[0, "raw_eight"] - checked,
            "signed_passes": hits, "first_signed_pass": first_hit,
            "opposite_original_checks": opposite_checked,
            "opposite_original_unopened": counts[1, "raw_eight"] - opposite_checked,
            "opposite_original_compatible": opposite_compatible, "opposite_original_witness": opposite_witness}


def original_repairs_possible(snapshot, fixed, parents):
    for parent in parents:
        feeds = all_feeds(parent)
        for slot, cut in enumerate(parent["cuts"]):
            condition = fixed if parent["kind"] == "A" else merged(
                fixed, ((feeds[slot][1], 0), (feeds[slot ^ 1][1], 1))
            )
            if condition is None or not any(snapshot.permits(merged(condition, ((n, bit) for n in snapshot.roster[cut])), cut)
                                             for bit in BITS):
                return False
    return True


def c_tape(parent, fresh):
    a = source_rows(parent["sources"][0][2], fresh)
    b = source_rows(parent["sources"][1][2], fresh + 3)
    inner, old_output, other_output, grown = fresh, fresh + 2, fresh + 5, fresh + 6
    return (*a, *b, (inner, old_output, grown), (old_output, grown, other_output))


def check_opposite_tape(snapshot, common, left, right):
    first, second = snapshot.new, snapshot.new + 7
    tail = (first + 6, first + 2, snapshot.new + 14)
    top = (first + 6, tail[2], second + 6)
    prefix = snapshot.roster + c_tape(left, first) + c_tape(right, second) + (tail,)
    checks = []
    for sign in BITS:
        fixed = complement(common, sign)
        original = snapshot.witness(fixed)
        original_pins = tuple((v, original >> v & 1) for v in snapshot.labels)
        for rows in (prefix, (*prefix, top)):
            with Cadical195(bootstrap_with=naes(rows)) as board:
                table = [bits for bits in product(BITS, repeat=3) if solve(board, merged(
                    original_pins, zip((first + 6, second + 6, tail[2]), bits, strict=True)
                )) is not None]
                assert table == [(sign, 1 ^ sign, 0), (sign, 1 ^ sign, 1)]
        checks.append({"raw_complete_original_hex": hex(original), "signed_pins": fixed, "before_and_after_bits": table})
    return {"parents": [describe(left), describe(right)], "both_signs": checks,
            "new_raw_labels": list(range(snapshot.new, snapshot.new + 15)), "top_names": top}


def describe(parent):
    return {k: v for k, v in parent.items() if k != "public"} | {"public": sorted(parent["public"])}


def from_producer(snapshot, row):
    sources = tuple(leaf(snapshot.physical(old["public"]), map(int, old["word"]),
                         (snapshot.physical((f["measured"], f["hidden"])) for f in old["feeds"]))
                    for old in row["first_joins"])
    cuts = tuple(f["lower_index"] for old in row["first_joins"] for f in old["feeds"])
    dropped = row["replaced_original"]
    parent = make_parent(sources, cuts, row["family"], None if dropped is None else snapshot.labels[dropped])
    assert parent["full"] == snapshot.pins(row["old_original_pins"])
    assert parent["pins"] == snapshot.pins(row["original_pins"])
    assert len(set(cuts)) == 4
    for public, word, feeds in sources:
        total, lost, proper = snapshot.leaf_table(public, feeds)
        assert total == 32 and proper == (16,) * 5
        missing = (*word, 1, 1, 0)
        assert missing in lost and tuple(1-bit for bit in missing) in lost
    feeds = all_feeds(parent)
    assert all(snapshot.holds(feed, cut) for feed, cut in product(feeds, cuts))
    for sign, (slot, cut) in product(BITS, enumerate(cuts)):
        public, word, source_feeds = sources[slot // 2]
        own, other = source_feeds[slot % 2], source_feeds[1 - slot % 2]
        fixed = complement(leaf_pins(sources[slot // 2]), sign)
        assert snapshot.witness(merged(fixed, ((own[1], sign),))) is None
        bypass = merged(complement(tuple(zip(public, word, strict=True)), sign),
                        ((other[0], 1 ^ sign), (other[1], sign)))
        assert snapshot.witness(bypass, cut, False) is None
        assert snapshot.witness(merged(fixed, ((own[1], sign), (other[1], 1 ^ sign))), cut, True) is not None
    assert both_signed(snapshot, parent["full"], (parent | {"kind": "C"},)) is not None
    return parent


def validate_receipt(snapshot, candidate):
    parents = tuple(from_producer(snapshot, entry) for entry in candidate["parents"])
    left, right = parents
    common = merged(left["pins"], right["pins"])
    assert common == snapshot.pins(candidate["signed_original_pins"])
    share, bit = candidate["shared_public"]
    assert set(dict(left["pins"])) & set(dict(right["pins"])) == {snapshot.labels[share]}
    assert dict(common)[snapshot.labels[share]] == bit and len(set(left["cuts"] + right["cuts"])) == 8
    signed = both_signed(snapshot, common, parents)
    assert signed is not None
    exact = (candidate["complete_originals_hex"], *(row["states_hex"] for row in candidate["cut_originals_hex"]))
    for sign in BITS:
        fixed = complement(common, sign)
        for k, (a, b) in enumerate(exact):
            assert int(a, 16) ^ int(b, 16) == (1 << len(snapshot.labels)) - 1
            raw = snapshot.physical_state((a, b)[sign])
            assert all(raw >> n & 1 == value for n, value in fixed)
            bad = [i for i, law in enumerate(snapshot.roster) if not satisfied(law, raw)]
            if k == 0:
                assert not bad
                continue
            assert bad == [candidate["cut_originals_hex"][k-1]["lower_index"]]
            parent, slot = (left, k-1) if k <= 4 else (right, k-5)
            feeds = all_feeds(parent)
            assert bad == [parent["cuts"][slot]]
            if parent["kind"] == "C":
                assert state_word(raw, (feeds[slot][1], feeds[slot ^ 1][1])) == (sign, 1 ^ sign)
    assert merged(left["pins"], complement(right["pins"], 1)) is None
    return {"case_id": candidate["case_id"], "parents": [describe(p) for p in parents], "signs": signed}


def validate_miss(snapshot, candidate):
    parents = tuple(from_producer(snapshot, entry) for entry in candidate["parents"])
    left, right = parents
    common = merged(left["pins"], right["pins"])
    share, bit = candidate["shared_public"]
    assert set(dict(left["pins"])) & set(dict(right["pins"])) == {snapshot.labels[share]}
    assert dict(common)[snapshot.labels[share]] == bit
    assert tuple(candidate["lower_indices"]) == left["cuts"] + right["cuts"]
    assert len(set(candidate["lower_indices"])) == 8
    assert (snapshot.physical_state(candidate["complete_originals_hex"][0]) ^ snapshot.mask
            == snapshot.physical_state(candidate["complete_originals_hex"][1]))
    signs = []
    for sign, original in enumerate(candidate["complete_originals_hex"]):
        original = snapshot.physical_state(original)
        fixed = complement(common, sign)
        assert all(original >> n & 1 == b for n, b in fixed)
        assert all(satisfied(law, original) for law in snapshot.roster)
        failed = []
        for parent in parents:
            feeds = all_feeds(parent)
            for slot, cut in enumerate(parent["cuts"]):
                pins = fixed if parent["kind"] == "A" else merged(
                    fixed, ((feeds[slot][1], sign), (feeds[slot ^ 1][1], 1 ^ sign))
                )
                if snapshot.witness(pins, cut, True) is None:
                    failed.append({"lower_index": cut, "raw_knot": snapshot.roster[cut]})
        assert [r["lower_index"] for r in failed] == candidate["failed_cuts"]
        signs.append({"raw_intact_hex": hex(original), "signed_pins": fixed, "failed_physical_cuts": failed})
    return {"rank": candidate["rank"], "parents": [describe(p) for p in parents], "signs": signs}


def compare_counts(independent, producer):
    for key, value in independent["counts"].items():
        assert value == producer["first_join_counts"].get(key, 0), key
    assert independent["four_cause_parents"] == producer["parent_counts"].get("four_cause_parent_rows", 0)
    checks = independent["family_comparison"]
    counted = producer["counts"]
    keys = {"public": "public_group_comparisons", "sole_shared": "sole_shared_measured_public", "raw_eight": "raw_eight_distinct"}
    for prefix, raw in zip(("", "opposite_relative_"), checks["raw"], strict=True):
        for given, archive in keys.items():
            assert raw.get(given, 0) == counted.get(prefix + archive, 0), prefix + archive
    if not checks["signed_unopened"] and not counted["signed_unopened"]:
        assert checks["signed_passes"] == counted.get("signed_cuts_pass", 0)
        assert checks["raw"][0].get("intact_refused", 0) == counted.get("signed_intact_refused", 0)
        assert checks["raw"][0].get("cuts_refused", 0) == counted.get("signed_cuts_refused", 0)


def run(args):
    receipt_paths = args.receipt or []
    documents = [(p, json.load(gzip.open(p, "rt"))) for p in receipt_paths]
    result = []
    for path in sorted(ARTIFACTS.glob("growth-*.json")):
        growth_bytes = path.read_bytes()
        growth = json.loads(growth_bytes)
        if args.stream is not None and growth["stream"] != args.stream:
            continue
        for row in growth["snapshots"]:
            if args.width is not None and row["original_n"] != args.width:
                continue
            snapshot = Snapshot(row)
            try:
                found = {"archive": str(path.relative_to(ROOT)), "archive_sha256": sha256(growth_bytes).hexdigest(),
                         "stream": growth["stream"], "width": row["original_n"], "birth_count": row["birth_count"],
                         "raw_names": snapshot.labels, "roster_sha256": row["roster_sha256"],
                         "physical_roster_sha256": row["physical_roster_sha256"],
                         "held_pair_count": len(snapshot.donors), "producer_checks": []}
                public = sorted(snapshot.donors)
                if row["target_sizes"] == ["thinned"] and len(public) >= 32:
                    public = [public[(2*j+1)*len(public)//64] for j in range(32)]
                found["registered_public_pair_window"] = len(public)
                if args.direct:
                    sources = direct_sources(snapshot, public)
                    parents = four_cause_parents(snapshot, sources)
                    tested, complete, example = direct_pair(snapshot, parents)
                    found["direct_D_only"] = {"leaves": len(sources), "four_cause_parents": len(parents),
                                              "signed_CC_checks": tested, "exhausted": complete, "example": example}
                if args.opposite:
                    counts, sources = unrestricted_sources(snapshot, public)
                    parents = four_cause_parents(snapshot, sources)
                    found["unrestricted_source_and_opposite_C_C"] = {"counts": counts, "four_cause_parents": len(parents),
                                                                      "example": opposite_example(snapshot, parents),
                                                                      "family_comparison": compare_families(snapshot, parents, args.signed_cap)}
                for p, document in documents:
                    if document["base_sha256"] == row["roster_sha256"]:
                        assert document["base"] == row["roster"]
                        checks = [validate_receipt(snapshot, candidate) for candidate in document["passing_candidates"][:args.limit]]
                        misses = [validate_miss(snapshot, candidate) for candidate in document["signed_near_misses"]]
                        assert document["raw_inventory"]["distinct_held_original_pairs_H"] == len(snapshot.donors)
                        if args.opposite:
                            compare_counts(found["unrestricted_source_and_opposite_C_C"], document)
                        found["producer_checks"].append({"path": str(p), "sha256": sha256(p.read_bytes()).hexdigest(),
                                                         "cases": checks, "sampled_misses": misses})
                result.append(found)
                print(growth["stream"], row["original_n"], len(snapshot.donors), flush=True)
            finally:
                snapshot.close()
    return result


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--stream", type=int)
    parser.add_argument("--width", type=int)
    parser.add_argument("--direct", action="store_true")
    parser.add_argument("--opposite", action="store_true")
    parser.add_argument("--signed-cap", type=int, default=100000)
    parser.add_argument("--receipt", type=Path, action="append")
    parser.add_argument("--limit", type=int, default=3)
    parser.add_argument("--output", type=Path, default=HERE / "lower_supply.json")
    options = parser.parse_args()
    options.output.write_text(json.dumps(run(options), indent=2) + "\n")
