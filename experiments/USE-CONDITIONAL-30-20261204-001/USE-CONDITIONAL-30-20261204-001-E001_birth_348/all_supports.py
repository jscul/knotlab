"""Enumerate all source-valid pin sets by their inclusion-minimal members, before reading birth 348."""

from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

from pysat.solvers import Minisat22

FAMILY = Path(__file__).resolve().parent
ROOT = FAMILY.parents[2]
OUT = ROOT / "artifacts" / FAMILY.parent.name / FAMILY.name
SOURCE = ROOT / "artifacts" / "LOWER-AND-REPEAT-20261204-001" / "LOWER-AND-REPEAT-20261204-001-E001_two_tests" / "replication" / "followup.json"
SOURCE_HASH = "ab256c6415f8364be2fba11608ec1a1f4cc4f60756ac1da01f58c4f901c61511"
ANCHORS = (0x003A53F, 0x7FC5AC0)
FULL = (1 << 27) - 1


def names(mask):
    return [i for i in range(27) if (mask >> i) & 1]


def projected_table(stage, variables):
    """Enumerate exact projection by blocking only the returned distinctions."""
    formula = []
    for law in stage:
        positive = [v + 1 for v in law]
        formula.extend((positive, [-v for v in positive]))
    rows = []
    with Minisat22(bootstrap_with=formula) as sat:
        while sat.solve():
            model = set(sat.get_model())
            word = sum(1 << i for i, v in enumerate(variables) if v + 1 in model)
            rows.append(word)
            sat.add_clause([-(v + 1) if v + 1 in model else v + 1 for v in variables])
    return sorted(rows)


def origins(stage):
    table = {}
    for projection in projected_table(stage, [*range(27), 30]):
        word, sign = projection & FULL, projection >> 27
        table[word] = table.get(word, 0) | (1 << sign)
    return table


def inclusion_minimal(constraints):
    kept = []
    for mask in sorted(set(constraints), key=lambda m: (m.bit_count(), m)):
        if not any(mask & prior == prior for prior in kept):
            kept.append(mask)
    return kept


def minimal_supports(constraints):
    formula = [[i + 1 for i in names(mask)] for mask in constraints]
    roster = []
    with Minisat22(bootstrap_with=formula) as sat:
        while sat.solve():
            candidate = sum(1 << (v - 1) for v in sat.get_model() if v > 0)
            candidate = greedily_free(candidate, range(27), constraints)
            assert candidate and all(candidate & edge for edge in constraints)
            assert all(any(not (candidate ^ (1 << n)) & edge for edge in constraints) for n in names(candidate))
            roster.append(candidate)
            sat.add_clause([-i - 1 for i in names(candidate)])
    assert len(roster) == len(set(roster))
    return sorted(roster, key=lambda m: (m.bit_count(), names(m)))


def greedily_free(mask, order, constraints):
    for name in order:
        attempt = mask & ~(1 << name)
        if all(attempt & difference for difference in constraints):
            mask = attempt
    return mask


def count_all_supports(constraints):
    # Count subsets which miss none of the constraints, by inclusion-exclusion.
    total = 1 << 27
    for n in range(1, len(constraints) + 1):
        sign = (-1) ** n
        for subset in combinations(constraints, n):
            union = 0
            for difference in subset:
                union |= difference
            total += sign * (1 << (27 - union.bit_count()))
    return total


def save(path, record):
    data = (json.dumps(record, sort_keys=True, separators=(",", ":")) + "\n").encode()
    if path.exists():
        assert path.read_bytes() == data, path
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as f:
            f.write(data)


def main():
    data = SOURCE.read_bytes()
    assert sha256(data).hexdigest() == SOURCE_HASH
    h = json.loads(data)
    assert tuple(h["targets"]) == ANCHORS and h["holder"] == 30 and len(h["births"]) == 198
    stage = h["base"] + h["births"]
    before, after = origins(stage[:-1]), origins(stage)
    assert list(map(before.get, ANCHORS)) == [3, 3] and list(map(after.get, ANCHORS)) == [1, 2]
    assert before.keys() == after.keys() and len(after) == 754
    for word, mask in after.items():
        assert after[word ^ FULL] == ((mask & 1) << 1) | ((mask & 2) >> 1)
    differences = [{word ^ anchor for word, mask in after.items() if mask & (1 << (1 - k))}
                   for k, anchor in enumerate(ANCHORS)]
    assert differences[0] == differences[1] and 0 not in differences[0]
    constraints = inclusion_minimal(differences[0])
    minima = minimal_supports(constraints)
    greeds = [greedily_free(FULL, order, constraints) for order in (range(27), reversed(range(27)))]
    assert all(mask in minima for mask in greeds)
    ranked = list(dict.fromkeys(greeds + minima))
    count = count_all_supports(constraints)
    record = {"source_sha256": SOURCE_HASH, "anchors": ANCHORS, "before_198": [3,3], "at_198": [1,2],
              "feasible_original_inputs": len(after), "wrong_sign_words_per_anchor": len(differences[0]),
              "minimal_forbidden_differences": constraints, "size_of_entire_pin_space": 1 << 27,
              "count_of_all_source_qualifying_supports": count, "minimal_support_count": len(ranked),
              "size_counts": dict(Counter(m.bit_count() for m in minima)), "greedy_masks": greeds,
              "greedy_names": [names(m) for m in greeds], "ranked_minimal_masks": ranked,
              "rank_order": "Increasing then decreasing greedy pin removal, deduplicate, then size and lexicographic increasing name list.",
              "proof": "All name choices are subsets of the 27 pins. They must intersect every wrong-word difference. Each returned minimum intersects every such difference and fails after each single retained pin is removed. Adding one clause excluding all supersets of each minimum exhausts the SAT search. Count of all qualifying supports uses inclusion-exclusion on the irredundant differences."}
    save(OUT / "source_roster.json", record)
    print(json.dumps({k:record[k] for k in ("minimal_support_count","count_of_all_source_qualifying_supports","greedy_names","size_counts")}))


if __name__ == "__main__":
    main()
