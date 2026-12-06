"""Exact one-name readings of an already paid old-name close."""

from collections import Counter
from itertools import combinations, permutations, product

from pysat.solvers import Cadical195


FLIP = str.maketrans("01", "10")


def cnf(stage):
    return [[sense * (name + 1) for name in row] for row in stage for sense in (1, -1)]


def laws(offers):
    return tuple(tuple(sorted((*payer, third))) for payer, third, _ in offers)


def pins(axes, word):
    return tuple((2 * int(bit) - 1) * (name + 1) for name, bit in zip(axes, word, strict=True))


def word_from(half, length):
    return "".join(str(half >> i & 1) for i in range(length - 1)) + "0"


def pair_expansion(words):
    return tuple(sorted(set(words).union(word.translate(FLIP) for word in words)))


def complement_reps(words):
    return tuple(sorted(word for word in words if word[-1] == "0"))


def projection(post, axes, *, reject_proper=True):
    """Scan the h=0 sector in Gray order; a second absent neighbor refutes K2."""
    assumed = [-(name + 1) for name in axes]
    absent = set()
    mask = (1 << (len(axes) - 1)) - 1
    for i in range(mask + 1):
        if i:
            j = (i & -i).bit_length() - 1
            assumed[j] = -assumed[j]
        if post.solve(assumptions=assumed):
            continue
        gray = i ^ (i >> 1)
        if reject_proper:
            for j in range(len(axes)):
                other = gray ^ (1 << j) if j < len(axes) - 1 else gray ^ mask
                if other in absent:
                    a = word_from(gray, len(axes))
                    b = word_from(other, len(axes))
                    if j == len(axes) - 1:
                        b = b.translate(FLIP)
                    return {"queries": i + 1, "proper_refusal": {
                        "kind": "two_missing_words_on_one_forgotten_name", "forgotten": axes[j],
                        "missing_words": sorted((a, b)),
                    }}
        absent.add(gray)
    return {"queries": mask + 1, "after_missing": pair_expansion(
        [word_from(bits, len(axes)) for bits in absent]
    )}


def before_absence(pre, axes, after):
    """Monotone top close implies every present after word already existed."""
    return pair_expansion([word for word in complement_reps(after) if not pre.solve(assumptions=pins(axes, word))])


def shape_for_comparison(words):
    """Complements and independent sign relabeling suffice for at most two pairs."""
    if not words:
        return ("full", 0)
    reps = complement_reps(words)
    if len(reps) == 1:
        return ("one_pair", 1)
    if len(reps) == 2:
        a, b = reps
        separation = sum(x != y for x, y in zip(a, b, strict=True))
        return ("two_pairs", min(separation, len(a) - separation))
    return ("more_than_two_pairs", len(reps))


def global_signature(words):
    reps = complement_reps(words)
    if not reps or len(reps) > 2:
        return (len(reps),)
    choices = []
    for order in permutations(reps):
        for flips in product((False, True), repeat=len(order)):
            oriented = tuple(w.translate(FLIP) if flip else w for w, flip in zip(order, flips, strict=True))
            counts = Counter("".join(bits) for bits in zip(*oriented, strict=True))
            choices.append(tuple(counts["".join(bits)] for bits in product("01", repeat=len(order))))
    return min(choices)


def certified_missing_pair(axes, names, word, kind):
    remaining = next(name for name in axes if name not in names)
    fixed = dict(zip(names, word, strict=True))
    pair = tuple("".join(fixed.get(name, str(b) if name == remaining else "0") for name in axes) for b in (0, 1))
    return {"kind": kind, "forgotten": remaining, "missing_words": pair, "retained_names": names,
            "retained_word": word}


class History:
    def __init__(self, domain, replay):
        self.n = domain["n"]
        self.base = tuple(map(tuple, domain["base"]))
        self.winner = replay["results"][0]["top"]["winner"]
        self.proposal = self.winner["proposal"]
        self.actual = laws(self.proposal["tape"])
        self.first = tuple(self.proposal["axes"])
        self.newest = self.proposal["third"]
        assert self.first[-1] == self.newest
        assert tuple(self.proposal["tape"][-2][1:]) == (self.newest, True)
        assert not any(self.newest in law for law in self.actual[:-2])
        self.first_table = self.winner["raw"]["table"]
        self.direct = tuple(self.proposal["parents"])
        self.before = self.base + self.actual[:-1]
        self.after = self.base + self.actual
        self.present = {name for row in self.before for name in row}
        self.alternate = sorted(self.present - set(self.first))
        self.cuts = self.winner["raw"]["interventions"]
        self.operative = {name for row in self.actual for name in row}
        self.operative.update(name for cut, _ in self.cuts.values() if cut is not None for name in self.base[cut])
        assert self.first_table["canonical_K1_K2_K3"] and self.first_table["newly_excluded_exactly_signed_pair"]
        assert all(name < self.n for name in self.first[:-1])
        assert self.n <= self.newest and self.newest in self.present

    def swaps(self):
        for dropped in self.first[:-1]:
            held = set(self.first[:-1]) - {dropped}
            for added in self.alternate:
                grade = ("older_grown" if added >= self.n else
                         "operative_original" if added in self.operative else "other_original")
                yield (dropped, added, grade, (*sorted(held | {added}), self.newest))

    def structural_refusal(self, axes, written):
        measured = set(axes)
        for old in self.direct:
            inherited = tuple(old["axes"])
            if set(inherited) < measured:
                return certified_missing_pair(axes, inherited, old["losses"][0], "retained_earlier_parent_reading")
        for triple in combinations(sorted(axes), 3):
            if triple in written:
                return certified_missing_pair(axes, triple, "000", "retained_written_knot")
        return None

    def original_alternative_provenance(self, added):
        if added in self.proposal["outputs"]:
            return "measured_parent_output"
        if added >= self.n:
            return "other_earlier_grown"
        if added in self.operative:
            return "operative_original"
        return "other_original"


def measure(history):
    first_missing = history.first_table["after_missing"]
    first_shape = shape_for_comparison(first_missing)
    first_global = global_signature(first_missing)
    written = set(history.after)
    counts, kinds = Counter(), Counter()
    rows, live = [], []
    with Cadical195(bootstrap_with=cnf(history.before)) as pre, Cadical195(bootstrap_with=cnf(history.after)) as post:
        for dropped, added, family, axes in history.swaps():
            row = {"dropped": dropped, "added": added, "family": family,
                   "added_role": history.original_alternative_provenance(added)}
            refusal = history.structural_refusal(axes, written)
            if refusal:
                rows.append(row | {"proper_refusal": refusal})
                kinds[(family, refusal["kind"])] += 1
                continue
            seen = projection(post, axes)
            counts[family] += seen["queries"]
            if "proper_refusal" in seen:
                rows.append(row | seen)
                kinds[(family, seen["proper_refusal"]["kind"])] += 1
                continue
            present_missing = seen["after_missing"]
            before_missing = before_absence(pre, axes, present_missing)
            new = tuple(sorted(set(present_missing) - set(before_missing)))
            shape = shape_for_comparison(present_missing)
            row |= seen | {"axes": axes, "before_missing": before_missing, "newly_missing": new,
                          "after_allowed": (1 << len(axes)) - len(present_missing),
                          "before_allowed": (1 << len(axes)) - len(before_missing),
                          "K1_K2_K3": bool(present_missing), "shape": shape,
                          "same_as_first_under_sign_and_renaming": shape == first_shape,
                          "same_as_first_under_global_sign_only": shape == first_shape and (
                              global_signature(present_missing) == first_global
                          ),
                          "wider_than_both_actual_parents": all(len(axes) > len(old["axes"]) for old in history.direct),
                          "new_complement_pairs": len(new) // 2}
            rows.append(row)
            kinds[(family, "full" if not present_missing else "proper_same_close" if new else "proper_old_only")] += 1
            if new:
                live.append(len(rows) - 1)
    return {
        "first_axes": history.first,
        "first_parent_axes": [old["axes"] for old in history.direct],
        "first_full_panel_can_appear": len(history.actual) - 1,
        "final_upper_birth": len(history.actual),
        "first_before_missing": history.first_table["before_missing"],
        "first_after_missing": first_missing,
        "swaps": rows,
        "same_close_new_loss": live,
        "queries_by_family": counts,
        "by_family_and_outcome": [(*names, count) for names, count in sorted(kinds.items())],
        "add_one_count": len(history.alternate),
        "add_one_certificate": "the first constrained reading is a proper projection after the close",
        "drop_one_count": len(history.first),
        "drop_one_certificate": "every proper projection of the first reading is full after the close was written",
    }
