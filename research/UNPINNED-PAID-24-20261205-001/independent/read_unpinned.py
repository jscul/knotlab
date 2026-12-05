"""Read an exact four-name relation with no original input fixed across rows."""

from itertools import product
import sys

from pysat.solvers import Glucose4

from rosters import AXES, H, ORIGINAL_PINS, Q, ROOT, exact, names, require

sys.path.insert(0,str(ROOT/"research/REUSE-JOINT-23-20261204-001/independent"))
from archived_source import admitted,clauses,pins,satisfying_state
sys.path.pop(0)
sys.path.insert(0,str(ROOT/"research/THREE-AT-446-20261204-001/independent"))
from static_three import solve
sys.path.pop(0)


WORDS=tuple("".join(bits) for bits in product("01",repeat=len(AXES)))
FLIP=str.maketrans("01","10")


def roster_table(stage,axes=AXES):
    """Test every value combination on the requested axes, quantifying the rest."""
    scope=names(stage)
    require(set(axes)<=set(scope),"The requested table includes an unheld axis")
    width=max(scope)+1
    collected={}
    with Glucose4(bootstrap_with=list(clauses(stage))) as sat:
        for bits in product("01",repeat=len(axes)):
            w="".join(bits)
            ok=sat.solve(assumptions=pins(axes,w))
            if not ok:
                collected[w]=None
                continue
            state=satisfying_state(sat)
            require(0<=state<(1<<width) and exact.as_word(state,axes)==w and all(admitted(state,k) for k in stage),
                    "A complete model does not realize the exact query on the shared actual roster")
            collected[w]=hex(state)
    allowed=[w for w,s in collected.items() if s is not None]
    require(allowed==sorted(w.translate(FLIP) for w in allowed),"Complementation fails on the shared unpinned actual and private roster")
    return {"ordered_roster_sha256":exact.stamp(stage),"names":len(scope),"names_on_axis":axes,"actual_law_count":len(stage),
            "projected_words":allowed,"projected_word_mask":sum(1<<int(w,2) for w in allowed),"full_model_hex_by_word":collected}


def reference_is_observer(reference):
    """If all shared words lift, an independently quantified copy adds no raw condition."""
    result=roster_table(reference,ORIGINAL_PINS)
    words=result["projected_words"]
    return {"shared_original_identities":ORIGINAL_PINS,"any_value_combination_extends_to_the_intact_reference":len(words)==8,
            "exact_shared_input_words":words,"standalone_complete_states":result["full_model_hex_by_word"]}


def decisive_difference(stages,labels,word,tables):
    keep,lose=labels
    accepted,rejected=(stages[x] for x in labels)
    known=tuple((x for x in (3,6,22,5,24,28,30,Q,H) if x in names(accepted)))
    expected=tuple(pins(AXES,word))
    add=solve(tuple(clauses(accepted)),expected)
    gone=solve(tuple(clauses(rejected)),expected,prove=True)
    require("state_hex" in add and "state_hex" not in gone and tables[keep]["full_model_hex_by_word"][word] is not None
            and tables[lose]["full_model_hex_by_word"][word] is None,"An independently checked direct witness contradicts the first projection mismatch")
    state=int(add["state_hex"],16)
    return {"measured_word":word,"present_in":keep,"excluded_in":lose,"full_satisfying_state_hex":add["state_hex"],
            "held_raw_and_private_values_in_witness":{x:(state>>x)&1 for x in known},
            "exclusion_proof":gone["unsat"]}
