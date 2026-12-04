"""Replay the two sealed records independently, without generating further histories."""

import argparse
from collections import Counter
import gzip
from hashlib import sha256
import json
from random import Random
import subprocess

from pysat.solvers import Glucose3

from engine import (CONTINUATION_SEED, HERE, HORIZON, INPUTS, MAX_CASES, ROOT, SEED, atomic_record,
                    compare_domains, continuation_from, exact, history, local_words, projected_holder, read,
                    seed_one)


SCOPE = HERE.parent.name
ARTIFACT = ROOT / "artifacts" / SCOPE / (SCOPE + "-E001_first_determination")
SELECTION_COMMIT = "d3a71c44f4e2bda1d0fee2eb6839df9cb165b07b"
CONTINUATION_COMMIT = "aedfd8d2f0fd90ac1680c7e7476115119eb1ef6c"
SELECTED = ARTIFACT / "selection/selected.json"
FIRST_USE = ARTIFACT / "continuation/first_use.json"
SELECTED_SHA = "1f00a5a220dbb63f7e7e7d2657acb8da745e6b08ad29678380e28ce2ed43ccbf"
FIRST_USE_SHA = "bbf0430942ac382839ecd7347e5c5b6d24b5f263d3416fbb516ae6dfa513a3f1"


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, check=True, capture_output=True).stdout


def sealed(path, commit, expected):
    blob = git("show", f"{commit}:{path.relative_to(ROOT)}")
    if sha256(blob).hexdigest() != expected or path.read_bytes() != blob:
        raise ValueError(f"A committed source differs from its supplied digest: {path}")
    return blob


def selected_start():
    selected = json.loads(sealed(SELECTED, SELECTION_COMMIT, SELECTED_SHA))
    base, births = seed_one(), exact.raw_knots(selected["births"])
    if (base != exact.raw_knots(selected["base"]) or exact.stamp(base) != selected["base_sha256"]
            or exact.stamp(births) != selected["births_sha256"]
            or exact.stamp(base + births) != selected["prefix_stage_sha256"] or len(births) != selected["determining_birth"]
            or list(births[-1]) != selected["determining_knot"] or selected["seed"] != SEED + selected["history_index"]):
        raise ValueError("The sealed selected prefix has inconsistent source, position or ordered roster")
    return selected, base, births


def rank():
    selected, base, selected_births = selected_start()
    for name, checksum in selected["source_hashes"].items():
        sealed(ROOT / name, SELECTION_COMMIT, checksum)
    manifest_path = ROOT / selected["ranked_receipt"]
    manifest = json.loads(sealed(manifest_path, SELECTION_COMMIT, selected["ranked_receipt_sha256"]))
    winner = selected["history_index"]
    if ((manifest["seed_base"], manifest["maximum_histories"], manifest["max_accepted_births_per_history"],
         tuple(manifest["original_names"])) != (SEED, MAX_CASES, HORIZON, INPUTS)
            or len(manifest["histories"]) != winner + 1):
        raise ValueError("The sealed receipt omits an earlier seed or differs from the frozen register")
    rows = []
    for index, item in enumerate(manifest["histories"]):
        name = ROOT / item["receipt"]
        blob = sealed(name, SELECTION_COMMIT, item["sha256"])
        raw = json.loads(gzip.decompress(blob))
        if (index != item["history_index"] or name != ARTIFACT / "selection/rank" / f"h{index:04d}.json.gz"
                or any(raw[k] != item[k] for k in ("history_index", "seed", "accepted_births", "tied_holders"))):
            raise ValueError("The ordered manifest and an archived row disagree")
        births, audit = history(base, index, raw)
        if bool(audit["first_boundary_candidates"]) != (index == winner):
            raise ValueError("An independently verified candidate changes the selected history")
        if index == winner:
            if ((name, item["sha256"]) != (ROOT / selected["exclusion_certificate"], selected["exclusion_certificate_sha256"])
                    or births != selected_births or raw["tied_holders"] != selected["tied_holders"]
                    or raw["tied_holders"][0] != selected["holder"]
                    or audit["first_boundary_candidates"][0]["introduced"] != selected["holder_birth"]):
                raise ValueError("The independent lexicographic choice differs from the sealed selection")
        rows.append(audit)
    return {"selection_commit": SELECTION_COMMIT, "selection_sha256": SELECTED_SHA,
            "parent_stage_sha256": selected["prefix_stage_sha256"], "sealed_source_files_verified": len(selected["source_hashes"]),
            "histories": len(rows), "accepted_births": sum(r["gate"]["prefixes_certified_including_start"] - 1 for r in rows),
            "earlier_terminal_grown_names_covered": sum(r["terminal_twins"]["covered_names"] for r in rows[:-1]),
            "earlier_terminal_full_state_pairs_checked": sum(r["terminal_twins"]["pairs"] for r in rows[:-1]),
            "ranked": rows}


def original_base_count(base):
    # A bit in each lane represents one assignment of the first 18 names.
    width = 18
    lanes = 1 << width
    full = (1 << lanes) - 1
    variable = []
    for i in range(width):
        run = 1 << i
        value = ((1 << run) - 1) << run
        while 2 * run < lanes:
            value |= value << (2 * run)
            run *= 2
        variable.append(value)
    count = 0
    for rest in range(1 << (len(INPUTS) - width)):
        columns = variable + [full if rest & (1 << j) else 0 for j in range(len(INPUTS) - width)]
        valid = full
        for a, b, c in base:
            valid &= (columns[a] ^ columns[b]) | (columns[a] ^ columns[c])
            if not valid:
                break
        count += valid.bit_count()
    return count


def published_rows(filename, digest):
    raw = gzip.decompress((ARTIFACT / "inputs" / filename).read_bytes())
    if sha256(raw).hexdigest() != digest:
        raise ValueError(f"The published input ledger does not have its stated digest: {filename}")
    return json.loads(raw)


def joined_word_rows(stage, before, holder, joining):
    rows = []
    with Glucose3(bootstrap_with=list(exact.nae(stage))) as solver:
        for raw, signs in sorted(before.items()):
            share = exact.pins(INPUTS, exact.as_word(raw, INPUTS))
            possible = [0, 0]
            for polarity in (0, 1):
                if signs & (1 << polarity):
                    pins = share + exact.pins((holder,), str(polarity))
                    possible[polarity] = sum(1 << i for i, word in enumerate(exact.ALL3)
                                             if solver.solve(assumptions=pins + exact.pins(joining, word)))
                    if not possible[polarity]:
                        raise ValueError("A realized holder sign has no independently feasible joined word")
            rows.append([raw, *possible])
    return rows


def comparison_counts(rows, allowed, all_base):
    counts = Counter((bool(left) + 2 * bool(right), bool(left & allowed) + 2 * bool(right & allowed))
                     for _, left, right in rows)
    counts[0, 0] = all_base - len(rows)
    return [{"old_holder_mask": old, "new_holder_mask": new, "original_words": count}
            for (old, new), count in sorted(counts.items())]


def fresh_126_counts(stage, input_to_holder):
    # The actual older ports are original 3 and the already determined holder 27.
    counts = Counter()
    with Glucose3(bootstrap_with=list(exact.nae(stage))) as solver:
        for raw, sign_mask in input_to_holder.items():
            if sign_mask not in (1, 2):
                raise ValueError("The use was expected to have a unique older holder sign")
            old = (raw >> 3) & 1
            holder = sign_mask - 1
            expected = (1 - old,) if old == holder else (0, 1)
            pins = exact.pins(INPUTS, exact.as_word(raw, INPUTS)) + exact.pins((27,), str(holder))
            allowed = tuple(bit for bit in (0, 1) if solver.solve(assumptions=pins + exact.pins((126,), str(bit))))
            if allowed != expected:
                raise ValueError("The actual fresh third does not follow the two older values")
            counts[{(0,): "only_zero", (1,): "only_one", (0, 1): "both"}[allowed]] += 1
    return dict(counts)


def suffix_draws(base, suffix, record):
    """Check the actual rejected as well as accepted raw offers on the sealed stream."""
    stage = base
    rng = Random(CONTINUATION_SEED)
    offers = []
    intended = iter(suffix)
    desired = next(intended, None)
    gate = exact.prior().previous_gate()
    for _ in range(record["registered_counts"]["raw_offers"]):
        a, b = rng.choice(sorted(exact.such_pairs(stage)))
        width = max(exact.names(stage)) + 1
        c = rng.randrange(width) if rng.random() < 0.9 else width
        proposal = tuple(sorted((a, b, c)))
        if c in (a, b) or proposal in stage:
            offers.append({"offer": proposal, "outcome": "repeat"})
            continue
        if desired is None:
            raise ValueError("The registered stream kept proposing after the recorded stop")
        verdict = gate(stage + (proposal,))
        accepted = verdict["passes"]
        if accepted != (proposal == desired):
            raise ValueError("The independent gate changes the first accepted offer in draw order")
        offers.append({"offer": proposal, "outcome": "accepted" if accepted else "refused", "gate": verdict})
        if accepted:
            stage += (desired,)
            desired = next(intended, None)
    if desired is not None:
        raise ValueError("The frozen stream did not finish at the recorded accepted endpoint")
    return offers


def continuation():
    selected, base, births = selected_start()
    if git("rev-parse", CONTINUATION_COMMIT + "^").decode().strip() != SELECTION_COMMIT:
        raise ValueError("The continuation is not a direct successor of the selection seal")
    if git("ls-tree", SELECTION_COMMIT, "--", str(FIRST_USE.relative_to(ROOT))):
        raise ValueError("The first-use record already existed at the selection seal")
    sealed(SELECTED, CONTINUATION_COMMIT, SELECTED_SHA)
    data = json.loads(sealed(FIRST_USE, CONTINUATION_COMMIT, FIRST_USE_SHA))
    full = exact.raw_knots(data["births"])
    holder = selected["holder"]
    if (exact.raw_knots(data["base"]) != base or full[:len(births)] != births
            or (data["holder"], data["determined_at"], data["selection_seed"], data["selection_commit"], data["selection_sha256"])
            != (holder, len(births), selected["seed"], SELECTION_COMMIT, SELECTED_SHA)):
        raise ValueError("The continuation was not generated from the exact selected case")
    suffix = full[len(births):]
    receipt = continuation_from(base, births, holder, suffix, data)
    receipt["raw_draw_order_and_gate"] = suffix_draws(base + births, suffix, data)
    return selected, base, births, data, full, receipt


def domain():
    selected, base, births, data, full, receipt = continuation()
    holder = selected["holder"]
    pre, determined = base + births[:-1], base + births
    before = projected_holder(pre, holder)
    after = projected_holder(determined, holder)
    summary = read(ARTIFACT / "inputs/summary.json")
    later = read(ARTIFACT / "inputs/followup.json")
    all_base = original_base_count(base)
    raw = joined_word_rows(pre, before, holder, births[-1])
    if (all_base != summary["starting_layer_words"] or comparison_counts(raw, 126, all_base) != summary["before_after"]
            or any(comparison_counts(raw, allowed, all_base) != summary["one_clause_controls"][condition]
                   for condition, allowed in (("forbid_000_only", 254), ("forbid_111_only", 127)))
            or raw != published_rows("words.json.gz", summary["words_uncompressed_sha256"])):
        raise ValueError("The independent projected input and determining-word ledger differs")
    ledger = [[word, signs, after.get(word, 0)] for word, signs in sorted(before.items())]
    if ledger != published_rows("original_inputs.json.gz", summary["original_inputs_uncompressed_sha256"]):
        raise ValueError("The original input ledger differs by actual word or holder sign")
    pairs = local_words(pre, holder, births[-1])
    if [[int(pair[k], 2) for k in ("left", "right")] for pair in pairs] != summary["boundary_word_pairs"]:
        raise ValueError("The exact oriented paired-word projection differs")
    earliest_use = data["use"]
    endpoint = base + full
    pre_use = endpoint[:-1] if earliest_use else endpoint
    at_use = projected_holder(pre_use, holder)
    followup = projected_holder(endpoint, holder)
    followup_ledger = [[word, after[word], at_use.get(word, 0), followup.get(word, 0)] for word in sorted(after)]
    if not earliest_use:
        followup_ledger = [row[:-1] for row in followup_ledger]
    if followup_ledger != published_rows(later["words_file"], later["words_uncompressed_sha256"]):
        raise ValueError("The continuation input ledger differs by actual word or holder sign")
    if earliest_use and (holder, full[-1]) == (27, (3, 27, 126)):
        receipt["fresh_126_fixed_original_inputs"] = fresh_126_counts(endpoint, at_use)
    return {"selection_sha256": SELECTED_SHA, "continuation_sha256": FIRST_USE_SHA, "commit_is_direct_successor": True,
            "starting_layer_original_words": all_base, "domains_at_determination": compare_domains(before, after),
            "all_prior_word_pair_rows_verified": len(raw), "all_followup_input_rows_verified": len(followup_ledger),
            "single_clause_controls_reproduced": True, "local_opposing_word_pairs": pairs, "continuation": receipt,
            "domains_selection_to_pre_use": compare_domains(after, at_use), "domains_across_use": compare_domains(at_use, followup)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("rank", "domain"))
    phase = parser.parse_args().phase
    result = (rank if phase == "rank" else domain)()
    output = HERE / ({"rank": "rank.json", "domain": "raw.json"}[phase])
    atomic_record(output, result)
    print(output)


if __name__ == "__main__":
    main()
