"""Short independent check using unordered pairs and every feasible host size."""

from functools import lru_cache
from itertools import combinations_with_replacement
from math import comb


UNIT = 10**10


def initial_value(horizon, any_live=False):
    @lru_cache(None)
    def price(step, level, original, rosters):
        if step == horizon:
            return UNIT if any_live or not original else 0
        total = 16 + 4 * step
        other_side = 5 + 4 * level
        unattached = max(0, -original)
        fixed = max(0, original) + sum(rosters)

        @lru_cache(None)
        def outcome(first, second):
            if first == "L":
                return UNIT if level == 2 else price(step + 1, level + 1, original, rosters)
            surviving = list(rosters)
            marked = original
            groups_hit = [payer for payer in (first, second) if isinstance(payer, int)]
            if first == second and (first == "C" or groups_hit):
                if first == "C":
                    marked = 2 - original
                else:
                    surviving.remove(rosters[first])
            else:
                if "C" in (first, second):
                    marked = -2 if original == 3 else original - 1
                marked += (first, second).count("loose")
                for group in groups_hit:
                    surviving.remove(rosters[group])
                surviving.extend(rosters[group] - 1 for group in groups_hit if rosters[group] > 3)
                if groups_hit or "C" in (first, second):
                    surviving.append(6)
            kept = tuple(sorted(surviving, reverse=True)[:2])
            return price(step + 1, level, marked, kept)

        baseline = outcome("other", "other")
        best = 0
        for inside in range(unattached + 1):
            outside = unattached - inside
            for h in range(2, total - other_side, 2):
                host = 1 + h + other_side
                if h < fixed + inside or total - host < outside:
                    continue
                counts = dict(enumerate(rosters))
                counts.update(C=max(0, original), loose=inside, other=h-fixed-inside)
                numerator = 2 * comb(other_side, 2) * outcome("L", "L")
                for i, j in combinations_with_replacement(counts, 2):
                    pairs = comb(counts[i], 2) if i == j else counts[i] * counts[j]
                    if pairs:
                        numerator += 2 * pairs * outcome(i, j)
                detached = (total - host) * baseline
                if outside:
                    single = outcome("loose", "other")
                    detached += 2 * outside * (single - baseline)
                    if outside >= 2:
                        double = outcome("loose", "loose")
                        detached += outside * max(0, double - 2 * single + baseline)
                numerator += (host - 1) * detached
                denominator = (3 * total - 10) * (host - 1)
                best = max(best, (3 * numerator + denominator - 1) // denominator)
        return min(UNIT, best)

    return price(0, 0, 6, (4,))


if __name__ == "__main__":
    before_eight = [initial_value(n) for n in range(8)]
    alive_at_eight = initial_value(8, any_live=True)
    print(before_eight, alive_at_eight)
    assert before_eight == [0, 0, 0, 115219917, 220435423, 310682621, 382677102, 439255725]
    assert alive_at_eight == 1487906996
