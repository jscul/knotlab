"""Literal checks for the four-arm release and fixed-exterior comparisons."""

import argparse
import hashlib
import json
import sys
import time
from fractions import Fraction
from functools import cache
from itertools import product
from pathlib import Path


RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(RESEARCH / "KEEP-BOTH-20261219-001/replayA"))
from literal_parts import Factor, State, StateParts, fixed_word, ledger, resources, seed_check_and_state, words, witness


def pay(state,pair,steps,stage,expected=True):
    group = state.birth(pair,steps,stage)
    row = steps[-1]
    n = row["eligible"]
    ordered = [Fraction(1,n*d) if group else Fraction(0) for d in row["degrees"]]
    assert Fraction(row["price"]) == sum(ordered)
    row["ordered_prices"] = list(map(str,ordered))
    if expected is not None:
        assert bool(group)==expected,row
    return group


def trial(state,pair,expected):
    trace = []
    pay(state.copy(),pair,trace,"named trial",expected)
    return trace[0]


def digest(root):
    @cache
    def get(n):
        if n<2:
            return bytes([n])
        letter,zero,one = words.nodes[n]
        return hashlib.sha256(letter.to_bytes(8,"big")+get(zero)+get(one)).digest()
    return get(root).hex()


def reader_prefix(state,issue,steps):
    a = pay(state,issue[:2],steps,"reader first double")
    b = pay(state,issue[2:4],steps,"reader second double")
    c = pay(state,(issue[4],a[0]),steps,"reader third cross")
    return a,b,c,issue[5]


def isolated_sister(plan):
    old = tuple(range(8,2,-1))

    @cache
    def even_word(i,weight):
        if i==len(old):
            return int(weight in (2,4))
        return words.node(old[i],even_word(i+1,weight),even_word(i+1,weight+1))

    route = [step for step in plan["steps"] if step["stage"].startswith("sister ")]
    state = StateParts((Factor.found(even_word(0,0)),),route[0]["issued"][0])
    replay = []
    for step in route:
        assert pay(state,step["pair"],replay,step["stage"]) == step["issued"]
    assert len(state.factors)==1 and state.live()==set(plan["sister_names"])
    return state.factors[0]


def large_launch(tail_length):
    state,twelve = seed_check_and_state()
    steps = []
    q = pay(state,(1,2),steps,"seed")
    p = tuple(range(3,9))
    a,b,c,h = reader_prefix(state,q,steps)
    left = set(p)

    def extend(pair,stage):
        nonlocal left
        group = pay(state,pair,steps,stage)
        left = (left-set(pair))|set(group)
        return group

    d = extend(p[:2],"sister first double")
    e = extend((p[2],d[0]),"sister first cross")
    old_five,old_six = d[1:],e
    for _ in range(tail_length):
        issue = extend((old_five[0],old_six[0]),"sister follow-on cross")
        old_five,old_six = old_six[1:],issue

    w = pay(state,(a[1],c[0]),steps,"reader first extra cross")
    x = pay(state,(a[2],c[1]),steps,"reader second extra cross")
    y = pay(state,(w[0],x[0]),steps,"reader cross the two new issues")
    z = pay(state,(c[2],y[0]),steps,"reader cross the old four with the latest issue")
    arms = ((w[1:],x[1:]),(z,y[1:]))
    assert [tuple(map(len,arm)) for arm in arms]==[(5,5),(6,5)]
    return state,{"steps":steps,"twelve":twelve,"pending_pair":(h,b[0]),"reader_B_tail":b[1:],
                  "reader_triples":(a[3:],c[3:]),"arms":arms,"sister_names":sorted(left),"menu":ledger(state)}


def before_release(start,plan,within):
    state,steps = start.copy(),[]
    records = []
    for (a,b),bit in zip(plan["arms"],within,strict=True):
        x = pay(state,(a[0],a[1] if bit else b[0]),steps,"matched first choice")
        y = pay(state,(b[1],b[0] if bit else a[1]),steps,"matched second choice")
        records.append({"left":a[2:],"right":b[2:],"X":x,"Y_tail":y[1:],"Y_payer":y[0]})
    shared = pay(state,tuple(r["Y_payer"] for r in records),steps,"cross the second issues")
    return state,records,shared,steps


def read_remainders(state,records,partner,steps):
    left0,left1 = [r["left"] for r in records]
    pay(state,(left1[0],partner),steps,"shorten the four")
    usable = left0,left1[1:]
    assert all(len(g)==3 for g in usable)
    issues = [pay(state,g[:2],steps,"double a surviving triple") for g in usable]
    ordinary_new = pay(state,tuple(g[2] for g in usable),steps,"pay the two surviving singletons")
    return issues,ordinary_new


def large_arm(start,plan,within):
    ancestor,records,shared,match = before_release(start,plan,within)
    expected = all(within)
    pre_separator = ancestor.copy()
    prior_steps = []
    prior_issues,_ = read_remainders(pre_separator,records,shared[0],prior_steps)
    base_test = {"steps":prior_steps,"joint":trial(pre_separator,tuple(g[0] for g in prior_issues),expected),
                 "reader_still_pending":trial(pre_separator,plan["pending_pair"],True)}

    state = ancestor.copy()
    split = []
    released_issue = pay(state,plan["pending_pair"],split,"finish odd reader and split")
    daughter = state.at(released_issue[0])
    other_names = set(plan["sister_names"])
    sister = next(f for f in state.factors if f.names==other_names)
    assert len(daughter.names)==58 and len(state.factors)==2
    assert sister.root==isolated_sister(plan).root
    old = set(daughter.names)
    cut = {"daughter_names":sorted(old),"sister_names":sorted(sister.names),"sister_root_sha256":digest(sister.root),
           "sister_equals_isolated_even_replay":True,"daughter_words":daughter.words,"menu":ledger(state),"split":split[0]}
    follow_steps = []
    issues,filler = read_remainders(state,records,released_issue[0],follow_steps)
    early = trial(state,tuple(g[0] for g in issues),expected)
    for record in records:
        g = record["X"]
        for i in (0,2,4):
            pay(state,g[i:i+2],follow_steps,"spend two old X slots")

    other_groups = [*plan["reader_triples"],*(r["right"] for r in records),plan["reader_B_tail"],
                    released_issue[1:],*(r["Y_tail"] for r in records),shared]
    assert {n for g in other_groups for n in g} == old & state.live()
    leftover = []
    for group in other_groups:
        for i in range(0,len(group)-1,2):
            pay(state,group[i:i+2],follow_steps,"spend two old ordinary slots")
        if len(group)%2:
            leftover.append(group[-1])
    for i in range(0,len(leftover),2):
        pay(state,tuple(leftover[i:i+2]),follow_steps,"cross old odd remainders")
    assert state.live().isdisjoint(old)
    assert state.at(plan["sister_names"][0]).root==sister.root
    later = trial(state,tuple(g[0] for g in issues),expected)
    individual = [trial(state,(g[0],filler[0]),bit) for g,bit in zip(issues,within,strict=True)]
    return {"settings":within,"match":match,"before_split_control":base_test,"cut":cut,"follow":follow_steps,
            "early_joint_trial":early,"remaining_old_daughter_names":sorted(old & state.live()),
            "final_joint_trial":later,"individual_trials":individual,"end_menu":ledger(state)}


def encode_word(names,word):
    return tuple((n,(word>>i)&1) for i,n in enumerate(names))


def named_words(state,names):
    patches = [tuple((n,i) for i,n in enumerate(names) if n in f.names) for f in state.factors]
    return [v for v in range(1<<len(names))
            if all(fixed_word(f.root,tuple((n,(v>>i)&1) for n,i in patch))
                   for f,patch in zip(state.factors,patches,strict=True) if patch)]


def exterior_sections(factor,names):
    initial = tuple(fixed_word(factor.root,encode_word(names,v)) for v in range(1<<len(names)))

    @cache
    def scan(residues):
        live = [r for r in residues if r>1]
        if not live:
            mask = sum(1<<i for i,r in enumerate(residues) if r)
            return {mask:()} if mask else {}
        letter = words.nodes[live[0]][0]
        assert all(words.nodes[r][0]==letter for r in live)
        answer = {}
        for bit in (0,1):
            update = tuple(words.nodes[r][bit+1] if r>1 else r for r in residues)
            for mask,exterior in scan(update).items():
                answer.setdefault(mask,((letter,bit),)+exterior)
        return answer

    return scan(initial)


def mask_words(mask):
    return [i for i in range(mask.bit_length()) if mask>>i&1]


def pair_comoves(mask,slots):
    changes = sum(1<<i for i in slots)
    return any(mask>>(v^changes)&1 for v in mask_words(mask))


def seed_release(redeem=False):
    state,twelve = seed_check_and_state()
    trace = []
    q = pay(state,(1,2),trace,"seed")
    p = tuple(range(3,9))
    for i in range(3):
        pay(state,(p[i],q[i]),trace,"first three crosses")
    before = state.copy()
    issue = pay(state,(p[3],q[3]),trace,"fourth cross releases two opposed pairs")
    r,s = p[4:],q[4:]
    six = pay(state,r,trace,"redeem a pair as a separate even six") if redeem else issue
    return state,before,(r,s),six,trace,twelve


def one_step_sections():
    state,before,sides,issue,trace,twelve = seed_release()
    a,b = sides
    target = a+b
    results = []
    for names in (a,b,target):
        menus = exterior_sections(before.at(names[0]),names)
        after = named_words(state,names)
        matches = sum(1<<v for v in after) in menus
        assert matches == (len(names)==2)
        results.append({"names":names,"after_words":after,"old_sections":[{"words":mask_words(m),"exterior":e} for m,e in menus.items()],
                        "one_section_matches":matches})
    joint = exterior_sections(before.at(target[0]),target)
    cross = (a[0],b[0])
    assert all(pair_comoves(m,(0,2)) for m in joint)
    old_factor = before.at(target[0])
    final_ones = set().union(*(witness(f.root) for f in state.factors))
    payers = trace[-1]["pair"]
    old_exterior = [(n,int(n in final_ones)) for n in old_factor.names-set(target)-set(payers)]
    required = 1^(sum(n in final_ones for n in issue)&1)
    sections = []
    for bit in (0,1):
        places = old_exterior+[(payers[0],bit),(payers[1],bit^required)]
        prior = fixed_word(old_factor.root,places)
        sections.append([v for v in range(1<<len(target)) if fixed_word(prior,encode_word(target,v))])
    assert sorted(set(sections[0])&set(sections[1]))==results[-1]["after_words"]
    return {"twelve":twelve,"steps":trace,"menu":ledger(state),"sections":results,"two_restored_sections":sections,
            "cross_before":trial(before,cross,True),"cross_after":trial(state,cross,False),
            "use_each_pair":[trial(state,g,True) for g in sides]}


def multiply_prices(trace):
    value = Fraction(1)
    for r in trace:
        value *= Fraction(r["price"])
    return value


def even_pair_trial(start,pair,expected):
    return even_pair_list(start.copy(),pair,expected)


def even_pair_list(state,pair,expected):
    trace = []
    issue = pay(state,pair,trace,"designated even-pair question")
    _,b,_,h = reader_prefix(state,issue,trace)
    end = pay(state,(h,b[0]),trace,"complete the even-pair question",expected)
    return {"steps":trace,"pays":bool(end),"named_price":str(multiply_prices(trace))}


def reorder_factor(factor, names):
    order = sorted(((names.get(n,n),n) for n in factor.names),reverse=True)

    @cache
    def rename(root,i):
        if not root or i==len(order):
            return root
        new,old = order[i]
        zero,one = (fixed_word(root,((old,bit),)) for bit in (0,1))
        return words.node(new,rename(zero,i+1),rename(one,i+1))

    return rename(factor.root,0)


def early_order_control(original,six,late,late_outside,old):
    late = late.copy()
    late_inside = even_pair_list(late,old[:2],True)["steps"]
    early = original.copy()
    early_inside = even_pair_list(early,old[:2],True)["steps"]
    outside = []
    issue = pay(early,six[:2],outside,"external double after the early internal list")
    _,_,c,h = reader_prefix(early,issue,outside)
    pay(early,(h,c[0]),outside,"finish with C1 after the early internal list")
    renames = {a:b for l,r in zip(early_inside+outside,late_inside+late_outside,strict=True)
               for a,b in zip(l["issued"],r["issued"],strict=True)}
    assert {reorder_factor(f,renames) for f in early.factors}=={f.root for f in late.factors}
    return {"early_inside":early_inside,"later_outside":outside,"birth_slot_renaming":sorted(renames.items()),
            "same_whole_table_after_renaming":True}


def long_sections():
    original,_,_,six,steps,twelve = seed_release(redeem=True)
    old = six[2:]
    initial = original.copy()
    paid = []
    issue = pay(initial,six[:2],paid,"double in a separate even six")
    pre_sections = exterior_sections(original.at(old[0]),old)
    controls = []
    for bits in product((0,1),repeat=2):
        exterior = tuple(zip(six[:2],bits,strict=True))
        root = fixed_word(original.at(old[0]).root,exterior)
        state = State(root,original.fresh)
        old_words = [v for v in range(16) if fixed_word(root,encode_word(old,v))]
        assert sum(1<<v for v in old_words) in pre_sections
        controls.append({"words":old_words,"exterior":exterior,"even_question":even_pair_trial(state,old[:2],True)})
    assert len({tuple(c["words"]) for c in controls})==len(pre_sections)
    _,b,c,h = reader_prefix(initial,issue,paid)
    afters = []
    reordered = None
    for last,kind in ((b[0],"B1"),(c[0],"C1")):
        state,last_receipt = initial.copy(),[]
        new = pay(state,(h,last),last_receipt,f"finish the reader with {kind}")
        carrier = state.at(old[0])
        detached = carrier.names==set(old)
        assert detached==(kind=="B1")
        projection = named_words(state,old)
        if detached:
            assert projection==[v for v in range(16) if v.bit_count()==2]
            assert sum(1<<v for v in projection) not in pre_sections
        afters.append({"partner":kind,"last_receipt":last_receipt[0],"carrier_part":sorted(carrier.names),
                       "old_words":projection,"even_question":even_pair_trial(state,old[:2],kind=="C1"),
                       "new_issue_control":trial(state,(old[0],new[0]),kind=="C1"),"menu":ledger(state)})
        if kind=="C1":
            reordered = early_order_control(original,six,state,paid+last_receipt,old)
    assert afters[0]["last_receipt"]["ordered_prices"]==afters[1]["last_receipt"]["ordered_prices"]
    return {"twelve":twelve,"launch":steps,"old_four":old,"reader_prefix":paid,
            "initial_sections":controls,"whole_initial_even_question":even_pair_trial(original,old[:2],True),
            "last_draws":afters,"earlier_order_control":reordered}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode",choices=("D","F"))
    parser.add_argument("--setting",choices=("00","01","10","11"),default="11")
    parser.add_argument("--sister-tail",type=int,default=12)
    args = parser.parse_args()
    began = time.monotonic()
    parent = Path(__file__).parents[1]
    if args.mode=="D":
        state,plan = large_launch(args.sister_tail)
        outcome = {"opening":plan,"arm":large_arm(state,plan,tuple(bit=="1" for bit in args.setting)),
                   "registered_sha256":hashlib.sha256((parent/"preregistration.md").read_bytes()).hexdigest()}
    else:
        outcome = {"one_step":one_step_sections(),"long_interval":long_sections(),
                   "registered_sha256":hashlib.sha256((parent/"section.md").read_bytes()).hexdigest()}
    outcome["resources"] = resources(began)
    print(json.dumps(outcome,separators=(",",":")))


if __name__=="__main__":
    main()
