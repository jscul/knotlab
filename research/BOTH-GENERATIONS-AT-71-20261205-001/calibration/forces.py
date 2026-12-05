"""Diagnose signed one-birth losses from constraints on individual names at the preceding stage."""
from collections import defaultdict
from contextlib import ExitStack
import gzip
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import subprocess

from pysat.solvers import Minisat22


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
OLD="PAIRED-SOURCE-GROWTH-20261205-001"
BRANCH="REQUEST-AND-FURTHER-USE-20261205-001"
CURRENT="BOTH-GENERATIONS-AT-71-20261205-001"
ORIGIN_SEAL="55734fa180593362cf7ee8ef0c31ce4f3a72f5ad"
SUFFIX_SEAL="1bf063ebf602413cba3251bb4f72175bc6d577b6"
R=(0,3,32,15)
R_BAD=("0010","1101")
Q=(0,3,8,15)
Q_BAD=("0000","1111")
WORDS=tuple("".join(v) for v in product("01",repeat=4))
ORIGINAL=tuple(range(27))
MASK=(1<<27)-1
RETURN=("omit_51","MK","D","J")
ANCESTORS=("MK","D","J")
SINGLES=("M","K")


def need(ok,why):
    if not ok:
        raise ValueError(why)


def digest(data):
    return sha256(json.dumps(data,separators=(",",":")).encode()).hexdigest()


def blob(revision,path):
    payload=subprocess.check_output(["git","show",f"{revision}:{path}"],cwd=ROOT)
    body=json.loads(gzip.decompress(payload) if str(path).endswith(".gz") else payload)
    return body,{"revision":revision,"file":str(path),"sha256":sha256(payload).hexdigest()}


def dataset(last):
    parent=Path("artifacts")/OLD/(OLD+"-E001_free")
    suffix=Path("artifacts")/BRANCH/(BRANCH+"-E001_two_tests")
    donor,d=blob(ORIGIN_SEAL,parent/"donors/group-1.json")
    history,m=blob(ORIGIN_SEAL,parent/"later/group-1.json")
    base=tuple(map(tuple,donor["base"]))
    first=tuple(map(tuple,history["births"][:min(last,51)]))
    refs=[d,m]
    if last<=51:
        return base,first,refs
    tape,s=blob(SUFFIX_SEAL,suffix/"physical/group-2.json")
    refs.append(s)
    later=tuple(map(tuple,tape["births"][:last-51]))
    check=tape["accepted_events"][last-52]
    need(check["absolute_birth"]==last and check["stage_sha256"]==digest(base+first+later),"different physical prefix")
    return base,first+later,refs


def rosters(base,births):
    d=len(base)-1
    cuts={"intact":set(),"omit_51":{d+51},"M":{d+22},"K":{d+30},"MK":{d+22,d+30},"D":{5},"J":{d+16}}
    return {name:tuple(k for i,k in enumerate(base+births) if i not in ix) for name,ix in cuts.items()}


def pats(axes,s):
    return tuple(v+1 if b=="1" else -v-1 for v,b in zip(axes,s,strict=True))


def bitword(state,axes):
    return "".join(str(state>>v&1) for v in axes)


def complement(w):
    return w.translate(str.maketrans("01","10"))


def cnf(stage):
    return [tuple(sign*(i+1) for i in law) for law in stage for sign in (1,-1)]


def forbidden(axes,words):
    return [tuple(-v for v in pats(axes,w)) for w in words]


def get_witness(solver,units,stage,extra=()):
    if not solver.solve(assumptions=units):
        return None
    val=sum(1<<(x-1) for x in solver.get_model() if x>0)
    true=lambda n: (val>>(abs(n)-1)&1)==(n>0)
    need(all(map(true,units)) and all(any(map(true,c)) for c in extra)
         and all(0<sum(val>>i&1 for i in k)<3 for k in stage),"invalid pre-birth completion")
    return val


class Columns:
    """Cache exact equal-to-holder names and concrete models for all others."""
    def __init__(self,scope,stack,rosters,names):
        self.scope=scope
        self.names=frozenset(names)
        self.rosters=rosters
        self.stack=stack
        self.solvers={}
        self.table={}

    def solver(self,arm,mode):
        if (arm,mode) not in self.solvers:
            extra={"raw":[],"R":forbidden(R,R_BAD),"Q":forbidden(Q,Q_BAD)}[mode]
            s=self.stack.enter_context(Minisat22(bootstrap_with=cnf(self.rosters[arm])+extra))
            self.solvers[arm,mode]=s,extra
        return self.solvers[arm,mode]

    def column(self,arm,mode,axes,slot,w):
        key=(arm,mode,axes,slot,w)
        if key in self.table:
            return self.table[key]
        s,extra=self.solver(arm,mode)
        units=pats(axes,w)
        stage=self.rosters[arm]
        h=int(w[slot])
        first=get_witness(s,units,stage,extra)
        fixed=set()
        other={}
        if first is not None:
            todo=set(self.names)
            def consume(state):
                for i in sorted(todo):
                    if (state>>i&1)!=h:
                        other[i]=state
                        todo.remove(i)
            consume(first)
            while todo:
                i=min(todo)
                state=get_witness(s,units+((i+1 if h==0 else -i-1),),stage,extra)
                if state is None:
                    fixed.add(i)
                    todo.remove(i)
                else:
                    consume(state)
            need(self.names==fixed|set(other),"incomplete partition")
        answer={"example":first,"fixed":frozenset(fixed),"opposite":other}
        self.table[key]=answer
        return answer

    def encoded(self):
        by_key={}
        for (arm,mode,axes,slot,w),p in sorted(self.table.items()):
            states=defaultdict(list)
            for name,state in sorted(p["opposite"].items()):
                states[hex(state)].append(name)
            key=f"{arm}/{mode}/"+",".join(map(str,axes))+"/"+w
            by_key[key]={"holder_slot":slot,"target_possible":p["example"] is not None,
                         "target_witness":None if p["example"] is None else hex(p["example"]),
                         "forced_to_holder":sorted(p["fixed"]),"opposing_full_states_and_names":dict(states)}
        return by_key


def possible(profile,partners):
    return profile["example"] is not None and any(n not in profile["fixed"] for n in partners)


def extension_state(profile,partners):
    for p in partners:
        if p in profile["opposite"]:
            return profile["opposite"][p]
    return None


def projected(stage,axes,w):
    original={}
    fixed=pats(axes,w)
    with Minisat22(bootstrap_with=cnf(stage)) as solver:
        while (s:=get_witness(solver,fixed,stage)) is not None:
            u=s&MASK
            need(u not in original,"duplicate original word")
            original[u]=s
            solver.add_clause([-n for n in pats(ORIGINAL,bitword(u,ORIGINAL))])
    return original


class Survivors:
    def __init__(self,stage,solver):
        self.stage,self.solver=stage,solver
        self.cohorts={}
        self.opposites={}

    def inputs(self,axes,w):
        if (axes,w) not in self.cohorts:
            self.cohorts[axes,w]=projected(self.stage,axes,w)
        return self.cohorts[axes,w]

    def test(self,pair,axes,slot,w):
        sibling=w[:slot]+complement(w[slot])+w[slot+1:]
        support=self.inputs(axes,w)
        states={}
        missed=[]
        for u,source in support.items():
            old_units=pats(ORIGINAL,bitword(u,ORIGINAL))+pats(axes,sibling)
            for v in pair:
                key=(axes,sibling,u,v)
                if key not in self.opposites:
                    contrary=(v+1 if sibling[slot]=="0" else -v-1)
                    self.opposites[key]=get_witness(self.solver,old_units+(contrary,),self.stage)
                if (s:=self.opposites[key]) is not None:
                    states[u]=s
                    break
            else:
                missed.append(u)
        return {"support":len(support),"survived":len(states),"support_sha256":digest(sorted(support)),
                "surviving_sha256":digest(sorted(states)),"missing_example":None if not missed else hex(min(missed)),
                "before_and_sibling_example":None if not states else [hex(support[min(states)]),hex(states[min(states)])]}


def signed_cut(cols,arm,axes,slot,w,partners,mode):
    context=cols.column(arm,mode,axes,slot,w)
    s=extension_state(context,partners)
    return {"returned":s is not None,"witness":None if s is None else hex(s),
            "R":None if s is None else bitword(s,R),"Q":None if s is None else bitword(s,Q)}


def read_case(cols,cohorts,stage,holder,partners,axes,slot,post,missing):
    cases={}
    for w in missing:
        arms={}
        for arm in (*RETURN,*SINGLES):
            modes=["raw"]
            if arm in RETURN:
                modes.append("R")
            if arm in ANCESTORS:
                modes.append("Q")
            arms[arm]={mode:signed_cut(cols,arm,axes,slot,w,partners,mode) for mode in modes}
        survival=cohorts.test(partners,axes,slot,w)
        cases[w]={"source_sign_compatible":[r for r in R_BAD if r[:slot]+r[slot+1:]==w[:slot]+w[slot+1:]],
                  "sibling_on_complete_original":survival,"cuts":arms}
    need(len(cases)==2 and complement(missing[0])==missing[1],"nonsymmetric target loss")
    first,second=(cases[w] for w in missing)
    for arm,modes in first["cuts"].items():
        for mode,rec in modes.items():
            need(rec["returned"]==second["cuts"][arm][mode]["returned"],"conditional complement mismatch")
    for key in ("support","survived"):
        need(first["sibling_on_complete_original"][key]==second["sibling_on_complete_original"][key],"original support mismatch")
    def exclusive(arm,mode):
        return first["cuts"][arm]["raw"]["returned"] and not first["cuts"][arm][mode]["returned"]
    gates={"exact_shape":True,
           "all_intact_siblings":all(x["sibling_on_complete_original"]["support"]>0 and
                                     x["sibling_on_complete_original"]["survived"]==x["sibling_on_complete_original"]["support"] for x in cases.values()),
           "immediate_51_exclusive":exclusive("omit_51","R"),
           "M_and_K_singles_absent":all(not first["cuts"][arm]["raw"]["returned"] for arm in SINGLES)}
    gates.update({f"{arm}_R_and_Q_exclusive":exclusive(arm,"R") and exclusive(arm,"Q") for arm in ANCESTORS})
    return {"slot":slot,"axes":axes,"lost":missing,"signed":cases,"gates":gates}


def kills_and_keeps(cols,h,axes,slot,w):
    tests=[("intact", "raw"),("omit_51","R"),("M","raw"),("K","raw")]
    tests += [(arm,mode) for arm in ANCESTORS for mode in ("R","Q")]
    contexts={f"{a}/{m}":cols.column(a,m,axes,slot,w) for a,m in tests}
    u=set(cols.names)
    reductions={}
    for name,p in contexts.items():
        if p["example"] is not None:
            u.intersection_update(p["fixed"])
        reductions[name]=sorted(u)
    reasons=[]
    if contexts["intact/raw"]["example"] is None:
        reasons.append({"reason":"the proposed lost sign was already impossible before the new knot"})
    if len(u)<2:
        reasons.append({"reason":"fewer than two distinct names can exclude the intact target and every bypass",
                        "number_of_names":len(u)})
    required={a:cols.column(a,"raw",axes,slot,w) for a in RETURN}
    required.update({f"intact other word {other}":cols.column("intact","raw",axes,slot,other)
                     for other in WORDS if other not in (w,complement(w))})
    needs={}
    for name,p in required.items():
        needs[name]=sorted(u-set(p["fixed"])) if p["example"] is not None else []
        if not needs[name]:
            reasons.append({"reason":"required surviving word has no model or both operands would kill every model",
                            "context":name,"possible_alone":p["example"] is not None})
    if not reasons:
        for (a,x),(b,y),(c,z) in combinations(needs.items(),3):
            if not (set(x)&set(y) or set(x)&set(z) or set(z)&set(y)):
                reasons.append({"reason":"two partners cannot occupy three pairwise disjoint required name sets","contexts":[a,b,c]})
                break
    return {"lost_representative":w,"slot":slot,"axes":axes,"candidate_names_by_necessary_kill_filter":reductions,
            "at_least_one_name_from_each_required_set":needs,"symbolic_no_pair_reasons":reasons}


def newborn_check():
    # E and L are the older operands of the birth introducing h; A,B are a second law's older operands.
    cases=0
    polarity={0,1}
    for e,l,a,b in product(range(2),repeat=4):
        first={h for h in polarity if len({e,l,h})==2}
        both={h for h in first if len({a,b,h})==2}
        need((not both)==(e==l and a==b and e!=a),"two-write test failed")
        if e in (a,b) or l in (a,b):
            need(both,"overlapping operand values cannot impose opposite singleton requirements")
        cases+=1
    states=((0,1,1),(1,0,1))
    need(all(len(set(s))==2 for s in states) and all(any(s[j]!=s[2] for s in states) for j in (0,1))
         and not any(s[0]!=s[2] and s[1]!=s[2] for s in states),"disjunction fixture")
    return {"binary_older_words":cases,"disjoint_completion_examples":states,
            "erases_full_older_state_exactly_when":"the old pair and the new pair are each equal and have opposite values",
            "shared_founder_operand_entails_full_older_state_survival":True}


def calibration():
    saved={}
    for age,axes,slot,actual,sigs in ((51,(0,3,32,15),2,(7,19,32),("0010","1101")),
                                      (101,(0,3,32,46),3,(9,34,46),("0011","1100"))):
        base,births,refs=dataset(age-1)
        stages=rosters(base,births)
        partners=tuple(i for i in actual if i!=axes[slot])
        clause=[tuple(v+1 for v in actual),tuple(-v-1 for v in actual)]
        checks=[]
        with ExitStack() as stack:
            cols=Columns("historical",stack,stages,partners)
            for arm,roster in stages.items():
                if arm=="omit_51" and age==51:
                    continue
                for mode in ("raw","R","Q"):
                    solver,extra=cols.solver(arm,mode)
                    after=stack.enter_context(Minisat22(bootstrap_with=cnf(roster)+extra+clause))
                    for w in sigs:
                        p=cols.column(arm,mode,axes,slot,w)
                        predicted=possible(p,partners)
                        direct=get_witness(after,pats(axes,w),roster+(actual,),extra)
                        need(predicted==(direct is not None),"one-name projections disagree with an archived literal append")
                        checks.append({"cut":arm,"mode":mode,"word":w,"after":predicted,"forced_names":sorted(p["fixed"]),
                                       "opposing_example":None if not predicted else hex(extension_state(p,partners))})
        saved[age]={"known_birth":actual,"axes":axes,"inputs":refs,"checked":checks}
    return {"archived_actuals":saved,"synthetic":newborn_check()}
