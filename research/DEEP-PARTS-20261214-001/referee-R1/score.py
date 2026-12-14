"""Score the archived observations and check a short history directly on missing words."""

from collections import Counter
from itertools import chain
from pathlib import Path
import json
from statistics import median


HERE = Path(__file__).resolve().parent
INPUT = HERE.parent / "results"


def seed_runs(seeds, weighting):
    return [
        json.loads((INPUT / f"deep_{weighting}_{seed}_10000.json").read_text())
        for seed in seeds
    ]


def pool(runs, birth):
    cuts = [run["checkpoints"][str(birth)] for run in runs]
    widths = Counter()
    for cut in cuts:
        widths.update({int(w): n for w, n in cut["joint_hist"].items()})
        assert sum(cut["joint_hist"].values()) == cut["joint_count"]
    count = widths.total()
    parts = sum(cut["parts"] for cut in cuts)
    bound_names = sum(w * n for w, n in widths.items())
    wide_names = sum(w * n for w, n in widths.items() if w > 10)
    return dict(
        conditions=count, parts=parts, per_part=count / parts,
        mean_width=bound_names / count if count else None,
        median_width=median(widths.elements()) if count else None,
        max_width=max(widths, default=0), widths=dict(sorted(widths.items())),
        over_ten=sum(n for w, n in widths.items() if w > 10),
        names_in_over_ten=wide_names,
        available_names=len(cuts) * (8 + 4 * birth),
        parts_with_largest_free=sum(cut["largest_joint_count"] == 0 for cut in cuts),
    )


def actual_products(words, n):
    """One representative of each nontrivial bipartition."""
    full = (1 << n) - 1
    for mask in range(1, full, 2):
        left = {w & mask for w in words}
        right = {w & (full ^ mask) for w in words}
        if len(left) * len(right) == len(words):
            yield mask


def one_history():
    # In the seed, H is mixed and even. Check every word after paying 1,2.
    seed = set(w for w in range(1, 255) if w.bit_count() % 2 == 0)
    for old in range(64):
        for fresh in range(64):
            p = fresh.bit_count() % 2
            inputs = (0, 3) if p else (1, 2)
            missing = fresh not in (0, 63) and all(((old << 2) | t) in seed for t in inputs)
            simple = old not in (0, 63) and fresh not in (0, 63) and (old.bit_count() + p) % 2 == 1
            assert missing == simple
    # Keep 9..14 untouched. Either parity is available there, so every
    # residual word below can satisfy the current part's total parity.
    # Remaining explicit input names occupy the low bits, then parity bits.
    relation = set(range(1, 63))
    explicit = 6
    example = []
    for groups in (1, 2, 3):
        explicit -= 2
        arity = explicit + groups
        remaining = set()
        for r in range(1 << (arity - 1)):
            for fresh_p, inputs in [(0, (1, 2)), (1, (0, 3))]:
                if all(((r << 2) | t) in relation for t in inputs):
                    remaining.add(r | (fresh_p << (arity - 1)))
        mask = (1 << explicit) - 1
        expected = set()
        for word in range(1 << arity):
            all_groups_odd = word >> explicit == (1 << groups) - 1
            rest_mixed = (word & mask) not in (0, mask)
            if not all_groups_odd or rest_mixed:
                expected.add(word)
        assert remaining == expected
        assert not list(actual_products(remaining, arity))
        example.append(dict(width=explicit + 6 * groups, variables=arity,
                            words=len(remaining), part_size=explicit + 6 * groups + 6))
        relation = remaining
    return example


def score():
    name_runs = seed_runs(range(301, 311), "name")
    pair_runs = seed_runs((401, 402), "pair")
    cuts = [250, 500, 1000, 2000, 3000, 5000, 7000, 10000]
    name = {c: pool(name_runs, c) for c in cuts}
    pair = {c: pool(pair_runs, c) for c in cuts}
    p3 = {}
    for run in name_runs:
        births = run["new_kind_births"]
        early = sum(b <= 5000 for b in births)
        late = len(births) - early
        assert run["kinds"] == len(births)
        p3[run["seed"]] = dict(kinds=len(births), top_five=run["top5_share"],
                               before_or_at=early, after=late,
                               passed=len(births) < 20 and run["top5_share"] >= .95 and late < early)
    mean_ratio = name[10000]["mean_width"] / name[2000]["mean_width"]
    p1 = abs(mean_ratio - 1) <= .15 and name[10000]["max_width"] <= 2 * name[2000]["max_width"]
    free = sum(x["parts_with_largest_free"] for x in name.values())
    ncp = sum(len(run["checkpoints"]) for run in name_runs)
    pair_rate = pair[10000]["conditions"] / (len(pair_runs) * 10000)
    name_rate = name[10000]["conditions"] / (len(name_runs) * 10000)
    for r in chain(name_runs, pair_runs):
        assert r["n"] == 10000 and r["stopped_at"] is None
    return dict(
        source="Archived checkpoint histograms, distinct from independent regrowth",
        uniform_name=name, uniform_pair=pair, P1=p1, P1_mean_ratio=mean_ratio,
        P2=name[10000]["conditions"] >= 3 * name[2000]["conditions"],
        P2_ratio=name[10000]["conditions"] / name[2000]["conditions"],
        P3=all(row["passed"] for row in p3.values()), P3_per_seed=p3,
        P4=free / ncp >= .8, P4_counts=[free, ncp],
        P5=pair_rate < name_rate, P5_rates=[pair_rate, name_rate],
        four_birth_history=one_history(),
    )


if __name__ == "__main__":
    print(json.dumps(score(), indent=2))
