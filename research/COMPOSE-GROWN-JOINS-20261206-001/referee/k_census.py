"""Project the archived K tables on every frozen measured panel."""

from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
import gzip
import json
from pathlib import Path
import runpy
import subprocess


ROOT = Path(__file__).resolve().parents[3]
DESIGN = "1933b6ab2938b15b547cef64aaa4a4528d3089a6"
OLD = "fb2ca9dc18a224ac71cd3eadcb7fa8a7507dd940"
K = "CHANGING-READINGS-20261206-001K"
COHORT = f"research/{K}/independent/cohorts.json"
K_SOURCE = f"artifacts/{K}/{K}-E001_private_readings/reading.json.gz"
ORIGINAL = (0, 1, 10, 11, 21)
GROWN = (27, 28, 29, 30)
NAMES = ORIGINAL + GROWN
ALL_OLD_FOUR = frozenset((11, 21, 28, 30))
PHYSICAL_OPERANDS = (27, 29)
THIRD = 11
BITS = {v: 1 << i for i, v in enumerate(NAMES)}
ORIGINAL_MASK = sum(BITS[v] for v in ORIGINAL)


def git(seal, name):
    return subprocess.check_output(["git", "show", f"{seal}:{name}"], cwd=ROOT)


def word(state, axes):
    return "".join(str(int(bool(state & BITS[v]))) for v in axes)


def mask_of(axes):
    return sum(BITS[v] for v in axes)


def permits(state, knots):
    return all(state & law not in (0, law) for law in knots)


def projection(states, mask):
    table = defaultdict(list)
    for state in states:
        table[state & mask].append(state)
    return table


def roster_inputs():
    old = git(OLD, COHORT)
    assert sha256(old).hexdigest() == "c3cf4ab248b684275921d7741735f9688746c0bfeb15265c612df146f3a2e816"
    cohort = json.loads(old)
    source = cohort["source"]
    donor = git(source["seal"], source["path"])
    assert sha256(donor).hexdigest() == source["sha256"]
    base = json.loads(donor)["base"]
    archived_k = (ROOT / K_SOURCE).read_bytes()
    assert sha256(archived_k).hexdigest() == "c5596d1985d6e852e9b7bbc535035064047e1f250b0b36b4e9e3ca0c4a8b7e74"
    record = json.loads(gzip.decompress(archived_k))["first"]
    assert record["base"] == base and [event["knot"] for event in record["events"]] == cohort["upper"]
    old_counter = str(ROOT / COHORT.replace(".json", ".py"))
    assert Path(old_counter).read_bytes() == git(OLD, COHORT.replace(".json", ".py"))
    full_originals = runpy.run_path(old_counter)["enumerate_lower"](list(map(tuple, base)))
    reps = {}
    counts = Counter()
    for full in sorted(full_originals):
        reduced = sum(BITS[v] for v in ORIGINAL if full >> v & 1)
        reps.setdefault(reduced, full)
        counts[word(reduced, ORIGINAL)] += 1
    assert counts == cohort["cohorts"]["intact"]["five_original_bit_pattern_counts"]
    return cohort, reps


def tables(cohort):
    upper = list(map(mask_of, cohort["upper"]))
    tables = {}
    for name, record in cohort["cohorts"].items():
        original_words = record["five_original_bit_pattern_counts"]
        states = [state for state in range(1 << len(NAMES)) if word(state, ORIGINAL) in original_words]
        tables[name] = {"before": [s for s in states if permits(s, upper[:-1])],
                        "after": [s for s in states if permits(s, upper)],
                        "isolated": ([s for s in states if permits(s, upper[:2])],
                                     [s for s in states if permits(s, upper[2:4])])}
    return tables


def isolate(tables, aligned_word, observed_mask, third_bit):
    # The other part's grown distinctions do not occur in an isolated query.
    shared = (observed_mask & ORIGINAL_MASK) | BITS[THIRD]
    value = (aligned_word & shared & ~BITS[THIRD]) | (third_bit * BITS[THIRD])
    sides = [mask_of((27, 28)), mask_of((29, 30))]
    result = {}
    for label, table in tables.items():
        distributions = []
        for laws, names, operand in zip(table["isolated"], sides, PHYSICAL_OPERANDS, strict=True):
            local = names & observed_mask
            distributions.append({int(bool(s & BITS[operand])) for s in laws
                                  if s & shared == value and s & local == aligned_word & local})
        result[label] = distributions
    return result


def report_example(before_state, after_state, lost, axes, output, representatives):
    return {"axes": axes, "output": output, "lost": word(lost, axes),
            "before_measured_universe_word": word(before_state, NAMES),
            "after_measured_universe_word": word(after_state, NAMES),
            "complete_original_hex": hex(representatives[before_state & ORIGINAL_MASK])}


def scan(axes, output, tables, neighbors, representatives):
    mask = mask_of(axes)
    output_bit = BITS[output]
    before = projection(tables["intact"]["before"], mask)
    after = projection(tables["intact"]["after"], mask)
    cuts = [projection(tables[label]["after"], mask) for label in ("omit_A", "omit_B")]
    lost_words = sorted(before.keys() - after.keys())
    # Complementation preserves every lower arm and every upper law.
    signed = [w for w in lost_words if w < mask ^ w]
    assert len(lost_words) == 2 * len(signed)
    k2 = bool(after) and all(len({state & ~BITS[v] for state in after}) == 1 << (len(axes) - 1) for v in axes)
    counts = Counter()
    examples = {}
    word_details = []
    for lost in signed:
        sibling = lost ^ output_bit
        prime = all(lost ^ BITS[v] in after for v in axes)
        both_cuts = all(lost in table for table in cuts)
        flags = {"new_signed_loss", *(["prime_loss"] if prime else []), *(["restored_by_both_cuts"] if both_cuts else [])}
        for label, table in zip(("A", "B"), cuts, strict=True):
            if lost in table:
                flags.add(f"restored_by_cut_{label}")
        possible = after.get(sibling, [])
        if possible:
            flags.add("held_on_surviving_context")
        if any(bool(a & BITS[v]) == bool(a & output_bit) for a in possible for v in neighbors):
            flags.add("same_sign_payer_on_surviving_context")
        if possible and both_cuts:
            flags.add("held_and_both_cuts")
        pairs = [(b, a) for b in before[lost] for a in possible if a & ORIGINAL_MASK == b & ORIGINAL_MASK]
        for b, a in pairs:
            flags.add("fixed_U_survival")
            if both_cuts:
                flags.add("fixed_U_and_both_cuts")
            paying = [v for v in neighbors if bool(a & BITS[v]) == bool(a & output_bit)]
            if paying:
                flags.add("fixed_U_with_same_sign_payer")
            examples.setdefault("fixed_U_survival", report_example(b, a, lost, axes, output, representatives))
        for sign in {int(bool(b & BITS[THIRD])) for b in before[lost]}:
            third = BITS[THIRD] * sign
            available = []
            for table, own, crossed in zip(cuts, PHYSICAL_OPERANDS, PHYSICAL_OPERANDS[::-1], strict=True):
                available.append(any(s & BITS[THIRD] == third and int(bool(s & BITS[own])) != sign
                                     and int(bool(s & BITS[crossed])) == sign for s in table.get(lost, [])))
            if not all(available):
                continue
            flags.add("both_aligned_cuts")
            dispositions = isolate(tables, lost, mask, sign)
            if dispositions != {"intact": [{sign}, {sign}], "omit_A": [{0, 1}, {sign}],
                                "omit_B": [{sign}, {0, 1}]}:
                continue
            flags.add("both_cuts_and_isolated_own_cross")
            if possible:
                flags.add("held_and_aligned_own_cross")
            for b, a in pairs:
                if b & BITS[THIRD] != third:
                    continue
                flags.add("fixed_U_and_aligned_own_cross")
                examples.setdefault("fixed_U_and_aligned_own_cross", report_example(b, a, lost, axes, output, representatives))
                paying = [v for v in neighbors if bool(a & BITS[v]) == bool(a & output_bit)]
                if paying:
                    flags.add("fixed_U_aligned_own_cross_same_sign_payer")
                    examples.setdefault("fixed_U_aligned_own_cross_same_sign_payer", {"neighbors": paying, **report_example(b, a, lost, axes, output, representatives)})
        if k2:
            flags.update("K2_and_" + flag for flag in sorted(flags))
        counts.update(flags)
        word_details.append({"word": word(lost, axes), "flags": sorted(flags)})
    return {"axes": axes, "output": output, "before": len(before), "after": len(after),
            "after_cut_A": len(cuts[0]), "after_cut_B": len(cuts[1]), "K2": k2,
            "contains_old_quartet": ALL_OLD_FOUR <= set(axes), "counts": counts,
            "words": word_details, "examples": examples}


def summarize(rows):
    panel_flags = Counter(flag for r in rows for flag in r["counts"])
    word_flags = Counter()
    for row in rows:
        word_flags.update(row["counts"])
    return {"panels": len(rows), "panels_containing_old_quartet": sum(r["contains_old_quartet"] for r in rows),
            "K2_panels": sum(r["K2"] for r in rows), "panel_counts": panel_flags, "signed_word_pair_counts": word_flags}


def census():
    instrument = git(DESIGN, "research/COMPOSE-GROWN-JOINS-20261206-001/instrument.md")
    assert sha256(instrument).hexdigest() == "8c46b0b1a5cefd25e6e0ba18ab760ff087b8fde19336235f3774b89d49c4775c"
    cohort, representatives = roster_inputs()
    data = tables(cohort)
    neighbors = {o: sorted({v for law in cohort["upper"] if o in law for v in law} - {o}) for o in GROWN}
    rows = [scan(axes, output, data, neighbors[output], representatives)
            for width in (5, 6, 7) for axes in combinations(NAMES, width) for output in GROWN if output in axes]
    assert len(rows) == 616
    calibration = [scan(tuple(sorted(ALL_OLD_FOUR)), output, data, neighbors[output], representatives) for output in (28, 30)]
    broad = (0, 1, 11, 28, 30)
    fixed = mask_of((0, 1))
    out = mask_of((28, 30))
    broad_before = {word(s, (28, 30)) for s in data["intact"]["before"] if s & ORIGINAL_MASK == fixed}
    broad_after = {word(s, (28, 30)) for s in data["intact"]["after"] if s & ORIGINAL_MASK == fixed}
    assert sorted(broad_before) == ["00", "01", "10", "11"] and sorted(broad_after) == ["00", "01", "10"]
    # Bits 0 through 8 set, the remaining 18 original names zero.
    base = json.loads(git(cohort["source"]["seal"], cohort["source"]["path"]))["base"]
    assert all(0 < sum(v < 9 for v in law) < 3 for law in base)
    broad_control = {"axes": broad, "complete_original_hex": "0x1ff", "lost_at_that_U": "11011",
                     "output_pair_before": sorted(broad_before), "output_pair_after": sorted(broad_after),
                     "both_cuts_still_exclude_that_word": all(
                         fixed | out not in projection(data[label]["after"], mask_of(broad)) for label in ("omit_A", "omit_B"))}
    return {"design": DESIGN, "K_receipt_commit": OLD, "measured_universe": NAMES,
            "fixed_U": "A complete assignment to all 27 originals, recorded as a bit mask", "new_draws": 0,
            "physical_neighbors": neighbors, "width_four_calibrations": calibration, "all_panels": summarize(rows),
            "by_width": {width: summarize([r for r in rows if len(r["axes"]) == width]) for width in (5, 6, 7)},
            "by_output": {o: summarize([r for r in rows if r["output"] == o]) for o in GROWN},
            "excluding_inherited_quartet": summarize([r for r in rows if not r["contains_old_quartet"]]),
            "broad_width_five_fixed_U_control": broad_control,
            "all_arity_K2_panels_with_new_losses": [r for r in rows if r["K2"] and r["counts"]],
            "panels_with_both_lower_arms_semantically_aligned": [r for r in rows if r["counts"]["fixed_U_and_aligned_own_cross"]]}


if __name__ == "__main__":
    print(json.dumps(census(), indent=2, sort_keys=True))
