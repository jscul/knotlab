"""Transport the fixed 51-name upper and each of its paid comparisons by physical identity."""

import argparse
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys
from time import perf_counter
from types import FunctionType

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
EPIC=HERE.parent.name[:-1]
OUT=ROOT/"artifacts"/(EPIC+"D")/HERE.name
for letter in ("B","C"):
    sys.path.insert(0,str(next((ROOT/"experiments"/(EPIC+letter)).glob("*-E001_*"))))

from grouped_roles import ParentFeasibility
from paid_top import controls, held_pairs, matched_fork
from readout import parent_raw, top_raw
from role_menu import Branch, digest, offer
from screen_supply import FirstJoin, Section, first_source_rows, holds_pair, pair_donors, parents_on
from verify_top import verify


def read(path):
    data=path.read_bytes()
    return json.loads(gzip.decompress(data) if path.suffix==".gz" else data)


class Transport:
    def __init__(self,original,native):
        self.original=original
        self.old_size=len(original)
        self.names=sorted({v for k in native for v in k})
        self.size=len(self.names)
        self.compact={v:i for i,v in enumerate(self.names)}
        self.base=tuple(tuple(self.compact[v] for v in k) for k in native)

    def name(self,v):
        if v>=self.old_size:
            return self.size+v-self.old_size
        return self.compact[self.original[v]]

    def many(self,values):
        return tuple(map(self.name,values))

    def tape(self,moves):
        return tuple(offer(self.many(pair),self.name(third),fresh) for pair,third,fresh in moves)

    def branch(self,raw):
        earlier=raw["earlier_top"]
        return Branch(self.tape(raw["moves"]), self.name(raw["output"]), self.many(raw["axes"]), tuple(raw["losses"]),
                      tuple(raw["cuts"]),raw["mark"],tuple(raw["ancestors"]),
                      tuple((start,stop,self.many(axes),tuple(words),tuple(cuts)) for start,stop,axes,words,cuts in raw["leaf_checks"]),
                      (earlier[0],self.many(earlier[1]),tuple(earlier[2]),self.name(earlier[3])) if earlier else None,raw["family"])

    def proposal(self,raw):
        parents=tuple(p|{"output":self.name(p["output"]),"axes":self.many(p["axes"]),"cuts":tuple(p["cuts"]),
                         "ancestors":tuple(p["ancestors"]),"losses":tuple(p["losses"])} for p in raw["parents"])
        return raw|{"tape":self.tape(raw["tape"]),"outputs":self.many(raw["outputs"]),"axes":self.many(raw["axes"]),
                    "third":self.name(raw["third"]),"losses":tuple(raw["losses"]),"parents":parents}

    def first_sources(self,case):
        keys=[]
        for parent in case["parents"]:
            wanted=[]
            for leaf in parent["first_joins"]:
                public=self.many(leaf["public"])
                feeds=tuple((self.name(f["measured"]),self.name(f["hidden"])) for f in leaf["feeds"])
                wanted.append((public,tuple(zip(public,map(int,leaf["word"]))),feeds,tuple(f["lower_index"] for f in leaf["feeds"])))
            keys.append(wanted)
        with Section(self.base) as board:
            donors=pair_donors(self.base)
            rows,_=first_source_rows(board,donors,sorted({p for pair in keys for p,_,_,_ in pair}),FirstJoin,holds_pair)
            for pair in keys:
                selected=[]
                for p,b,feeds,cuts in pair:
                    item=next((r for r in rows if r.public==p and r.signs==b and r.feeds==feeds and cuts in r.cuts),None)
                    if item is None:
                        return {"passes":False,"failure":"first_source","public":p,"feeds":feeds,"cuts":cuts}
                    selected.append(item)
                sources,_=parents_on(ParentFeasibility(board),selected)
                expected=tuple(k for *_,cuts in pair for k in cuts)
                if not any(s.cuts==expected for s in sources):
                    return {"passes":False,"failure":"four_distinct_parent_roles","cuts":sorted(expected)}
        return {"passes":True}


def accepted_frames(paid,interventions):
    for role in ("intact",*interventions):
        yield paid["final_forks"][role]
    for role in interventions:
        yield paid["earlier_forks"][role]
        for arm in ("true","fresh"):
            yield paid["nested_forks"][role+"_"+arm]


def exact_controls(ref,base,tape,axes,signed,cuts,old):
    frames=iter(accepted_frames(old,cuts))
    used=[]
    def matched(n,prefix,choices,age,tail,measured,expected,tables,models,*,earlier=(),preferred=()):
        frame=next(frames)
        try:
            anchor=ref.many(frame["anchor"])
            payer=ref.many(frame["reinstall_payer"])
        except KeyError as failure:
            return {"passes":False,"failure":"archived_physical_name_not_present","physical_original":int(failure.args[0])}
        move=next((m for m in choices if m[0]==payer),None)
        if move is None or anchor not in held_pairs(prefix):
            return {"passes":False,"failure":"archived_payer_or_private_anchor_absent","anchor":anchor,"payer":payer}
        result=matched_fork(n,prefix,move,age,tail,anchor,measured,expected,tables,models,earlier=earlier)
        used.append((anchor,payer))
        return result|{"reinstall_payer":payer}
    # Bind the ordinary control evaluator to the archived-choice policy just for this call.
    kernel=FunctionType(controls.__code__,dict(controls.__globals__,matched=matched),controls.__name__,controls.__defaults__)
    kernel.__kwdefaults__=controls.__kwdefaults__
    result=kernel(ref.size,base,tape,axes,signed,cuts)
    if result["passes"]:
        assert next(frames,None) is None
    return result,used


def payment(ref,tape,axes,raw,baseline):
    cuts=raw["interventions"]
    archived,used=exact_controls(ref,ref.base,tape,axes,raw["signs"],cuts,baseline)
    if archived["passes"]:
        return {"passes":True,"archived_controls_pass":True,"accepted_archived_forks":len(used),"receipt":archived}
    result=controls(ref.size,ref.base,tape,axes,raw["signs"],cuts)
    return {"passes":result["passes"],"archived_controls_pass":False,"archived_first_failure":archived,
            "accepted_archived_forks_before_failure":len(used),"receipt":result}


def run(age):
    begin=perf_counter()
    path=OUT/"sample_distance_stream-0-51-full-48006-113019.json.gz"
    actual=OUT/"paid_native/stream-0-51-48006-113019.json.gz"
    original=read(path);base_meta=original["base_source"]
    growth=next((ROOT/"artifacts"/(EPIC+"B")).glob("*/growth-0.json"))
    assert sha256(growth.read_bytes()).hexdigest()==base_meta["sha256"]
    case,=original["passing_candidates"];record,=read(actual)["results"]
    known=record["top"]["winner"]; sequence=read(growth)["all_retained_raw_knots"]
    native=sequence[:age];ref=Transport(base_meta["physical_name_for_original_index"],native)
    for entry in case["cut_originals_hex"]:
        i=entry["lower_index"]
        assert native[i]==[ref.original[v] for v in original["base"][i]]
    proposal=ref.proposal(known["proposal"]);source=ref.first_sources(case)
    result={"lower_birth":age,"appearing":ref.size,"physical_names":ref.names,"compact_sha256":digest(ref.base),
            "signed_parent_source":source,"parents":[],"passes":False,"archive_passes":False}
    def end(status):
        result.update(status=status,elapsed_seconds=perf_counter()-begin)
        return result
    if not source["passes"]:
        return end("registered_original_source_refused")
    raw=top_raw(ref.size,ref.base,proposal,(ref.name(case["shared_public"][0]),case["shared_public"][1]))
    result["top_raw"]=raw
    if not raw["passes"]:
        return end("real_top_signed_test_refused")
    for parent in known["both_paid_parents"]:
        branch=ref.branch(parent["physical_parent"])
        score=parent_raw(ref.size,ref.base,branch)
        row={"raw":score};result["parents"].append(row)
        if not score["passes"]:
            return end("standalone_parent_signed_test_refused")
        row["paid"]=payment(ref,branch.moves,branch.axes,score,parent["paid"])
        if not row["paid"]["passes"]:
            return end("standalone_parent_payment_refused")
    result["paid"]=payment(ref,proposal["tape"],proposal["axes"],raw,known["paid"])
    if not result["paid"]["passes"]:
        return end("physical_top_payment_refused")
    result["independent"]=verify(ref.size,ref.base,proposal,raw)
    result["passes"]=result["independent"]["passes"]
    result["archive_passes"]=result["paid"]["archived_controls_pass"] and all(p["paid"]["archived_controls_pass"] for p in result["parents"])
    return end("paid_witness")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--age",type=int,required=True,choices=range(140,153));parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    result=run(args.age);data=(json.dumps(result,separators=(",",":"))+"\n").encode()
    args.output.write_bytes(gzip.compress(data,mtime=0))
    print({k:v for k,v in result.items() if k in ("lower_birth","appearing","status","passes","archive_passes","elapsed_seconds")})
