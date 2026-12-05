"""Independent signed original readings and literal source substitution on one saved use."""

from itertools import product

from pysat.solvers import Glucose4

from starting_layer import ORIGINALS, ORIGINAL_MASK, admitted, clauses, exact, names, pins, require, satisfying_state


ALL3=tuple("".join(word) for word in product("01",repeat=3))
MIXED=ALL3[1:-1]
ALL4=tuple("".join(word) for word in product("01",repeat=4))


def anchor_tuple(anchors):
    anchors=tuple(anchors)
    require(len(anchors)==2 and anchors[0][0]^anchors[1][0]==ORIGINAL_MASK
            and min(v for v,_ in anchors)>=0 and max(v for v,_ in anchors)<=ORIGINAL_MASK
            and {t for _,t in anchors}=={0,1},"The source must use full complementary original words with opposite licensed signs")
    return anchors


def source_table(stage,holder,support,anchors):
    """Project the raw holder, allowing every coordinate outside the fixed originals to vary."""
    require(holder in names(stage) and holder not in ORIGINALS and set(support)<=set(ORIGINALS) and len(support)==len(set(support)),
            "A source holder is not a grown held label, or it is silently pinned in the comparison")
    out=[]
    with Glucose4(bootstrap_with=list(clauses(stage))) as solver:
        for anchor,t in anchors:
            support_word=exact.as_word(anchor,support)
            given=pins(support,support_word)
            found={}
            for value in (0,1):
                if solver.solve(assumptions=given+pins((holder,),str(value))):
                    state=satisfying_state(solver)
                    require(exact.as_word(state,support)==support_word and (state>>holder)&1==value and all(admitted(state,k) for k in stage),
                            "A found source completion changes held originals, output or one raw law")
                    found[str(value)]=hex(state)
            out.append({"anchor":hex(anchor),"support_word":support_word,"licensed_sign":t,"mask":sum(1<<int(v) for v in found),"actual_full_states":found})
    return out


def check_source_transition(base,births,selection_age,holder,anchors):
    anchors=anchor_tuple(anchors)
    require(1<=selection_age<=len(births) and holder not in ORIGINALS,"The source transition names an unavailable age or original holder")
    first=next(i for i,k in enumerate(births[:selection_age],1) if holder in k)
    require(first<selection_age,"The source holder has no actually held pre-source value to resolve")
    earlier=base+births[:selection_age-1]
    source=earlier+(births[selection_age-1],)
    before,after=(source_table(stage,holder,ORIGINALS,anchors) for stage in (earlier,source))
    require([row["mask"] for row in before]==[3,3] and [row["mask"] for row in after]==[1<<t for _,t in anchors],
            "The selected source erases an anchor, was already fixed, or does not resolve it on that birth")
    return {"holder_introduction":first,"source_age":selection_age,"source_knot":births[selection_age-1],
            "source_pre_stage_sha256":exact.stamp(earlier),"source_post_stage_sha256":exact.stamp(source),"before":before,"after":after}


def greedy_support(source,holder,anchors,order):
    """Compute source-only eligibility for a specified pruning order."""
    anchors=anchor_tuple(anchors)
    require(tuple(sorted(order))==ORIGINALS,"Original-name pruning does not visit each fixed coordinate once")
    support=ORIGINALS
    decisions=[]
    with Glucose4(bootstrap_with=list(clauses(source))) as solver:
        for name in order:
            trial=tuple(v for v in support if v!=name)
            blocked=[]
            for anchor,t in anchors:
                held=pins(trial,exact.as_word(anchor,trial))
                require(solver.solve(assumptions=held+pins((holder,),str(t))),"An original pin pruning loses a previously reported licensed sign")
                blocked.append(not solver.solve(assumptions=held+pins((holder,),str(1-t))))
            decisions.append((name,blocked))
            if all(blocked):
                support=trial
    require(support and [row["mask"] for row in source_table(source,holder,support,anchors)]==[1<<t for _,t in anchors],
            "The source-only greedy pins do not identify opposite nonempty readings")
    return support,decisions


def literal_projection(before,after,reference,holder,ports,support,anchors,*,declared_originals=()):
    """Four-bit tables sharing only the pinned originals between actual and intact reference."""
    anchors=anchor_tuple(anchors)
    require(set(declared_originals)<=set(ORIGINALS) and holder in names(before)
            and set(ports)<=set(names(before))|set(declared_originals) and len(set(ports)|{holder})==3,
            "An alleged old use has a new member or repeats its holder")
    width=max(names(after))+1
    reference_names=names(reference)
    translate={v:v if v in support else v+width for v in reference_names}
    require(set(names(after))&set(translate.values())==set(support),"The copies share an actual grown label or an unpinned original")
    mirrored=tuple(tuple(translate[v] for v in knot) for knot in reference)
    axes=(holder,translate[holder],*ports)
    halves=[]
    for stage in (before,after):
        rows=[]
        with Glucose4(bootstrap_with=list(clauses(stage+mirrored))) as solver:
            for anchor,t in anchors:
                held=exact.as_word(anchor,support)
                fixed=pins(support,held)
                states={}
                for word in ALL4:
                    if not solver.solve(assumptions=fixed+pins(axes,word)):
                        continue
                    model=satisfying_state(solver)
                    actual=model&((1<<width)-1)
                    ref=sum(1<<v for v,y in translate.items() if (model>>y)&1)
                    require(all(admitted(actual,k) for k in stage) and all(admitted(ref,k) for k in reference)
                            and exact.as_word(actual,support)==exact.as_word(ref,support)==held and (ref>>holder)&1==t
                            and exact.as_word(actual,(holder,))+exact.as_word(ref,(holder,))+exact.as_word(actual,ports)==word,
                            "A joined actual/reference witness violates its signed reading or one retained knot")
                    states[word]={"current_hex":hex(actual),"intact_reference_hex":hex(ref)}
                physical=sorted({w[0]+w[2:] for w in states})
                copied=sorted({w[1:] for w in states})
                rows.append({"anchor":hex(anchor),"readout_sign":t,"support_word":held,"physical":physical,
                             "substituted":copied,"full_words":states})
        require({w.translate(str.maketrans("01","10")) for w in rows[0]["full_words"]}==set(rows[1]["full_words"]),
                "Two exact complementary input bins produce noncomplementary word tables")
        halves.append({"ordered_actual_roster_sha256":exact.stamp(stage),"rows":rows,"pooled":sorted({w for r in rows for w in r["substituted"]})})
    return {"reference_stage_sha256":exact.stamp(reference),"support":support,"actual_holder":holder,"separate_reference_holder":translate[holder],
            "actual_partners":ports,"before":halves[0],"after":halves[1],"genuine_eight_to_six":halves[0]["pooled"]==list(ALL3) and halves[1]["pooled"]==list(MIXED)}


def all_singletons(base,births,source_age,use,holder,ports,support,anchors):
    """Remove only the current indexed original knot, preserving the full source copy."""
    reference=base+births[:source_age]
    prefix=births[:use-1]
    ending=births[:use]
    require(1<=source_age<use<=len(births) and tuple(sorted((holder,*ports)))==ending[-1],"The singleton panel changes its source/use identities")
    baseline=literal_projection(base+prefix,base+ending,reference,holder,ports,support,anchors)
    require(baseline["genuine_eight_to_six"],"An ineligible actual use is being counted in the intervention")
    rows=[]
    for i,knot in enumerate(base):
        lower=base[:i]+base[i+1:]
        states=literal_projection(lower+prefix,lower+ending,reference,holder,ports,support,anchors)
        releases=[]
        for row in states["after"]["rows"]:
            t=row["readout_sign"]
            equal=str(t)*3
            requested=str(1-t)+equal
            witness=row["full_words"].get(requested)
            require(bool(witness)==(equal in row["substituted"]),"Equal copied word is inconsistent with the physical NAE knot")
            if witness is not None:
                raw=int(witness["current_hex"],16)
                require([j for j,k in enumerate(base) if not admitted(raw,k)]==[i],"A release did not use its exact indexed lower omission")
                releases.append({"sign":t,"equal_word":equal,"original_hex":hex(raw&ORIGINAL_MASK),**witness})
        require(len(releases) in (0,2),"The complementary actual single-deletion results disagree")
        rows.append({"starting_index":i,"starting_knot":knot,"full_tables":states,"releases":releases})
    return baseline,rows
