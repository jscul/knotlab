"""Independent interval audit using small truth tables, terminal SAT and early full states."""

from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
from time import perf_counter

import numpy as np
from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
ROOT = STUDY.parents[1]
ID = STUDY.name
FAMILY = ID + "-E001_independent_start"
SELECTION = ROOT / "artifacts" / ID / FAMILY / "growth/selection.json"
EXPECTED_SELECTION = "fcefe92e597029de1f42e53bd889b72b1aeeb1e8b89f36cd59bde084cb1d35a9"


def small_projection(laws, support):
    names = sorted(set().union(*map(set, laws)))
    assert set(support) <= set(names)
    words = set()
    for raw in product((0, 1), repeat=len(names)):
        state = dict(zip(names, raw))
        if all(len({state[v] for v in k}) == 2 for k in laws):
            words.add("".join(str(state[i]) for i in support))
    return words


def terminal_check(solver, stage, support, full_states):
    def word_witness(names, word):
        pins = [i + 1 if w == "1" else -i - 1 for i, w in zip(names, word)]
        if not solver.solve(assumptions=pins):
            return None
        model = sum(1 << (lit - 1) for lit in solver.get_model() if lit > 0)
        assert all(len({(model >> v) & 1 for v in law}) == 2 for law in stage)
        assert all((model >> v) & 1 == int(w) for v, w in zip(names, word))
        return full_states.setdefault(model, len(full_states))

    def table(names):
        allowed = {}
        for digits in product("01", repeat=len(names)):
            word = "".join(digits)
            witness = word_witness(names, word)
            if witness is not None:
                allowed[word] = witness
        return allowed

    full = table(support)
    erasures = []
    for i, name in enumerate(support):
        witnesses = table(support[:i] + support[i + 1:])
        assert len(witnesses) == 1 << (len(support) - 1)
        erasures.append({"forgotten": name, "word_to_full_state": witnesses})
    return sorted(full), erasures


def persistent_witnesses(selection, claim):
    base = [tuple(sorted(k)) for k in selection["base"]]
    holder, end = selection["holder"], selection["use"] - 1
    births = [tuple(sorted(k)) for k in selection["births"][:end]]
    stage = base + births
    formed = {k: 0 for k in base}
    for i, k in enumerate(births, 1):
        assert k not in formed
        formed[k] = i
    assert len(stage) == len(formed) and end == claim["through_pre_use_birth"]
    original_names = set().union(*map(set, base))
    assert {int(i) for i in claim["short_bonds_by_member"]} == original_names
    assert holder not in original_names and holder == claim["holder"]
    clauses = [[sign * (v + 1) for v in law] for law in stage for sign in (1, -1)]
    evidence = {}
    state_indices = {}
    with Solver(name="cadical195", bootstrap_with=clauses) as solver:
        for name, reported in claim["short_bonds_by_member"].items():
            member = int(name)
            date = reported["from_birth"]
            supports = [tuple(sorted(k)) for k in reported["sufficient_laws"]]
            support = reported["support"]
            assert holder in support and member in support and len(set(support)) == len(support)
            assert len(supports) in (1, 2) and 3 <= len(support) <= 4
            assert max(formed[k] for k in supports) == date
            local = small_projection(supports, support)
            forbidden = ["".join(w) for w in product("01", repeat=len(support)) if "".join(w) not in local]
            assert forbidden and local
            final, erasures = terminal_check(solver, stage, support, state_indices)
            assert sorted(reported["allowed_final"]) == final and set(final) <= local
            evidence[member] = {"from_birth": date, "support": support, "laws": supports,
                                "their_actual_births": [formed[k] for k in supports],
                                "locally_forbidden_words": forbidden, "terminal_allowed": final,
                                "terminal_erasure_witnesses": erasures}
    knot_coverage = []
    for i, k in enumerate(base):
        earliest = min(evidence[v]["from_birth"] for v in k)
        knot_coverage.append(earliest)
        row, = (t for t in claim["short_bond_excludes_four_by_starting_knot"] if t["starting_index"] == i)
        assert row["member"] in k and earliest == evidence[row["member"]]["from_birth"] == row["from_birth"]
    all_members_from = max(x["from_birth"] for x in evidence.values())
    assert (max(knot_coverage), all_members_from) == (claim["all_knots_excluded_from"],
                                                     claim["all_members_within_three_from"])
    by_birth = {t: {"knots": sum(x <= t for x in knot_coverage),
                    "members": sum(d["from_birth"] <= t for d in evidence.values())}
                for t in sorted({9, 15, 16, 37, 38, end} | {x["from_birth"] for x in evidence.values()})}
    return {"terminal_stage_from_selected_history": end, "knot_coverage_from": knot_coverage,
            "complete_knot_coverage_from": max(knot_coverage), "complete_name_coverage_from": all_members_from,
            "coverage_at_birth": by_birth, "witnesses": evidence,
            "terminal_state_hex_in_index_order": [hex(s) for s in state_indices]}


def enumerate_states(laws, holder):
    names = {v for law in laws for v in law}
    counts = Counter(v for law in laws for v in law)
    priority = sorted(names, key=lambda v: (-counts[v], v))
    incident = defaultdict(list)
    for law in laws:
        mask = sum(1 << i for i in law)
        for i in law:
            incident[i].append(mask)
    states = []
    # Global complementation supplies the other half of this unsigned NAE system.
    stack = [(0, 0, [(holder, 0)])]
    while stack:
        zero, one, todo = stack.pop()
        valid = True
        while todo and valid:
            name, value = todo.pop()
            flag = 1 << name
            if (one if value else zero) & flag:
                continue
            if (zero if value else one) & flag:
                valid = False
                break
            if value:
                one |= flag
            else:
                zero |= flag
            for law in incident[name]:
                if law & zero and law & one:
                    continue
                free = law & ~(zero | one)
                if not free:
                    valid = False
                    break
                if free.bit_count() == 1:
                    todo.append((free.bit_length() - 1, int(not (law & one))))
        if valid and (zero | one).bit_count() == len(names):
            states.append(one)
        elif valid:
            name = next(v for v in priority if (zero | one) & (1 << v) == 0)
            stack.extend([(zero, one, [(name, 0)]), (zero, one, [(name, 1)])])
    assert len(states) == len(set(states)) and all(s & (1 << holder) == 0 for s in states)
    return sorted(names), states


def exact_early_distances(laws, holder, targets):
    names, states = enumerate_states(laws, holder)
    assert max(names) < 64
    arr = np.asarray(states, dtype=np.uint64)
    universe = (1 << len(states)) - 1
    columns = {}
    for x in names:
        ones = int.from_bytes(np.packbits((arr >> x) & 1, bitorder="little").tobytes(), "little")
        columns[x] = (universe ^ ones, ones)

    @lru_cache(None)
    def first_two(extras):
        parts = (universe,)
        for j in extras:
            parts = tuple(p & c for p in parts for c in columns[j])
        return parts

    def allowed_words(extras):
        parts = first_two(extras[:2])
        for x in extras[2:]:
            parts = tuple(p & c for p in parts for c in columns[x])
        whole = (1 << (1 + len(extras))) - 1
        half = [i for i, p in enumerate(parts) if p]
        return half + [whole ^ i for i in half]

    found = {}
    rest = [v for v in names if v != holder]
    written = {tuple(sorted(k)) for k in laws}
    for size in range(2, 6):
        for extras in combinations(rest, size - 1):
            needed = [v for v in extras if v in targets and v not in found]
            if not needed:
                continue
            scope = (holder, *extras)
            if size > 3 and any(t in written for t in combinations(sorted(scope), 3)):
                continue  # A certified nonfree proper subset forbids an irreducible bond.
            words = allowed_words(extras)
            if len(words) == 1 << size:
                continue
            erasures = []
            for bit in range(size):
                low = (1 << bit) - 1
                erasures.append(len({((w >> (bit + 1)) << bit) | (w & low) for w in words}))
            if all(n == 1 << (size - 1) for n in erasures):
                for v in needed:
                    found[v] = {"distance": size - 1, "support_holder_first": scope,
                                "allowed_word_mask": hex(sum(1 << w for w in words))}
    return {"all_allowed_states": 2 * len(states), "names": len(names), "exact": found,
            "no_bond_through_five_places": sorted(targets - set(found))}


def early_window(selection, fixed, report):
    base, births, holder = (selection[k] for k in ("base", "births", "holder"))
    targets = set().union(*map(set, base))
    start = next(i for i, triple in enumerate(births, 1) if holder in triple)
    end = fixed["complete_knot_coverage_from"]
    assert start == report["from_birth"] and end == report["persistent_exclusions_from"]
    results = {}
    for t in range(start, end):
        r = exact_early_distances(base + births[:t], holder, targets)
        four = {v for v, w in r["exact"].items() if w["distance"] == 4}
        ids = [i for i, law in enumerate(base) if set(law) <= four]
        late = sorted(set(selection["needed_start"]) & set(ids))
        assert ids == report["whole_distance_four_by_birth"][str(t)]
        assert late == report["later_indispensable_and_wholly_four_by_birth"][str(t)]
        results[t] = {**r, "wholly_four_ids": ids, "later_indispensable_among_them": late}
    last = max(t for t, r in results.items() if r["wholly_four_ids"])
    assert last == report["last_birth_with_whole_distance_four"] == end - 1
    return {"stages": results, "last_wholly_four_birth": last, "every_whole_four_excluded_from": end}


def nonmonotone_example():
    # Two held-pair additions to a seven-name stage. Check all 32 subsets
    # containing 4 and 5, including the full seven-place projection.
    laws = [(0, 1, 2), (0, 3, 4), (1, 5, 6)]
    results = []
    names = tuple(range(7))
    for addition in (None, (0, 3, 5), (0, 4, 5)):
        if addition is not None:
            assert any(len(set(k) & set(addition)) == 2 for k in laws)
            laws.append(addition)
        states = [s for s in range(128) if all(len({(s >> v) & 1 for v in k}) > 1 for k in laws)]

        @lru_cache(None)
        def words(scope):
            return {tuple((s >> v) & 1 for v in scope) for s in states}

        assert all(len(words(triple)) == (6 if triple in laws else 8) for triple in combinations(names, 3))
        bonds = []
        for size in range(2, 8):
            for extra in combinations((0, 1, 2, 3, 6), size - 2):
                scope = tuple(sorted((4, 5, *extra)))
                if len(words(scope)) < 1 << size and all(len(words(part)) == 1 << (size - 1)
                                                         for part in combinations(scope, size - 1)):
                    bonds.append(scope)
        distance = min((len(q) - 1 for q in bonds), default=None)
        results.append({"laws": list(laws), "full_states": len(states), "all_35_triples_faithful": True,
                        "all_bonds_containing_4_and_5": bonds, "distance": distance,
                        "allowed_words_on_2_3_5_6": len(words((2, 3, 5, 6)))})
    assert [r["distance"] for r in results] == [4, None, 2]
    return results


def main():
    t0 = perf_counter()
    raw = SELECTION.read_bytes()
    assert sha256(raw).hexdigest() == EXPECTED_SELECTION
    selection = json.loads(raw)
    path = STUDY / "persistent_short_bonds.json"
    early = STUDY / "early_interval.json"
    fixed = persistent_witnesses(selection, json.loads(path.read_bytes()))
    window = early_window(selection, fixed, json.loads(early.read_bytes()))
    receipt = {"selection_sha256": EXPECTED_SELECTION,
               "short_bond_claim_sha256": sha256(path.read_bytes()).hexdigest(),
               "early_interval_claim_sha256": sha256(early.read_bytes()).hexdigest(),
               "terminal_solver": "Cadical195; explicit witnesses for every word of each one-name erasure",
               "persistent": fixed, "early_window": window,
               "nonmonotone_distance_example": nonmonotone_example(), "seconds": round(perf_counter() - t0, 3)}
    (HERE / "short_bond_audit.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({"last_wholly_four_birth": window["last_wholly_four_birth"],
                      "all_knots_from": fixed["complete_knot_coverage_from"],
                      "all_members_from": fixed["complete_name_coverage_from"], "seconds": receipt["seconds"]}))


if __name__ == "__main__":
    main()
