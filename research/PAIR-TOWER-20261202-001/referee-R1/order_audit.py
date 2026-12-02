"""Exact finite checks on the recorded orders, variants, and their chances."""
import argparse
from collections import Counter
from fractions import Fraction
from itertools import combinations, product
import json
from math import log10
from pathlib import Path
from time import perf_counter

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out"
TEMPLATE = [(0,3,6), (0,3,8), (0,4,8), (1,4,7), (2,4,7), (2,4,8), (2,5,8)]


def weights(order):
    """Probability that each first proposal is the specified next law."""
    stages = [set(map(tuple, order[:j])) for j in range(1, len(order))]
    result = {}
    for b in map(Fraction, ("0.3", "0.6", "0.9")):
        probability = Fraction(1)
        upper = Fraction(1)
        for prefix, (laws, target) in enumerate(zip(stages, order[1:]), 1):
            pool = sorted({p for law in laws for p in combinations(law, 2)})
            n = len(set().union(*laws))
            exits = Counter()
            old = b if n > 3 else 0
            for pair in pool:
                for z in range(n + 1):
                    p = 1 - old if z == n else old / n
                    exits[tuple(sorted((*pair, z)))] += Fraction(p) / len(pool)
            target_mass = exits[tuple(target)]
            probability *= target_mass
            # Any remaining tower law sharing a held pair is admissible here:
            # every subset of these height-one and height-two stages is faithful.
            # Any as-yet unseen third distinction is proposed under the next name.
            admissible = {tuple(min(x, n) for x in law) for law in order[prefix:]
                          if sum(x >= n for x in law) <= 1 and
                          any(pair in pool for pair in combinations(law, 2))}
            guaranteed_mass = sum(exits[t] for t in admissible)
            upper *= target_mass / guaranteed_mass
        result[str(float(b))] = {"fraction": str(probability), "log10": log10(probability),
                                 "upper_bound_log10_named_order_under_held_names": log10(upper)}
    return result


def variants():
    data = {}
    for height in (1, 2, 3):
        side = 3 ** height
        laws = []
        for word in product(TEMPLATE, repeat=height):
            laws.append(tuple(group*side + sum((law[group]%3)*3**(height-1-j)
                                                for j, law in enumerate(word))
                              for group in range(3)))
        pairs = Counter(p for law in laws for p in combinations(law, 2))
        holders = Counter(x for law in laws for x in law)
        data[height] = {"laws":len(laws), "pair_multiplicities":sorted(Counter(pairs.values()).items()),
                        "holdings_per_distinction":sorted(Counter(holders.values()).items()),
                        "legal_second_laws_from_first_named_law":sum(
                            len(set(laws[0]).intersection(t)) == 2 for t in laws[1:]),
                        "third_or_later_holdings":sum(max(v-2, 0) for v in holders.values()),
                        "meeting_rule_upper_limit":len(laws)-2}
    return data


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--pilot", action="store_true")
    args = ap.parse_args()
    start = perf_counter()
    result = {"variants":variants(), "weights":{}}
    for h in ((1,) if args.pilot else (1, 2)):
        record = json.loads((OUT / f"tower_h{h}.json").read_text())
        values = weights(record["birth order (relabelled)"])
        saved = json.loads((OUT / f"order_weight_h{h}.json").read_text())
        assert all(round(e["log10"], 2) == saved[b] for b,e in values.items())
        result["weights"][h] = values
    print("Seconds", round(perf_counter()-start, 3))
    if not args.pilot:
        (HERE/"order_counts.json").write_text(json.dumps(result, indent=2)+"\n")


if __name__ == "__main__":
    main()
