"""Exact counterfactuals for one offered knot after 192 recorded births.

At a fixed ambiguous input word and output value, an offered NAE knot rules
out that value exactly when its three names agree in every realizing state.
Two conditional equality partitions therefore screen the entire pair menu.
"""

import argparse
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import hashlib
import importlib.util
from itertools import combinations, product
import json
from pathlib import Path
import sys

from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PREVIOUS = "REUSE-GROWN-20261203-001"
SOURCE = ROOT / "artifacts" / PREVIOUS / f"{PREVIOUS}-E001_free_births" / "witness_grown.json"
DEST = ROOT / "artifacts" / HERE.parent.name / HERE.name / "birth193" / "offers.json"
SUPPORT = (4, 8, 13, 14, 16)
TARGET = 37
EXPECTED_SOURCE_DIGEST = "498a6e193762e5d808c6988e3746cf4926f52447ded102cc50afd8f777b0cb41"


@lru_cache(maxsize=1)
def source():
    data = json.loads(SOURCE.read_text())
    births = tuple(map(tuple, data["births"]))
    digest = hashlib.sha256(json.dumps(births, separators=(",", ":")).encode("ascii")).hexdigest()
    if digest != EXPECTED_SOURCE_DIGEST or births[192] != (43, 51, 64):
        raise ValueError("archived source or birth changed")
    return tuple(map(tuple, data["base"])) + births[:192], births[192]


def clauses(knots):
    for knot in knots:
        values = tuple(v + 1 for v in knot)
        yield values
        yield tuple(-v for v in values)


def input_pins(word):
    return [v + 1 if bit == "1" else -v - 1 for v, bit in zip(SUPPORT, word)]


def model_int(solver):
    return sum(1 << (v - 1) for v in solver.get_model() if v > 0)


def read_word(mask):
    return "".join(str((mask >> v) & 1) for v in SUPPORT)


def check_mask(mask, knots, word, bit):
    if read_word(mask) != word or (mask >> TARGET) & 1 != bit:
        raise AssertionError("incorrect five-input word or output")
    if any((mask >> a) & 1 == (mask >> b) & 1 == (mask >> c) & 1 for a, b, c in knots):
        raise AssertionError("counterexample violates an offered knot")


def relation(knots):
    table = {}
    twins = {}
    with Solver(name="m22", bootstrap_with=clauses(knots)) as s:
        for bits in product("01", repeat=len(SUPPORT)):
            word = "".join(bits)
            pair = {}
            for bit in (0, 1):
                if s.solve(assumptions=[*input_pins(word), TARGET + 1 if bit else -TARGET - 1]):
                    mask = model_int(s)
                    check_mask(mask, knots, word, bit)
                    pair[bit] = hex(mask)
            table[word] = list(pair)
            if len(pair) == 2:
                twins[word] = list(pair.values())
    return table, twins


def equality_fibres(knots, old_names, word, bit):
    pins = [*input_pins(word), TARGET + 1 if bit else -TARGET - 1]
    parts = [tuple(old_names)]
    witnesses = []
    queries = 0
    with Solver(name="m22", bootstrap_with=clauses(knots)) as s:
        if not s.solve(assumptions=pins):
            raise ValueError("cannot compare names on an empty family of states")
        while True:
            counterexample = None
            for group in parts:
                a = group[0] + 1
                for v in group[1:]:
                    b = v + 1
                    for signs in ((a, -b), (-a, b)):
                        queries += 1
                        if s.solve(assumptions=[*pins, *signs]):
                            counterexample = model_int(s)
                            break
                    if counterexample is not None:
                        break
                if counterexample is not None:
                    break
            if counterexample is None:
                break
            check_mask(counterexample, knots, word, bit)
            witnesses.append(hex(counterexample))
            parts = [part for group in parts for value in (0, 1)
                     if (part := tuple(v for v in group if (counterexample >> v) & 1 == value))]
    return {"output": bit, "input_word": word, "classes": sorted(parts),
            "separating_states_hex": witnesses, "exact_inequality_queries": queries}


@lru_cache(maxsize=1)
def issued_gate():
    path = ROOT / "research/HOLD-STRICT-20261203-001/referee-R1/gate.py"
    name = "_birth193_referee_gate"
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module.check_gate


def read_offer(offer):
    prefix, _ = source()
    knots = (*prefix, offer)
    gate = issued_gate()(knots, stop_on_failure=True)
    table, twins = relation(knots)
    return {"offer": offer, "legal": gate.passed, "reason": gate.reason, "ties": gate.ties[:1],
            "other_shapes": gate.bonds[:1], "unlaid_knot": gate.missing[:1],
            "input_words": sum(bool(values) for values in table.values()),
            "determined": not twins and any(table.values()), "table": table,
            "post_ambiguity_witnesses_hex": twins}


def catalogue():
    prefix, actual = source()
    old_names = sorted({x for k in prefix for x in k})
    fresh = max(old_names) + 1
    laid = {tuple(sorted(k)) for k in prefix}
    held_pairs = {p for k in laid for p in combinations(k, 2)}
    actual_pairs = sorted(p for p in combinations(actual, 2) if p in held_pairs)
    def offers(pairs):
        return {tuple(sorted((*pair, x))) for pair in pairs for x in [*old_names, fresh]
                if x not in pair} - laid
    same = offers(actual_pairs)
    everyone = offers(held_pairs)
    table, twins = relation(prefix)
    ambiguous = sorted(twins)
    if len(ambiguous) != 2 or any(a == b for a, b in zip(*ambiguous)):
        raise AssertionError("expected one complementary pair of ambiguous inputs")
    word = ambiguous[0]
    fibres = [equality_fibres(prefix, old_names, word, bit) for bit in (0, 1)]
    eliminating = []
    for f in fibres:
        # A new third can always be given the opposite of the first old name.
        eliminating.append({t for group in f["classes"] for t in combinations(group, 3)} & everyone)
    qualifiers = eliminating[0] | eliminating[1]
    return prefix, actual, old_names, fresh, held_pairs, actual_pairs, same, everyone, table, twins, fibres, qualifiers


@lru_cache(maxsize=1)
def fast_gate():
    sys.path.insert(0, str(ROOT / "experiments" / PREVIOUS / f"{PREVIOUS}-E001_free_births"))
    from growth import faithful
    return faithful


def broad_offer(offer):
    prefix, _ = source()
    stage = (*prefix, offer)
    if not fast_gate()(stage):
        return offer, False, None
    table, twins = relation(stage)
    if twins or not any(table.values()):
        raise AssertionError("a conditional equality certificate did not remove the ambiguous word")
    return offer, True, table


def compare(table, actual, prior):
    reached = {w for w, vs in table.items() if vs}
    common = sorted(w for w in reached if actual[w])
    return {"common_words": len(common), "different_on_common": [w for w in common if table[w] != actual[w]],
            "input_words_lost": sorted(w for w in prior if prior[w] and not table[w]),
            "remaining_input_words": len(reached)}


def run(workers):
    prefix, actual, old_names, fresh, held_pairs, actual_pairs, same, everyone, prior, twins, fibres, possible = catalogue()
    actual_table, actual_twins = relation((*prefix, actual))
    if actual_twins:
        raise ValueError("the recorded birth did not determine 37")
    with ProcessPoolExecutor(max_workers=workers) as pool:
        same_rows = list(pool.map(read_offer, sorted(same), chunksize=1))
        broad = dict((offer, (ok, table)) for offer, ok, table in pool.map(broad_offer, sorted(possible), chunksize=4))
    same_winners = []
    for row in same_rows:
        k = row["offer"]
        if row["determined"] != (k in possible):
            raise AssertionError("direct table disagreed with the conditional equality partition")
        if k in possible and broad[k][0] != row["legal"]:
            raise AssertionError("two exact gate readers disagree")
        if row["legal"] and row["determined"]:
            row["comparison_to_actual"] = compare(row["table"], actual_table, prior)
            same_winners.append(k)
    broad_winners = [{"offer": k, "comparison_to_actual": compare(table, actual_table, prior)}
                     for k, (ok, table) in broad.items() if ok]
    fresh_control = []
    for a, b in actual_pairs:
        k = (a, b, fresh)
        # Every old state extends. Assign the new third the opposite of a,
        # so the added NAE holds independently of b.
        states = {}
        for word, pair in twins.items():
            extensions = []
            for bit, packed in enumerate(pair):
                mask = int(packed, 16)
                mask |= (1 - ((mask >> a) & 1)) << fresh
                check_mask(mask, (*prefix, k), word, bit)
                extensions.append(hex(mask))
            states[word] = extensions
        row = next(r for r in same_rows if r["offer"] == k)
        if not row["legal"] or row["table"] != prior:
            raise AssertionError("fresh-third control either failed the gate or changed the old table")
        fresh_control.append({"offer": k, "extension_rule": [fresh, "opposite of", a],
                              "retained_before_witnesses_hex": states})
    supports = {str(pair): [k for k in prefix if set(pair).issubset(k)] for pair in actual_pairs}
    return {"source": str(SOURCE.relative_to(ROOT)), "source_births_sha256": EXPECTED_SOURCE_DIGEST,
            "prefix_births": 192, "starting_laws": len(prefix) - 192, "held_names": old_names,
            "support": SUPPORT, "output": TARGET, "actual": actual, "actual_held_pair_support": supports,
            "before_table": prior, "before_same_input_witnesses_hex": twins, "actual_table": actual_table,
            "actual_post_witnesses": actual_twins, "fresh_controls": fresh_control,
            "same_pair": {"available_offers": len(same), "old_third_offers": sum(fresh not in k for k in same),
                          "legal": sum(row["legal"] for row in same_rows),
                          "determine_before_gate": len(same & possible),
                          "legal_determining": same_winners, "offers": same_rows},
            "all_held_pairs": {"number_of_held_pairs": len(held_pairs), "eligible_distinct_offers": len(everyone),
                               "old_third_offers": sum(fresh not in k for k in everyone),
                               "fresh_third_offers": sum(fresh in k for k in everyone),
                               "determine_before_gate": len(possible), "legal_determining_count": len(broad_winners),
                               "legal_determining": broad_winners, "exact_equality_partitions": fibres,
                               "gate_scope": "all offers capable of determination; every same-pair offer also read directly"}}


def verify_winners(result, workers):
    """Replay the nine positive whole-menu alternatives with the older referee's gate."""
    prefix, actual = source()
    if result["source_births_sha256"] != EXPECTED_SOURCE_DIGEST:
        raise ValueError("input summary refers to another archive")
    # Compare direct projections and gates. Preserve a concrete surviving old
    # state at each word whose ambiguity is removed by the observation.
    expected = result["all_held_pairs"]["legal_determining"]
    offers = [tuple(x["offer"]) for x in expected]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        rows = list(pool.map(read_offer, offers, chunksize=1))
    verification = []
    for entry, direct in zip(expected, rows):
        if not direct["legal"] or not direct["determined"]:
            raise AssertionError("independent full gate or direct projected table disagrees")
        actual_cmp = compare(direct["table"], result["actual_table"], result["before_table"])
        if actual_cmp != entry["comparison_to_actual"]:
            raise AssertionError("independent comparison disagrees on a support word")
        verification.append({"offer": direct["offer"], "legal": direct["legal"], **actual_cmp})
    after = {}
    with Solver(name="m22", bootstrap_with=clauses((*prefix, actual))) as s:
        for word in result["before_same_input_witnesses_hex"]:
            good, = result["actual_table"][word]
            if not s.solve(assumptions=[*input_pins(word), TARGET + 1 if good else -TARGET - 1]):
                raise AssertionError("actual reading lost a claimed word")
            state = model_int(s)
            check_mask(state, (*prefix, actual), word, good)
            if s.solve(assumptions=[*input_pins(word), -TARGET - 1 if good else TARGET + 1]):
                raise AssertionError("actual reading retained both outputs")
            after[word] = {"output": good, "state_hex": hex(state), "opposite_output_unsatisfiable": True}
    return {"source_births_sha256": EXPECTED_SOURCE_DIGEST, "registered_gate": "HOLD-STRICT referee-R1 gate.py",
            "replayed": verification, "actual_states_at_resolved_words": after}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--verify-winners", action="store_true")
    args = parser.parse_args()
    if args.verify_winners:
        evidence = verify_winners(json.loads(DEST.read_text()), args.workers)
        DEST.with_name("offers_winner_audit.json").write_text(json.dumps(evidence, indent=2) + "\n")
        print("Independent gate and table replayed:", len(evidence["replayed"]))
    else:
        result = run(args.workers)
        DEST.parent.mkdir(parents=True, exist_ok=True)
        DEST.write_text(json.dumps(result, indent=2) + "\n")
        print("same-pair legal / qualifying:", result["same_pair"]["legal"], result["same_pair"]["legal_determining"])
        print("whole menu: eligible / could determine / admitted and determine:",
              *(result["all_held_pairs"][k] for k in ("eligible_distinct_offers", "determine_before_gate", "legal_determining_count")))
