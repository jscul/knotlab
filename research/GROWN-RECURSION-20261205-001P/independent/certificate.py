"""Direct post-table replay and signed explanations of the P refusals."""

from collections import Counter, defaultdict
import gzip
import json
from time import perf_counter

from screen import (AXES, EXCLUDED, HERE, PRIMARY, SLOTS, WORDS, clauses, closure_inventory, ensure_exact_old_sources,
                    holds, names, need, pins, read_state, solver, table, word_of)


def direct_tables(source, row):
    """Exhaust post-tables through explicit activation clauses, without the forced-name filter."""
    grown = names(source["stage"]) - names(source["base"])
    h = row["intro"][-1]
    before = source["stage"] + (tuple(row["intro"]),)
    options = closure_inventory(before, grown, h)
    selectors = {k: h + 2 + i for i, k in enumerate(options)}
    formula = [(-sel, *clause) for knot, sel in selectors.items() for clause in clauses(knot)]
    counts = Counter()
    with solver(before, formula) as board:
        for i in SLOTS:
            axes = (*AXES[:i], h, *AXES[i+1:])
            pre = table(board, axes)
            recorded = row["slots"][str(i)]
            need(set(WORDS) - set(pre) == set(recorded["pre_words_missing"]),
                 "Current pre-table differs from the exact cofactor receipt")
            if pre != WORDS:
                continue
            expected = {tuple(result["closing"]): tuple(result["lost"]) for result in recorded["exact_then_immediate"]}
            direct = {}
            for knot, selector in selectors.items():
                after = tuple(w for w in WORDS if board.solve(assumptions=(selector,) + pins(axes, w)))
                counts.update(post_tables=1, paid_spellings_with_known_post_table=len(options[knot]["payers"]))
                if len(after) == 14:
                    lost = tuple(w for w in WORDS if w not in after)
                    need(lost[0] == lost[1].translate(str.maketrans("01", "10")), "A direct exact loss is not complementary")
                    direct[knot] = lost
            need(direct == expected, "Literal explicit post-tables and the exhaustive cofactor inventory differ")
    return counts


def example(what, source, intro, entry, branch, aligned, direct_bypass):
    word = entry["lost"][0]
    state = int(entry["omit66"][word]["restoration_state_hex"], 16)
    witness = int(direct_bypass, 16) if direct_bypass else state
    need(holds(branch, state) and word_of(state, entry["axes"]) == word and holds(branch, witness)
         and word_of(witness, entry["axes"]) == word and word_of(witness, AXES) not in EXCLUDED,
         "An explicit cut bypass is not a valid full state under the older reading")
    for w, model in aligned.items():
        need(holds(branch, model) and word_of(model, entry["axes"]) == w
             and word_of(model, AXES) == entry["omit66"][w]["expected_b66_word"],
             "An aligned cut witness changes the old source word or new target")
    return {"mechanism": what, "source": source["rank"], "introduction": intro, "closing": entry["closing"], "payers": entry["payers"],
            "axes": entry["axes"], "target_word": word, "allowed_b66_word_in_bypass": word_of(witness, AXES),
            "complete_bypass_state_hex": hex(witness), "aligned_state_hex": hex(aligned[word]) if aligned else None}


def pricing(summary, unions):
    result = {}
    for label in (*SLOTS, "rotated", "all"):
        result[str(label)] = {**summary[label], "unique_two_knot_paths": len(unions[(label, "laws")]),
                              "unique_payer_labelled_paths": len(unions[(label, "spellings")])}
    return result


def run():
    started = perf_counter()
    raw = (HERE / "census.json.gz").read_bytes()
    known = json.loads(gzip.decompress(raw))
    roots = {row["rank"]: row for row in ensure_exact_old_sources("all")}
    proofs, stats, paths, examples = Counter(), defaultdict(Counter), defaultdict(set), {}
    aligned_rotations, incompatible_rotations = set(), set()
    for issued in known["sources"]:
        source = roots[issued["rank"]]
        old = source["stage"][:-2]
        with solver(old) as board:
            for bit in "01":
                need(read_state(board, pins((45, 44, 46), bit*3)) is not None
                     and read_state(board, pins((45, 44, 46, 47), bit*3 + ("1" if bit == "0" else "0"))) is None,
                     "The old b64 restriction on the common old 47 is false")
        for row in issued["details"]:
            if not row["physical_fresh_legal"]:
                continue
            proofs.update(direct_tables(source, row))
            for i in SLOTS:
                for entry in row["slots"][str(i)]["exact_then_immediate"]:
                    signature, words = entry["omit66"], entry["lost"]
                    restored_both = entry["both_return"]
                    shape = all(signature[w]["expected_b66_word"] is not None for w in words)
                    stage = source["stage"][:-1] + (tuple(row["intro"]), tuple(entry["closing"]))
                    aligned = {}
                    if shape:
                        with solver(stage) as board:
                            for w in words:
                                units = pins(entry["axes"], w) + pins(AXES, signature[w]["expected_b66_word"])
                                result = read_state(board, units)
                                if result is not None:
                                    aligned[w] = result
                    need(len(aligned) in (0, 2), "A signed witness loses complement symmetry")
                    only = bool(aligned) and entry["only_aligned"]
                    summary = {"raw_16_to_14": 1, "retained_supports_earlier_word": shape, "both_literal_returns": restored_both,
                               "both_aligned_returns": bool(aligned), "aligned_without_bypass": only,
                               "primary_shape_but_no_return": i == PRIMARY and shape and not restored_both,
                               "restores_with_retained_sign_incompatible": restored_both and not shape,
                               "restores_through_earlier_word_and_bypasses": bool(aligned) and not only}
                    for q in (i, "all") if i == PRIMARY else (i, "rotated", "all"):
                        stats[q].update(summary)
                        identity = source["rank"], tuple(row["intro"]), tuple(entry["closing"])
                        paths[q,"laws"].add(identity)
                        paths[q,"spellings"].update((*identity, tuple(pair)) for pair in entry["payers"])
                    if i == PRIMARY:
                        # This proves the negative even on the unstrengthened literal old roster.
                        closing = set(entry["closing"])
                        need(entry["lost"] == list(EXCLUDED) and {47,49} < closing
                             and (closing-{47,49}) <= {45,44,46} and not restored_both,
                             "The common primary obstruction does not cover all exact candidates")
                    elif restored_both:
                        label = "aligned_with_bypass" if aligned else "retained_bits_incompatible"
                        (aligned_rotations if aligned else incompatible_rotations).add(
                            (source["rank"], tuple(row["intro"]), tuple(entry["closing"])))
                        if label not in examples:
                            examples[label] = example(label, source, row["intro"], entry, stage,
                                                      aligned, signature[words[0]]["bypass_state_hex"])
    return {"direct_formula": "A fresh selector activates both explicit NAE clauses of each closing law; the new holder remains a SAT variable.",
            "direct_counts": proofs, "raw_slot_counts": pricing(stats, paths), "example_witnesses": examples,
            "rotated_distinct_path_overlap": {"aligned_with_bypass": len(aligned_rotations), "retained_bits_incompatible": len(incompatible_rotations),
                                              "both_on_different_readings": len(aligned_rotations & incompatible_rotations)},
            "primary_47_equality_verified_on_every_b64_roster": True, "new_draws": 0, "seconds": perf_counter()-started}


if __name__ == "__main__":
    d = run()
    with (HERE / "crosscheck.json").open("x") as out:
        json.dump(d, out, indent=2, sort_keys=True)
        out.write("\n")
    print(d["direct_counts"])
    print(d["raw_slot_counts"])
    print(d["seconds"])
