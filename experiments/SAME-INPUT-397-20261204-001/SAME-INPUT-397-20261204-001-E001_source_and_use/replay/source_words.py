"""Reconstruct all 54 original words on which birth 198 made physical 30 single-valued."""
import gzip
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from time import perf_counter

from pysat.solvers import Minisat22

HERE=Path(__file__).resolve().parent
FAMILY=HERE.parent
ROOT=FAMILY.parents[2]
OUT=ROOT/"artifacts"/FAMILY.parent.name/FAMILY.name/"replay"
EARLY_ID="LOWER-AND-REPEAT-20261204-001"
ARCHIVE_FAMILY=Path(EARLY_ID)/(EARLY_ID+"-E001_two_tests")
PREVIOUS=ROOT/"experiments"/ARCHIVE_FAMILY/"replication"
ORIGIN=ROOT/"artifacts"/ARCHIVE_FAMILY/"replication/followup.json"
SEAL="0880501f5ab72b1f157b62edba58d87a89214f80"
SHA="ab256c6415f8364be2fba11608ec1a1f4cc4f60756ac1da01f58c4f901c61511"
SOURCE=OUT/"source.json"
HOLDER=30
ANCHORS=(0x003a53f,0x7fc5ac0)
sys.path.insert(0,str(PREVIOUS))
import endpoint_census as legacy
import prospective as sat_tools


def compact(x):
    return json.dumps(x,separators=(",",":"),ensure_ascii=True).encode("ascii")


def fingerprint(x):
    return sha256(compact(x)).hexdigest()


def ref(p):
    return {"path":str(p.relative_to(ROOT)),"sha256":sha256(p.read_bytes()).hexdigest()}


def compare_seal(commit,paths):
    for p in paths:
        b=subprocess.check_output(["git","show",f"{commit}:{p.relative_to(ROOT)}"],cwd=ROOT)
        assert b==p.read_bytes()


def store(p,data):
    payload=compact(data)+b"\n"
    if p.suffix==".gz":
        payload=gzip.compress(payload,compresslevel=6,mtime=0)
    if not p.exists():
        with p.open("xb") as f:
            f.write(payload)
    assert p.read_bytes()==payload
    return p


def base_and_births():
    compare_seal(SEAL,[ORIGIN])
    assert ref(ORIGIN)["sha256"]==SHA
    h=json.loads(ORIGIN.read_bytes())
    base,births=(tuple(map(tuple,h[k])) for k in ("base","births"))
    assert (h["holder"],h["terminal_birth"],h["seed"],tuple(h["targets"]))==(HOLDER,198,202612040900000,ANCHORS)
    assert births[-1]==(11,55,58) and fingerprint(base+births)==h["stage_sha256"]
    return base,births


def signed_states(stage, fixed, signed):
    width=max(map(max,stage))+1
    out={}
    with Minisat22(bootstrap_with=sat_tools.clauses(stage)) as oracle:
        for w in fixed:
            sides=[]
            for sign in (0,1):
                pins=sat_tools.pins(w)+[sat_tools.literal(HOLDER,sign)]
                feasible=oracle.solve(assumptions=pins)
                assert feasible==bool(signed[w]&(1<<sign))
                if not feasible:
                    sides.append(None)
                    continue
                state=sat_tools.packed(oracle,width)
                assert state&sat_tools.ORIGINAL_MASK==w and (state>>HOLDER)&1==sign
                assert all(sat_tools.allows(state,k) for k in stage)
                sides.append(hex(state))
            out[w]=sides
    return out


def produce():
    t0=perf_counter()
    base,born=base_and_births()
    stages=(base+born[:-1],base+born)
    bench=[]
    for stage in stages:
        ts=perf_counter()
        _,n,end=legacy.words_with_blocking(stage,HOLDER,128)
        assert n==128 and not end
        bench.append(round(perf_counter()-ts,6))
    projections=[]
    for stage in stages:
        mapping,n,exhausted=legacy.words_with_blocking(stage,HOLDER)
        assert exhausted and n == sum(m.bit_count() for m in mapping.values())
        projections.append(mapping)
    pre,post=projections
    assert set(pre)==set(post)
    words=sorted(pre)
    for mapping,stage in zip(projections,stages):
        assert legacy.verify_pins(stage,HOLDER,words,mapping)==2*len(words)
    all_rows=[[w,pre[w],post[w]] for w in words]
    assert fingerprint(all_rows)=="cd0daa8975302225ea2ca860d9e3784e2af1a70715cb6b04996433697cd8e156"
    selected={w:post[w]-1 for w in words if pre[w]==3 and post[w] in (1,2)}
    assert len(selected)==54 and all(selected[w^sat_tools.ORIGINAL_MASK]==1-v for w,v in selected.items())
    assert [selected[w] for w in ANCHORS]==[0,1]
    pairs=[signed_states(stage,selected,mapping) for stage,mapping in zip(stages,projections)]
    rows=[{"original":w,"hex":f"0x{w:07x}","licensed":s,"bit_21":(w>>21)&1,
           "source_axes_allow_the_licensed_equal_word":(w>>21)&1==s,
           "signed_states_197":pairs[0][w],"signed_states_198":pairs[1][w]} for w,s in selected.items()]
    source={"origin":ref(ORIGIN),"origin_seal":SEAL,"holder":HOLDER,"original_width":27,"named_originals":ANCHORS,
            "base_knots":len(base),"stage_197_sha256":fingerprint(stages[0]),"stage_198_sha256":fingerprint(stages[1]),
            "stage_counts":[legacy.totals(m) for m in projections],"all_projection_masks_197_198":all_rows,
            "projection_sha256":fingerprint(all_rows),"selected":rows,"selected_count":len(rows),
            "source_word_sign_sha256":fingerprint(sorted(selected.items())),
            "source_words_whose_bit_21_allows_equality":sum(s["source_axes_allow_the_licensed_equal_word"] for s in rows),
            "method":"Distinct signed-original blocking to exhaustion, followed by both signed literal queries for every original and checks of every complementary mask."}
    store(SOURCE,source)
    p=OUT/"pilot.json"
    if not p.exists():
        store(p,{"source_only":True,"pilot_signed_words_per_stage":128,"pilot_seconds":bench,"complete_source_seconds":round(perf_counter()-t0,6)})
    return source


if __name__=="__main__":
    data=produce()
    print(json.dumps({"count":data["selected_count"],"source_upper_bound_from_bit_21":data["source_words_whose_bit_21_allows_equality"],"source":ref(SOURCE)}))
