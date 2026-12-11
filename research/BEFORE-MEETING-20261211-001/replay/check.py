"""Read every unwritten completed input pair before the two selected meetings."""

import argparse
import importlib.util
import json
import resource
import sys
from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path
from random import Random
from time import monotonic

from pysat.solvers import Solver


def predecessor():
    path = Path(__file__).resolve().parents[2] / "WRITTEN-CHOICES-20261211-001" / "replay" / "check.py"
    spec = importlib.util.spec_from_file_location("before_meeting_written_choices", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


WRITTEN = predecessor()
PRIOR = WRITTEN.PRIOR
BASE = PRIOR.BASE
BINDING = PRIOR.BINDING


def word_text(rows):
    return ["".join(map(str, row)) for row in sorted(rows)]


def extend(rows, a, pair, private, z):
    u, v = sorted(pair)
    return [*rows, (u, v, private), (private, a, z)]


def source_words():
    """Every assignment of a and the two old inputs has a fresh extension."""
    for a, u, v in product((0, 1), repeat=3):
        assert any(len({u, v, d}) > 1 and len({d, a, z}) > 1
                   for d, z in product((0, 1), repeat=2))


def consequences(makers, s, trials, z):
    implications = tuple((*inputs, c) for c, inputs in makers.items())
    close = BINDING.closure_service(implications)
    available = set(makers) - s
    earlier = BINDING.all_bindings(s, available, close)
    sources = defaultdict(set)
    anti_checks = 0
    for w in available:
        premises = s | {w}
        present = close(premises) & set(makers)
        omitted = {n: close(premises - {n}) for n in premises}
        for u, v in combinations(present, 2):
            pair = frozenset((u, v))
            if pair not in trials or any(pair <= smaller for smaller in omitted.values()):
                continue
            extended = BINDING.closure_service((*implications, (u, v, z)))
            # Check the positive implication, each premise deletion and the
            # reverse condition even when the new output is assumed true.
            assert z in extended(premises)
            for n in premises:
                assert z not in extended(premises - {n})
                assert n not in extended((premises - {n}) | {z})
                anti_checks += 1
            sources[pair].add(w)
    return earlier, sources, anti_checks


def partner(makers, w):
    try:
        h, steps = PRIOR.locate_h(w, makers)
    except AssertionError as error:
        condition = error.args[0]
        return ("no_maker_step" if condition[0] == "no directly related input"
                else "ambiguous_maker_step"), None, None
    if h not in makers:
        return "partner_is_not_completed", h, steps
    return "valid_partner", h, steps


def evaluate(rows):
    """Anonymous decision on the present alone. No scoring inputs are passed here."""
    readout, makers, pending = WRITTEN.decide(rows)
    ancestry, local = (readout[key] for key in ("ancestry_hidden", "local_hidden"))
    assert ancestry == local
    s = ancestry["sources"]
    a = BASE.raw_makers(rows)[2]
    claims, _ = WRITTEN.claim_pairs(makers, pending)
    completed = set(makers)
    all_pairs = {frozenset(pair) for pair in combinations(completed, 2)}
    trials = all_pairs - claims
    unused = completed - set().union(*claims)
    private = max(n for triple in rows for n in triple) + 1
    z = private + 1
    earlier, leads, anti_checks = consequences(makers, s, trials, z)
    checked_walks = {}
    results = {}
    for pair in trials:
        extra = leads.get(pair, set())
        survivors = BINDING.select(earlier | {(w, z) for w in extra})
        status = "no_arrow_to_z" if not extra else "z_not_the_sole_survivor"
        w = h = steps = None
        local_use = False
        if survivors == {z}:
            status = "ambiguous_extra_name"
            if len(extra) == 1:
                w, = extra
                if w not in checked_walks:
                    checked_walks[w] = partner(makers, w)
                status, h, steps = checked_walks[w]
                if status == "valid_partner":
                    local_use = (h, z) in WRITTEN.classify_local({**makers, z: pair}, [(h, z)])
        results[pair] = {"sources": extra, "sole": survivors == {z}, "status": status,
                         "w": w, "h": h, "steps": steps, "strong_use": local_use,
                         "unused_only": pair <= unused}
    return {"a": a, "S": s, "completed": completed, "exclusions": len(all_pairs & claims),
            "unused": unused, "earlier": earlier, "trials": results, "private": private,
            "z": z, "explicit_anti_implications": anti_checks}


def renaming_control(rows, reading, core):
    observed = sorted({n for row in rows for n in row})
    rng = Random(20261211 + len(rows) + core)
    alias = dict(zip(observed, rng.sample(observed, len(observed)), strict=True))
    copied = [tuple(alias[n] for n in row[::-1]) for row in rows]
    rng.shuffle(copied)
    other = evaluate(copied)
    assert other["a"] == alias[reading["a"]]
    for key in ("S", "completed", "unused"):
        assert other[key] == {alias[n] for n in reading[key]}
    assert other["earlier"] == {(alias[w], alias[c]) for w, c in reading["earlier"]}
    assert other["explicit_anti_implications"] == reading["explicit_anti_implications"]
    for pair, answer in reading["trials"].items():
        changed = other["trials"][frozenset(alias[n] for n in pair)]
        assert changed == {**answer, "sources": {alias[n] for n in answer["sources"]},
                           "w": alias.get(answer["w"]), "h": alias.get(answer["h"])}
    original = PRIOR.decode_roles(rows, core)
    renamed = PRIOR.decode_roles(copied, core)
    assert renamed.pairs == {frozenset(alias[n] for n in pair) for pair in original.pairs}


def summary(entries, true_pair, true_w, true_sources, target_h, offered):
    tally = Counter()
    for pair, info in entries:
        tally["trials"] += 1
        if pair in offered:
            tally["actually_offered"] += 1
        tally[info["status"]] += 1
        if true_w in info["sources"]:
            tally["same_positive_relation_with_actual_w"] += 1
        if info["sources"] == true_sources:
            tally["same_answers_on_all_ordered_pairs"] += 1
        if info["sole"]:
            tally["sole_z"] += 1
            tally["offered_sole_z"] += int(pair in offered)
        if info["status"] == "valid_partner":
            tally["offered_valid_partner"] += int(pair in offered)
        if info["strong_use"]:
            tally["direct_use"] += 1
            tally["offered_direct_use"] += int(pair in offered)
        if info["status"] == "valid_partner" and info["h"] == target_h:
            tally["same_H"] += 1
            tally["offered_same_H"] += int(pair in offered)
            tally["other_offered_same_H"] += int(pair in offered and pair != true_pair)
            if info["strong_use"]:
                tally["same_H_and_direct_use"] += 1
                tally["offered_same_H_and_direct_use"] += int(pair in offered)
                tally["other_offered_same_H_and_direct_use"] += int(pair in offered and pair != true_pair)
    return dict(tally)


def read_all(solver, names):
    result = set()
    for rest in product((0, 1), repeat=len(names) - 1):
        word = (0, *rest)
        if solver.solve(assumptions=[n if bit else -n for n, bit in zip(names, word, strict=True)]):
            result.add(word)
            result.add(tuple(1 - n for n in word))
    return result


def check_visible_words(rows, reading, true_pair, fixed_v, arriving, predecessor):
    a, z = reading["a"], reading["z"]
    beginning = (a, *sorted(reading["S"]))
    rival = frozenset((fixed_v, predecessor))
    assert rival in reading["trials"] and rival != true_pair
    words0 = BASE.formulas(extend(rows, a, true_pair, reading["private"], z))
    words1 = BASE.formulas(extend(rows, a, rival, reading["private"], z))
    comparisons = set(reading["completed"]) - reading["S"]
    one = {}
    two = {}
    with (Solver(name="glucose4", bootstrap_with=words0) as actual,
          Solver(name="glucose4", bootstrap_with=words1) as alternate,
          Solver(name="glucose4", bootstrap_with=BASE.formulas(rows)) as old):
        for w in comparisons:
            visible = (*beginning, w, z)
            original, rival_words = read_all(actual, visible), read_all(alternate, visible)
            if original != rival_words:
                one[w] = [len(original - rival_words), len(rival_words - original)]
            if w != fixed_v:
                visible = (*beginning, fixed_v, w, z)
                left, right = read_all(actual, visible), read_all(alternate, visible)
                if left != right:
                    two[w] = {"only_true": word_text(left - right), "only_rival": word_text(right - left)}
        for extra in (arriving, predecessor):
            visible = (*beginning, fixed_v, extra)
            assert read_all(actual, visible) == read_all(alternate, visible) == read_all(old, visible)
    return {"rival_pair": sorted(rival), "single_old_name_readings": len(comparisons),
            "single_differences": one, "with_V_and_one_more_old_name": len(comparisons) - 1,
            "with_V_differences": two, "two_old_names_without_z_controls": 2}


def compare(core, count):
    trace = BASE.Trace(cyclic=core == 5).line(count.bit_length())
    _, _, x = BASE.selected(count)
    first, finish = trace.birth[x].knots
    rows = sorted((k for k in trace.raw if max(k) < first[-1]), key=max)
    reading = evaluate(rows)
    renaming_control(rows, reading, core)
    actual, _, roots, _, unavailable = WRITTEN.score(rows, core)
    assert reading["S"] == roots and unavailable is None
    typed = actual.assignments[0]
    by_tag = {tag: n for n, tag in typed.signals.items()}
    target_h = by_tag[("H", count, 0)]
    v, y = trace.birth[x].inputs
    fixed_v, arriving = by_tag[v], by_tag[y]
    yp = by_tag[trace.birth[y].inputs[0]]
    true_pair = frozenset((fixed_v, arriving))

    completed_offers = {}
    for pair in actual.pairs:
        if pair <= reading["completed"]:
            assert pair in reading["trials"]
            action = PRIOR.standard_action(pair, actual)
            assert action is not None
            completed_offers[pair] = action
    assert true_pair in completed_offers and completed_offers[true_pair].target == x
    true_info = reading["trials"][true_pair]
    assert true_info["status"] == "valid_partner" and true_info["h"] == target_h and true_info["strong_use"]
    true_w = true_info["w"]
    entries = list(reading["trials"].items())
    slices = {"all": entries,
              "holding_V": [(pair, info) for pair, info in entries if fixed_v in pair],
              "holding_arrival": [(pair, info) for pair, info in entries if arriving in pair],
              "unused_only": [(pair, info) for pair, info in entries if info["unused_only"]]}
    tallies = {label: summary(items, true_pair, true_w, true_info["sources"], target_h, completed_offers)
               for label, items in slices.items()}

    # Confirm the positive full projected relations independently on literal knots.
    a, z = reading["a"], reading["z"]
    physical_checks = 0
    recorded = []
    for pair, info in entries:
        if info["sources"]:
            with Solver(name="glucose4", bootstrap_with=BASE.formulas(extend(rows, a, pair, reading["private"], z))) as sat:
                for w in info["sources"]:
                    BINDING.check_all_words(sat, (a, *sorted(roots), w, z))
                    physical_checks += 1
            recorded.append({**info, "pair": sorted(pair), "sources": sorted(info["sources"]),
                             "actual_offer": pair in completed_offers})

    failed = frozenset((by_tag[("H", 1, 0)], by_tag[("H", 2, 0)]))
    assert reading["trials"][failed]["status"] == "no_arrow_to_z"
    with Solver(name="glucose4", bootstrap_with=BASE.formulas(extend(rows, a, failed, reading["private"], z))) as sat:
        failed_names = (a, *sorted(roots), true_w, z)
        failed_read = read_all(sat, failed_names)
        assert BINDING.expected(len(failed_names)) <= set(word_text(failed_read))

    assert frozenset(first[:2]) in actual.pairs
    pending = PRIOR.decode_roles([*rows, first], core)
    assert frozenset(finish[:2]) in pending.pairs
    finished_rows = [*rows, first, finish]
    wrote = PRIOR.decide(finished_rows, a, roots)
    assert wrote["offer"] == frozenset((target_h, finish[-1])) and wrote["witness"] == true_w
    finished_offers = PRIOR.decode_roles(finished_rows, core)
    assert wrote["offer"] in finished_offers.pairs
    assert PRIOR.classify(PRIOR.standard_action(wrote["offer"], finished_offers), finished_offers) == "doubling_H"
    assert (reading["private"], z) == (first[-1], finish[-1])

    visible = check_visible_words(rows, reading, true_pair, fixed_v, arriving, yp)
    refused_rivals = [r for r in recorded if r["h"] == target_h and r["strong_use"] and not r["actual_offer"]]
    example = next((r for r in refused_rivals if r["pair"] == visible["rival_pair"]), None)
    return {
        "start": core, "T": count, "knots": len(rows), "completed_names": len(reading["completed"]),
        "all_pairs_before_exclusions": len(entries) + reading["exclusions"],
        "written_pairs_excluded": reading["exclusions"],
        "unused_names": len(reading["unused"]), "earlier_S": sorted(roots),
        "actual_meeting": sorted(true_pair), "actual_H": target_h, "actual_w": true_w,
        "actual_V": fixed_v, "actual_arriving_input": arriving, "arriving_predecessor": yp,
        "offered_pairs_total": len(actual.pairs), "offered_pairs_with_completed_inputs": [
            {"pair": sorted(pair), "action": act.action, "target": act.target,
             "trial_status": reading["trials"][pair]["status"], "trial_H": reading["trials"][pair]["h"],
             "direct_use": reading["trials"][pair]["strong_use"]} for pair, act in
            sorted(completed_offers.items(), key=lambda entry: sorted(entry[0]))
        ],
        "tallies": tallies, "answers": sorted(recorded, key=lambda r: r["pair"]),
        "fixed_V_predecessor_strong_refused_rival": example,
        "failed_trial": {"pair": sorted(failed), "with_actual_w_allowed_words": len(failed_read),
                         "designated_exclusions_present": sorted(
                             set(BINDING.expected(len(failed_names))) & set(word_text(failed_read)))},
        "actual_finished_product_and_partner": sorted(wrote["offer"]),
        "positive_words_verified_on_physical_knots": physical_checks,
        "explicit_anti_implications_checked": reading["explicit_anti_implications"],
        "larger_observation_control": visible,
    }


def main():
    settings = argparse.ArgumentParser(description=__doc__)
    settings.add_argument("--pilot", action="store_true")
    config = settings.parse_args()
    start = monotonic()
    source_words()
    cases = [(5, 4)] if config.pilot else list(product((5, 6), (4, 8)))
    results = [compare(core, count) for core, count in cases]
    process = Path("/proc/self/status").read_text().splitlines()
    resident = next(int(line.split()[1]) for line in process if line.startswith("VmHWM:"))
    print(json.dumps({"cases": results, "seconds": round(monotonic() - start, 3),
                      "address_space_cap_bytes": resource.getrlimit(resource.RLIMIT_AS)[0],
                      "peak_resident_kib": resident}, indent=2))


if __name__ == "__main__":
    main()
