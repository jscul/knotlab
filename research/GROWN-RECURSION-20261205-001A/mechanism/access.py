"""Use only the sealed 99 source to classify which unconditioned partners can close an all-grown word."""
from argparse import ArgumentParser
from hashlib import sha256
from itertools import combinations,product
import json
from pathlib import Path
from subprocess import check_output
import sys

from pysat.solvers import Minisat22


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
SEAL="3a2e1cbab25a078bbb4dba20ecf5b9d5881c5b4e"
PRIOR="FREE-READING-AFTER-65-20261205-001"
OLDER="FREE-READING-FROM-58-20261205-001"
KEEP=(46,44,58)
T=(46,4,44,58)


def need(condition,reason):
    if not condition:
        raise ValueError(reason)


def frozen(path):
    return check_output(["git","show",f"{SEAL}:{path}"],cwd=ROOT)


def record(path):
    return json.loads(frozen(path))


def fixed():
    lib=Path("research")/PRIOR/"mechanism"
    for name in ("source.py","observed.py","transition.py","birth99.py"):
        need((ROOT/lib/name).read_bytes()==frozen(lib/name),"A sealed helper differs")
    sys.path.insert(0,str(ROOT/lib))
    import source,observed,transition,birth99
    a,start,cuts,_,_=source.fixed()
    tape,_=transition.tape(observed.RELEASE,7)
    suffix=tuple(map(tuple,tape["births"][:33]))
    before=start+suffix
    alt=birth99.ALTERNATE
    stage=before+(alt,)
    receipts=record(lib/"birth99.json")
    need(a.digest(stage)==receipts["alternate_SHA"] and a.digest(before)==receipts["pre_SHA"] and len(stage)==133,
         "Incorrect frozen source")
    return a,{"intact":stage,"omit_99":before,**{n:s+suffix+(alt,) for n,s in cuts.items()}}


def forced(a,stage,bit):
    units=a.pins(KEEP,bit*3)
    with Minisat22(bootstrap_with=a.cnf(stage)) as solver:
        return {j:"".join(v for v in "01" if solver.solve(assumptions=units+a.pins((j,),v)))
                for j in range(1+max(max(k) for k in stage))}


def state_cells(a,stage,bit,h,pair):
    out={}
    # h is a symbolic orientation, not a new native variable or an appended law.
    for z,label in ((bit,"proper_T"),(a.complement(bit),"T_allowed")):
        sector=a.pins(KEEP,bit*3)+a.pins((4,),z)
        all_u={}
        surviving={}
        patterns={}
        for bits in map("".join,product("01",repeat=2)):
            us=a.projected(stage,sector+a.pins(pair,bits))
            all_u.update(us)
            if us:
                patterns[bits]=len(us)
            if bits!=h*2:
                surviving.update(us)
        row={"originals":len(all_u),"originals_with_mixed_words_on_symbolic_h_and_pair":len(surviving),
             "partner_words":patterns}
        if surviving:
            u=min(surviving)
            row["example"]={"U":hex(u),"state":hex(surviving[u]),"partners":a.word(surviving[u],pair)}
        out[label]=row
    return out


def run():
    a,worlds=fixed()
    stage=worlds["intact"]
    labels={}
    for b in "01":
        bits=forced(a,stage,b)
        groups={v:[n for n,vals in bits.items() if vals==v] for v in ("0","1","01")}
        opp=a.complement(b)
        need(groups[opp]==[3,4,25] and groups[b]==[13,44,46,58] and len(groups["01"])==53,
             "The original forcing sets differ")
        out=[]
        for h in (b,opp):
            for pair in combinations(groups[h],2):
                keep_overlap=set(pair)&set(KEEP)
                row={"symbolic_h":h,"pair":pair,"held_donor_indices":[i for i,k in enumerate(stage) if set(pair)<=set(k)]}
                if len(keep_overlap)==2:
                    row["classification"]="inside_target_three_written_names_can_leave_at_most_twelve_words"
                else:
                    sectors={role:state_cells(a,roster,b,h,pair) for role,roster in worlds.items()}
                    empty=sectors["intact"]["T_allowed"]["originals_with_mixed_words_on_symbolic_h_and_pair"]
                    need(not empty,"An alleged forced pair has a mixed physical state")
                    starved=[n for n,v in sectors.items() if n!="intact"
                             and not v["proper_T"]["originals_with_mixed_words_on_symbolic_h_and_pair"]]
                    bypass=[n for n,v in sectors.items() if n!="intact" and
                            v["T_allowed"]["originals_with_mixed_words_on_symbolic_h_and_pair"]]
                    if pair in ((3,4),(4,25)):
                        blame="omit_65" if pair==(3,4) else "omit_99"
                        n=36 if pair==(3,4) else 123
                        need(not starved and bypass==[blame] and sectors[blame]["T_allowed"]["originals_with_mixed_words_on_symbolic_h_and_pair"]==n and
                             not row["held_donor_indices"],"External repair changed")
                    else:
                        need(set(("omit_58","omit_D","omit_J"))<=set(starved),"Reference loses a required permanent obstruction")
                    row.update({"classification":"source_bypass_must_be_removed" if not starved else "proper_returns_permanently_blocked_on_this_pair",
                                "proper_return_absent":starved,"bypass_histories":bypass,"sectors":sectors})
                out.append(row)
        labels[b]={"forced_or_free_by_value":groups,"all_unconditioned_closing_pairs":out}
    return {"source_sha256":a.digest(stage),"archived_revision":SEAL,"given_T":T,"retained":KEEP,
            "conditional_on_equal_retained_grown_values":labels,"no_future_holder_or_proposal":True}


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true")
    args=p.parse_args()
    r=run()
    raw=(json.dumps(r,sort_keys=True,separators=(",",":"))+"\n").encode()
    out=HERE/"access.json"
    if args.write and not out.exists():
        with out.open("xb") as f:f.write(raw)
    if out.exists():need(out.read_bytes()==raw,"Access receipt changed")
    print(sha256(raw).hexdigest())
