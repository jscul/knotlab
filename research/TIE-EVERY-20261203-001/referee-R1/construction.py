"""Build the written stages from their ternary words. All distinction names start at zero."""

from itertools import product


def triple(slots, width):
    return tuple(group * width + slot for group, slot in enumerate(slots))


def combine(t, w, a, b):
    """Append the b-digit word of each member of w to its partner in t."""
    suffix = 3**b
    assert all(x // (3**a) == y // suffix == g for g, (x, y) in enumerate(zip(t, w)))
    return tuple(x * suffix + y % suffix for x, y in zip(t, w))


def p6():
    return sorted(triple((i, i, (i + shift) % 3), 3) for i in range(3) for shift in (0, 1))


def seven():
    words = ("001", "012", "021", "022", "110", "112", "222")
    return [triple(map(int, word), 3) for word in words]


def s2():
    result = []
    for i in range(3):
        same = triple((i, i, i), 3)
        following = triple((i, i, (i + 1) % 3), 3)
        joining = triple(((i - 1) % 3, i, i), 3)
        result.extend(combine(same, w, 1, 1) for w in p6() if w != triple((0, 0, 0), 3))
        result.extend(combine(following, w, 1, 1) for w in seven())
        for b, c in product((1, 2), repeat=2):
            result.append(combine(joining, triple((0, b, c), 3), 1, 1))
    return sorted(result)


def renamed_s2():
    rename = {0: 2, 2: 0, 9: 11, 11: 9}
    return sorted(tuple(rename.get(x, x) for x in t) for t in s2())


def layers(name, special):
    """Return the upper stage, the lower stage per upper knot, and their heights."""
    if name == "paper3":
        top, low, a, b = p6(), s2(), 1, 2
    elif name in ("sub3", "A"):
        top, low, a, b = s2(), p6(), 2, 1
    elif name in ("B4", "B4alt"):
        top, low, a, b = s2(), s2() if name == "B4" else renamed_s2(), 2, 2
    else:
        raise ValueError(name)
    if name == "A" and special not in range(len(top)):
        raise ValueError("Rule A requires the index of its special knot")
    return top, {t: seven() if name == "A" and i == special else low for i, t in enumerate(top)}, a, b


def build(name, special=None):
    top, lowers, a, b = layers(name, special)
    knots = sorted(combine(t, w, a, b) for t in top for w in lowers[t])
    crossings = {a: top}
    if a == 2:
        crossings[1] = p6()
    if b == 2:
        crossings[a + 1] = sorted(combine(t, w, a, 1) for t in top for w in p6())
    return knots, a + b, dict(sorted(crossings.items()))


def named_parts(name, special=None):
    top, lowers, a, b = layers(name, special)
    parts = {}

    def beneath(parents):
        return sorted(combine(t, w, a, b) for t in parents for w in lowers[t])

    if a == 2:
        prefix = "" if name == "A" else "beneath "
        for t in top:
            parts[f"{prefix}knot {list(t)}"] = beneath([t])
        for q in range(3):
            parts[f"{prefix}Q_{q}"] = beneath(t for t in top if (t[1] % 9) // 3 == q)
        for c in p6():
            parts[f"{prefix}copy {list(c)}"] = beneath(t for t in top if tuple(x // 3 for x in t) == c)
    if b == 2:
        for t in (top if a == 1 else top[:3]):
            place = f"under {list(t)}" if a == 1 else f"beneath {list(t)}"
            if a == 1:
                parts[f"copy of S2 {place}"] = beneath([t])
            for q in range(3):
                parts[f"Q_{q} of the copy {place}"] = [
                    combine(t, w, a, b) for w in lowers[t] if (w[1] % 9) // 3 == q
                ]
    return parts
