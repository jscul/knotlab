"""Trace the sign of 30 on the fixed rank-148 word and audit the small sufficient core."""
from collections import defaultdict
from hashlib import sha256
import json

from pysat.solvers import Glucose4

from endpoint import FOUR, NAMES, SOURCE, checked
from observations import HERE, J, L, bitword, project


def core_necessity(base, births):
    indexed = {("starting",i):k for i,k in enumerate(base)}
    indexed.update({("birth",i):k for i,k in enumerate(births,1)})
    indexed["birth",25] = J
    indexed["birth",26] = L
    roster = [("starting",i) for i in (16,29)] + [("birth",i) for i in (2,3,6,9,15,19)]
    observations = {}
    for key in roster:
        laws = [k for name,k in indexed.items() if name != key]
        projected = project(laws, NAMES + (30,))
        words = {}
        for signed, opposite in (("00111","1"), ("11000","0")):
            query = signed + opposite
            state = projected.get(query)
            if state is not None:
                assert len(set(bitword(int(state,16),indexed[key]))) == 1
            words[signed] = {"opposite_30_returns":state is not None, "complete_state":state}
        observations[f"{key[0]}_{key[1]}"] = {"law":indexed[key],"observations":words}
    necessary = {k for k,v in observations.items() if v["observations"]["00111"]["opposite_30_returns"]}
    assert necessary == {"starting_29","birth_2","birth_6","birth_9","birth_19"}
    assert all(v["observations"]["00111"]["opposite_30_returns"] == v["observations"]["11000"]["opposite_30_returns"]
               for v in observations.values())
    return {"tested_exactly_the_eight_sufficient_laws":observations,
            "individually_necessary_in_full_prefix_through_26":sorted(necessary),
            "why_all_others_are_covered":
                "The eight-law sufficiency certificate remains intact if any law outside these eight is omitted."}


def original_examples(laws, visible_word):
    names = NAMES + (27, 30)
    cnf = [[sgn*(k+1) for k in row] for row in laws for sgn in (1,-1)]
    by_hidden = defaultdict(dict)
    for h in ("0","1"):
        w = visible_word + h + visible_word[1]
        pins = [(v+1)*(1 if b=="1" else -1) for v,b in zip(names,w,strict=True)]
        with Glucose4(bootstrap_with=cnf) as sat:
            while sat.solve(assumptions=pins):
                state = sum(1<<(v-1) for v in sat.get_model() if v>0)
                original = state & ((1<<27)-1)
                assert bitword(state,names)==w and all(len(set(bitword(state,k)))==2 for k in laws)
                assert (state >> 0 & 1) == (state >> 5 & 1) != (state >> 25 & 1)
                assert (state >> 27 & 1) != (state >> 9 & 1)
                by_hidden[h][original] = state
                sat.add_clause([(v+1)*(-1 if (original>>v)&1 else 1) for v in range(27)])
    zero,one = set(by_hidden["0"]),set(by_hidden["1"])
    overlap = sorted(zero & one)
    r = {"27_zero_only":len(zero-one),"27_one_only":len(one-zero),"27_both":len(overlap)}
    if overlap:
        u = overlap[0]
        a = by_hidden["0"][u]
        b = a ^ (1<<27)
        assert all(len(set(bitword(b,k)))==2 for k in laws)
        r["one_original_input_with_both_27_values"] = {"original":hex(u),"27_zero":hex(a),"27_one":hex(b)}
    return r


if __name__ == "__main__":
    data = checked(SOURCE,"953647a8bd56a78c02e753ec886cdc3eac477cf14d5c1ba1e8afa601def8ac7d")
    base, births = data["base"], data["births"]
    r = core_necessity(base,births)
    r["old_background_complete_input_counts"] = {w:original_examples(base+births,w) for w in ("00111","11000")}
    output = json.dumps(r,indent=2) + "\n"
    p = HERE / "source_necessity.json"
    if p.exists():
        assert p.read_text() == output
    else:
        p.write_text(output)
    print(sha256(output.encode()).hexdigest())
