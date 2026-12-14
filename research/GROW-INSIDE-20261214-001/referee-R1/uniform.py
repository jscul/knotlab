"""Replay the uniform inside weighting on the independent decision-diagram law."""

import argparse
from collections import Counter
from fractions import Fraction
import json
from math import prod
from pathlib import Path
from random import Random
from statistics import mean
import sys


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "DEEP-PARTS-20261214-001" / "referee-R1"))
from draw import record_step
from factor_audit import factor_masks
from law import BDD, raw_step, seed_part


def fresh_six(t):
    return tuple(range(21 + 6 * (t - 1), 27 + 6 * (t - 1)))


def pay(parts, acted, x, y, fresh):
    successor = record_step(acted, x, y, fresh)
    assert set().union(*(set(part.names) for part in successor)) == (
        set(acted.names) - {x, y}) | set(fresh)
    assert sum(len(part.names) for part in successor) == len(acted.names) + 4
    return [part for part in parts if part is not acted] + successor


def start():
    parts = [seed_part()]
    parts = pay(parts, parts[0], 1, 2, tuple(range(9, 15)))
    acted = next(part for part in parts if 3 in part.names)
    return pay(parts, acted, 3, 4, tuple(range(15, 21)))


def stored_joint(block):
    if len(block.groups) <= 1:
        return False
    if all(len(group) == 1 for group in block.groups):
        return not block.plain_mixed
    return True


def condition_rank(entry):
    _, block = entry
    return len(block.names), block.word_count


def census(parts, check_counts, audit):
    stored, exact, all_factors = [], [], []
    for part in parts:
        for block in part.blocks:
            if block not in audit:
                audit[block] = tuple((factor, factor.joint) for factor in block.factor())
            factors = audit[block]
            check_counts["stored block observations"] += 1
            check_counts["stored blocks above eight variables"] += len(block.groups) > 8
            check_counts["stored blocks requiring a Cartesian split"] += len(factors) > 1
            is_joint = stored_joint(block)
            if is_joint:
                stored.append((part, block))
            check_counts["stored blocks differing in joint status"] += is_joint != any(
                joint for _, joint in factors)
            for factor, joint in factors:
                all_factors.append(factor)
                if joint:
                    exact.append((part, factor))
    stored.sort(key=condition_rank, reverse=True)
    exact.sort(key=condition_rank, reverse=True)
    return stored, exact, all_factors


def exceeds_limit(block, x, y, limit=22):
    gx = next(group for group in block.groups if x in group)
    gy = next(group for group in block.groups if y in group)
    arity = len(block.groups)
    if gx == gy:
        return arity + len(gx) - 3 > limit
    for group in (gx, gy):
        if len(group) >= 3 and arity + 1 > limit:
            return True
        arity += len(group) >= 4
    return False


def signature(block):
    fibers = {group[0]: (1, 1) for group in block.groups}
    counts = []
    for group in block.groups:
        fibers[group[0]] = (0, 1)
        counts.append((len(group), sum(BDD.parity_counts(block.root, fibers))))
        fibers[group[0]] = (1, 1)
    return str((len(block.groups), block.word_count, block.parities, tuple(sorted(counts))))


def classify_step(old, x, y, fresh, old_exact, exact, all_factors):
    survivors = set(old.names) - {x, y}
    joint_successors = [block for _, block in exact if survivors.intersection(block.names)]
    fragments = [block for block in all_factors if survivors.intersection(block.names)]
    assert set().union(*(set(block.names) for block in fragments)).issuperset(survivors)
    best = exact[0][1] if exact else None
    overlap = len(survivors.intersection(best.names)) if best else 0
    unchanged_other = best is not None and any(
        block is not old and set(block.names) == set(best.names)
        and block.physical_root() == best.physical_root() for _, block in old_exact)
    surviving_joint = len(joint_successors)
    selected = best is not None
    carries_all = best is not None and survivors.issubset(best.names)
    carries_fresh = bool(best and set(fresh).issubset(best.names))
    if not selected:
        event = "no joint factor"
    elif not overlap:
        event = "switch while a joint descendant remains" if surviving_joint else "disjoint replacement"
    elif surviving_joint > 1:
        event = "split into joint descendants"
    elif carries_all:
        event = "all surviving names in selected joint factor"
    else:
        event = "some surviving names left the selected joint factor"
    released = survivors - set(best.names) if best else set()
    opposite = len(released) == 2 and any(
        set(block.names) == released and block.physical_counts == (0, 2)
        for block in fragments)
    return {
        "event": event,
        "joint_descendants": surviving_joint,
        "joint_descendants_with_two_old_names": sum(
            len(survivors.intersection(block.names)) >= 2 for block in joint_successors),
        "fragments": len(fragments),
        "old_names_retained": overlap,
        "carries_all_survivors": carries_all,
        "carries_fresh_six": carries_fresh,
        "releases_opposite_pair": opposite,
        "selected_was_unchanged_joint": unchanged_other,
        "widest_tied_on_width": bool(best and len(exact) > 1 and len(exact[1][1].names) == len(best.names)),
        "widest_tied_on_width_and_words": bool(best and len(exact) > 1
            and len(exact[1][1].names) == len(best.names) and exact[1][1].word_count == best.word_count),
    }


def describe(block):
    return {"groups": block.groups, "words": block.word_count, "parities": block.parities}


def factors_checked(block):
    factors = block.factor()
    assert prod(factor.word_count for factor in factors) == block.word_count
    word_table_checked = len(block.groups) <= 24 and block.word_count <= 250_000
    if word_table_checked:
        indices = {group: i for i, group in enumerate(block.groups)}
        masks = [sum(1 << indices[group] for group in factor.groups) for factor in factors]
        assert tuple(sorted(masks)) == factor_masks(block.words, len(block.groups))
    return {"relation": describe(block), "Cartesian factors": [describe(factor) for factor in factors],
            "independent word table checked": word_table_checked}


def whole_relation(blocks, parity):
    names = [name for block in blocks for name in block.names]
    result = BDD.parity(names, parity)
    for block in blocks:
        result = BDD.and_(result, block.physical_root())
    return result


def check_witness(acted, x, y, fresh, next_parts):
    raw, parity = raw_step(acted, x, y, fresh)
    changed_names = (set(acted.names) - {x, y}) | set(fresh)
    after = 1
    for part in next_parts:
        if changed_names.intersection(part.names):
            assert changed_names.issuperset(part.names)
            after = BDD.and_(after, whole_relation(part.blocks, part.parity))
    assert after == whole_relation(raw, parity)
    return factors_checked(raw[-1])


def history(rng, tails, steps, tally, examples, rare_cases, *, match_limit, sample):
    parts = start()
    audit = {}
    before, before_exact, _ = census(parts, tally, audit)
    assert len(before) == 1 and len(before[0][1].names) == 10
    assert before[0][1].word_count == 30
    capped, complete, signatures, paid = [], [], set(), []
    first_censor = None
    for t in range(1, steps + 1):
        acted, old = before[0]
        fresh = fresh_six(t)
        x, y = rng.sample(old.names, 2)
        paid.append([x, y])
        if match_limit and first_censor is None and exceeds_limit(old, x, y):
            capped.append({"t": t - 1, "end": "size limit"})
            first_censor = t
            rng = tails
        next_parts = pay(parts, acted, x, y, fresh)
        after, after_exact, all_factors = census(next_parts, tally, audit)
        tally["births"] += 1
        old_reader = after[0][1] if after else None
        exact_reader = after_exact[0][1] if after_exact else None
        changed_widest = old_reader is not exact_reader
        tally["births with differing widest factor"] += changed_widest
        event = classify_step(old, x, y, fresh, before_exact, after_exact, all_factors)
        event["t"] = t
        if after_exact:
            block = after_exact[0][1]
            event["width"] = len(block.names)
            event["change"] = len(block.names) - len(old.names)
            event["variables"] = len(block.groups)
        else:
            event["end"] = "dissolved"
        complete.append(event)
        rare = event["event"] in ("split into joint descendants", "disjoint replacement",
                                 "switch while a joint descendant remains")
        first_example = event["event"] not in examples and event["event"] != "all surviving names in selected joint factor"
        if rare or first_example:
            witness = {"sample": sample, "t": t, "payments": paid[:], "fresh": fresh,
                "past size limit": first_censor is not None,
                "before_selected": describe(old), "other_old_joint_factors": [
                    describe(block) for _, block in before_exact if block is not old],
                "after_joint_factors": [describe(block) for _, block in after_exact],
                "after_factors_with_old_names": [describe(block) for block in all_factors
                    if set(block.names).intersection(set(old.names) - {x, y})],
                "raw changed block and verified factors": check_witness(acted, x, y, fresh, next_parts),
                "reading": event,
            }
            if rare:
                rare_cases.setdefault(event["event"], []).append(witness)
            if first_example:
                examples[event["event"]] = witness
        if changed_widest:
            rare_cases.setdefault("stored widest differs from exact widest", []).append({
                "sample": sample, "t": t, "payments": paid[:], "fresh": fresh,
                "stored widest verified factors": factors_checked(old_reader) if old_reader else None,
                "exact widest": describe(exact_reader) if exact_reader else None,
            })
        if match_limit and first_censor is None:
            if not after:
                capped.append({"t": t, "width": 0, "end": "dissolved"})
            else:
                block = after[0][1]
                sig = signature(block)
                capped.append({"t": t, "width": len(block.names), "vars": len(block.groups),
                    "words": block.word_count, "groups": sum(len(group) > 1 for group in block.groups),
                    "parts": len(next_parts), "new_sig": sig not in signatures, "sig": sig})
                signatures.add(sig)
        if not after_exact:
            break
        before, before_exact, parts = after, after_exact, next_parts
        # Subsequent payments use the exact condition. Where stored and exact
        # differ before the limit, the comparison below exposes that divergence.
        if first_censor is not None or not match_limit:
            before = before_exact
    return capped, complete, first_censor


def summarize(rows, steps):
    endings = Counter(tr[-1].get("end", "through horizon") for tr in rows)
    sizes = {}
    events = Counter()
    increments = Counter()
    named_checks = Counter()
    increments_by_event = {}
    survival = Fraction(1)
    risks = []
    for t in range(1, steps + 1):
        present = [row for tr in rows for row in tr if row["t"] == t and row.get("end") != "size limit"]
        died = sum(row.get("end") == "dissolved" for row in present)
        active = [row for row in present if "end" not in row]
        width = [row["width"] for row in active]
        if width:
            sizes[t] = [len(width), min(width), mean(width), max(width)]
        if present:
            survival *= 1 - Fraction(died, len(present))
            risks.append({"birth": t, "risk": len(present), "dissolved": died,
                          "hazard": died / len(present), "survival": float(survival)})
        events.update(row["event"] for row in present if "event" in row)
        increments.update(row["change"] for row in active)
        for row in active:
            increments_by_event.setdefault(row["event"], Counter())[row["change"]] += 1
        for row in present:
            for flag in ("carries_all_survivors", "carries_fresh_six", "releases_opposite_pair",
                         "selected_was_unchanged_joint", "widest_tied_on_width", "widest_tied_on_width_and_words"):
                named_checks[flag] += bool(row.get(flag))
            if "event" in row:
                named_checks["more than one fragment retaining old names"] += row["fragments"] > 1
                named_checks["multiple joint descendants"] += row["joint_descendants"] > 1
                named_checks["no joint descendant with any old name"] += row["joint_descendants"] == 0
                named_checks["no joint descendant with two old names"] += row["joint_descendants_with_two_old_names"] == 0
                named_checks["width plus two with an opposite pair released"] += (
                    row.get("change") == 2 and row["releases_opposite_pair"] and row["carries_fresh_six"])
                named_checks["width plus four with all surviving names and fresh six"] += (
                    row.get("change") == 4 and row["carries_all_survivors"] and row["carries_fresh_six"])
    return {"endings": endings, "widths": sizes, "risks": risks, "events": events,
            "increments": increments, "named_checks": named_checks,
            "increments_by_event": increments_by_event,
            "median_dissolution_birth": next((row["birth"] for row in risks if row["survival"] <= 0.5), None)}


def matched_window(complete, censor):
    if censor:
        return complete[:censor - 1] + [{"t": censor - 1, "end": "size limit"}]
    return complete


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs", type=int, default=200)
    parser.add_argument("--steps", type=int, default=30)
    parser.add_argument("--seed", type=int, default=11)
    parser.add_argument("--tails-seed", type=int, default=20261214)
    parser.add_argument("--independent", action="store_true")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    rng, tails = Random(args.seed), Random(args.tails_seed)
    recorded = None
    if not args.independent and args.seed == 11 and args.steps == 30 and args.runs <= 200:
        recorded = json.loads((HERE.parent / "results" / "uniform_11_200_30.json").read_text())[:args.runs]
    capped, complete, monitored = [], [], []
    tally, examples, rare_cases = Counter(), {}, {}
    agreement = Counter()
    signatures = set()
    extra_dissolutions = []
    for i in range(1, args.runs + 1):
        original, actual, censor = history(
            rng, tails, args.steps, tally, examples, rare_cases,
            match_limit=not args.independent, sample=i)
        complete.append(actual)
        if not args.independent:
            capped.append(original)
            monitored.append(matched_window(actual, censor))
            signatures.update(row["sig"] for row in original if "sig" in row)
            if censor and actual[-1].get("end") == "dissolved":
                extra_dissolutions.append([i, censor, actual[-1]["t"]])
            if recorded is not None:
                target = recorded[i - 1]
                if original != target and "first_mismatch" not in examples:
                    examples["first_mismatch"] = {"sample": i, "actual": original, "record": target}
                agreement["trajectories"] += original == target
                agreement["equal rows"] += sum(a == b for a, b in zip(original, target))
                agreement["record rows"] += len(target)
    result = {"seed": args.seed, "tails_seed": args.tails_seed, "runs": args.runs, "steps": args.steps,
              "exact_audit": tally, "witnesses": examples, "all unusual transitions": rare_cases,
              "complete": summarize(complete, args.steps)}
    if capped:
        result.update({"capped": summarize(monitored, args.steps), "matching": agreement,
                       "distinct_signatures": len(signatures), "extra_dissolutions": extra_dissolutions})
    if args.out:
        args.out.write_text(json.dumps(result, indent=2) + "\n")
    plain = {name: value for name, value in result.items() if name not in (
        "witnesses", "all unusual transitions", "capped", "complete", "extra_dissolutions")}
    plain["witnesses"] = {name: [entry["sample"], entry.get("t")] for name, entry in examples.items()}
    for key in ("capped", "complete"):
        if key in result:
            plain[key] = {name: value for name, value in result[key].items() if name not in ("risks", "widths")}
    print(json.dumps(plain, indent=2))


if __name__ == "__main__":
    main()
