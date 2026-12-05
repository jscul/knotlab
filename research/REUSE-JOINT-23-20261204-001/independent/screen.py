"""Independent finite loss census and exact tests of the old missing pair."""

from collections import Counter
from itertools import combinations, product
import sys

from pysat.solvers import Glucose4

from archived_source import (ANCHORS, LOWER_INDEX, ORIGINAL_PINS, ORIGINALS, PAIR, ROOT, SOURCE_BIRTH, SOURCE_HOLDER,
                             admitted, clauses, exact, names, pins, require)

sys.path.insert(0,str(ROOT/"research/FRESH-SPONSOR-446-20261204-001/independent"))
from gate_replay import solve
sys.path.pop(0)


FLIP=str.maketrans("01","10")
def projected(sat,axes,held):
    words=tuple("".join(w) for w in product("01",repeat=len(axes)))
    return tuple(w for w in words if sat.solve(assumptions=held+pins(axes,w)))


def live_bin(bits=0):
    anchor,t=ANCHORS[bits]
    return pins(ORIGINAL_PINS,exact.as_word(anchor,ORIGINAL_PINS)),t


def no_score_fresh(stage,fresh):
    old=set(names(stage))
    new=set(fresh)-old
    if not new:
        return False
    require(new=={max(old)+1},"A supposedly fresh accepted birth introduces more than the next distinction")
    return True


def axis_menu(scope,knot):
    holders=tuple(v for v in scope if v not in ORIGINALS and v!=SOURCE_HOLDER)
    selectable=set(holders)
    binary=[]
    for a,b in combinations(scope,2):
        if not {a,b}&selectable or not {a,b}&set(knot):
            continue
        binary.append((a,b) if a in selectable else (b,a))
    all_binary=len(holders)*(len(scope)-len(holders))+len(holders)*(len(holders)-1)//2
    return tuple((v,) for v in holders),tuple(sorted(binary)),all_binary


def losses(before,knot,stop_axes=None,stop_word=None):
    """The smaller original bin determines the complementary one by full complementation."""
    held,_=live_bin(0)
    scope=names(before)
    unary,binary,total=axis_menu(scope,knot)
    counts=Counter({"unary_axes_available":len(unary),"binary_incident_axes_available":len(binary),
                    "binary_nonincident_axes_out_of_scope":total-len(binary)})
    if no_score_fresh(before,knot):
        return {"fresh_skip":True,"counts":dict(counts),"named_losses":[]}
    after=before+(knot,)
    with Glucose4(bootstrap_with=list(clauses(before))) as pre, Glucose4(bootstrap_with=list(clauses(after))) as post:
        require(pre.solve(assumptions=held) and post.solve(assumptions=held),"A pinned original bin is erased rather than a grown choice reduced")
        latest={v:projected(post,(v,),held) for v in scope if v not in ORIGINAL_PINS}
        rows=[]
        for axes in (*unary,*binary):
            tier="unary" if len(axes)==1 else "binary"
            counts[f"{tier}_axes_examined"]+=1
            if len(axes)==1:
                second=latest[axes[0]]
                if len(second)!=1:
                    continue
            else:
                if not all(latest.get(v)==("0","1") for v in axes):
                    continue
                second=projected(post,axes,held)
                if len(second)==4:
                    continue
            first=projected(pre,axes,held)
            require(set(second)<=set(first),"An old coordinate gained a legal word after an added knot")
            newly_missing=sorted(set(first)-set(second))
            if not newly_missing:
                continue
            counts[f"{tier}_axes_with_loss"]+=1
            for word in newly_missing:
                counts[f"{tier}_signed_losses"]+=1
                rows.append({"kind":tier,"axes":axes,"old_words":first,"new_words":second,"lost":word})
                if (axes,word)==(stop_axes,stop_word):
                    return {"fresh_skip":False,"counts":dict(counts),"named_losses":rows}
    require(stop_axes is None,"The registered last output is not a newly lost old-name word")
    return {"fresh_skip":False,"counts":dict(counts),"named_losses":rows}


def classify_loss(base,births,age,axes,word,prove=False):
    """Retain each later knot and independently remove only the two proposed causes."""
    require(age>SOURCE_BIRTH and len(axes) in (1,2) and set(axes).isdisjoint(ORIGINAL_PINS),"A later loss re-measures its pins or the already missing source pair")
    actual_pre=base+births[:age-1]
    actual=base+births[:age]
    dropped_source=base+births[:SOURCE_BIRTH-1]+births[SOURCE_BIRTH:age]
    dropped_lower=base[:LOWER_INDEX]+base[LOWER_INDEX+1:]+births[:age]
    require(actual[-1]==dropped_source[-1]==dropped_lower[-1] and len(actual_pre)==len(actual)-1,
            "A causal omission accidentally drops the later actual law")
    outcomes=[]
    for side,(anchor,t) in enumerate(ANCHORS):
        wanted=word if side==0 else word.translate(FLIP)
        held,_=live_bin(side)
        fixed=held+pins(axes,wanted)
        pre=solve(tuple(clauses(actual_pre)),fixed)
        post=solve(tuple(clauses(actual)),fixed,prove=prove)
        require("state_hex" in pre and "state_hex" not in post,"The signed state is not an exact immediate loss on an intact bin")
        raw_pre=int(pre["state_hex"],16)
        require(not admitted(raw_pre,actual[-1]) and all(admitted(raw_pre,k) for k in actual_pre),
                "The before model identifies an already absent word or another omitted law")
        entry={"anchor_hex":hex(anchor),"licensed_source_sign":t,"lost_word":wanted,"before_full_state_hex":hex(raw_pre),
               "intact_after_exclusion":post.get("unsat")}
        for label,stage,omitted,expected_physical in (("omit_23",dropped_source,births[SOURCE_BIRTH-1],t),
                                                      ("omit_lower_13",dropped_lower,base[LOWER_INDEX],1-t)):
            terms=tuple(clauses(stage))
            restored=solve(terms,fixed,prove=prove)
            require(PAIR[0] not in ORIGINAL_PINS and PAIR[1] not in ORIGINAL_PINS,"Reimposition should constrain the old pair and no original pin")
            no_old_equal=tuple(-lit for lit in pins(PAIR,str(t)*2))
            tightened=solve(terms+(no_old_equal,),fixed,prove=prove)
            success="state_hex" in restored
            other="state_hex" in tightened
            through=solve(terms,fixed+pins(PAIR,str(t)*2),prove=prove) if success else {"unsat":"same full target query is already unsatisfiable"}
            via_pair="state_hex" in through
            require(success or not other,"Reimposing a restriction created a restoration")
            require(success==(via_pair or other),"The two old pair sectors do not cover the entire restored choice")
            if success:
                current=int(restored["state_hex"],16)
                require(not admitted(current,omitted) and all(admitted(current,k) for k in stage) and admitted(current,actual[-1]),
                        "A reappearing choice already obeys the removed law, or drops the actual later law")
                if not other:
                    require(exact.as_word(current,PAIR)==str(t)*2 and (current>>SOURCE_HOLDER)&1==expected_physical,
                            "The restored word does not cross the expected old pair with the required physical holder sign")
            entry[label]={"restored":success,"all_restorations_require_equal_source_pair":success and not other,
                          "equal_source_pair_restores":via_pair,"same_later_law_retained":actual[-1],"raw_release_or_exclusion":restored,
                          "J_reimposed_release_or_exclusion":tightened,"old_equal_pair_release_or_exclusion":through}
        outcomes.append(entry)
    truth=lambda r,label:(r[label]["restored"],r[label]["all_restorations_require_equal_source_pair"])
    require(all(truth(outcomes[0],label)==truth(outcomes[1],label) for label in ("omit_23","omit_lower_13")),
            "The two complementary bins disagree about the same literal restoration")
    passes=all(truth(entry,cut)==(True,True) for entry in outcomes for cut in ("omit_23","omit_lower_13"))
    return {"axes":axes,"after_birth":age,"same_actual_later_knot":actual[-1],"both_necessary_through_old_pair":passes,"bins":outcomes}


def pair_reachability(base,births,age):
    actual=base+births[:age]
    stages={"intact":actual,"birth23":base+births[:SOURCE_BIRTH-1]+births[SOURCE_BIRTH:age],
            "lower13":base[:LOWER_INDEX]+base[LOWER_INDEX+1:]+births[:age]}
    values={}
    with Glucose4(bootstrap_with=list(clauses(actual))) as solver:
        for side in (0,1):
            fixed,t=live_bin(side)
            require(solver.solve(assumptions=fixed) and not solver.solve(assumptions=fixed+pins(PAIR,str(t)*2)),
                    "The main bin disappeared or regained the already excluded old pair")
    for label,stage in stages.items():
        both=[]
        with Glucose4(bootstrap_with=list(clauses(stage))) as solver:
            for side in (0,1):
                fixed,t=live_bin(side)
                both.append(solver.solve(assumptions=fixed+pins(PAIR,str(t)*2)))
        require(both[0]==both[1],"Old equal-pair availability does not complement")
        values[label]=both
    return values
