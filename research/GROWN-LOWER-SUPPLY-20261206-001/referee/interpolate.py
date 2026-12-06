"""Signed first-attained size checks on the identical three sealed native lower histories."""
from argparse import ArgumentParser
from collections import Counter,defaultdict
from hashlib import sha256
from itertools import product
import gzip
import json
from pathlib import Path
import resource
import signal
import subprocess
from time import monotonic,process_time

from lower_supply import ARTIFACTS, HERE, ROOT, Snapshot, all_feeds, both_signed, four_cause_parents, make_parent, merged, projection, unrestricted_sources
from signed_group import Allowed, Group, count_pair, names, pair_of_masks

SEAL="d8284920a2"
PLAN="research/GROWN-LOWER-SUPPLY-20261206-001B/smaller_sizes.md"
OUT=HERE/"interpolation"
HASHES=("3052bc6e17e1164e10a0fc76431247d2c7b88f098cac7734d50153c1eb833351",
        "99872e918c12ed0a5496595bf5a4f201ede01cdaafa3c5b07db73002c3a56507",
        "0360fec0a8966d7670780b22b4aa8315705e39c4c339524c7753f4329df44092")


def digest(value):
    return sha256(json.dumps(value,separators=(",",":")).encode()).hexdigest()


def first_prefix(stream,target):
    path=ARTIFACTS/f"growth-{stream}.json"
    raw=path.read_bytes()
    assert sha256(raw).hexdigest()==HASHES[stream]
    growth=json.loads(raw)
    seen=set()
    plateaux=[]
    for i,row in enumerate(growth["all_retained_raw_knots"],1):
        seen.update(row)
        if len(seen)==target:
            plateaux.append(i)
        if len(seen)>target:
            break
    if not plateaux:
        return None
    stage=growth["all_retained_raw_knots"][:plateaux[0]]
    physical=sorted(set().union(*stage))
    compact={v:i for i,v in enumerate(physical)}
    roster=[[compact[v] for v in row] for row in stage]
    return {"stream":stream,"seed":growth["seed"],"path":str(path.relative_to(ROOT)),"sha256":HASHES[stream],
            "target":target,"birth_count":plateaux[0],"last_retained_birth_at_this_size":plateaux[-1],
            "physical_name_for_original_index":physical,"physical_roster_sha256":digest(stage),
            "roster_sha256":digest(roster),"roster":roster}


def make_groups(snap,parents):
    collected={"C":{},"A":{}}
    for p in parents:
        feeds=all_feeds(p)
        public=sum(1<<v for v in p["public"])
        for drop in (None,*sorted({m for m,_ in feeds})):
            kind="C" if drop is None else "A"
            vv=p if kind=="C" else make_parent(p["sources"],p["cuts"],kind,drop)
            pins=pair_of_masks(vv["pins"])
            key=public,pins
            if key not in collected[kind]:
                g=Group(public,pins)
                g.representatives={}
                collected[kind][key]=g
            g=collected[kind][key]
            roles=tuple(sorted((d,1<<feeds[i][1],1<<feeds[i^1][1]) if kind=="C" else (d,0,0) for i,d in enumerate(p["cuts"])))
            g.variants[roles]+=1
            g.representatives.setdefault(roles,vv)
    return {k:list(data.values()) for k,data in collected.items()}


def format_parent(p,compact,board):
    feeds=all_feeds(p)
    leaves=[]
    for i,(pub,word,ff) in enumerate(p["sources"]):
        leaves.append({"public":[compact[v] for v in pub],"word":"".join(map(str,word)),
                       "feeds":[{"measured":compact[m],"hidden":compact[h],"lower_index":p["cuts"][2*i+j]}
                                for j,(m,h) in enumerate(ff)]})
    return {"family":p["kind"],"parent_id":digest([p["kind"],leaves,p["dropped"]])[:18],
            "replaced_original":None if p["dropped"] is None else compact[p["dropped"]],
            "original_pins":[[compact[v],b] for v,b in p["pins"]],
            "old_original_pins":[[compact[v],b] for v,b in p["full"]],
            "output_value_at_canonical_signed_pins":0,"first_joins":leaves,
            "earlier_original_footprint":sorted({compact[v] for v in set(dict(p["full"]))|
                {h for _,h in feeds}|set().union(*(set(board.roster[d]) for d in p["cuts"]))})}


def receipt(snap,stream,size,shared,parents):
    fixed=merged(*(p["pins"] for p in parents))
    checked=both_signed(snap,fixed,parents)
    assert checked is not None and len(checked)==2
    compact={v:i for i,v in enumerate(snap.labels)}
    mask=(1<<len(compact))-1
    def signed(integer):
        physical=int(integer,16)
        encoded=sum(((physical>>v)&1)<<i for v,i in compact.items())
        return [hex(encoded),hex(encoded^mask)]
    cases=checked[0]["individual_repairs"]
    raw_pins=tuple(v for v,_ in fixed)
    table=projection(snap.roster,raw_pins)
    missing=next((w for w in product((0,1),repeat=len(raw_pins)) if w not in table),None)
    feeds=tuple(role for p in parents for role in all_feeds(p))
    stronger=[]
    for i,r in enumerate(cases):
        c=r["lower_index"]
        pins=merged(fixed,((h,0 if j==i else 1) for j,(_,h) in enumerate(feeds)))
        witness=snap.witness(pins,c,True)
        stronger.append(None if witness is None else signed(hex(witness)))
    return {"rank":1,"case_id":f"retained-{stream}-first-{size}-first-passing","family":"".join(sorted(p["kind"] for p in parents)),
            "relative_sign":1,"shared_public":[compact[shared],dict(fixed)[shared]],
            "signed_original_pins":[[compact[v],b] for v,b in fixed],"signed_output_values":[[0,0],[1,1]],
            "complete_originals_hex":signed(checked[0]["raw_intact_hex"]),
            "cut_originals_hex":[{"lower_index":r["lower_index"],"states_hex":signed(r["raw_state_hex"])} for r in cases],
            "parents":[format_parent(p,compact,snap) for p in parents],
            "source_grade":{"physical_signed_pins":fixed,"directly_solved_original_states_and_repairs":checked,
                            "physical_root_payers_survive_every_single_original_cut":all(snap.holds(feed,r["lower_index"]) for feed in feeds for r in cases),
                            "all_seven_crossed_hidden_signs_held_at_own_reversal":stronger,
                            "original_projection":{"axes_physical":raw_pins,"allowed":len(table),"full":missing is None,
                                                   "first_missing":missing}}}


def conduct(snap,stream,size,state):
    state["stage"]="complete first-source inventory"
    first,rows=unrestricted_sources(snap,sorted(snap.donors))
    state["first_source_counts"]=dict(first)
    state["stage"]="complete four-cause parent inventory"
    parents=four_cause_parents(snap,rows)
    state["four_cause_parents"]=len(parents)
    state["stage"]="index signed original settings and physical cuts"
    books=make_groups(snap,parents)
    oracle=Allowed(snap)
    for panels in books.values():
        for g in panels:
            g.finish(oracle)
    state["signed_panel_groups"]={k:len(v) for k,v in books.items()}
    state["variant_spellings"]={k:sum(g.count for g in v) for k,v in books.items()}
    def passing(g,h):
        z,o=g.zero|h.zero,g.one|h.one
        answers={}
        for roles in g.variants:
            for d,rz,ro in roles:
                key=d,rz,ro
                if key not in answers:
                    answers[key]=not (z&ro or o&rz) and bool(oracle.panel(d,g.zero|rz,g.one|ro)&oracle.panel(d,h.zero,h.one))
                if not answers[key]:
                    break
            else:
                yield sum(1<<d for d,_,_ in roles),g.representatives[roles]
    state["compared"]=phases={}
    for left_kind,right_kind in (("C","C"),("A","C"),("A","A")):
        phase=left_kind+right_kind
        state["stage"]="matching "+phase
        metrics=Counter()
        phases[phase]=metrics
        lefts,rights=books[left_kind],books[right_kind]
        index=defaultdict(list)
        for j,g in enumerate(rights):
            for v in names(g.pub):
                index[v,bool(g.one&(1<<v))].append((j,g))
        for i,a in enumerate(lefts):
            metrics["left_settings_visited"]+=1
            for shared in names(a.pub):
                for j,b in index[shared,bool(a.one&(1<<shared))]:
                    if left_kind==right_kind and j<=i:
                        continue
                    if a.names&b.names!=1<<shared:
                        continue
                    scale=count_pair(a,b)
                    if not scale:
                        continue
                    metrics["aligned_eight_distinct"]+=scale
                    if not a.intact&b.intact:
                        continue
                    metrics["compatible_intact"]+=scale
                    left=tuple(passing(a,b))
                    if not left:
                        continue
                    for rd,r in passing(b,a):
                        for ld,l in left:
                            if ld&rd:
                                continue
                            state["stage"]="certifying first signed positive"
                            return receipt(snap,stream,size,shared,(l,r))
        metrics["exhausted"]=1
    state["stage"]="all registered aligned cases exhausted"
    return None


def check(stream,size):
    sealed=subprocess.check_output(["git","show",SEAL+":"+PLAN],cwd=ROOT)
    assert sealed==(ROOT/PLAN).read_bytes()
    source=first_prefix(stream,size)
    if source is None:
        return {"status":"size skipped","stream":stream,"size":size}
    snap=Snapshot(source)
    state={}
    t=process_time()
    def stop(*_):
        raise TimeoutError
    signal.signal(signal.SIGPROF,stop)
    signal.setitimer(signal.ITIMER_PROF,149)
    case=None
    try:
        case=conduct(snap,stream,size,state)
        status="positive" if case else "exhausted negative"
    except TimeoutError:
        status="CPU budget reached, unresolved"
    except MemoryError:
        status="memory budget reached, unresolved"
    finally:
        signal.setitimer(signal.ITIMER_PROF,0)
        snap.close()
    return {"roster_id":f"native-stream-{stream}-first-{size}","n":size,"stream":stream,"size":size,
            "base":source["roster"],"base_sha256":source["roster_sha256"],
            "source_receipt":{k:v for k,v in source.items() if k!="roster"}|{"design_seal":SEAL,"design_sha256":sha256(sealed).hexdigest()},
            "counts":{"signed_cuts_pass":int(case is not None),"signed_passes_saved":int(case is not None)},
            "registered_group_census":state,"passing_candidates":[] if case is None else [case],"cpu_seconds":round(process_time()-t,3),
            "status":status,"first_prefix_only":True}


if __name__=="__main__":
    p=ArgumentParser()
    p.add_argument("--stream",type=int,required=True)
    p.add_argument("--size",type=int,required=True)
    args=p.parse_args()
    assert args.stream in range(3) and args.size in (28,29,30,31,32,33,34,35)
    resource.setrlimit(resource.RLIMIT_AS,(3*2**30,3*2**30))
    result=check(args.stream,args.size)
    print(json.dumps(result,separators=(",",":")))
