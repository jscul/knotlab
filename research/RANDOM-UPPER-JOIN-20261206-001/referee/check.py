"""Deterministic checks on the registered sources and the fresh-payer argument."""
from collections import Counter, defaultdict
from fractions import Fraction
import gzip
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import sys
from time import perf_counter

from pysat.solvers import Cadical195


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
C = next((ROOT / "artifacts/FIFTH-JOIN-TAIL-20261206-001C").glob("*E001*"))
COVER = ROOT / "research/FIFTH-JOIN-AND-CRITICAL-WEIGHT-20261206-001/referee"
sys.path.insert(0, str(COVER))
sys.path.insert(0, str(ROOT / "research/ROUGH-CLOSING-WEIGHTS-20261206-001/referee"))
from literal_cover import cover


def read(path):
    content = path.read_bytes()
    return json.loads(gzip.decompress(content) if path.suffix == ".gz" else content)


def fingerprint(path):
    return sha256(path.read_bytes()).hexdigest()


def pairs(row):
    return combinations(sorted(row), 2)


def holders(rows):
    result = defaultdict(set)
    for row in rows:
        for pair in pairs(row):
            result[pair].add(next(iter(set(row) - set(pair))))
    return result


def good(pair, held):
    return all(not set(pair) <= others for others in held.values())


def connected(elements, adjacent):
    if not elements:
        return False
    rest = set(elements)
    pending = [rest.pop()]
    while pending:
        new = {u for u in rest if adjacent(pending[-1], u)}
        pending.pop()
        pending.extend(new)
        rest -= new
    return not rest


def masks_for(triples, n):
    return [s for s in range(1 << n)
            if all(len({s >> k & 1 for k in r}) == 2 for r in triples)]


def faithful(rows, n):
    models = masks_for(rows, n)
    for triple in combinations(range(n), 3):
        words = {tuple(s >> k & 1 for k in triple) for s in models}
        if len(words) != (6 if triple in rows else 8):
            return False
    return True


def exact_width_five():
    possibilities = tuple(combinations(range(5), 3))
    checked = 0
    histogram = Counter()
    for code in range(1 << len(possibilities)):
        rows = {r for i, r in enumerate(possibilities) if code >> i & 1}
        if set().union(*map(set, rows)) != set(range(5)):
            continue
        if not connected(rows, lambda x, y: len(set(x) & set(y)) == 2) or not faithful(rows, 5):
            continue
        checked += 1
        h = holders(rows)
        viable = set()
        for p, others in h.items():
            new_ok = faithful(rows | {(*p, 5)}, 6)
            assert new_ok == good(p, h)
            if new_ok:
                viable.add(p)
            else:
                assert len(others) == 1
                a, = others
                assert all(len(h[tuple(sorted((a, u)))]) >= 2 for u in p)
        assert connected(range(5), lambda x, y: tuple(sorted((x, y))) in viable)
        histogram[len(viable)] += 1
    complete_four = set(combinations(range(4), 3))
    assert faithful(complete_four, 4)
    assert not any(faithful(complete_four | {(*p, 4)}, 5) for p in holders(complete_four))
    return {"labelled_faithful_pair_connected_rosters": checked, "viable_held_pair_histogram": histogram,
            "four_name_small_control_viable": 0}


def ready_schedule(path, base, upper, modules):
    n = len({v for tr in base for v in tr})
    entry_width = n
    held = holders(base)
    original_cycle = len(held)
    mass = Fraction(1)
    trace = []
    m = len(modules)
    excluded = {4,33}
    enrolled = set(range(n)) - excluded
    for pair, v, is_new in upper:
        pair = tuple(sorted(pair))
        row = tuple(sorted((*pair, v)))
        actual_spellers = [p for p in pairs(row) if p in held]
        assert actual_spellers == [pair] and len(set(pair) & enrolled)>0
        assert not set((*pair,v)) & excluded
        for spoiler in modules:
            assert spoiler in held and good(spoiler, held) and spoiler != pair
        chance = Fraction(1 if is_new else 9, 10*len(held)*(1 if is_new else n))
        mass *= chance
        trace.append([n, len(held), list(pair), v, bool(is_new), len(actual_spellers)])
        for p in pairs(row):
            held[p].add(next(iter(set(row) - set(p))))
        if is_new:
            assert v == n
            n += 1
            enrolled.add(v)
        assert len(held) == trace[-1][1] + 2
    o = sum(not step[4] for step in trace)
    assert o == 4*m-1 and len(trace) == 12*m-2
    return {"input_sha256": fingerprint(path), "lower_names": entry_width, "lower_held_pairs": original_cycle,
            "actual_marks": trace, "raw_probability": str(mass), "fresh_marks": len(trace)-o, "old_marks": o,
            "all_m_spoilers_eligible_everywhere": True,
            "lifetime_paid_spelling_bound": str(Fraction(9,entry_width-1)**o),
            "lifetime_old_physical_bound": str(Fraction(27,entry_width-1)**o)}


def signed_measured(base, axes):
    selected_output = HERE.parent / "marked/original_words.json"
    expected = read(selected_output)
    physical = tuple(map(tuple, base))
    held = holders(physical)
    assert len(held) == 100 and len([p for p in held if len(held[p])==2]) == 62
    records = []
    def word_count(solver):
        all_words = set()
        for bits in product(range(2), repeat=len(axes)):
            if solver.solve(assumptions=[(v+1)*(2*b-1) for v,b in zip(axes,bits)]):
                all_words.add("".join(map(str,bits)))
        return all_words
    def clauses(rows):
        return [[sign*(v+1) for v in tri] for sign in (1,-1) for tri in rows]
    with Cadical195(bootstrap_with=clauses(physical)) as untouched:
        before = word_count(untouched)
    assert len(before)==64
    for tri, deposited in zip(combinations(axes,3), expected["rows"], strict=True):
        assert list(tri) == deposited["knot"]
        spellers = [p for p in pairs(tri) if p in held]
        assert list(map(list,spellers)) == deposited["payers"] and tri not in physical
        if not spellers:
            records.append([list(tri), "no_payer"])
            continue
        extended = (*physical, tri)
        with Cadical195(bootstrap_with=clauses(extended)) as board:
            if deposited["passes"]:
                physical_cover = cover(extended)
                after = word_count(board)
                assert before-after == set(deposited["lost_original_words"])
                records.append([list(tri),"full_ternary_cover",len(spellers),len(after),
                                physical_cover["direct_incident_or_open_triples"],
                                sorted(set(expected["two_old_inputs_for_observed_signed_loss"])-after)])
            else:
                failure = deposited["refusal"]["whole_stage"]
                pin = [(v+1)*(2*int(b)-1) for v,b in zip(failure["triple"],failure["word"])]
                assert not board.solve(assumptions=pin)
                with Cadical195(bootstrap_with=clauses(physical)) as old:
                    assert old.solve(assumptions=pin)
                assert tuple(failure["triple"]) != tri
                records.append([list(tri),"unattainable_after",len(spellers),failure["triple"],failure["word"]])
    actual_block = sum(Fraction(9*r[2],47000) for r in records if r[1]=="full_ternary_cover")
    exact_word_block = sum(Fraction(9*r[2],47000) for r in records if r[1]=="full_ternary_cover" and r[-1])
    assert str(actual_block) == expected["all_three_measured_first_draw_blocking_mass"]
    assert str(exact_word_block) == expected["first_draw_mass_removing_both_actual_original_inputs"]
    # Exhibit a concrete, fully accepted first upper that exits the A454 state class.
    pr = next(p for p in sorted(held) if len(held[p])==2)
    grown = (*physical, (*pr, 47))
    assert good(pr, held) and len(holders(grown)[pr]) == 3
    return {"producer_input": fingerprint(selected_output), "six_originals": axes, "examined": records,
            "raw_any_block": str(actual_block), "raw_both_original_signs_removed": str(exact_word_block),
            "third_holder": {"payer": pr, "before": sorted(held[pr]), "after": sorted(holders(grown)[pr]),
                             "physical_ternaries":cover(grown)["direct_incident_or_open_triples"],
                             "raw_mass_from_all_doubly_held_fresh": "31/500"}}


def main():
    path = C / "module.json"
    local = read(path)["source_module"]
    schedule = [ready_schedule(path, local["base"], local["physical_parent"]["moves"], [(35,44)])]
    for depth in [3,5]:
        path = C / f"depth{depth}.json"
        state = read(path)
        spoilers = [tuple(sorted((r["original_map"][35],r["original_map"][44]))) for r in state["modules"]]
        schedule.append(ready_schedule(path,state["lower"],state["upper"],spoilers))
    print(json.dumps({"canonical_order":schedule,"good_pairs_five_names":exact_width_five(),
                      "permanent_measured_original_control":signed_measured(local["base"], local["physical_parent"]["axes"][:-1])},
                     indent=2))
if __name__ == "__main__":
    start = perf_counter()
    main()
    print(f"{perf_counter()-start:.3f}s",file=sys.stderr)
