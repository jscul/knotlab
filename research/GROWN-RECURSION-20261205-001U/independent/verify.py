"""Independent finite replay of the four registered deletions between 54 and 58."""
from functools import cache
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations, product
from pathlib import Path
from subprocess import check_output
import gzip
import json
import time

from pysat.solvers import Minisat22


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
P="GROWN-RECURSION-20261205-001"
N=Path("artifacts")/(P+"N")/(P+"N-E001_strict")
SEAL="082fc389957cb29b4af4b7fa85d75ac2114a7135"
OLDER=(28,29,32,35)
START_CUT=11
ROLES=("physical","lower","introduced","without54","true54","neutral54","without58","true58","neutral58")
INPUTS={}


def require(ok,message):
    if not ok:raise ValueError(message)


def read_at(seal,path):
    raw=check_output(["git","show",f"{seal}:{path}"],cwd=ROOT)
    INPUTS[str(path)]={"seal":seal,"sha256":sha256(raw).hexdigest()}
    return json.loads(gzip.decompress(raw) if str(path).endswith(".gz") else raw)


def digest(value):
    return sha256(json.dumps(value,separators=(",",":"),sort_keys=True).encode()).hexdigest()


def sealed_input():
    ref=read_at(SEAL,N/"binding.json")["source"]["sealed_L_source"]
    src=read_at(ref["seal"],ref["path"])["origin"]
    require(INPUTS[ref["path"]]["sha256"]==ref["sha256"],"N source mismatch")
    n=read_at(SEAL,N/"suffixes/rep-7/physical.json.gz")
    base=tuple(map(tuple,src["base"]))
    events=src["events"]+[row for row in n["absolute_accepted_events"] if row["birth"]<=58]
    require(len(base)==32 and len(events)==58,"Bad start or historical endpoint")
    return base,events


def imported_gate():
    rel=Path("research")/(P+"N")/"calibration/source_check.py"
    s=check_output(["git","show",f"{SEAL}:{rel}"],cwd=ROOT)
    require((ROOT/rel).read_bytes()==s,"The previously verified prefix checker changed")
    spec=spec_from_file_location("u_old_prefix_checker",ROOT/rel)
    m=module_from_spec(spec);spec.loader.exec_module(m)
    return m.gate_prefixes


prefix_gate=cache(imported_gate())


def pins(axes,word):
    return tuple(v+1 if c=="1" else -v-1 for v,c in zip(axes,word,strict=True))


def solver(stage):
    return Minisat22(bootstrap_with=[cl for law in stage for cl in (pins(law,"000"),pins(law,"111"))])


def word(state,axes):return "".join(str((state>>v)&1) for v in axes)


def full(sat):return sum(1<<(v-1) for v in sat.get_model() if v>0)


def allows(stage,state):return all(word(state,k) not in ("000","111") for k in stage)


def originals(stage,axes,w):
    results={}
    with solver(stage) as sat:
        while sat.solve(assumptions=pins(axes,w)):
            state=full(sat);u=state&((1<<27)-1)
            require(u not in results and allows(stage,state) and word(state,axes)==w,"Invalid original witness")
            results[u]=state
            sat.add_clause([-v for v in sat.get_model()[:27]])
    return results


def u_pins(u):
    return tuple(v+1 if u>>v&1 else -v-1 for v in range(27))


def actual(base,events,omit):
    retained=tuple(x for x in events if x["birth"] not in omit)
    def rename(v):
        require(55 not in omit or v!=44,"A retained physical law reads the deleted fresh identity")
        return v-int(55 in omit and v>44)
    rows=[(e["birth"],tuple(map(rename,e["knot"])),tuple(map(rename,e["held_pair"])),rename(e["third"])) for e in retained]
    return rows,rename(45)


def pairs(laws):
    return {p for law in laws for p in combinations(law,2)}


def prepare_fork(physical,law,payer,excluded,base_count):
    p=1+max(map(max,physical));third,=set(law)-set(payer)
    accepted=[]
    anchors=sorted(x for x in pairs(physical) if x[1]<27 and excluded.isdisjoint(x))
    for rank,(a,b) in enumerate(anchors,1):
        k1,k2,k3=(a,b,p),(a,p,p+1),(third,p,p+1)
        shared=physical+(k1,k2)
        try:
            true=prefix_gate(shared+(law,),base_count);neutral=prefix_gate(shared+(k3,),base_count)
        except ValueError as exc:
            accepted.append({"rank":rank,"anchors":(a,b),"refusal":str(exc)})
            continue
        return {"rank":rank,"anchors":(a,b),"private":(p,p+1),"third":third,
                "laws":(k1,k2,k3),"source_payers":((a,b),(a,p),(p,p+1)),
                "failed_before":accepted,"true_gate":true,"neutral_gate":neutral}
    raise ValueError("No lawful matched fork in the registered order")


def replay(base,rows,h):
    real=base
    forks={}
    excluded=set(base[11])|{12,24,28}|set(OLDER)
    for age,law,payer,third in rows:
        if age in (54,58):
            excluded|=set(law)
            if age==58:excluded.add(h)
            forks[age]=prepare_fork(real,law,payer,excluded,len(base))
        real+=(law,)
    cutidx={"lower":[11],"introduced":[len(base)+7],"without54":[len(base)+53],"neutral54":[len(base)+53],
            "without58":[len(real)-1],"neutral58":[len(real)-1]}
    cuts={r:tuple(cutidx.get(r,[])) for r in ROLES}
    output={};hidden={}
    for role in ROLES:
        stage=base[:11]+base[12:] if role=="lower" else base
        begin=len(stage);ledger=[];shift=0;floor=10**9;private={}
        if role=="introduced":
            floor=28;shift=1;private={28:(12,1)}
        if role in ("true54","neutral54","true58","neutral58"):
            fork=forks[int(role[-2:])]
            floor=fork["private"][0];shift=2
            private={floor:(fork["anchors"][0],1),floor+1:(fork["third"],1)}
        def mapped(k):
            return tuple(v+shift*(v>=floor) for v in k)
        def append(k,payment,source):
            nonlocal stage
            donors=[(i,row) for i,row in enumerate(stage) if set(payment)<=set(row)]
            width=max(map(max,stage))+1
            require(len(donors)>0 and k==tuple(sorted(set(k))) and len(k)==3 and k not in stage and
                    set(payment)<set(k) and max(k)<=width,"Repeated, unsupported or nonfresh retained law")
            ledger.append((age,source,k,payment,tuple(i for i,_ in donors)));stage+=(k,)
        for age,k,payment,third in rows:
            if role=="introduced" and age==8:
                append((12,24,28),(12,24),"private");append((12,28,29),(12,28),"private")
            elif role in ("without54","without58") and age==int(role[-2:]):
                continue
            elif role in ("true54","neutral54","true58","neutral58") and age==int(role[-2:]):
                fork=forks[age]
                for l,p in zip(fork["laws"][:2],fork["source_payers"][:2]):append(l,p,"private")
                if role.startswith("true"):append(mapped(k),mapped(payment),"actual")
                else:append(fork["laws"][2],fork["source_payers"][2],"private")
            else:append(mapped(k),mapped(payment),"actual")
        raw=tuple(k for i,k in enumerate(real) if i not in cuts[role])
        require(tuple(k for k in stage if private.keys().isdisjoint(k))==tuple(mapped(k) for k in raw),"Different real projection")
        reverse={v:k for k,v in enumerate(mapped(range(1+max(map(max,real)))))}
        for law in stage:
            if private.keys().isdisjoint(law):continue
            dependencies=[private[v] if v in private else (reverse[v],0) for v in law]
            names=sorted({v for v,_ in dependencies})
            for bits in product((0,1),repeat=len(names)):
                values=dict(zip(names,bits))
                require(len({values[v]^inv for v,inv in dependencies})==2,"A private comparison excludes a real state")
        gate=prefix_gate(stage,begin)
        output[role]={"paid_stage_sha256":digest(stage),"steps":len(ledger),"ledger_sha256":digest(ledger),
                      "tail_payment":[x for x in ledger if x[0]>=54],"gate":gate,"real_law_count":len(raw)}
        hidden[role]=(raw,stage,private,reverse)
    return real,forks,output,hidden


def check_reading(real,arms,axes,w,h):
    old_word="0100"
    sign={w:old_word,complement(w):complement(old_word)}
    with solver(real[:-1]) as prior,solver(real) as post:
        before=[f"{i:04b}" for i in range(16) if prior.solve(assumptions=pins(axes,f"{i:04b}"))]
        after=[f"{i:04b}" for i in range(16) if post.solve(assumptions=pins(axes,f"{i:04b}"))]
        proper=all(len({''.join(word[j] for j in range(4) if j!=i) for word in after})==8 for i in range(4))
        details={};passed=len(before)==16 and set(before)-set(after)==set(sign) and proper
        for missing,older in sign.items():
            us=originals(real[:-1],axes,missing)
            flip_h=''.join(complement(c) if v==h else c for v,c in zip(axes,missing))
            flip_g=''.join(complement(c) if v==28 else c for v,c in zip(axes,missing))
            siblings={u:full(post) for u in us if post.solve(assumptions=u_pins(u)+pins(axes,flip_h))}
            cohorts={};families={}
            for role,(raw,paid,private,reverse) in arms.items():
                returned=originals(raw,axes,missing)
                with solver(raw) as cut:
                    at_old=[f"{i:04b}" for i in range(16)
                            if cut.solve(assumptions=pins(axes,missing)+pins(OLDER,f"{i:04b}"))]
                if role in ("lower","introduced","without54","neutral54"):
                    passed &= bool(returned) and at_old==[older]
                if role in ("physical","true54","true58"):
                    passed &= not returned
                if role in ("without58","neutral58"):passed &= set(returned)==set(us)
                lifted={}
                for u,state in returned.items():
                    wrapped=sum(((state>>v)&1)<<name for name,v in reverse.items())
                    wrapped|=sum((((state>>v)&1)^inv)<<name for name,(v,inv) in private.items())
                    require(allows(paid,wrapped),"One full restoration failed its paid lift")
                    lifted[hex(u)]=hex(wrapped)
                families[role]=returned
                cohorts[role]={"count":len(returned),"earlier_words":at_old,"paid_witnesses":lifted}
            d=families["without54"]
            mates={u:full(post) for u in d if post.solve(assumptions=u_pins(u)+pins(axes,flip_g))}
            passed &= set(d)==set(families["neutral54"]) and len(siblings)==len(us) and bool(mates)
            details[missing]={"pre_originals":len(us),"siblings":{hex(u):hex(v) for u,v in siblings.items()},
                              "source28_mates":{hex(u):hex(v) for u,v in mates.items()},"arms":cohorts}
    return {"passes":bool(passed),"before":before,"after":after,"proper_projections_full":proper,"signs":details}


def complement(w):return w.translate(str.maketrans("01","10"))


def calculate():
    base,events=sealed_input();checks=[]
    for omitted in ((),(55,),(57,),(55,57)):
        rows,h=actual(base,events,omitted)
        real,forks,funding,arms=replay(base,rows,h)
        panels={str(drop):check_reading(real,arms,tuple(h if v==drop else v for v in OLDER),w,h)
                for drop,w in ((29,"0000"),(35,"0101"))}
        checks.append({"omitted":omitted,"h":h,"acquired_distinctions":len(set(x for k in real for x in k)),
                       "retained_absolute_knot_labels":[x[0] for x in rows if x[0]>54],"physical_sha256":digest(real),
                       "forks":forks,"chronology":funding,"targets":panels})
    return {"source_inputs":INPUTS,"cases":checks,"new_draws":0}


if __name__=="__main__":
    start=time.perf_counter();result=calculate()
    raw=json.dumps(result,sort_keys=True,separators=(",",":")).encode()+b"\n"
    (HERE/"receipt.json.gz").write_bytes(gzip.compress(raw,mtime=0))
    print([(x["omitted"],{k:v["passes"] for k,v in x["targets"].items()}) for x in result["cases"]], round(time.perf_counter()-start,3))
