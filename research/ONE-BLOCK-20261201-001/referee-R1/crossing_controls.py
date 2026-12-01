"""Check the seeded-search controls from a fresh lower inventory."""

import argparse
from itertools import combinations
import json
from pathlib import Path
from time import perf_counter

from crossing_patterns import full_image
from crossing_sets import HERE, RAW, count_stage, named_masks, top_zero


def named_nine(triples):
    """Read the supplied nine consecutive blocks on the two built large controls."""
    blocks = [sum(1 << x for x in range(i, i + 3)) for i in range(0, 27, 3)]
    slots = {b: divmod(j, 3) for j, b in enumerate(blocks)}
    laws = []
    for t in triples:
        if not set(t).issubset(slots):
            continue
        placed = sorted(slots[b] for b in t)
        if [g for g, _ in placed] == [0, 1, 2]:
            laws.append(tuple(s for _, s in placed))
    binding = [list(subset) for n in range(len(laws) + 1) for subset in combinations(laws, n)
               if not top_zero(subset)]
    assert binding
    return {"crossing_laws": laws, "binding_subsets": binding}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--case", action="append")
    p.add_argument("--seed-sample", type=int, help="evenly spaced sign pairs in sorted inventory order")
    a = p.parse_args()
    data = json.loads(a.input.read_text())
    archived = json.loads((RAW / "seeded_controls.json").read_text())
    out = {}
    for name in a.case or list(archived):
        start = perf_counter()
        row = data[name]
        triples = named_masks(row["triples"])
        seed_indices = None
        if a.seed_sample:
            n = row["sign_pairs"]
            wanted = min(n, a.seed_sample)
            seed_indices = {1 + i * n // wanted for i in range(wanted)}
        result = count_stage(triples, seed_indices, collect_bindings=True)
        if seed_indices is None:
            representatives = result.pop("binding_examples")
            examples = {}
            for witness in representatives:
                pattern = tuple(sorted(witness["crossing_slots"]))
                if pattern not in examples:
                    image = full_image(pattern)
                    assert image == ["001", "010", "011", "100", "101", "110"]
                    examples[pattern] = [0, image]
                examples[pattern][0] += 1
            result["literal_checks_of_binding_patterns"] = [
                {"slot_triples": pat, "concrete_families": n, "literal_image": image}
                for pat, (n, image) in sorted(examples.items())]
            assert len(representatives) == sum(result["binding_families_by_size"].values())
        if name in ("four", "six"):
            result["given_nine"] = named_nine(triples)
        if seed_indices is None and name in archived:
            old = archived[name]
            assert (old["triples"], old["sign pairs"], old["most compatible triples"],
                    old["any binding set"], old["covering"], old["Pasch"]) == (
                        len(triples), result["sign_pairs"], result["max_with_sign"],
                        sum(result["binding_families_by_size"].values()),
                        result["covering"], result["parity"])
        result["wall_seconds"] = round(perf_counter() - start, 4)
        out[name] = result
        print(name, result["wall_seconds"], "s", flush=True)
    a.output.write_text(json.dumps(out, indent=2) + "\n")


if __name__ == "__main__":
    main()
