"""Independent necessary-condition exhaustion for an existing measured letter and one old closing."""

from collections import Counter
from itertools import combinations,product
import json
from subprocess import check_output

from pysat.solvers import Glucose4

from export_check import CUTS, DESIGN, PREVIOUS, ROOT, base_input, laws, native_cnf


def pins(names,word):
    return [v+1 if b else -v-1 for v,b in zip(names,word,strict=True)]


def can_split(board,condition,triple):
    """A not-all-equal triple iff one of two consecutive pairs differs."""
    for x,y in zip(triple,triple[1:]):
        for side in (1,-1):
            if board.solve(assumptions=condition+[side*(x+1),-side*(y+1)]):
                return True
    return False


def twins(stage,other_stage=None):
    # Join two copies at all 27 originals, giving each grown distinction of the second
    # copy a disjoint SAT variable. The first copy realizes the lost word.
    other=lambda v:v if v<27 else v+10
    second=stage if other_stage is None else other_stage
    return Glucose4(bootstrap_with=native_cnf(stage)+native_cnf([tuple(map(other,k)) for k in second]))


def held(rows):
    return {p for row in rows for p in combinations(row,2)}


def zero(stage,external,earlier_cuts):
    """Treat the last archived top as the determining write and require only its six strict ancestors."""
    pre=stage[:-1]
    old=Glucose4(bootstrap_with=native_cnf(pre))
    active=Glucose4(bootstrap_with=native_cnf(stage))
    fixed_original=twins(pre,stage)
    lower=[Glucose4(bootstrap_with=native_cnf(stage[:i]+stage[i+1:])) for i in earlier_cuts[:4]]
    upper=[twins(pre,stage[:i]+stage[i+1:]) for i in earlier_cuts[4:]]
    counts=Counter()
    try:
        for index in range(len(external)):
            for g in range(27,33):
                axes=external[:index]+(g,)+external[index+1:]
                if any(not active.solve(assumptions=pins(axes[:i]+axes[i+1:],w))
                       for i in range(len(axes)) for w in product((0,1),repeat=len(axes)-1)):
                    continue
                counts["panels_with_full_proper_projections"]+=1
                for tail in product((0,1),repeat=len(axes)-1):
                    word=(0,)+tail
                    condition=pins(axes,word)
                    if not old.solve(assumptions=condition) or active.solve(assumptions=condition):
                        continue
                    counts["new_complementary_word_pairs"]+=1
                    if not fixed_original.solve(assumptions=condition+pins((g+10,),(1-word[index],))):
                        continue
                    if not all(b.solve(assumptions=condition) for b in lower):
                        continue
                    same=condition+pins((g+10,),(word[index],))
                    if all(b.solve(assumptions=same) for b in upper):
                        counts["survivors"]+=1
    finally:
        for b in [old,active,fixed_original,*lower,*upper]:
            b.delete()
    assert not counts["survivors"]
    return dict(counts)


def run(name):
    data=json.loads(check_output(["git","show",f"{DESIGN}:{PREVIOUS}/{name}.json"],cwd=ROOT))
    offers=data.get("all_nine_offers") or data["all_ten_offers"]
    older=base_input()
    stage=older+laws(offers)
    external=tuple(data["six_or_seven_measured_names"])
    cuts=tuple(CUTS)+(len(older)+3,len(older)+7,len(stage)-1)
    subset=[stage[:i]+stage[i+1:] for i in cuts]
    eligible=set.intersection(*(held(short) for short in subset))
    triples=[k for k in combinations(range(33),3) if k not in stage and any(p in eligible for p in combinations(k,2))]
    counts=Counter()
    sizes=Counter()
    survivors=[]
    unaligned_example=None
    boards=[Glucose4(bootstrap_with=native_cnf(row)) for row in subset]
    intact=Glucose4(bootstrap_with=native_cnf(stage))
    twin=twins(stage)
    upper_twins=[twins(stage,row) for row in subset[4:]]
    try:
        for index in range(len(external)):
            for g in range(27,33):
                axes=external[:index]+(g,)+external[index+1:]
                counts["panels"]+=1
                representatives=[[0]+list(w) for w in product((0,1),repeat=len(axes)-1)]
                counts["all_signed_words_mod_complement"]+=len(representatives)
                if any(not intact.solve(assumptions=pins(axes[:i]+axes[i+1:],w))
                       for i in range(len(axes)) for w in product((0,1),repeat=len(axes)-1)):
                    counts["panels_with_an_inherited_proper_loss"]+=1
                    continue
                for w in representatives:
                    condition=pins(axes,w)
                    sibling=condition+pins((g+10,),(1-w[index],))
                    if not twin.solve(assumptions=sibling):
                        continue
                    if any(not any(board.solve(assumptions=condition+pins(stage[cut],(bit,)*3)) for bit in (0,1))
                           for cut,board in zip(cuts,boards,strict=True)):
                        continue
                    counts["words_with_all_seven_individual_defects_and_pre_sibling"]+=1
                    # Determine exact equivalence classes on this word, from SAT witnesses
                    # for unequal pairs. Each newly excluding triple must lie in one class.
                    classes=[]
                    for v in range(33):
                        for members in classes:
                            if not can_split(intact,condition,(v,members[0])):
                                members.append(v)
                                break
                        else:
                            classes.append([v])
                    ids={v:i for i,c in enumerate(classes) for v in c}
                    for k in triples:
                        if len({ids[v] for v in k})!=1:
                            continue
                        counts["excluded_words_on_physically_available_unordered_triples"]+=1
                        grown_second=tuple(v if v<27 else v+10 for v in k)
                        if not can_split(twin,sibling,grown_second):
                            continue
                        if any(not can_split(board,condition,k) for board in boards):
                            continue
                        counts["all_seven_returns_and_same_original_survivor"]+=1
                        # No comparison of the missing word to an archived signed word.
                        restricted=False
                        for i in range(len(axes)):
                            sub=axes[:i]+axes[i+1:]
                            if any(not can_split(intact,pins(sub,x),k) for x in product((0,1),repeat=len(sub))):
                                restricted=True
                                break
                        if not restricted:
                            counts["proper_word_with_unaligned_upper_returns"]+=1
                            same_word=condition+pins((g+10,),(w[index],))
                            if all(can_split(board,same_word,grown_second) for board in upper_twins):
                                survivors.append((axes,w,k))
                            else:
                                sizes["upper_return_cannot_share_a_word_supporting_original"]+=1
                                if unaligned_example is None:
                                    failing=[i for i,board in zip((4,8,len(offers)),upper_twins,strict=True)
                                             if not can_split(board,same_word,grown_second)]
                                    unaligned_example={"measured_names":axes,"word":w,"proposed_closing":k,
                                                       "upper_births_failing_aligned_restoration":failing}
                        else:
                            sizes["proper_projection_rejects"]+=1
    finally:
        intact.delete()
        twin.delete()
        for board in boards+upper_twins:
            board.delete()
    return {"archived":name,"zero_additional_births":zero(stage,external,cuts[:-1]),"whole_real_knots_on_common_held_pairs":len(triples),
            "counts":dict(counts),"last_obligation":dict(sizes),"unaligned_example":unaligned_example,"survivors":survivors}


if __name__=="__main__":
    result=[run(name) for name in ("top_six","top_seven","top_ten")]
    assert not any(s["survivors"] for s in result)
    print(json.dumps(result,separators=(",",":")))
