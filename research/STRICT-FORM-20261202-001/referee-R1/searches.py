"""Recount the unfinished search records and enumerate bounds for the T7 pool."""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import combinations, islice, product
import json
from math import comb, prod
from pathlib import Path


OUT = Path(__file__).resolve().parents[1] / "out"
# The seven block triples listed as T7 in the pair-rule tower record.
T7 = ((0, 3, 6), (0, 3, 8), (0, 4, 8), (1, 4, 7), (2, 4, 7), (2, 4, 8), (2, 5, 8))
CROSSING_CLAUSE = "a crossing bound (some law chosen)"
STOPPED = {
    "strict2_d": (50, "clauses", False),
    "strict2_strict": (50, "clauses", False),
    "strict3_d": (20, "clauses learned", False),
    "strict3_strict": (20, "clauses learned", False),
    "strict4_d": (20, "clauses learned", True),
    "strict4_strict_timeout": (20, "clauses learned", True),
    "strict5_strict_timeout": (20, "clauses learned", True),
}


def read_log(path):
    content = path.read_bytes()
    return [json.loads(line) for line in content.splitlines() if line.strip()], sha256(content).hexdigest()


def stopped_logs():
    results = {}
    for name, (cadence, learned_key, records_kinds) in STOPPED.items():
        rows, digest = read_log(OUT / "stopped" / f"{name}.log")
        terminal = [row for row in rows if "found" in row]
        progress = [row for row in rows if "new clauses" in row]
        kinds = [row["kinds of clauses"] for row in rows if "kinds of clauses" in row]
        assert [row["round"] for row in progress] == list(range(cadence, cadence * (len(progress) + 1), cadence))
        assert len(rows) == len(terminal) + len(progress) + len(kinds)
        assert len(kinds) == (len(progress) if records_kinds else 0)
        for row, kind_counts in zip(progress, kinds):
            assert sum(kind_counts.values()) == row[learned_key] + row["new clauses"]
        result = {"log sha256": digest, "log rows": len(rows), "terminal rows": terminal}
        if progress:
            last = progress[-1]
            result["last progress row"] = last
            result["clause instances counted including the last proposal"] = last[learned_key] + last["new clauses"]
            result["sampled proposal law count range"] = [min(row["laws"] for row in progress),
                                                          max(row["laws"] for row in progress)]
            result["sampled proposals with zero new clauses"] = sum(row["new clauses"] == 0 for row in progress)
            result["clause instances per second through last progress row"] = round(
                result["clause instances counted including the last proposal"] / last["seconds"], 2
            )
        if kinds:
            result["kinds counted including the last proposal"] = kinds[-1]
            result["only crossing clauses through last progress row"] = set(kinds[-1]) == {CROSSING_CLAUSE}
        results[name] = result
    return results


def plain_sampling_clock():
    totals = {"samples": 0, "strict": 0, "seconds": 0}
    by_file = {}
    for path in sorted(OUT.glob("sample2_[0-9]*.log")):
        rows, _ = read_log(path)
        samples, final = rows[:-1], rows[-1]
        summary = {"samples": len(samples), "strict": sum(row["strict"] for row in samples),
                   "seconds": final["seconds"]}
        assert all(value == final[key] for key, value in summary.items())
        for key, value in summary.items():
            totals[key] += value
        by_file[path.name] = summary
    return {"by file": by_file, "samples": totals["samples"], "strict hits": totals["strict"],
            "sum of batch seconds": round(totals["seconds"], 1),
            "minutes per observed hit at this sampling weighting": round(totals["seconds"] / 60 / totals["strict"], 3)}


def upper_words():
    private = [[] for _ in T7]
    zero_top_breaks = Counter()
    top_when_kept = Counter()
    for word in product(range(2), repeat=9):
        top = "".join(str(int(sum(word[start:start + 3]) >= 2)) for start in (0, 3, 6))
        broken = [i for i, (a, b, c) in enumerate(T7) if word[a] == word[b] == word[c]]
        if not broken:
            top_when_kept[top] += 1
        if top == "000":
            zero_top_breaks[len(broken)] += 1
            if len(broken) == 1:
                private[broken[0]].append("".join(map(str, word)))
    assert sum(zero_top_breaks.values()) == 64
    return {"top words with multiplicities under T7": top_when_kept,
            "number of broken laws on words with top 000": zero_top_breaks,
            "words with top 000 breaking only the corresponding law": private,
            "total words breaking exactly one law at top 000": sum(map(len, private))}


def pool_counts():
    blocks = [tuple(range(3 * block, 3 * (block + 1))) for block in range(9)]
    pool = [law for crossing in T7 for law in product(*(blocks[block] for block in crossing))]
    raw_pairs = {pair for law in pool for pair in combinations(law, 2)}
    upper_pairs = Counter(pair for law in T7 for pair in combinations(law, 2))
    assert len(raw_pairs) == len(upper_pairs) * 9
    # A shortest shared-pair path of d steps uses 2d+3 distinct pairs. Each
    # consecutive pair of laws shares one pair, and any other share shortens the path.
    return {"laws": len(pool), "upper pairs": len(upper_pairs),
            "upper pairs in two laws": sum(count == 2 for count in upper_pairs.values()),
            "all pool pairs": len(raw_pairs), "upper bound on steps from any founder": (len(raw_pairs) - 3) // 2}


def crossing_clause_counts(pilot):
    # Count broken pool laws for all raw states by their nine block weights.
    # The term for each crossing counts all-zero and all-one member triples.
    weights = product(range(4), repeat=9)
    if pilot:
        weights = islice(weights, 2048)
    local_counts = Counter()
    for word in product(range(2), repeat=9):
        if any(sum(word[start:start + 3]) >= 2 for start in (0, 3, 6)):
            continue
        broken = sum(word[a] == word[b] == word[c] for a, b, c in product(range(3), range(3, 6), range(6, 9)))
        local_counts[broken] += 1
    minima = [190] * len(T7)
    witnesses_at_minimum = [0] * len(T7)
    weight_count = 0
    for weight in weights:
        weight_count += 1
        falsified = [i for i, crossing in enumerate(T7) if all(weight[b] <= 1 for b in crossing)]
        if not falsified:
            continue
        cost = sum(prod(3 - weight[b] for b in crossing) + prod(weight[b] for b in crossing) for crossing in T7)
        multiplicity = prod(comb(3, w) for w in weight)
        for i in falsified:
            if cost < minima[i]:
                minima[i] = cost
                witnesses_at_minimum[i] = 0
            if cost == minima[i]:
                witnesses_at_minimum[i] += multiplicity
    return {"block weight tuples counted": weight_count, "direct clause width histogram for one crossing": local_counts,
            "global minimum width by failed crossing": minima,
            "raw states giving that minimum by failed crossing": witnesses_at_minimum}


def other_runs():
    strict6, strict6_digest = read_log(OUT / "strict6.log")
    three_layers, three_layers_digest = read_log(OUT / "strict3l.log")
    upper_model = json.loads((OUT / "strict7_on_off.json").read_text())["stage"]
    gated_model = json.loads((OUT / "strict7_on_on.json").read_text())["stage"]
    pool_size = 27 * len(upper_model)
    clause_count = pool_size * (6 * (27 + 9 + 3) + 3 + 2 * (pool_size - 1)) + 81 + 64 * len(upper_model)
    assert three_layers[0]["pool"] == pool_size and three_layers[0]["clauses"] == clause_count
    return {"strict6": {"log sha256": strict6_digest, "log rows": strict6,
                        "result file present": (OUT / "strict6.json").is_file()},
            "strict3l": {"log sha256": three_layers_digest, "log rows": three_layers,
                         "result file present": (OUT / "strict3l.json").is_file(), "recounted pool size": pool_size,
                         "recounted input clauses": clause_count, "upper laws": len(upper_model),
                         "upper law selection agrees with the gated model": upper_model == gated_model}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true", help="count a prefix of the nine-block weights for timing")
    args = parser.parse_args()
    result = {"stopped logs": stopped_logs(), "other search logs": other_runs(),
              "plain sampling clock": plain_sampling_clock(), "upper word census": upper_words(),
              "pool counts": pool_counts(), "crossing clause counts": crossing_clause_counts(args.pilot)}
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
