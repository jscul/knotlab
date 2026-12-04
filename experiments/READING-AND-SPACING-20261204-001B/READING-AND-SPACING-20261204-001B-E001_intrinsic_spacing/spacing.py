"""Measure intrinsic bond distance in three archived pre-use NAE stages."""

import hashlib
import json
from itertools import combinations
import os
from pathlib import Path
import subprocess
import sys
from time import perf_counter

from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT / "artifacts" / HERE.parent.name / HERE.name
SOURCE = (ROOT / "artifacts/REUSE-GROWN-20261203-001"
          / "REUSE-GROWN-20261203-001-E001_free_births")
CASES = (
    ("grown228", "witness_grown.json", 228, "grown228_paid_pair.json"),
    ("plain86", "witness_plain.json", 86, "plain86_original_pair.json"),
    ("plain268", "witness_alternate_weight.json", 268, "h1227_ascending.json"),
)


def compact(value):
    return json.dumps(value, separators=(",", ":")).encode()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def constraints(knots, mapping):
    for knot in knots:
        positive = [mapping[i] for i in knot]
        yield positive
        yield [-x for x in positive]


def selected_panel(case, name):
    if case == "plain268":
        panel = SOURCE / "alternate_weight" / name
        row = json.loads(panel.read_bytes())
        assert row["meets_comparison"] and not row["comparator_necessary"]
        return panel, row["output"], row["support"], row["original_necessary"]
    panel = SOURCE / "off_catalogue/verified_matches.json"
    row, = (r for r in json.loads(panel.read_bytes()) if r["control_file"] == name)
    assert not row["needed_in_control"]
    return panel, row["holder"], row["support"], row["needed_original_indices"]


def same_reading(knots, n, inputs, holder):
    # Only the selected original inputs are identified across two copies.
    first = [i + 1 for i in range(n)]
    second = [i + n + 1 for i in range(n)]
    for i in inputs:
        second[i] = first[i]
    with Solver(name="g4", bootstrap_with=[*constraints(knots, first),
                                            *constraints(knots, second)]) as solver:
        # Complementation takes the other direction of disagreement to this one.
        return not solver.solve(assumptions=[first[holder], -second[holder]])


class Projection:
    """Ask about actual prefix states; previously found full states prove existence."""

    def __init__(self, knots):
        self.knots = knots
        self.n = max(max(t) for t in knots) + 1
        self.solver = Solver(name="g4", bootstrap_with=constraints(knots, range(1, self.n + 1)))
        self.states = []
        self.columns = [0] * self.n
        self.all_states = 0
        self.impossible = set()
        self.sat_queries = 0

    def close(self):
        self.solver.delete()

    def remember(self, state):
        assert all(len({(state >> i) & 1 for i in t}) == 2 for t in self.knots)
        bit = 1 << len(self.states)
        self.states.append(state)
        self.all_states |= bit
        for i in range(self.n):
            if state & (1 << i):
                self.columns[i] |= bit

    def witness(self, names, word):
        candidates = self.all_states
        for name, value in zip(names, word):
            ones = self.columns[name]
            candidates &= ones if value == "1" else self.all_states ^ ones
        if candidates:
            return (candidates & -candidates).bit_length() - 1
        if (names, word) in self.impossible:
            return None
        self.sat_queries += 1
        pins = [name + 1 if v == "1" else -name - 1 for name, v in zip(names, word)]
        if not self.solver.solve(assumptions=pins):
            self.impossible.add((names, word))
            self.impossible.add((names, word.translate(str.maketrans("01", "10"))))
            return None
        state = sum(1 << (lit - 1) for lit in self.solver.get_model() if 0 < lit <= self.n)
        index = len(self.states)
        self.remember(state)
        self.remember(((1 << self.n) - 1) ^ state)
        return index

    def words(self, names):
        allowed = {}
        for raw in range(1 << len(names)):
            word = format(raw, f"0{len(names)}b")
            witness = self.witness(names, word)
            if witness is not None:
                allowed[word] = witness
        return allowed


def erased_sizes(allowed, size):
    return [len({w[:i] + w[i + 1:] for w in allowed}) for i in range(size)]


def is_bond(allowed, size):
    return (0 < len(allowed) < 1 << size and
            all(count == 1 << (size - 1) for count in erased_sizes(allowed, size)))


def canonical_check(allowed, size):
    labels = tuple("abcdefgh"[:size])
    missing = [w for i in range(1 << size) if (w := format(i, f"0{size}b")) not in allowed]
    clauses = [" ".join(("~" if v == "1" else "") + name for name, v in zip(labels, word))
               for word in missing]
    cmd = [sys.executable, "-B", "-m", "knotlab", "check", "--cnf", "; ".join(clauses),
           "--loops", *labels[:-1], "--contact", labels[-1], "--json"]
    env = dict(os.environ, PYTHONPATH=str(ROOT / "tools"))
    run = subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True, text=True)
    verdict = json.loads(run.stdout)
    assert sorted(allowed) == verdict["allowed"]
    assert is_bond(allowed, size) == verdict["is_knot"]
    return {k: verdict[k] for k in ("binding", "loss_on_erasure", "coexistence", "is_knot")}


def controls():
    base = [(0, 1, 2), (2, 3, 4)]
    controls = (("written", base, (0, 1, 2), True),
                ("one_shared_name", base, (0, 1, 3, 4), True),
                ("constrained_proper_subset", base + [(0, 1, 3)], (0, 1, 3, 4), False))
    results = []
    for name, knots, support, expected in controls:
        reader = Projection(knots)
        try:
            allowed = reader.words(support)
        finally:
            reader.close()
        canonical = canonical_check(allowed, len(support))
        assert canonical["is_knot"] == expected
        results.append({"name": name, "knots": knots, "support": support, "allowed": sorted(allowed),
                        "erasure_counts": erased_sizes(allowed, len(support)), "canonical": canonical})
    return results


def measure_pair(reader, written, holder, member):
    pair = tuple(sorted((holder, member)))
    pair_states = reader.words(pair)
    assert len(pair_states) == 4
    others = [n for n in range(reader.n) if n not in pair]
    triple_relations = []
    direct_bonds = []
    for z in others:
        triple = tuple(sorted((*pair, z)))
        allowed = reader.words(triple)
        mask = sum(1 << int(w, 2) for w in allowed)
        assert mask == (126 if triple in written else 255), (triple, mask)
        triple_relations.append([z, mask])
        if triple in written:
            direct_bonds.append(triple)
    row = {"member": member, "direct": bool(direct_bonds), "written_triples": direct_bonds,
           "two_place_rows": pair_states, "third_names_checked": len(others),
           "full_triples": len(others) - len(direct_bonds),
           "third_name_to_mask_sha256": digest(compact(triple_relations))}

    # All smaller supports have been checked when the first four-place bond is found.
    # A written triple certifies K2 failure for any quartet containing it.
    tested = skipped = full = failed_erasure = 0
    bond = direct_bonds[0] if direct_bonds else None
    if bond is None:
        for a, b in combinations(others, 2):
            support = tuple(sorted((*pair, a, b)))
            if any(t in written for t in combinations(support, 3)):
                skipped += 1
                continue
            tested += 1
            allowed = reader.words(support)
            if len(allowed) == 16:
                full += 1
            elif is_bond(allowed, 4):
                bond = support
                break
            else:
                failed_erasure += 1
    row["quartet_search"] = {"ordering": "ascending two extra names, stop at first bond",
                            "constrained_proper_subset_skipped": skipped, "projected": tested,
                            "full": full, "nonfull_failed_erasure": failed_erasure}
    if bond is None:
        row.update(bond=None, lower_distance=4, upper_distance=None)
        return row
    allowed = reader.words(bond)
    row.update(bond=bond, allowed_words_to_full_state_index=allowed,
               erased_projection_sizes=erased_sizes(allowed, len(bond)),
               canonical=canonical_check(allowed, len(bond)),
               lower_distance=len(bond) - 1, upper_distance=len(bond) - 1)
    return row


def reading_sensitivity(case, use, holder, lower_knots, pairs, base, prefix):
    # Additional descriptive comparison requested after the primary study was frozen.
    path = SOURCE / "off_catalogue" / f"{case}_all_minimal.json"
    archive = json.loads(path.read_bytes())
    assert archive["exhaustive"] and (archive["birth"], archive["output"]) == (use, holder)
    assert {tuple(s) for s in archive["minimal_supports"]} == {tuple(x["support"]) for x in archive["deletions"]}
    measured = {k["index"] for k in lower_knots}
    distant = {k["index"] for k in lower_knots if k["all_three_finite_beyond_immediate"]}
    necessities = [set(row["needed_start"]) for row in archive["deletions"]]
    matched = sum(bool(needed & distant) for needed in necessities)
    uncertain = sum(not (needed & distant) and bool(needed - measured) for needed in necessities)
    result = {"source_file": str(path.relative_to(ROOT)), "source_sha256": digest(path.read_bytes()),
            "all_inclusion_minimal_readings": len(necessities),
            "measured_wholly_distant_ids": sorted(distant),
            "readings_needing_each_distant_id": {i: sum(i in ns for ns in necessities) for i in sorted(distant)},
            "readings_needing_any_measured_distant_id": matched,
            "readings_without_measured_distant_id_and_with_unmeasured_necessity": uncertain,
            "readings_needing_no_starting_knot": sum(not ns for ns in necessities),
            "possible_count_using_only_primary_distances": [matched, matched + uncertain]}

    # Settle only the remaining reading choices. Prefer a necessary lower knot shared
    # by more of them, then one with no written direct member and fewer new pairs.
    fixed = set(measured)
    confirmed = set(distant)
    by_member = {p["member"]: p for p in pairs}
    extra_pairs = []
    extra_knots = []
    initially_open = [row for row in archive["deletions"] if
                      not (set(row["needed_start"]) & distant) and set(row["needed_start"]) - measured]
    pending = list(initially_open)
    written = set(prefix)
    direct_members = {m for t in prefix if holder in t for m in t if m != holder}
    reader = Projection(prefix)
    try:
        while pending:
            candidates = {j for row in pending for j in row["needed_start"] if j not in fixed}
            if not candidates:
                break

            def priority(j):
                coverage = sum(j in row["needed_start"] for row in pending)
                names = set(base[j])
                return (-coverage, bool(names & direct_members), len(names - by_member.keys()), j)

            j = min(candidates, key=priority)
            names = list(base[j])
            direct = sorted(set(names) & direct_members)
            # One direct member suffices to reject a knot. Certify all three for a positive.
            for name in direct[:1] if direct else names:
                if name not in by_member:
                    row = measure_pair(reader, written, holder, name)
                    extra_pairs.append(row)
                    by_member[name] = row
            lo = [by_member[n]["lower_distance"] if n in by_member else None for n in names]
            hi = [by_member[n]["upper_distance"] if n in by_member else None for n in names]
            all_beyond = all(l is not None and l > 2 and u is not None for l, u in zip(lo, hi))
            if all_beyond:
                confirmed.add(j)
            if not all_beyond and 2 not in hi:
                # This larger-size search would need a new certificate. Report the interval.
                break
            fixed.add(j)
            extra_knots.append({"index": j, "members": names, "lower_distances": lo,
                                "upper_distances": hi, "all_three_finite_beyond_immediate": all_beyond})
            pending = [row for row in pending if not (set(row["needed_start"]) & confirmed)
                       and set(row["needed_start"]) - fixed]
    finally:
        reader.close()
    count = sum(bool(ns & confirmed) for ns in necessities)
    unresolved = sum(not (ns & confirmed) and bool(ns - fixed) for ns in necessities)
    result.update(additional_pairs=extra_pairs, additional_lower_knots=extra_knots,
                  additional_full_state_hex=[hex(s) for s in reader.states],
                  readings_initially_unresolved=[{"support": row["support"], "needed_start": row["needed_start"],
                      "confirmed_distant_ids": sorted(set(row["needed_start"]) & confirmed)} for row in initially_open],
                  final_possible_count=[count, count + unresolved])
    return result


def run_case(case, history_name, use, panel_name):
    started = perf_counter()
    source = SOURCE / history_name
    archived = json.loads(source.read_bytes())
    prefix = [tuple(sorted(t)) for t in archived["base"] + archived["births"][:use - 1]]
    panel, holder, inputs, indices = selected_panel(case, panel_name)
    assert use in archived["using_births_one_based"] and holder in archived["births"][use - 1]
    assert min(holder, *inputs) >= 0 and max(inputs) < 27 <= holder
    members = sorted({v for j in indices for v in archived["base"][j]})
    reader = Projection(prefix)
    try:
        assert same_reading(prefix, reader.n, inputs, holder)
        pairs = [measure_pair(reader, set(prefix), holder, member) for member in members]
    finally:
        reader.close()
    by_member = {p["member"]: p for p in pairs}
    lower_knots = []
    for j in indices:
        names = archived["base"][j]
        rows = [by_member[v] for v in names]
        lower_knots.append({"index": j, "members": names,
                            "lower_distances": [r["lower_distance"] for r in rows],
                            "upper_distances": [r["upper_distance"] for r in rows],
                            "all_three_finite_beyond_immediate":
                                all(r["lower_distance"] > 2 and r["upper_distance"] is not None for r in rows)})
    result = {"case": case, "history_file": str(source.relative_to(ROOT)),
            "history_sha256": digest(source.read_bytes()), "prefix_sha256": digest(compact(prefix)),
            "panel_file": str(panel.relative_to(ROOT)), "panel_sha256": digest(panel.read_bytes()),
            "using_birth": use, "prefix_knots": len(prefix), "prefix_names": reader.n,
            "holder": holder, "reading_inputs": inputs, "opposite_intact_holder_on_same_inputs": "UNSAT",
            "indispensable_indices": indices, "pairs": pairs, "lower_knots": lower_knots,
            "full_state_hex": [hex(s) for s in reader.states], "projection_sat_queries": reader.sat_queries,
            "seconds_including_canonical_cli": round(perf_counter() - started, 4)}
    if case in ("grown228", "plain86"):
        result["post_registered_reading_sensitivity"] = reading_sensitivity(
            case, use, holder, lower_knots, pairs, archived["base"], prefix)
    return result


def main():
    record = {"schema_version": 1, "prefix_semantics": "base plus births strictly before use; all other raw names forgotten when projecting",
              "encoding": "word order matches the ascending support; bit i of a full-state hex mask is the value of raw name i",
              "controls": controls(), "cases": [run_case(*case) for case in CASES]}
    distinct = [p for c in record["cases"] for p in c["pairs"]]
    lower = [k for c in record["cases"] for k in c["lower_knots"]]
    record["totals"] = {"distinct_pairs": len(distinct), "incidences": 3 * len(lower),
                        "indispensable_starting_knots": len(lower),
                        "direct_distinct_pairs": sum(p["direct"] for p in distinct),
                        "exact_distinct_pairs": sum(p["lower_distance"] == p["upper_distance"] for p in distinct),
                        "whole_lower_knots_finite_beyond_immediate":
                            sum(k["all_three_finite_beyond_immediate"] for k in lower)}
    assert (len(distinct), len(lower)) == (18, 8)
    output = OUT / "measurements.json"
    temporary = output.with_suffix(".tmp")
    temporary.write_text(json.dumps(record, indent=2) + "\n")
    temporary.replace(output)
    print(json.dumps(record["totals"], sort_keys=True))


if __name__ == "__main__":
    main()
