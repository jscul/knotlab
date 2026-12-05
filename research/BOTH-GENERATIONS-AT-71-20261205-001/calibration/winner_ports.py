"""Exact partners of the sealed first success and its original-input lineage."""
from itertools import combinations, product
import json

from pysat.solvers import Glucose4

from forces import (CURRENT, HERE, MASK, Q, Q_BAD, R, R_BAD, RETURN, SINGLES, WORDS, bitword,
                    blob, cnf, complement, dataset, digest, forbidden, get_witness, need, pats,
                    projected, rosters)


OUTCOME="e861747297537ac23f2f27dee9c74e604c98b267"
N=(9,15,46)
FOUNDER=(12,15,46)
T=(0,3,32,46)
SIGNS=("0011","1100")
BINS=("001","110")
OLD_NAME_PORTS=(9,15,46,8,12)


def cell_states(stage,target):
    found={}
    with Glucose4(bootstrap_with=cnf(stage)) as solver:
        for values in product("01",repeat=len(OLD_NAME_PORTS)):
            cell="".join(values)
            units=pats(T,target)+pats(OLD_NAME_PORTS,cell)
            s=get_witness(solver,units,stage)
            if s is not None:
                found[cell]={"full_state":hex(s),"original_input":hex(s&MASK),
                             "new_operands":bitword(s,N),"R":bitword(s,R),"Q":bitword(s,Q),
                             "founding_operands":bitword(s,FOUNDER)}
    return found


def read_projection(stage,axes,conditions):
    with Glucose4(bootstrap_with=cnf(stage)) as solver:
        out={}
        for values in product("01",repeat=len(axes)):
            w="".join(values)
            s=get_witness(solver,conditions+pats(axes,w),stage)
            if s is not None:
                out[w]=hex(s)
        return out


def extend_only_46(stage,word):
    signed=pats(T,word)
    reversed_bit=complement(word[-1])
    sibling=word[:3]+reversed_bit
    before=projected(stage,T,word)
    after=stage+(N,)
    rows=[]
    for u,s in sorted(before.items()):
        clone=s^(1<<46)
        need((clone&MASK)==u and bitword(clone,T)==sibling and all(0<sum(clone>>a&1 for a in k)<3 for k in after),
             "the one-name example failed")
        rows.append({"original":hex(u),"before":hex(s),"only_46_reversed":hex(clone)})
    no_bad={}
    with Glucose4(bootstrap_with=cnf(stage)) as solver:
        for law in (FOUNDER,N):
            # Only these laws contain the flipped name. They could fail only if the other two
            # operands already equal the new value.
            others=tuple(a for a in law if a!=46)
            s=get_witness(solver,signed+pats(others,reversed_bit*2),stage)
            need(s is None,"some losing completion cannot reverse 46 on the same whole older state")
            no_bad[str(law)]={"other_two_values_needed_to_break_the_flip":reversed_bit*2,"feasible":False}
    return {"count":len(rows),"complete_original_sha256":digest(sorted(before)),
            "all_older_coordinates_preserved_in_each_example":True,"complete_original_examples":rows,
            "counterexample_queries_on_all_possible_pre_states":no_bad}


def run():
    scan,receipt=blob(OUTCOME,f"artifacts/{CURRENT}/{CURRENT}-E001_offers/scan.json.gz")
    win=scan["winner"]
    need(scan["bound"]==win["rank"]==134 and tuple(win["knot"])==N and tuple(win["payer"])==(15,46)
         and tuple(win["axes"])==T and tuple(win["words"])==SIGNS,"different winner or stop")
    base,births,refs=dataset(71)
    ro=rosters(base,births)
    src=rosters(base,births[:51])
    seed_law=(0,3,9)
    need(births[2]==seed_law and births[-1]==FOUNDER and [k for k in ro["intact"] if 46 in k]==[FOUNDER],
         "one of the simple supporting laws differs")
    directed=[i for i,k in enumerate(ro["intact"]) if {15,46}.issubset(k)]
    need(directed==[len(base)+70],"winner's actual payer is not supplied solely by founder at 71")
    arms={}
    for arm,stage in ro.items():
        need(seed_law in stage and FOUNDER in stage,"the partner laws must survive every named cut")
        pair_at_bins={w:read_projection(stage,(9,15),pats(T[:3],w)) for w in BINS}
        old={}
        for w,rword in zip(SIGNS,R_BAD,strict=True):
            pre=cell_states(stage,w)
            post=cell_states(stage+(N,),w)
            expected={key for key,row in pre.items() if len(set(row["new_operands"]))==2}
            need(expected==set(post),"the candidate removes a mixed operand word or retains an equal one")
            before_operands=sorted({c["new_operands"] for c in pre.values()})
            after_operands=sorted({c["new_operands"] for c in post.values()})
            current_R=sorted({c["R"] for c in post.values()})
            current_Q=sorted({c["Q"] for c in post.values()})
            expected_operand="101" if w==SIGNS[0] else "010"
            if arm in RETURN:
                need(after_operands==[expected_operand] and current_R==[rword],"one of the cuts rescues a different partner")
                ancestral_q=Q_BAD[w==SIGNS[1]] if arm!="omit_51" else rword
                need(current_Q==[ancestral_q],"different old Q mediation or immediate alternate route")
            else:
                need(before_operands==[w[-1]*3] and not post,"a single source unexpectedly rescues the target")
            survived=projected(stage+(N,),T,w)
            formation=projected(src[arm],R,rword)
            if arm in RETURN:
                need(survived.keys()==formation.keys(),"the restored original set differs from the source-at-51 original set")
            old[w]={"before_operands":before_operands,"after_operands":after_operands,"before_cells":pre,"after_cells":post,
                    "after_R_words":current_R,"after_Q_words":current_Q,
                    "reimposing_R_removes_every_restored_state":bool(post) and all(q in R_BAD for q in current_R),
                    "reimposing_Q_removes_every_restored_state":bool(post) and all(q in Q_BAD for q in current_Q),
                    "source_and_winner_input_sets_identical":set(formation)==set(survived),
                    "source_51_originals":[hex(u) for u in sorted(formation)],"winner_originals":[hex(u) for u in sorted(survived)],
                    "original_count":len(survived)}
        l,r=(set(old[w]["winner_originals"]) for w in SIGNS)
        need({hex(MASK^int(u,16)) for u in l}==r,"signed original sets not complements")
        arms[arm]={"retained_three_conditioned_9_and_15":pair_at_bins,"target":old}
    seen={}
    for w in SIGNS:
        case={a:set(arms[a]["target"][w]["winner_originals"]) for a in RETURN}
        seen[w]={a+" with "+b:len(case[a]&case[b]) for a,b in combinations(RETURN,2)}
    flips={w:extend_only_46(ro["intact"],w) for w in SIGNS}
    for w in SIGNS:
        now={z["original"] for z in flips[w]["complete_original_examples"]}
        need(all(now.isdisjoint(arms[a]["target"][w]["winner_originals"]) for a in RETURN),
             "a restored ancestral original was an intact supporting original")
    return {"issued_scan":receipt,"physical_inputs":refs,"stopping_rank":134,"payer":(15,46),
            "payer_donor":{"birth":71,"knot":FOUNDER,"roster_index":directed[0]},
            "retained_law_for_9":{"birth":3,"knot":seed_law},
            "written_candidate":N,"target_order":T,"signed_words":SIGNS,"joint_cell_order":OLD_NAME_PORTS,
            "physical_arms":arms,"complete_intact_state_single_flip":flips,"restoring_input_intersections":seen}


if __name__=="__main__":
    result=run()
    path=HERE/"winner_ports.json"
    encoded=json.dumps(result,indent=2)+"\n"
    if path.exists():
        need(path.read_text()==encoded,"signed partner evidence changed")
    else:
        path.write_text(encoded)
    print("Each cut, both signs, all prior source original sets and every losing full-state flip verified.")
