"""Independent exact check of the fixed prices using explicit pair rosters."""

import argparse
import json
from collections import Counter
from fractions import Fraction as F
from functools import cache
from itertools import combinations, combinations_with_replacement
from pathlib import Path

from loss_price import DoubleBudget


ORDER = ("A0", "A5", "A4", "A3", "B")


@cache
def roster_pairs(c, groups):
    label = tuple(i for i, (n, _) in enumerate(groups) for _ in range(n))
    assert len(label) <= c
    full = label + (-1,) * (c - len(label))
    return tuple(Counter(combinations(full, 2)).items())


def weighted_fourths(weights):
    def made_one(groups, x, y, outside):
        if x == y:
            # A same-issue double spoils its nomination. It makes no fourth.
            return 0, 0, tuple(raw for i, raw in enumerate(groups) if i != x)
        chosen = frozenset(v for v in (x, y) if v >= 0)
        rewards = []
        for holder, other in ((x, y), (y, x)):
            if holder < 0 or groups[holder] != (3, True):
                continue
            next_size = (groups[other][0] - 1) if other >= 0 else (3 if outside >= 4 else 0)
            rewards.append(weights.get(next_size, weights[0]))
        out = [(6, False)]
        lost = 0
        for i, (size, mark) in enumerate(groups):
            if i in chosen:
                size -= 1
            if size == 2:
                lost += 2
            else:
                out.append((size, mark))
        return max(rewards, default=0), lost, tuple(sorted(out))

    @cache
    def best(remaining, whole, cap, groups):
        if not remaining or not any(active for _, active in groups):
            return F(0)
        start = sum(n for n, _ in groups)
        return max((price(remaining, whole, c, groups) for c in range(start + start % 2, cap + 1, 2)),
                   default=F(0))

    @cache
    def price(remaining, whole, c, groups):
        if not remaining or not any(active for _, active in groups):
            return F(0)
        outside = c - sum(n for n, _ in groups)
        answer = F(whole - c, whole) * price(remaining-1, whole+4, c, groups)
        counted = 0
        for (x, y), multiplicity in roster_pairs(c, groups):
            reward, departed, revised = made_one(groups, x, y, outside)
            continuation = best(remaining-1, whole+4, c+4-departed, revised)
            answer += F(2 * multiplicity, whole * (c-1)) * (reward + continuation)
            counted += multiplicity
        assert 2 * counted == c * (c-1)
        return answer

    return price


def audit(end, weights, scale):
    def update(role, fourth, doubled, spare, where):
        nonlocal maxima, cases
        total = fourth + doubled*scale - spare*scale
        row = (total, where, doubled*scale, fourth, spare)
        if role not in maxima or row[0] > maxima[role][0]:
            maxima[role] = row
        cases += 1

    role_of_size = {3: "A3", 4: "A4", 5: "A5", 0: "A0"}
    all_weights = {role_of_size[r]: weights[r] for r in role_of_size} | {"B": scale}
    maxima, cases = {}, 0
    for source in range(6, end+1, 2):
        v = source+4
        doubles = DoubleBudget(v, 2, "walk")
        price = weighted_fourths(weights)
        for c in range(6, v, 2):
            residual = v-c
            for n in (0, 1, 2):
                for marked in combinations_with_replacement((3, 4, 5), n):
                    if sum(marked) + 6 > c:
                        continue
                    sizes = tuple((r, True) for r in marked) + ((6, False),)
                    fourth = price(3, v, c, sizes)
                    d = doubles.initial(c, (*marked, 6))
                    where = (source, c, marked)
                    if n < 2:
                        role = role_of_size[marked[0] if marked else 0]
                        update(role, fourth, d + doubles.first[2] + doubles.rest[residual-2],
                               int(n == 1 and residual > 2), where)
                        update("B", fourth, d + doubles.rest[residual], 0, where)
                    else:
                        update("B", fourth, d + doubles.first[residual], 0, where)
                        if residual >= 4:
                            update("B", fourth, d + doubles.rest[residual], 1, where)
        price.cache_clear()
        roster_pairs.cache_clear()
    finite = dict(maxima)
    first_large = end + 2
    d = F(10, first_large + 8) + F(20, first_large + 12)
    a = sum(F(6, first_large + 4*j) for j in range(1, 4))
    for role, m in zip(ORDER, (0, 1, 1, 1, 2), strict=True):
        update(role, a * weights[3] * m, d, 0, (first_large, "tail"))
    return {"end": end, "finite_rows": cases-5, "finite": finite, "with_tail": maxima,
            "strict": all(maxima[role][0] < all_weights[role] for role in ORDER)}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pilot", action="store_true")
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    checked = Path(__file__).resolve().parents[1] / "earnings" / "all.json"
    original = json.loads(checked.read_text())
    try_all = next(f for f in original["results"] if f["gate"] == 2)
    weights = dict(zip((0, 5, 4, 3), try_all["weights"][:4], strict=True))
    out = audit(22 if args.pilot else try_all["end"], weights, original["scale"])
    if not args.pilot:
        assert out["strict"] and out["finite_rows"] == try_all["n"]
        for role, row in zip(ORDER, try_all["maximum"], strict=True):
            assert out["with_tail"][role][0] <= row[0], (role, out["with_tail"][role], row)
    output = {"scale": original["scale"], "weights": weights, **out}
    args.output.write_text(json.dumps(output, default=str, indent=2) + "\n")


if __name__ == "__main__":
    main()
