"""Truth-table checks of the overlap bound and two small mathematical examples."""

from collections import Counter
from itertools import combinations, product
import json


def bit_words(size):
    return tuple("".join(map(str, bits)) for bits in product(range(2), repeat=size))


def flip(word):
    return word.translate(str.maketrans("01", "10"))


def project(word, positions):
    return "".join(word[i] for i in positions)


def check_masks():
    words = set(bit_words(4))
    representatives = sorted(w for w in words if w < flip(w))
    by_retention = {}
    for kept in (2, 3):
        histograms = set()
        instances = 0
        for source in representatives:
            for positions in combinations(range(4), kept):
                signs = {project(w, positions) for w in (source, flip(source))}
                possible = [w for w in representatives if project(w, positions) in signs]
                counts = Counter()
                for length in range(len(possible) + 1):
                    for picked in combinations(possible, length):
                        lost = set(picked) | {flip(w) for w in picked}
                        post = words - lost
                        if all(len({project(w, triple) for w in post}) == 8 for triple in combinations(range(4), 3)):
                            counts[len(lost)] += 1
                histograms.add(tuple(sorted(counts.items())))
                instances += 1
        assert len(histograms) == 1
        histogram = dict(histograms.pop())
        assert histogram == ({0: 1, 2: 4, 4: 2} if kept == 2 else {0: 1, 2: 2})
        by_retention[kept] = {"source_pairs_and_overlap_choices": instances, "masks_by_missing_words_per_choice": histogram}
    return by_retention


def states(names, laws, condition=lambda state: True):
    return [state for w in bit_words(len(names)) if condition(state := dict(zip(names, w, strict=True)))
            and all(len({state[v] for v in law}) > 1 for law in laws)]


def table(rows, names):
    return sorted({"".join(s[v] for v in names) for s in rows})


def gate(names, laws, rows):
    written = {frozenset(law) for law in laws}
    for triple in combinations(names, 3):
        words = table(rows, triple)
        expected = [w for w in bit_words(3) if frozenset(triple) not in written or w not in ("000", "111")]
        assert words == expected, (triple, words, expected)
    return True


def adverse_native():
    laws = ["acx", "adx", "bcx", "bdx"]
    payers = ["ax", "cx", "bx"]
    rows = []
    for count in range(1, len(laws) + 1):
        current = laws[:count]
        names = sorted(set("".join(current)))
        if count > 1:
            assert any(set(payers[count - 2]) <= set(k) for k in current[:-1])
        roster = states(names, current)
        rows.append({"written": list(current), "payer_of_last": None if count == 1 else payers[count - 2],
                     "native_gate": gate(names, current, roster), "four_words": table(roster, "abcd") if len(names) == 5 else None})
    before, after = (set(row["four_words"]) for row in rows[-2:])
    assert len(before) == 14 and len(after) == 12
    return {"prefixes": rows, "already_absent_before_close": sorted(set(bit_words(4)) - before),
            "newly_absent_at_close": sorted(before - after)}


def abstract_arm():
    """Explicit supplied old relation. It makes no assertion of a physical lower realization."""
    base = ["rsm", "cuv", "zwp"]
    scheduled = [("zwm", "zw"), ("cuh", "cu"), ("chk", "ch"), ("hky", "hk")]
    names = "rszwmcyuvp"
    origin = lambda a: not (a["r"] == a["s"] and a["c"] == a["y"]) or a["z"] == a["w"] == flip(a["r"])
    marks = {"source": "rszw", "target": "rshk"}
    laws = list(base)
    receipts = []
    for age in range(5):
        if age:
            law, pair = scheduled[age - 1]
            assert any(set(pair) <= set(k) for k in laws)
            fresh = set(law) - set(names)
            assert len(fresh) == (1 if age in (2, 3) else 0)
            names += "".join(sorted(fresh))
            laws.append(law)
        rows = states(names, laws, origin)
        receipts.append({"age_relative_to_mark": age-1, "roster": list(laws),
                         "all_ternary_projections_as_written": gate(names, laws, rows),
                         "tables": {part: table(rows, key) for part, key in marks.items() if set(key) <= set(names)}})
    assert [len(r["tables"]["source"]) for r in receipts] == [16, 14, 14, 14, 14]
    assert [len(r["tables"]["target"]) for r in receipts[-2:]] == [16, 12]
    source_allowed = set(receipts[1]["tables"]["source"])
    wanted = set(bit_words(4)) - set(receipts[-1]["tables"]["target"])
    assert wanted == {"0000", "0011", "1100", "1111"}
    cuts = {}
    for key, omitted in (("starting_law", "rsm"), ("mark", "zwm"), ("closing", "hky")):
        cut = [law for law in laws if law != omitted]
        rows = states(names, cut, origin)
        after = [r for r in rows if "".join(r[v] for v in "rszw") in source_allowed]
        returned = set(table(rows, "rshk")) & wanted
        after_reimposition = set(table(after, "rshk")) & wanted
        assert returned == wanted and after_reimposition == (wanted if key == "closing" else set())
        cuts[key] = {"returned": sorted(returned), "after_reimposing_source": sorted(after_reimposition)}
    return {"old_supplied_six_name_relation": "(r=s and c=y) implies z=w=1-r",
            "scheduled_written_relations_and_payers": scheduled, "prefixes": receipts, "cuts": cuts}


if __name__ == "__main__":
    print(json.dumps({"overlap_masks": check_masks(), "native_endpoint_with_inherited_holes": adverse_native(),
                      "two_slot_abstract_boundary": abstract_arm()}, indent=2))
