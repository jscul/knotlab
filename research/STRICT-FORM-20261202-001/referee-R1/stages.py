"""Independent reconstruction of the recorded two-layer stages and their birth orders."""
import argparse
import hashlib
import itertools
import json
import sys
import time
from collections import Counter
from pathlib import Path

from pysat.solvers import Solver

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out"
ROOT = HERE.parents[2]
LIB = next((ROOT / "experiments/KNOTS-ALONE-20261111-001A").glob("*/knots_alone.py"))
assert hashlib.sha256(LIB.read_bytes()).hexdigest() == "aee9a2eda0907064b89eae4fe4badddb22b80fecb62bd91d5a5fa448397010de"
sys.path.insert(0, str(LIB.parent))
from knots_alone import LAWS, read_law_sat

UPPER = [(0, 3, 6), (0, 3, 8), (0, 4, 8), (1, 4, 7), (2, 4, 7), (2, 4, 8), (2, 5, 8)]
POOL = [tuple(3 * block + m for block, m in zip(crossing, members))
        for crossing in UPPER for members in itertools.product(range(3), repeat=3)]
WORDS = list(itertools.product(range(2), repeat=3))
NAE = {w for w in WORDS if len(set(w)) == 2}
MIDDLE = list(itertools.product(range(2), repeat=9))


def word(values):
    return "".join(map(str, values))


def read_three(bits):
    return tuple(int(sum(bits[i:i+3]) >= 2) for i in range(0, len(bits), 3))


def projection(bits, indices):
    return tuple(bits[i] for i in indices)


def obeys(bits, law):
    return len({bits[i] for i in law}) == 2


def abstract_middle(crossings):
    return {bits for bits in MIDDLE if all(obeys(bits, law) for law in crossings)}


def literal(index, value):
    return index + 1 if value else -(index + 1)


def assumptions(indices, values):
    return [literal(i, b) for i, b in zip(indices, values)]


def add_reading(solver, indices, output):
    # Rule out each incorrect truth-table row on the three inputs and output.
    for bits in WORDS:
        wrong = assumptions([*indices, output], (*bits, int(sum(bits) < 2)))
        solver.add_clause([-v for v in wrong])


def stage_solver(stage):
    solver = Solver()
    for i in stage:
        triple = POOL[i]
        solver.add_clause(assumptions(triple, (1, 1, 1)))
        solver.add_clause(assumptions(triple, (0, 0, 0)))
    for b in range(9):
        add_reading(solver, range(3*b, 3*b+3), 27+b)
    for g in range(3):
        add_reading(solver, range(27+3*g, 30+3*g), 36+g)
    return solver


def parts(stage):
    remaining = set(stage)
    sizes = []
    while remaining:
        frontier = [remaining.pop()]
        size = 0
        while frontier:
            triple = set(POOL[frontier.pop()])
            add = {j for j in remaining if len(triple.intersection(POOL[j])) == 2}
            frontier.extend(add)
            remaining.difference_update(add)
            size += 1
        sizes.append(size)
    return sorted(sizes, reverse=True)


def registered(stage):
    # Relabel just the distinctions already born, in order of first occurrence.
    names = {}
    triples = []
    for i in stage:
        triples.append(tuple(sorted(names.setdefault(x, len(names)) for x in POOL[i])))
    return read_law_sat(len(names), sorted(triples), LAWS["NAE"])


def order_check(order, stage):
    assert sorted(stage) == sorted(order) and len(set(order)) == len(order)
    seen, records = set(), []
    for k, i in enumerate(order):
        earlier = [j for j in order[:k] if len(set(POOL[i]).intersection(POOL[j])) == 2]
        fresh = sorted(set(POOL[i]) - seen)
        seen.update(fresh)
        gate = registered(order[:k+1])
        records.append(dict(prefix=k+1, law=i, earlier_with_pair=earlier, new_distinctions=fresh,
                            distinctions_held=len(seen), gate=gate))
    return records


def local_words(stage, c):
    # Read each of the 512 raw assignments of the nine distinctions directly.
    local_laws = [tuple(3 * slot + v % 3 for slot, v in enumerate(POOL[i]))
                  for i in stage if i // 27 == c]
    return sorted({word(read_three(bits)) for bits in MIDDLE if all(obeys(bits, t) for t in local_laws)})


def deletions(stage):
    rows = []
    for i in stage:
        rest = [j for j in stage if j != i]
        with stage_solver(rest) as solver:
            witness = None
            equal_words = []
            for w in [(0, 0, 0), (1, 1, 1)]:
                if solver.solve(assumptions=assumptions(range(36, 39), w)):
                    bits = tuple(int(v > 0) for v in solver.get_model()[:27])
                    assert read_three(read_three(bits)) == w and all(obeys(bits, POOL[j]) for j in rest)
                    assert not obeys(bits, POOL[i])
                    equal_words.append(word(w))
                    if witness is None:
                        witness = word(bits)
            freed = [c for c, triple in enumerate(UPPER)
                     if solver.solve(assumptions=assumptions([27+x for x in triple], (0, 0, 0)))]
            forced = not solver.solve(assumptions=assumptions(POOL[i], (0, 0, 0)))
        components = parts(rest)
        held = len(set().union(*(set(POOL[j]) for j in rest)))
        rows.append(dict(law=i, equal_top_words=equal_words, witness_for_first_equal_word=witness,
                         freed_crossings=freed, forced=forced, remaining_parts=components,
                         remaining_distinctions=held))
    return rows


def examine(data):
    ids = data["stage"]
    assert len(ids) == len(set(ids)) and all(0 <= i < len(POOL) for i in ids)
    with stage_solver(ids) as solver:
        middle = {bits for bits in MIDDLE if solver.solve(assumptions=assumptions(range(27, 36), bits))}
        actual_top = {read_three(bits) for bits in middle}
        # For every law and reading, fix a whole raw law word and vary that reading.
        # A single such word with both outputs rules out a function of the raw law.
        tests = [(i, r) for i in ids for r in range(27, 39)]
        determined = []
        for i, r in tests:
            if not any(all(solver.solve(assumptions=assumptions(POOL[i], w) + [literal(r, b)])
                           for b in (0, 1)) for w in sorted(NAE)):
                determined.append([i, r])
    abstract = abstract_middle(UPPER)
    projections = {t: {projection(w, t) for w in middle} for t in itertools.combinations(range(9), 3)}
    local = [local_words(ids, c) for c in range(7)]
    rows = deletions(ids)
    births = order_check(data["birth order"], ids) if "birth order" in data else []
    gate = births[-1]["gate"] if births else registered(ids)
    holders = Counter(x for i in ids for x in POOL[i])
    return dict(laws=len(ids), held=len(holders), parts=parts(ids),
                loose_distinctions=sorted(x for x, count in holders.items() if count == 1),
                counts_per_crossing=[sum(i // 27 == c for i in ids) for c in range(7)], gate=gate,
                middle_words_count=len(middle), missing_from_abstract=sorted(map(word, abstract - middle)),
                outside_abstract=sorted(map(word, middle - abstract)), top_words=sorted(map(word, actual_top)),
                constrained_middle_triples=[{"distinctions":t,"words":sorted(map(word, w))}
                                            for t,w in projections.items() if len(w) < 8],
                within_group_word_counts=[len(projections[tuple(range(3*g,3*g+3))]) for g in range(3)],
                other_middle_triple_word_counts=dict(Counter(len(w) for t,w in projections.items() if t not in UPPER)),
                words_from_own_laws=local, single_law_reading_tests=len(tests), determined=determined,
                needed_top=sum(bool(x["equal_top_words"]) for x in rows),
                needed_crossing_only=sum(bool(x["freed_crossings"]) and not bool(x["equal_top_words"]) for x in rows),
                deletions=rows, order_witnesses=births)


def compare_archive(records, data):
    saved = json.loads((OUT / "check44.json").read_text())
    s = records["strict7_on_on"]
    births = s["order_witnesses"]
    assert saved["file"] == "out/strict7_on_on.json"
    check = {
        "laws": s["laws"],
        "distinct": len(set(data["strict7_on_on"]["stage"])),
        "held": s["held"],
        "top words": s["top_words"],
        "crossings bound": sum(tuple(item["distinctions"]) in UPPER for item in s["constrained_middle_triples"]),
        "needed at the top": s["needed_top"],
        "T7 crossings alone bind the top": {read_three(w) for w in abstract_middle(UPPER)} == NAE,
        "order is the stage": sorted(b["law"] for b in births) == sorted(data["strict7_on_on"]["stage"]),
        "births without a shared pair": sum(not b["earlier_with_pair"] for b in births[1:]),
        "prefixes failing the registered gate": [b["prefix"] for b in births if not b["gate"]["faithful"]],
    }
    assert saved == {"file": saved["file"], **check}
    for name, s in records.items():
        assert s["gate"]["faithful"] == data[name]["faithful"]
        assert (len(s["parts"]) == 1) == data[name]["connected"]
        assert s["counts_per_crossing"] == data[name]["per crossing"]
    sample = records["grown_42"]
    spares = [r for r in sample["deletions"] if not r["freed_crossings"]]
    expected = data["grown_42"]
    assert expected["needs"] == {"top":sample["needed_top"], "a crossing, top preserved":sample["needed_crossing_only"],
                                 "nothing":len(spares)}
    assert expected["idle reasons"] == [
        {"forced":r["forced"], "connected without it":len(r["remaining_parts"]) == 1,
         "all held without it":r["remaining_distinctions"] == 27} for r in spares]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    names = ["strict7_on_on", "strict7_on_off", "strict7_off_on", "strict7_off_off", "grown_42"]
    data = {n: json.loads((OUT / f"{n}.json").read_text()) for n in names}
    if args.pilot:
        start = time.perf_counter()
        stage = data[names[0]]["stage"]
        gate = registered(data[names[0]]["birth order"])
        print("One complete 44-law gate", round(time.perf_counter()-start, 3), gate["faithful"])
        start = time.perf_counter()
        with stage_solver(stage) as s:
            sum(s.solve(assumptions=assumptions(range(27, 36), w)) for w in MIDDLE)
        print("All middle words of one endpoint", round(time.perf_counter()-start, 3))
        return
    records = {}
    for n in [names[0], names[2], names[4]]:
        records[n] = examine(data[n])
    compare_archive(records, data)
    same = {pair[0]: {"same_laws":data[pair[0]]["stage"] == data[pair[1]]["stage"],
                      "same_order":data[pair[0]].get("birth order") == data[pair[1]].get("birth order")}
            for pair in [(names[1],names[0]),(names[3],names[2])]}
    sample = json.loads((OUT / "sample2_conn_3000.json").read_text())
    seed = data["grown_42"]["seed"]
    matching = [r for r in sample if r["seed"] == seed]
    abstract = abstract_middle(UPPER)
    removed = [abstract_middle(UPPER[:i]+UPPER[i+1:]) for i in range(7)]
    obj = {"pool":len(POOL), "upper_laws":UPPER, "abstract_middle_count":len(abstract),
           "abstract_top_words":sorted({word(read_three(w)) for w in abstract}),
           "abstract_top_words_after_crossing_deletion":[sorted({word(read_three(w)) for w in R}) for R in removed],
           "switch_duplicates":same, "switch_records":{n:{k:data[n][k] for k in
              ("connection","gate","rounds","faithfulness clauses","seconds")} for n in names[:4]},
           "grown_sample_matches":len(matching)==1 and matching[0]["stage"]==data["grown_42"]["stage"],
           "stages":records}
    print(json.dumps(obj, indent=2))


if __name__ == "__main__":
    main()
