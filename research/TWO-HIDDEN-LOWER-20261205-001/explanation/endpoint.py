"""The sealed offer 148 only, with the credited earlier and starting cuts."""
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path

from observations import (HERE, ROOT, HIDDEN, J, L, bitword, canonical, complement,
                          minimal_readings, project, project_table, restrict)


SOURCE = ROOT / "artifacts/IMMEDIATE-JOINT-23-20261204-001/IMMEDIATE-JOINT-23-20261204-001-E001_one_birth/comparisons/0001-rank-1206/actual.json"
FAMILY = ROOT / "artifacts/TWO-HIDDEN-LOWER-20261205-001/TWO-HIDDEN-LOWER-20261205-001-E001_starting_knot"
NAMES = (0,5,10,15,19)
FOUR = NAMES[1:]
M = (15,19,27)


def checked(path, digest):
    data = path.read_bytes()
    assert sha256(data).hexdigest() == digest, path
    return json.loads(data)


def hidden_rows(observations, visible, w):
    out = {}
    for name, words in observations.items():
        groups = {}
        for long_word,model in words.items():
            if restrict(long_word[:len(NAMES)], NAMES, visible) == w:
                state = int(model, 16)
                pair = bitword(state,HIDDEN)
                groups.setdefault(pair, {"full_state":model, "original_input":hex(state & ((1<<27)-1))})
        out[name] = groups
    s = set(out["background"])
    rect = {p[0]+q[1] for p in s for q in s}
    assert rect == s and len(s) == 2
    assert {p[0] for p in s} == {"0","1"} and len({p[1] for p in s}) == 1
    assert set(out["widened_background"]) == {"00","01","10","11"}
    return {"hidden_pair_models":out, "product_of_background_marginals":sorted(rect),
            "product_equals_measured_background":True, "still_excluded_when_using_product":True}


def verify_source(base, births):
    # Displayed sufficiency of the eight cited actual laws. No assertion of
    # minimum-cardinality for a core is needed.
    starting = (16,29)
    born = (2,3,6,9,15,19)
    roster = [base[i] for i in starting] + [births[i-1] for i in born]
    rows = project(roster,FOUR + (30,))
    signed = {w:{r[-1]:v for r,v in rows.items() if r.startswith(w)} for w in ("0111","1000")}
    assert list(signed["0111"]) == ["0"] and list(signed["1000"]) == ["1"]
    return {"visible_names":FOUR, "output":30,
            "sufficient_starting_indices_and_laws":[[i,base[i]] for i in starting],
            "sufficient_birth_numbers_and_laws":[[i,births[i-1]] for i in born],
            "allowed_30_signs_with_full_models":signed}


if __name__ == "__main__":
    issued = checked(FAMILY / "result.json", "3a9a9e643b6150e30f9b758bff29297fc577cb02854491dcbb7d7d13d6be7ee0")["witness"]
    assert (issued["rank"],tuple(issued["knot"]),tuple(issued["visible"]),issued["word"]) == (148,M,NAMES,"00111")
    assert (issued["starting_index"],issued["earlier_birth"]) == (29,25)
    source = checked(SOURCE,"953647a8bd56a78c02e753ec886cdc3eac477cf14d5c1ba1e8afa601def8ac7d")
    base,births = source["base"],source["births"]
    assert base[29] == [6,15,19] and base[6] == [0,10,19]
    bg = base + births
    wide = base[:29] + base[30:] + births
    laws = {"background":bg, "widened_background":wide, "before_M":bg+[J,L], "with_all":bg+[J,L,M],
            "omit_credited_earlier":bg+[L,M], "omit_L":bg+[J,M], "omit_credited_lower":wide+[J,L,M]}
    observations = {label:project(roster, NAMES+HIDDEN) for label,roster in laws.items()}
    visible = {label:{w[:len(NAMES)] for w in rows} for label,rows in observations.items()}
    assert sorted(visible["with_all"]) == issued["actual_after_allowed"]
    assert sorted(visible["before_M"]) == issued["actual_before_allowed"]
    assert visible["with_all"] == visible["omit_L"]
    subset_receipt = minimal_readings(NAMES,visible,"00111")
    assert subset_receipt["all_inclusion_minimal_name_sets"] == [list(FOUR)]
    assert len(subset_receipt["all_word_specific_minima"]) == 1
    spot = subset_receipt["all_word_specific_minima"][0]
    assert spot["minimal_newly_lost_complement_pairs"] == [["0111","1000"]]
    assert not spot["before"]["canonical"]["is_knot"] and spot["after"]["canonical"]["is_knot"]
    initial = visible["before_M"]
    final = visible["with_all"]
    quartet = project_table(final,NAMES,FOUR)
    all_words = {"".join(w) for w in product("01",repeat=5)}
    literal_lower = {w for w in all_words if len(set(restrict(w,NAMES,(0,10,19)))) == 2}
    assert initial == literal_lower and final == {w for w in literal_lower if restrict(w,NAMES,FOUR) in quartet}
    proper = {}
    for n in range(1,len(NAMES)):
        for subset in combinations(NAMES,n):
            before = project_table(initial,NAMES,subset)
            after = project_table(final,NAMES,subset)
            proper[",".join(map(str,subset))] = {"before":sorted(before), "after":sorted(after)}
    r = {"rank":148,"visible_names":NAMES,"hidden_names":HIDDEN,"joining_birth":M,
         "credited_prior":J,"credited_lower":base[29],
         "five_name_canonical":{"before":canonical(NAMES,initial),"after":canonical(NAMES,final)},
         "all_nonempty_proper_projections":proper,
         "inclusion_minimal_same_signed_deletion_readings":subset_receipt,
         "signed_hidden_tables":{w:hidden_rows(observations,NAMES,w) for w in ("00111","11000")},
         "minimal_reading_signed_hidden_tables":{w:hidden_rows(observations,FOUR,w) for w in ("0111","1000")},
         "exact_five_name_factorization":{"before":"NAE(0,10,19)","after":"NAE(0,10,19) and the new quartet",
                                          "new_quartet_missing":["0111","1000"]},
         "eight_law_30_source":verify_source(base,births)}
    p = HERE / "endpoint.json"
    data = json.dumps(r,indent=2) + "\n"
    if p.exists():
        assert p.read_text() == data
    else:
        p.write_text(data)
    print(sha256(data.encode()).hexdigest())
