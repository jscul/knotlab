"""Exact payable menu on the current roster. No next proposal or random generator is an input."""
from collections import Counter, defaultdict
from contextlib import ExitStack
from fractions import Fraction
from functools import cache
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
import json
from pathlib import Path

from pysat.solvers import Minisat22


ROOT=Path(__file__).resolve().parents[3]
R=(3,4,44,25)
Q=(3,4,18,25)
R_BAD=("0110","1001")
ORIGINALS=tuple(range(27))
WORDS=tuple(format(i,"04b") for i in range(16))
ELEVEN=("physical","bare_K","fresh_true","fresh_null","requested_intact","omit_D","omit_J","intact","omit_M","omit_K","omit_M_K")


def need(test,message):
    if not test:
        raise ValueError(message)


def stamp(value):
    return sha256(json.dumps(value,separators=(",",":")).encode()).hexdigest()


def flip(word):
    return word.translate(str.maketrans("01","10"))


def at(word,slot,value):
    return word[:slot]+value+word[slot+1:]


def first():
    return {"phase":1,"axes":R,"missing":R_BAD,"holder":44,"slots":(0,1,3),"roles":ELEVEN,
            "immediate":"bare_K","relations":{"bare_K":R,"omit_D":Q,"omit_J":Q},
            "aligned":{w:{name:w for name in ("bare_K","omit_D","omit_J")} for w in R_BAD}}


def second(axes,missing,introduced_holder,*,latest="omit_mark",true="fresh_true_mark",neutral="fresh_null_mark",roles=None):
    axes=tuple(axes)
    missing=tuple(sorted(missing))
    need(len(axes)==4 and len(set(axes))==4 and 44 in axes and introduced_holder>44 and introduced_holder in axes
         and len(missing)==2 and len(missing[0])==4 and set(missing[0])<={"0","1"} and
         missing[1]==flip(missing[0]),"Invalid first drawn reading")
    index=axes.index(introduced_holder)
    need(axes[:index]+axes[index+1:]==R[:index]+R[index+1:] and R[index] in ORIGINALS,
         "The first reading did not replace a single original position")
    slots=tuple(i for i,n in enumerate(axes) if n in ORIGINALS)
    rel={latest:axes,"bare_K":R,"omit_D":Q,"omit_J":Q}
    align={}
    for w in missing:
        old=[v for v in R_BAD if all(w[i]==v[i] for i in range(4) if i!=index)]
        need(len(old)==1,"The first source has no unique signed ancestor")
        align[w]={latest:w,"bare_K":old[0],"omit_D":old[0],"omit_J":old[0]}
    expected=(*ELEVEN,latest,true,neutral)
    roles=tuple(roles) if roles is not None else expected
    need(len(set(expected))==14 and set(expected)==set(roles) and len(roles)==14,"Fourteen distinct enrolled roles required")
    return {"phase":2,"axes":axes,"missing":missing,"holder":introduced_holder,"slots":slots,"roles":roles,
            "immediate":latest,"relations":rel,"aligned":align}


@cache
def gates():
    p=next((ROOT/"experiments/PROSPECTIVE-LOWER-REUSE-20261205-001").glob("*/control.py"))
    s=spec_from_file_location("prospective392_gates",p)
    m=module_from_spec(s)
    s.loader.exec_module(m)
    return m


def gate_book():
    return gates().GateBook()


def lit(name,bit,shift=0):
    n=name+(shift if name>=27 else 0)+1
    return n if bit=="1" else -n


def pins(names,word,shift=0):
    return tuple(lit(n,b,shift) for n,b in zip(names,word,strict=True))


def cnf(stage,shift=0):
    return [tuple(lit(n,b,shift) for n in knot) for knot in stage for b in "10"]


def solver(stack,stage):
    return stack.enter_context(Minisat22(bootstrap_with=cnf(stage)))


def twin(stack,cut,intact,shift):
    return stack.enter_context(Minisat22(bootstrap_with=cnf(cut)+cnf(intact,shift)))


def whole_mask(s,axes):
    return sum(1<<i for i,w in enumerate(WORDS) if s.solve(assumptions=pins(axes,w)))


def original_pins(u):
    return tuple((i+1) if (u>>i)&1 else -(i+1) for i in ORIGINALS)


def model(s):
    return sum(1<<(x-1) for x in s.get_model() if x>0)


def projected(stage,units):
    found=[]
    with Minisat22(bootstrap_with=cnf(stage)) as s:
        while s.solve(assumptions=units):
            u=model(s)&((1<<27)-1)
            found.append(u)
            s.add_clause([-v for v in original_pins(u)])
    return tuple(sorted(found))


def forced_names(s,axes,w,slot,width):
    """Only names with h's sign in every realizing state can be co-operands of a closing triple."""
    fixed=pins(axes,w)
    need(s.solve(assumptions=fixed),"Empty four-word sector reached the necessary filter")
    hval=w[slot]
    reference=model(s)
    candidates=[n for n in range(width) if n!=axes[slot] and ((reference>>n)&1)==int(hval)]
    return tuple(n for n in candidates if not s.solve(assumptions=fixed+(lit(n,flip(hval)),)))


def verify_maps(stage,cuts,arms,n):
    """Validate exactly that the paid histories project to their declared real omissions."""
    for name,arm in arms.items():
        raw=tuple(k for i,k in enumerate(stage) if i not in cuts[name])
        mapping=tuple(arm.names(range(n)))
        private={v:(ref,f) for v,ref,f in arm.private_bits}
        real=dict(zip(mapping,range(n),strict=True))
        need(len(real)==n and not set(real)&set(private),"A paid name aliases another identity")
        paid_raw=[k for k in arm.stage if set(k).isdisjoint(private)]
        need(sorted(paid_raw)==sorted(arm.names(k) for k in raw),"Paid real laws differ from the literal deletion")
        for k in arm.stage:
            if set(k).isdisjoint(private):
                continue
            deps={real[v] if v in real else private[v][0] for v in k}
            need(all(0<=r<n for r in deps),"Undeclared private dependency")
            names=tuple(sorted(deps))
            for value in range(1<<len(names)):
                state={r:(value>>i)&1 for i,r in enumerate(names)}
                bits=[state[real[v]] if v in real else state[private[v][0]]^private[v][1] for v in k]
                need(any(bits) and not all(bits),"Private source does not lift all real states")


def source_possible(preboards,spec,source_word):
    return all(s.solve(assumptions=pins(spec["relations"][k],spec["aligned"][source_word][k])) for k,s in preboards.items())


def event_possible(spec,axes,w,aligned,preboards,premate,width):
    y=pins(axes,w)
    for name,s in preboards.items():
        if not s.solve(assumptions=y+pins(spec["relations"][name],aligned[name])):
            return False
    old_slot=axes.index(spec["holder"])
    other=at(w,old_slot,flip(w[old_slot]))
    immediate=spec["immediate"]
    return premate.solve(assumptions=y+pins(spec["relations"][immediate],aligned[immediate])+pins(axes,other,width))


def exact_sign(post,cutboards,twins,spec,axes,w,slot,aligned,width,before_stage,pre,from_origins,flip_cache):
    y=pins(axes,w)
    for role,board in cutboards.items():
        required=pins(spec["relations"][role],aligned[role])
        if not board.solve(assumptions=y+required):
            return None,role+"_no_restoration"
        if any(board.solve(assumptions=y+(-v,)) for v in required):
            return None,role+"_bypass"
    old_slot=axes.index(spec["holder"])
    counterpart=at(w,old_slot,flip(w[old_slot]))
    joined=y+pins(axes,counterpart,width)
    immediate=spec["immediate"]
    if not twins[immediate].solve(assumptions=joined):
        return None,"no_immediate_same_original_h_and_retained_mate"
    same_u=model(twins[immediate])&((1<<27)-1)
    key=(axes,w)
    if key not in flip_cache:
        h=axes[slot]
        incident=[k for k in before_stage if h in k]
        flip_cache[key]=all(not pre.solve(assumptions=y+pins(k,at(b*3,k.index(h),flip(b))))
                            for k in incident for b in "01")
    sibling=at(w,slot,flip(w[slot]))
    if flip_cache[key]:
        siblings={"proof":"all_full_states_flip_only_holder","prior_incident_count":sum(axes[slot] in k for k in before_stage)}
    else:
        if key not in from_origins:
            from_origins[key]=projected(before_stage,y)
        support=from_origins[key]
        if any(not post.solve(assumptions=original_pins(u)+pins(axes,sibling)) for u in support):
            return None,"missing_post_sibling_on_one_pre_original"
        siblings={"proof":"complete_original_enumeration","originals":len(support),"originals_sha256":stamp(support)}
    details={"matched_ancestry":aligned,"same_input_mate_U":hex(same_u),"all_siblings":siblings}
    if spec["phase"]==2:
        counterpart=at(w,axes.index(44),flip(w[axes.index(44)]))
        details["older_same_U_h_and_first_holder"]=twins["bare_K"].solve(assumptions=y+pins(axes,counterpart,width))
    return details,None


def paid_spelling(knot,pair,roles,arms,book,checked):
    passes={}
    for role in roles:
        arm=arms[role]
        p=arm.names(pair)
        k=arm.names(knot)
        ds=tuple(i for i,law in enumerate(arm.stage) if set(p)<=set(law))
        if not ds:
            return False,{"role":role,"reason":"missing_same_payer","mapped_pair":p}
        if role not in checked:
            checked[role]=book.check(arm.stage+(k,))
        gate=checked[role]
        if not gate["passes"]:
            return False,{"role":role,"reason":"whole_stage_gate","gate":gate}
        passes[role]={"mapped_pair":p,"donor_indices":ds,"gate_key":gate["gate_key"],"after_sha256":gate["ordered_stage_sha256"]}
    return True,passes


def holder_clock(stage,cuts,born,spec):
    # The immutable 58 cut fixes the boundary of the original roster even for a new phase-two mark.
    lower_count,=tuple(index-57 for index in cuts["bare_K"])
    index,=cuts[spec["immediate"]]
    mark=index+1-lower_count
    need(lower_count==34 and 0<=index<len(stage) and (mark==58 if spec["phase"]==1 else mark>58),
         "Invalid lower or mark boundary")
    width=max(max(k) for k in stage[:index+1])+1
    rebuilt={}
    for age,knot in enumerate(stage[index+1:],mark+1):
        last=max(knot)
        need(last<=width,"An existing name was skipped by the real chronology")
        if last==width:
            rebuilt[width]=age
            width+=1
    need(born==rebuilt,"The menu needs all and only previously born post-mark holders")
    return len(stage)-lower_count,mark


def build(stage,born,cuts,arms,spec=None,*,book=None):
    """Read every eligible holder on the current prefix, before the next draw. Does not mutate its histories."""
    stage=tuple(map(tuple,stage))
    spec=first() if spec is None else spec
    width=1+max(max(k) for k in stage)
    roles=tuple(spec["roles"])
    need(set(roles)==set(arms)==set(cuts) and len(stage)==len(set(stage)),"Invalid chronological roster or roles")
    physical=arms["physical"]
    need(physical.stage==stage and not cuts["physical"] and all(
         isinstance(h,int) and 27<=h<width and h not in spec["axes"] for h in born),"Invalid physical or post-mark holder state")
    age,mark=holder_clock(stage,cuts,born,spec)
    held={p for k in stage for p in combinations(k,2)}
    written=set(stage)
    summary={"phase":spec["phase"],"source_birth":mark,"current_birth":age,"next_birth":age+1,
             "pre_stage_sha256":stamp(stage),"width":width,"distinct_held_pairs":len(held),
             "old_payable_aliases":len(held)*(width-2)-3*len(stage),"postmark_holders":sorted(born),
             "spec_axes":spec["axes"],"spec_missing":spec["missing"],"slots":spec["slots"],"structural_candidates":[],
             "pure_signed":[],"qualified":[],"refused_signed_spellings":[],"rejections":{},"exact_raw_mass":[0,1]}
    stopped=[role for role in roles if arms[role].first_failure is not None]
    if stopped:
        summary["permanent_zero"]={"already_unpaid":stopped}
        return summary
    raw={name:tuple(k for i,k in enumerate(stage) if i not in cuts[name]) for name in spec["relations"]}
    width_by_row={h:born[h] for h in sorted(born)}
    rejects=Counter()
    layouts_checked=False
    active={}
    with ExitStack() as stack:
        pre=solver(stack,stage)
        preboards={name:solver(stack,cut) for name,cut in raw.items()}
        # Every problem is invariant under global bit complement, including the paid presentations.
        if not source_possible(preboards,spec,spec["missing"][0]):
            summary["permanent_zero"]={"one_or_more_ancestral_source_signs_closed":True}
            return summary
        if not born:
            return summary
        premate=twin(stack,raw[spec["immediate"]],stage,width)
        for h in width_by_row:
            for slot in spec["slots"]:
                axes=tuple(h if i==slot else v for i,v in enumerate(spec["axes"]))
                if whole_mask(pre,axes)!=65535:
                    rejects["panel_not_complete"]+=1
                    continue
                source_w=spec["missing"][0]
                for b in "01":
                    w=at(source_w,slot,b)
                    if not event_possible(spec,axes,w,spec["aligned"][source_w],preboards,premate,width):
                        rejects["source_or_same_U_already_unavailable"]+=1
                        continue
                    names=forced_names(pre,axes,w,slot,width)
                    for d,e in combinations(names,2):
                        if d in axes and e in axes:
                            continue
                        k=tuple(sorted((h,d,e)))
                        if k in written or not any(p in held for p in combinations(k,2)):
                            continue
                        active.setdefault(k,[]).append((h,slot,axes,w))
        from_origins={}
        flip_cache={}
        summary["structural_candidates"]=list(sorted(active))
        for k in sorted(active):
            next_stage=stage+(k,)
            wins=[]
            with ExitStack() as after:
                post=solver(after,next_stage)
                appended={name:cut+(k,) for name,cut in raw.items()}
                postboards={name:solver(after,cut) for name,cut in appended.items()}
                to_test={spec["immediate"]}|({"bare_K"} if spec["phase"]==2 else set())
                twins={name:twin(after,appended[name],next_stage,width) for name in to_test}
                for h,slot,axes,w in sorted(active[k]):
                    target=65535^(1<<int(w,2))^(1<<int(flip(w),2))
                    if whole_mask(post,axes)!=target:
                        rejects["nonexact_target_loss"]+=1
                        continue
                    signs={}
                    for word,source_w in ((w,spec["missing"][0]),(flip(w),spec["missing"][1])):
                        evidence,failure=exact_sign(post,postboards,twins,spec,axes,word,slot,spec["aligned"][source_w],
                                                   width,stage,pre,from_origins,flip_cache)
                        if failure:
                            rejects[failure]+=1
                            break
                        signs[word]=evidence
                    if len(signs)==2:
                        wins.append({"holder":h,"holder_birth":born[h],"slot":slot,"axes":axes,"lost":sorted(signs),"signed":signs,
                                     "before_mask":65535,"after_mask":target,"all_three_name_projections_open":True})
            if not wins:
                continue
            if not layouts_checked:
                verify_maps(stage,cuts,arms,width)
                layouts_checked=True
            if book is None:
                book=gate_book()
            summary["pure_signed"].append({"knot":k,"panels":wins})
            checked={}
            for pair in combinations(k,2):
                if pair not in held: continue
                passed,evidence=paid_spelling(k,pair,roles,arms,book,checked)
                if passed:
                    summary["qualified"].append({"knot":k,"payer":pair,"third":next(v for v in k if v not in pair),
                                                 "panels":wins,"paid":evidence})
                else:
                    summary["refused_signed_spellings"].append({"knot":k,"payer":pair,**evidence})
    mass=Fraction(9*len(summary["qualified"]),10*len(held)*width)
    summary["exact_raw_mass"]=[mass.numerator,mass.denominator]
    summary["rejections"]=dict(sorted(rejects.items()))
    return summary


def on_reader(reader,spec=None,*,book=None):
    return build(reader.stage,reader.born,reader.cuts,reader.arms,spec,book=book)


def for_receiving(reader,*,book=None):
    """Translate the second reader's verified source axes, signs, and current chronological arms."""
    config=reader.settings
    spec=second(config["S"],config["S_words"],config["h1"])
    need(tuple(config["R"])==R and tuple(config["Q"])==Q and tuple(config["slots"])==spec["slots"]
         and set(config["R_words"])==set(config["Q_words"])==set(R_BAD),"Invalid receiving-source relations")
    for sw,aligned in spec["aligned"].items():
        need(config["alignment"][sw]=={"S":sw,"R":aligned["bare_K"],"Q":aligned["omit_D"]},
             "The current mark has a different signed alignment")
    return on_reader(reader,spec,book=book)
