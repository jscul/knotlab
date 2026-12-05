"""Explicitly remove every pair of starting laws on the two final supports."""

from itertools import combinations

from pysat.solvers import Glucose3

from lower import (FULL_INPUT_MASK, HERE, HOLDER, ORIGINALS, SEALED_SHA, admitted, archived_actual, atomic_record,
                   clauses, exact, masks, model, names, pins, require)


def pair_panel(base, births, support):
    stage = base + births
    n = max(names(stage)) + 1
    guard_ids = tuple(range(n + 1, n + 1 + len(base)))
    gate = [(-flag, *clause) for flag, law in zip(guard_ids, base, strict=True) for clause in clauses((law,))]
    seen, opened = [], []
    with Glucose3(bootstrap_with=list(clauses(births)) + gate) as solver:
        require(masks(solver, support, enabled=guard_ids)[0] == [1, 2], "The unremoved roster does not read the fixed partial words")
        for a, b in combinations(range(len(base)), 2):
            bits = tuple(-var if i in (a, b) else var for i, var in enumerate(guard_ids))
            observed, signed = masks(solver, support, enabled=bits)
            require(observed in ([1, 2], [3, 3]), "Removing two laws loses a previously allowed sign")
            seen.append([a, b, *observed])
            if observed != [3, 3]:
                continue
            still = tuple(law for i, law in enumerate(base) if i not in (a, b)) + births
            proof = []
            for bin_id, (_, states) in enumerate(signed):
                wrong = 1 - bin_id
                state = states[wrong] & ((1 << n) - 1)
                raw = state & FULL_INPUT_MASK
                require((state >> HOLDER) & 1 == wrong and all(admitted(state, law) for law in still)
                        and not admitted(state, base[a]) and not admitted(state, base[b])
                        and exact.as_word(state, support) == exact.as_word(ORIGINALS[bin_id], support),
                        "A signed full raw reopening does not violate both omissions or preserve all other laws")
                proof.append({"bin": bin_id, "restored_sign": wrong, "raw_state_hex": hex(state), "raw_original_hex": f"0x{raw:07x}",
                              "last_law_word": exact.as_word(state, births[-1])})
            opened.append({"indices": [a, b], "omitted_laws": [base[a], base[b]], "releases_by_bin": proof})
    return {"support": support, "pairs_scored": len(seen), "signed_queries": 4 * len(seen), "ordered_pair_results": seen,
            "exact_releasing_pairs": opened, "releasing_pair_count": len(opened)}


def matched_pair_preservation(base, actual, private_births, public_support, releasing):
    private = pair_panel(base, private_births, public_support)
    old_names = names(base + actual)
    private_last = private_births[-1]
    results = []
    for record in releasing["exact_releasing_pairs"]:
        pair = record["indices"]
        kept = tuple(law for i, law in enumerate(base) if i not in pair) + private_births[:-1]
        extensions = []
        with (Glucose3(bootstrap_with=list(clauses(kept))) as before,
              Glucose3(bootstrap_with=list(clauses(kept + (private_last,)))) as after):
            for row in record["releases_by_bin"]:
                raw = int(row["raw_state_hex"], 16)
                assignment = pins(old_names, exact.as_word(raw, old_names))
                admitted_early = before.solve(assumptions=assignment)
                if admitted_early:
                    extension = model(before)
                    require(exact.as_word(extension, old_names) == exact.as_word(raw, old_names)
                            and all(admitted(extension, law) for law in kept), "A private extension changed one of the pinned actual raw values")
                else:
                    extension = None
                extensions.append({"bin": row["bin"], "actual_raw_names_all_pinned": len(old_names),
                                   "pre_join_extends_all_old_values": admitted_early, "private_pre_join_full_state_hex": hex(extension) if extension is not None else None,
                                   "post_join_extends_all_old_values": after.solve(assumptions=assignment)})
        results.append({"indices": pair, "exact_extension_tests": extensions})
    return {"private": private, "actual_release_full_state_preservation": results,
            "matched_zero_for_pairs": private["releasing_pair_count"] == 0 and all(
                e["pre_join_extends_all_old_values"] and not e["post_join_extends_all_old_values"]
                for row in results for e in row["exact_extension_tests"])}


if __name__ == "__main__":
    base, history = archived_actual()
    assemblies = (("ascending",(1, 17, 25, 26)), ("descending",(0, 1, 2, 17)))
    score = {key: pair_panel(base, history, support) for key, support in assemblies}
    result = {"scope": "collective lower-law withdrawal diagnostic", "actual_source_sha256": SEALED_SHA,
              "two_final_original_supports": score}
    path = HERE / "pair_deletions.json"
    atomic_record(path, result)
    for key, row in score.items():
        print(key, row["releasing_pair_count"], [case["indices"] for case in row["exact_releasing_pairs"]])
    print(path)
