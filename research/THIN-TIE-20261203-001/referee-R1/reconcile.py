"""Verify the finite subset exclusions and collect the referee counts."""

import argparse
import itertools
import json
import resource
import time

from pysat.solvers import Solver

from reading_check import FIRST, HERE, SEVEN, beneath, majority_table, rotation_classes, tied_layer


def read(name):
    return json.loads((HERE / name).read_text())


def check_margin_states(margin, tied, first, pilot):
    plain = list(first)
    for _ in range(3):
        plain = [beneath(k, s) for k in plain for s in FIRST]
    product = {tuple(9 * a + b % 9 for a, b in zip(outer, inner))
               for outer in tied for inner in tied}
    stages = {48: tied, 1296: plain, 2304: product}
    for row in margin.values():
        knots = stages[row["knots"]]
        for field in (("recorded_witness",) if pilot else ("recorded_witness", "independent_witness")):
            witness = row[field]
            bits = list(map(int, "".join(witness["state_by_group"])))
            broken = {k for k in knots if bits[k[0]] == bits[k[1]] == bits[k[2]]}
            assert broken == set(map(tuple, witness["broken_knots"]))
            assert len(broken) == row["least_break_count"]
            while len(bits) > 3:
                bits = [int(sum(bits[i:i + 3]) >= 2) for i in range(0, len(bits), 3)]
            assert bits == witness["top"] and len(set(bits)) == 1


def check_local_lists(pilot):
    local = read("local_counts.json")
    blocks = local["local block order"]
    labels = ["eleven after removing first", "corrected eleven after removing first",
              "eleven after removing second"]
    families = local["six block families"]
    block_words = list(itertools.product((0, 1), repeat=3))
    groups = [[w for w in block_words if (sum(w) >= 2) == bit] for bit in (0, 0, 0, 1)]
    choices = groups + [block_words, block_words[:1] if pilot else block_words]
    # Different from the saved table's minority-slot count. Enumerate the
    # labelled 18-bit states with four specified majority readings directly.
    names = {3 * block + i: 3 * n + i for n, block in enumerate(blocks) for i in range(3)}
    triples = [[tuple(names[x] for x in k) for k in families[label]["knots"]] for label in labels]
    counts = [0] * len(labels)
    for words in itertools.product(*choices):
        state = sum(words, ())
        for j, knots in enumerate(triples):
            if all(not (state[a] == state[b] == state[c]) for a, b, c in knots):
                counts[j] += 1
    if not pilot:
        assert counts == [families[k]["reading words"]["0001"] for k in labels] == [4, 0, 0]
    return dict(zip(labels, counts))


def strict_witness_clauses(knots, optional, required, levels, requirements):
    """Each retained knot needs its own top-equal witness for strictness."""
    choice = {k: i for i, k in enumerate(optional, start=1)}
    offset = len(choice)
    for k in map(tuple, requirements):
        assert k in required or k in choice
        for below, above in zip(levels, levels[1:]):
            for j, v in enumerate(above):
                children = [offset + x for x in below[3 * j:3 * j + 3]]
                yield from majority_table(children, offset + v)
        condition = [-choice[k]] if k in choice else []
        for v in levels[-1]:
            yield condition + [-offset - v]
        for other in knots:
            if other != k:
                guard = [-choice[other]] if other in choice else []
                bits = [offset + 1 + x for x in other]
                yield guard + bits
                yield guard + [-b for b in bits]
        offset += levels[-1][-1]


def check_order(row, tied, first):
    special = set(map(tuple, row["special"]))
    knots = sorted(beneath(p, s) for p in tied for s in (SEVEN if p in special else FIRST))
    optional = [tuple(k) for k in row["legal_first_drop_knots"]]
    required = set(knots) - set(optional)
    assert len(set(optional)) == len(optional) and row["mandatory"] == len(required)
    assert not row["forced_otherwise_removable"]

    # Direct truth tables for the readings. Numbers increase from bottom bits
    # through the three top bits and then the switches.
    levels = [list(range(1, 82))]
    clauses = []
    while len(levels[-1]) > 3:
        old = levels[-1]
        new = list(range(old[-1] + 1, old[-1] + 1 + len(old) // 3))
        for j, v in enumerate(new):
            clauses.extend(majority_table(old[3 * j:3 * j + 3], v))
        levels.append(new)
    top = levels[-1]
    switch = dict(zip(knots, itertools.count(top[-1] + 1)))
    for knot, v in switch.items():
        bits = [x + 1 for x in knot]
        clauses.extend([[-v] + bits, [-v] + [-x for x in bits]])
    facts = [top] + [[levels[1][x] for x in p] for p in tied] + [[levels[2][x] for x in p] for p in first]
    # A free fact has an all-zero witness by complement.
    triggers = list(range(max(switch.values()) + 1, max(switch.values()) + 1 + len(facts)))
    bad = triggers[-1] + 1
    clauses.append([-bad] + triggers)
    clauses.extend([[-t, -v] for t, fact in zip(triggers, facts) for v in fact])
    with Solver(bootstrap_with=clauses) as sat:
        def possible(held, ask):
            return sat.solve(assumptions=[switch[k] for k in sorted(held)] + ask)

        assert not possible(knots, [bad])
        for k in required:
            assert possible(set(knots) - {k}, [bad])
        for k in optional:
            assert not possible(set(knots) - {k}, [bad])
        top_zero = [-x for x in top]
        search = row["subset_search"]
        count = 0
        if row["verdict"] == "strict at the start":
            assert all(possible(set(knots) - {k}, top_zero) for k in knots)
        elif row["spare_knots_certified_by_mandatory_set"]:
            for k in map(tuple, row["spare_knots_certified_by_mandatory_set"]):
                assert k in required and not possible(required - {k}, top_zero)
        elif search["strict_subset"]:
            end = set(knots)
            for k in map(tuple, search["legal_drop_order"]):
                end.remove(k)
                assert not possible(end, [bad]) and possible(end, [-x - 1 for x in k])
            assert all(possible(end - {k}, top_zero) for k in end)
        else:
            exclusions = []
            for proof in search["exclusions"]:
                clause = proof["clause"]
                assert all(1 <= abs(i) <= len(optional) for i in clause)
                support = {optional[abs(i) - 1] for i in clause}
                if "spare_knot" in proof:
                    k = tuple(proof["spare_knot"])
                    assert all(i < 0 for i in clause) and k in required | support
                    assert not possible((required | support) - {k}, top_zero)
                else:
                    assert all(i > 0 for i in clause)
                    bits = list(map(int, proof["bottom_state"]))
                    assert len(bits) == 81 and set(bits) <= {0, 1}
                    broken = {k for k in knots if len({bits[x] for x in k}) == 1}
                    assert broken == support
                    bits = [0] + bits
                    for lower in levels[:-1]:
                        for j in range(0, len(lower), 3):
                            bits.append(int(sum(bits[x] for x in lower[j:j + 3]) >= 2))
                    assert any(len({bits[x] for x in fact}) == 1 for fact in facts)
                exclusions.append(clause)
            requirements = search.get("witness_requirements", [])
            with Solver(bootstrap_with=exclusions) as choices:
                for clause in strict_witness_clauses(knots, optional, required, levels, requirements):
                    choices.add_clause(clause)
                assert not choices.solve()
            count = len(exclusions)
    return {"special": row["special"], "result": row["verdict"],
            "first_drops": len(optional), "mandatory_knots": len(required),
            "always_spare_in_mandatory": row["spares_certified_by_mandatory_set"],
            "subset_clauses_verified": count,
            "joint_witness_requirements": len((search or {}).get("witness_requirements", []))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    pilot = parser.parse_args().pilot
    resource.setrlimit(resource.RLIMIT_AS, (1536 * 1024**2,) * 2)
    tied = tied_layer()
    first = [beneath((0, 1, 2), s) for s in FIRST]
    result = {}
    begin = time.perf_counter()
    local_lists = check_local_lists(pilot)
    print(f"Four-reading check took {time.perf_counter() - begin:.3f}s on a {'1/8' if pilot else 'full'} table.")
    margin = read("margin_counts.json")["rows"]
    begin = time.perf_counter()
    check_margin_states(margin, tied, first, pilot)
    print(f"Direct break-witness check took {time.perf_counter() - begin:.3f}s.")
    rows = read("order_counts.json")["rows"]
    for family, cases in rows.items():
        begin = time.perf_counter()
        check = [max(cases, key=lambda r: len((r["subset_search"] or {}).get("exclusions", [])))] if pilot else cases
        result[family] = [check_order(row, tied, first) for row in check]
        elapsed = time.perf_counter() - begin
        print(f"{family}: {len(check)} checked in {elapsed:.3f}s. Projected {elapsed / len(check) * len(cases):.3f}s.")
    if pilot:
        return
    classes = rotation_classes(tied)
    assert {tuple(row["special"][0]) for row in rows["one_special"]} == {c[0] for c in classes}
    assert {tuple(sorted(map(tuple, row["special"]))) for row in rows["three_special"]} == set(classes)
    assert all(r["result"] == "no strict subset" for key in ("one_special", "three_special") for r in result[key])
    replay, reading = read("replay_counts.json"), read("reading_counts.json")
    assert replay["replay rows matching every raw field"] == replay["saved endpoint sets matching the fresh runs"] == 48
    assert not replay["raw coverage errors"] and all(run["why matches"] for run in replay["runs"].values())
    ends = reading["end_comparison"]
    assert sum(not e["same_end"] for e in ends) == replay["different endpoint sets between the two orders"]
    checks = [r for s in reading["starts"] for r in s["parent_crossing_after_an_end_knot_is_removed"]]
    assert all(all(r["recorded_counts_match"].values()) and r["recorded_row_matches_log"] for r in margin.values())
    local = read("local_counts.json")
    result = {
        "verdict": "Confirmed with fixes",
        "thinning_runs_matched": replay["cases checked"],
        "terminal_spare_deletions": replay["why total"],
        "crossings_freed_by_terminal_spares": replay["crossing types total"],
        "all_terminal_knots_tested_for_own_crossing": sum(c["tested"] for c in checks),
        "own_crossing_stayed_bound": sum(c["parent_still_bound_count"] for c in checks),
        "different_drop_sequences": sum(not e["same_sequence"] for e in ends),
        "different_retained_sets": sum(not e["same_end"] for e in ends),
        "different_spare_counts": sum(len(set(e["spare_name_seed"])) > 1 for e in ends),
        "any_order": result,
        "break_minima": {name: row["least_break_count"] for name, row in margin.items()},
        "local_eleven_first_list_counterexample": local["six block families"]["eleven after removing first"]["counterexample blocks in stated order"],
        "local_eleven_first_list_repair": local["one exchange giving eleven for first removal"],
        "six_block_contents_giving_0001": local_lists,
        "evidence": {"replay_counts.json": "All 48 rows, saved drops and freed crossings",
                     "order_counts.json": "Mandatory knots and finite exclusions for every placement",
                     "margin_counts.json": "Minimum breaks, states and individual forcing",
                     "local_counts.json": "Six-block truth tables and the full-stage readings",
                     "reading_counts.json": "Full-stage control, endpoint identities, earlier joining samples"},
    }
    (HERE / "counts.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
