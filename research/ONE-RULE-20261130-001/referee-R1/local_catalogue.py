"""Find a specified four-law arrangement in every archived majority stage and verify its readings."""

import argparse
from collections import Counter
from itertools import product
import json
from pathlib import Path
import resource
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
sys.path.insert(0, str(RESEARCH / "NAE-LAYER-20261127-001" / "referee-R1"))
from growth_rule import advance, supports_of


def mask(xs):
    return sum(1 << x for x in xs)


def obeys(state, laws):
    return all((state & law) not in (0, law) for law in laws)


def word(state, blocks):
    answer = 0
    for b in blocks:
        answer = 2 * answer + ((state & b).bit_count() >= 2)
    return answer


def extend(laws, zeros=0, ones=0):
    """Find one completion. Propagate a last free place only when all fixed values agree."""
    if zeros & ones:
        raise ValueError("A fixed distinction received both values")
    branch = 0
    while True:
        fixed = zeros | ones
        branch = 0
        shortest = None
        for law in laws:
            has_zero, has_one = zeros & law, ones & law
            if has_zero and has_one:
                continue
            free = law & ~fixed
            if not free:
                return None
            count = free.bit_count()
            if count == 1 and (has_zero or has_one):
                if has_zero:
                    ones |= free
                else:
                    zeros |= free
                break
            if shortest is None or count < shortest:
                shortest, branch = count, free & -free
        else:
            break
    if not branch:
        assert obeys(ones, laws)
        return ones
    result = extend(laws, zeros | branch, ones)
    return result if result is not None else extend(laws, zeros, ones | branch)


def arrangements(supports):
    """Require one shared distinction with each of three disjoint three-place knots."""
    triples = [(i, set(s)) for i, s in enumerate(supports) if len(s) == 3]
    for center, names in triples:
        by_name = [[(j, other - names) for j, other in triples if other & names == {x}]
                   for x in sorted(names)]
        for others in product(*by_name):
            paired = [pair for _, pair in others]
            if len(set.union(*paired)) != 6:
                continue
            yield center, sorted(names), [i for i, _ in others], paired


def make_blocks(center_vars, paired, shift):
    return tuple(sorted(tuple(sorted(pair | {center_vars[(index + shift) % 3]}))
                        for index, pair in enumerate(paired)))


def check_arrangement(supports, start_size, center, center_vars, others, pairs, raw_width):
    selected = [center] + others
    laws = [mask(s) for s in supports]
    four = [laws[i] for i in selected]
    raw = sorted(set(center_vars).union(*pairs))
    fixed = mask(raw)
    all_bits = (1 << raw_width) - 1
    cycles = [make_blocks(center_vars, pairs, sign) for sign in (1, -1)]
    local_rows, extendable = [], []
    for uncoded in range(1 << len(raw)):
        raw_word = sum(1 << x for j, x in enumerate(raw) if uncoded & 1 << j)
        local_rows.append(raw_word)
        if obeys(raw_word, four):
            witness = extend(laws, fixed ^ raw_word, raw_word)
            if witness is not None:
                assert witness & fixed == raw_word and obeys(witness, laws)
                extendable.append(witness)
    assert sum(obeys(row, four) for row in local_rows) == 162
    hits = []
    for blocks in cycles:
        bm = [mask(b) for b in blocks]
        images = {}
        for witness in extendable:
            images[word(witness, bm)] = witness
        if set(images) != set(range(1, 7)):
            raise ValueError(("Some of the six words did not extend", blocks, images))
        restored = {}
        for drop in selected:
            remaining = [law for i, law in enumerate(laws) if i != drop]
            for local in local_rows:
                if word(local, bm) == 0 and not obeys(local, [laws[drop]]):
                    witness = extend(remaining, fixed ^ local, local)
                    if witness is not None:
                        dual = all_bits ^ witness
                        assert word(witness, bm) == 0 and word(dual, bm) == 7
                        assert all(obeys(z, remaining) and not obeys(z, [laws[drop]]) for z in (witness, dual))
                        restored[drop] = [witness, dual]
                        break
            else:
                raise ValueError(("Some deletion failed to restore the two poles", drop, blocks))
        pivotal_witnesses = {}
        for block in bm:
            assert all(block & law != block for law in laws)
            for name in raw:
                bit = 1 << name
                if not block & bit:
                    continue
                # The remaining two members of the block must differ. In each law
                # containing this place the remaining members must already differ.
                needs = [law & ~bit for law in laws] + [block & ~bit]
                witness = extend(needs)
                assert witness is not None
                other = witness ^ bit
                assert obeys(witness, laws) and obeys(other, laws) and word(witness, bm) != word(other, bm)
                pivotal_witnesses[name] = witness
        hits.append({"blocks": blocks, "six_full_stage_examples_by_output": images,
                     "restored_000_and_111_by_removed_law": restored, "each_input_pivotal": pivotal_witnesses})
    return {"center": center, "others_in_center_order": others, "laws_needed": sorted(selected),
            "birth_laws_needed": sum(i >= start_size for i in selected), "nine_distinctions": raw,
            "nine_distinction_states_allowed_by_four": 162,
            "nine_distinction_states_that_extend_to_stage": len(extendable), "hits": hits}


def archived():
    answer = {}
    for path in sorted((HERE.parent / "out").glob("maj_*.jsonl")):
        for line in path.read_text().splitlines():
            row = json.loads(line)
            if row["start"] in answer:
                raise ValueError("Repeat start")
            answer[row["start"]] = row["rounds"]
    return sorted(answer.items())


def fixed_starts(census, limit):
    """Look up the entire four-knot fixture among fixed, ungrown census entries."""
    matches = []
    for index, start in enumerate(census[:limit]):
        if start[0] != 4:
            continue
        supports = supports_of(start)
        if any(len(s) != 3 for s in supports):
            continue
        for center, center_vars, others, pairs in arrangements(supports):
            matches.append({"start": index, "supports": supports, "center": center,
                            "others_in_center_order": others,
                            "blocks": [make_blocks(center_vars, pairs, sign) for sign in (1, -1)]})
    return {"census_starts_examined": len(census[:limit]), "matches": matches}


def catalogue(limit):
    observed = archived()
    census = json.loads((RESEARCH / "FORBID-EDITS-20261126-001" / "starts.json").read_text())
    fixed = fixed_starts(census, 700 if limit else len(census))
    first = json.loads((HERE.parent / "post" / "first_hit.json").read_text())
    record, differences, archived_examples = [], [], 0
    for i, history in observed:
        supports = supports_of(census[i])
        start_size = len(supports)
        for stage in history:
            if stage["round"]:
                grown = advance(supports)
                assert grown.status == "funded"
                supports = grown.supports
            names = sorted(set().union(*(set(s) for s in supports)))
            assert names == list(range(len(names)))
            assert (len(supports), len(names)) == (stage["knots"], stage["distinctions"])
            if i == 0 and stage["round"] in (1, 2):
                assert list(map(list, supports)) == first[f"round {stage['round']}"]["knots"]
            if not stage.get("read"):
                continue
            families = [check_arrangement(supports, start_size, *arr, len(names)) for arr in arrangements(supports)]
            predicted = {
                h["blocks"]: f["laws_needed"] for f in families for h in f["hits"]
            }
            assert len(predicted) == sum(len(f["hits"]) for f in families)
            observed_examples = [
                (tuple(map(tuple, h["blocks"])), h["laws needed"]) for h in stage["examples"]
            ]
            archived_examples += len(observed_examples)
            if len(predicted) != stage["bound triples"] or any(
                    predicted.get(blocks) != expected for blocks, expected in observed_examples):
                differences.append({"start": i, "round": stage["round"], "predicted": len(predicted),
                                    "archived_count": stage["bound triples"], "archived_examples": observed_examples})
            record.append({"start": i, "round": stage["round"], "start_knots": start_size,
                           "stage_knots": len(supports), "distinctions": len(names), "families": families})
            if len(record) == limit:
                return record, differences, archived_examples, fixed
    return record, differences, archived_examples, fixed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true", help="use the first eight archived majority stages")
    args = parser.parse_args()
    started = perf_counter()
    rows, differences, archive_examples, fixed = catalogue(8 if args.pilot else None)
    families = [f for r in rows for f in r["families"]]
    stage_sizes = Counter(r["stage_knots"] for r in rows for f in r["families"])
    history = {(r["start"], tuple(f["laws_needed"])) for r in rows for f in r["families"]}
    result = {"raw_witness_encoding": "Distinction x is bit x, least significant first.",
              "starts_with_read_stage": len({r["start"] for r in rows}), "read_stages": len(rows),
              "starts_with_arrangement": len({r["start"] for r in rows if r["families"]}),
              "stages_with_arrangement": sum(bool(r["families"]) for r in rows),
              "arrangement_occurrences": len(families), "distinct_start_and_four_laws": len(history),
              "triples_supplied": sum(len(f["hits"]) for f in families),
              "occurrences_by_number_of_birth_laws": dict(sorted(Counter(f["birth_laws_needed"] for f in families).items())),
              "occurrences_by_whole_stage_knot_count": dict(sorted(stage_sizes.items())),
              "occurrences_by_nine_distinction_states_extendable":
                  dict(sorted(Counter(f["nine_distinction_states_that_extend_to_stage"] for f in families).items())),
              "archived_examples_compared": archive_examples, "archive_differences": differences,
              "entire_four_knot_arrangement_as_ungrown_census_start": fixed,
              "stages": rows, "seconds": round(perf_counter() - started, 5),
              "maximum_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    path = HERE / ("local_catalogue_pilot.json" if args.pilot else "local_catalogue.json")
    path.write_text(json.dumps(result, indent=2) + "\n")
    print(path.name, {k: v for k, v in result.items() if k != "stages"})


if __name__ == "__main__":
    main()
