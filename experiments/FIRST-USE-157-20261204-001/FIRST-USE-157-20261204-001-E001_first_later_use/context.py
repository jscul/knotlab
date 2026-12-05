"""Count the effect of birth 442 on all feasible original inputs at that use."""

from collections import Counter
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import sys

FAMILY = Path(__file__).resolve().parent
ROOT = FAMILY.parents[2]
PREVIOUS = "SAME-INPUT-397-20261204-001"
SUPPORT = "USE-CONDITIONAL-30-20261204-001"
sys.path.insert(0, str(ROOT / "experiments" / SUPPORT / (SUPPORT + "-E001_birth_348")))
from all_supports import FULL, projected_table, save


def checked_json(path, digest):
    data = path.read_bytes()
    if sha256(data).hexdigest() != digest:
        raise ValueError(f"Changed evidence at {path}")
    return json.loads(data)


def projections(stage):
    """Bit 2*y+z is set if (157=y, 172=z) occurs on this original word."""
    tables = {}
    for code in projected_table(stage, [*range(27), 157, 172]):
        word = code & FULL
        y, z = (code >> 27) & 1, (code >> 28) & 1
        tables[word] = tables.get(word, 0) | (1 << (2*y + z))
    return tables


def values(table, shift):
    return sorted({(pair >> shift) & 1 for pair in range(4) if table & (1 << pair)})


def check_binary_identity():
    """Allow arbitrary prior dependence among the fixing partner, holder and later third."""
    assignments = list(product((0, 1), repeat=3))
    newly_fixed = Counter()
    for x in (0, 1):
        for mask in range(1 << len(assignments)):
            before = [row for bit, row in enumerate(assignments) if mask & (1 << bit)]
            after = [(h, y, z) for h, y, z in before if x != h or h != y]
            if len({y for h, y, z in before}) == 2 and len({y for h, y, z in after}) == 1:
                newly_fixed[x] += 1
                assert all(y == 1-x and len({x, y, z}) == 2 for h, y, z in after)
    return {"prior_relations_checked": 2 * (1 << len(assignments)),
            "new_determinations_by_fixed_x": [newly_fixed[0], newly_fixed[1]]}


def main():
    history_id = "FOLLOW-HOLDER-30-20261204-001"
    history_file = ROOT / "artifacts" / history_id / "FOLLOW-HOLDER-30-20261204-001-E001_determination_and_use" / "stream" / "terminal.json"
    history = checked_json(history_file, "a40ff425e2c507d37a7b5bfea353cb7c00bc054c8492dadf72de9c8056ccf350")
    earliest = next((i for i in range(398, 799) if 157 in history["births"][i-1]), None)
    assert earliest == 442 and history["births"][earliest-1] == [21, 157, 172]
    stage = history["base"] + history["births"][:earliest-1]
    before, after = projections(stage), projections(stage + [[21,157,172]])

    previous = ROOT / "research" / PREVIOUS / "independent" / "successor_receipt.json"
    prior = checked_json(previous, "eb0168c0df5f820f01e81595a7f78facc37550d7eacedb0e13d8c9a7727164b3")
    source = dict(prior["newly_fixed_157_signed_words"])
    assert len(source) == 112 and all(t == 1-((w >> 21) & 1) for w,t in source.items())
    primary_path = ROOT / "artifacts" / PREVIOUS / "SAME-INPUT-397-20261204-001-E001_source_and_use" / "replay" / "primary.json"
    fixed = checked_json(primary_path, "6780fd67a38365bb2a0fc97de9380d4ef6bc5cb1541b0a1867f73faea5dc330e")
    cohort = {int(w,16): 1-s for w,s in fixed["overlapping_inputs_and_licensed_signs"]}
    assert len(cohort) == 12 and all(source[w] == t for w,t in cohort.items())

    lost = []
    changed_marginals = {"157": Counter(), "172": Counter()}
    for w, old in before.items():
        x = (w >> 21) & 1
        current = after.get(w, 0)
        assert current == old & ~(1 << (3*x))
        if current != old:
            lost.append(w)
        for name,shift in (("157",1),("172",0)):
            changed_marginals[name][len(values(old,shift)), len(values(current,shift))] += 1
        if w in source:
            assert values(old,1) == [1-x] and current == old
        if w in cohort:
            assert values(current,0) == [0,1]
        complement = w ^ FULL
        assert before[complement] == sum(1 << (3-k) for k in range(4) if old & (1 << k))
        assert after.get(complement,0) == sum(1 << (3-k) for k in range(4) if current & (1 << k))
    assert not (after.keys()-before.keys())
    record = {
        "role": "Context for the selected birth only. The primary population is the twelve signed original inputs.",
        "selection": {"source": 397, "use": earliest, "triple": [21,157,172]},
        "total": {"originals_before":len(before), "originals_after":len(after),
                  "originals_losing_a_triple":len(lost), "originals_erased":len(before.keys()-after.keys()),
                  "original_and_pair_rows_before":sum(m.bit_count() for m in before.values()),
                  "original_and_pair_rows_after":sum(m.bit_count() for m in after.values())},
        "twelve_primary_inputs": {"at_source":len(cohort),"before":len(cohort.keys() & before.keys()),
                                  "after":len(cohort.keys() & after.keys()),"losing_a_triple":len(cohort.keys() & set(lost))},
        "all_inputs_first_fixing_157_at_397": {"at_source":len(source), "before":len(source.keys() & before.keys()),
                                              "after":len(source.keys() & after.keys()),
                                              "losing_a_triple":len(source.keys() & set(lost))},
        "number_of_signs_before_after_and_count":
            {n:[[i,j,count] for (i,j),count in sorted(counter.items())] for n,counter in changed_marginals.items()},
        "binary_identity":check_binary_identity(),
        "row_order":["original","before_157_172_mask","after_157_172_mask"],
        "rows":[[w,m,after.get(w,0)] for w,m in sorted(before.items())],
    }
    output = ROOT / "artifacts" / FAMILY.parent.name / FAMILY.name / "context.json"
    save(output,record)
    print(json.dumps({key:value for key,value in record.items() if key != "rows"},indent=2))


if __name__ == "__main__":
    main()
