"""Exact bounded source ranking using only two neighboring accepted prefixes."""

from pysat.card import CardEnc, EncType
from pysat.solvers import Cadical195, Glucose4

from literal import greedy_support, source_table
from starting_layer import ORIGINALS, ORIGINAL_MASK, admitted, clauses, exact, names, pins, require, satisfying_state


INPUT_CAP=1024
PAIR_CAP=8
MINIMAL_SUPPORT_CAP=8
RETAINED_CAP=32


def first_feasible_words(solver,stage,limit=INPUT_CAP):
    """Ascending lexicographic SAT traversal, stopping at the frozen bound."""
    require(0<limit<=INPUT_CAP,"The original-input screen exceeds its frozen cap")
    found=[]

    def walk(x,assumptions,witness):
        if x<0:
            found.append((witness&ORIGINAL_MASK,witness))
            return
        there=(witness>>x)&1
        for bit in (0,1):
            if len(found)==limit:
                return
            held=assumptions+pins((x,),str(bit))
            if bit==there:
                walk(x-1,held,witness)
            elif solver.solve(assumptions=held):
                walk(x-1,held,satisfying_state(solver))

    complement_head=pins((26,),"0")
    if solver.solve(assumptions=complement_head):
        walk(25,complement_head,satisfying_state(solver))
    words=[w for w,_ in found]
    require(words==sorted(set(words)) and all(w<(1<<26) for w in words)
            and all(all(admitted(state,k) for k in stage) for _,state in found),"The lexicographic original roster repeats, reverses, or fails a retained law")
    return found


def determining_pairs(base,births,age,maximum=PAIR_CAP,cache=None):
    ending=births[age-1]
    before=base+births[:age-1]
    after=before+(ending,)
    previous=set(names(before))
    holders=tuple(x for x in ending if x not in ORIGINALS and x in previous)
    if not set(ending)<=previous or not holders:
        return {"birth":age,"knot":ending,"eligible_holders":holders,"screened":0,"first_pairs":{},"safe_skip_reason":"fresh third or no old grown holder"}
    result={x:[] for x in holders}
    totals={x:0 for x in holders}
    with Glucose4(bootstrap_with=list(clauses(after))) as post, Glucose4(bootstrap_with=list(clauses(before))) as pre:
        window=cache.first(post,after) if cache is not None else first_feasible_words(post,after)
        for anchor,new_state in window:
            original_word=exact.as_word(anchor,ORIGINALS)
            held=pins(ORIGINALS,original_word)
            for holder in holders:
                t=(new_state>>holder)&1
                wrong_pin=pins((holder,),str(1-t))
                if post.solve(assumptions=held+wrong_pin) or not pre.solve(assumptions=held+wrong_pin):
                    continue
                totals[holder]+=1
                if maximum is not None and len(result[holder])==maximum:
                    continue
                old=satisfying_state(pre)
                require(all(admitted(old,k) for k in before) and not admitted(old,ending)
                        and old&ORIGINAL_MASK==anchor and (old>>holder)&1==1-t and all(admitted(new_state,k) for k in after),
                        "The proposed source either erases an input, was fixed already, or changes another roster")
                result[holder].append({"anchors":((anchor,t),(anchor^ORIGINAL_MASK,1-t)),"last_unwanted_hex":hex(old),"kept_hex":hex(new_state)})
    return {"birth":age,"knot":ending,"eligible_holders":holders,"screened":len(window),"origins_sha256":exact.stamp([w for w,_ in window]),
            "first_screened_word":window[0][0] if window else None,"last_screened_word":window[-1][0] if window else None,
            "first_pairs":result,"total_new_pairs_by_holder":totals}


class OriginalWindow:
    """Keep verified low originals under additions and refill their exact lexicographic suffix."""

    def __init__(self):
        self.old=[]
        self.length=0

    def first(self,solver,stage):
        if not self.old:
            self.old=first_feasible_words(solver,stage)
            self.length=len(stage)
            return self.old
        # Until the boundary changes, a still-valid model proves that its
        # complete original word retains its rank relative to other survivors.
        candidates=[]
        maximum=self.old[-1][0]
        for original,raw in self.old:
            if all(admitted(raw,k) for k in stage[self.length:]):
                candidates.append((original,raw))
            elif solver.solve(assumptions=pins(ORIGINALS,exact.as_word(original,ORIGINALS))):
                candidates.append((original,satisfying_state(solver)))
        if len(candidates)<len(self.old) and len(self.old)==INPUT_CAP:
            # Add only the lowest feasible values larger than our previous
            # window. An increasing disjunction partitions that suffix by
            # its highest differing bit, without blocking any earlier prefix.
            high=tuple(x for x in range(25,-1,-1) if not maximum>>x&1)
            free=whole_suffix(solver,stage,maximum,high,INPUT_CAP-len(candidates))
            candidates.extend(free)
        require([w for w,_ in candidates]==sorted(set(w for w,_ in candidates)),"The monotone original window is not strictly ordered")
        self.old=candidates
        self.length=len(stage)
        return self.old


def whole_suffix(solver,stage,maximum,high,limit):
    results=[]

    def descend(x,held,raw):
        if x<0:
            results.append((raw&ORIGINAL_MASK,raw))
            return
        current=(raw>>x)&1
        for bit in (0,1):
            if len(results)==limit:
                return
            prior=held+pins((x,),str(bit))
            if bit==current:
                descend(x-1,prior,raw)
            elif solver.solve(assumptions=prior):
                descend(x-1,prior,satisfying_state(solver))

    for x in reversed(high):
        if len(results)==limit:
            break
        fixed=tuple(range(26,x,-1))
        held=pins(fixed,exact.as_word(maximum,fixed))+pins((x,),"1")
        if solver.solve(assumptions=held):
            descend(x-1,held,satisfying_state(solver))
    require(all(w>maximum and all(admitted(s,k) for k in stage) for w,s in results),"A refilled input does not lie in the true later feasible suffix")
    return results


def first_cardinality_minima(stage,holder,anchors,cap=MINIMAL_SUPPORT_CAP):
    """Find the first inclusion minima using SAT counterexamples as hitting-set clauses."""
    anchor,t=anchors[0]
    ordered=[]
    hit_clauses=[]
    uncovered=[]
    complement=anchors[1][0]
    require(anchor^complement==ORIGINAL_MASK and anchors[1][1]==1-t,"The support search loses its complementary license")
    labels=[v+1 for v in ORIGINALS]
    with Glucose4(bootstrap_with=list(clauses(stage))) as wrong:
        for count in range(1,len(ORIGINALS)+1):
            if len(ordered)==cap:
                break
            card=CardEnc.equals(labels,bound=count,encoding=EncType.seqcounter).clauses
            excludes=[tuple(-x-1 for x in s) for s in ordered]
            with Cadical195(bootstrap_with=card+hit_clauses+excludes) as choose:
                while len(ordered)<cap and choose.solve():
                    earlier=()
                    selected=[]
                    for x in ORIGINALS:
                        if len(selected)==count:
                            break
                        if choose.solve(assumptions=earlier+(x+1,)):
                            selected.append(x)
                            earlier+=(x+1,)
                        else:
                            earlier+=(-x-1,)
                    require(len(selected)==count,"The cardinality/lex support search cannot construct its claimed SAT model")
                    support=tuple(selected)
                    fixed=pins(support,exact.as_word(anchor,support))+pins((holder,),str(1-t))
                    if wrong.solve(assumptions=fixed):
                        other=satisfying_state(wrong)&ORIGINAL_MASK
                        diff=anchor^other
                        require(diff and all(not diff>>x&1 for x in support),"The license counterexample changes a selected pin or loses the full source sign")
                        positive=tuple(x+1 for x in ORIGINALS if diff>>x&1)
                        hit_clauses.append(positive)
                        uncovered.append(other)
                        choose.add_clause(positive)
                    else:
                        require(all(wrong.solve(assumptions=pins(tuple(y for y in support if y!=x),
                                        exact.as_word(anchor,tuple(y for y in support if y!=x)))+pins((holder,),str(1-t)))
                                    for x in support),"A cardinality-ordered support retains a redundant original pin")
                        ordered.append(support)
                        choose.add_clause(tuple(-x-1 for x in support))
    require(len(ordered)<=cap and ordered==sorted(set(ordered),key=lambda s:(len(s),s)),"The support minima are incomplete in rank order or repeat")
    return ordered,{"observed_opposite_originals":len(uncovered),"opposite_originals_sha256":exact.stamp(uncovered)}


def right_to_prune(stage,base,support,holder,anchors):
    """Test each source single cut. A zero can never gain a later lower release."""
    continued=stage[len(base):]
    guard_base=max(names(stage))+2
    switches=tuple(guard_base+i for i in range(len(base)))
    terms=tuple(clauses(continued))+tuple((-g,*c) for law,g in zip(base,switches,strict=True) for c in clauses((law,)))
    positive=[]
    a,t=anchors[0]
    fixed=pins(support,exact.as_word(a,support))+pins((holder,),str(1-t))
    with Glucose4(bootstrap_with=terms) as solver:
        for i in range(len(base)):
            signs=switches[:i]+(-switches[i],)+switches[i+1:]
            if solver.solve(assumptions=fixed+signs):
                raw=satisfying_state(solver)&((1<<(max(names(stage))+1))-1)
                require([j for j,k in enumerate(base) if not admitted(raw,k)]==[i] and all(admitted(raw,k) for k in continued)
                        and exact.as_word(raw,support)==exact.as_word(a,support) and (raw>>holder)&1==1-t,
                        "A source cut does not go through the exact one original law or use its frozen pins")
                positive.append({"zero_based_index":i,"wrong_source_hex":hex(raw)})
    return positive


def register_candidates(stage,base,holder,determining):
    options={}
    for ordinal,source in enumerate(determining[:PAIR_CAP],1):
        anchors=source["anchors"]
        low,sign=anchors[0]
        asc,_=greedy_support(stage,holder,anchors,ORIGINALS)
        desc,_=greedy_support(stage,holder,anchors,tuple(reversed(ORIGINALS)))
        minima,_=first_cardinality_minima(stage,holder,anchors)
        for support in dict.fromkeys((asc,desc,*minima)):
            mask=sum(1<<x for x in support)
            key=(mask,low&mask,sign)
            if key in options:
                continue
            require([r["mask"] for r in source_table(stage,holder,support,anchors)]==[1<<t for _,t in anchors],
                    "A frozen support does not license the exact selected signs")
            cuts=right_to_prune(stage,base,support,holder,anchors)
            options[key]={"anchors":anchors,"anchor_order":ordinal,"support":support,"support_mask":mask,
                          "exact_source_opening_indices":[row["zero_based_index"] for row in cuts],"source_cut_certificates":cuts}
    ranked=sorted(options.values(),key=lambda r:(not r["exact_source_opening_indices"],r["anchor_order"],len(r["support"]),r["support"]))
    return {"source_pin_candidate_count":len(ranked),"retained":ranked[:RETAINED_CAP]}
