"""Read only the two sealed rosters at the specified use; keep physical and reference signs distinct."""
import argparse
from collections import Counter
import gzip
from itertools import combinations
import json
from pathlib import Path
from time import perf_counter

from pysat.solvers import Cadical195

import source_words as src
import run as prior

S=src.sat_tools
H=src.HOLDER
T=(30,21,157)
UP_ID="FOLLOW-HOLDER-30-20261204-001"
UF=Path(UP_ID)/(UP_ID+"-E001_determination_and_use")
CLOCK=src.ROOT/"artifacts"/UF/"stream/terminal.json"
CLOCK_SHA="a40ff425e2c507d37a7b5bfea353cb7c00bc054c8492dadf72de9c8056ccf350"
CLOCK_SEAL="17e9be5d001fd974c0f25c1cc2fbe09a75c11e4d"
SOURCE_WORD_SHA="3a3ee1abc1df2be92c89f7876de9ec4478f06eb37978ebd3fb30232d9cc68e48"


def frozen(commit):
    declaration=src.ROOT/"research"/src.FAMILY.parent.name/"preregistration.md"
    contract=src.FAMILY/"contract.json"
    src.compare_seal(commit,(src.SOURCE,declaration,contract))
    assert json.loads(contract.read_bytes())["status"]=="Frozen"
    return {"commit":commit,"preregistration":src.ref(declaration),"contract":src.ref(contract)}


def get(p):
    raw=p.read_bytes()
    return json.loads(gzip.decompress(raw) if p.suffix==".gz" else raw)


def referenced(ref):
    p=src.ROOT/ref["file"]
    assert src.ref(p)["sha256"]==ref["sha256"]
    return get(p)


def chronology():
    base,early=src.base_and_births()
    src.compare_seal(CLOCK_SEAL,(CLOCK,))
    assert src.ref(CLOCK)["sha256"]==CLOCK_SHA
    clock=get(CLOCK)
    births=tuple(map(tuple,clock["births"][:397]))
    assert tuple(map(tuple,clock["base"]))==base and births[:198]==early and births[-1]==tuple(sorted(T))
    h=get(src.ORIGIN)
    choice=referenced(h["registered_prefix"])
    first=referenced(choice["raw_traces"])["histories"][0]
    through_198=referenced(h["new_offers"])
    stream=referenced(clock["phase_trace"])
    last=[row for row in stream["rows"] if row[1]<=397]
    raw=first["rows"]+through_198["rows"]+last
    twice=referenced(h["refusals"])["records"]
    suffix=referenced(clock["phase_refusals"])["records"]
    rejects=first["refusals"]+twice+[r for r in suffix if r["next_birth"]<=397]
    assert all(x[0]==n for n,x in enumerate(raw,1)) and raw[-1][5]=="accepted"
    written=set(base)
    names=set(range(27))
    pairs={p for k in base for p in combinations(k,2)}
    accepted=[]
    for num,n,pair,third,knot,verdict,reason in raw:
        t=tuple(knot)
        assert n==len(accepted)+1 and tuple(pair) in pairs and 0<=third<=len(names)
        assert t==tuple(sorted((*pair,third)))
        repeated=third in pair or t in written
        assert (verdict=="repeat")==repeated
        if verdict=="accepted":
            accepted.append(t)
            names.update(t)
            pairs.update(combinations(t,2))
            written.add(t)
    assert tuple(accepted)==births
    last_row=raw[-1]
    prev_stage=base+births[:-1]
    pair=last_row[2]
    sponsors=[{"base_index":i,"knot":law} if i<len(base) else {"birth":i-len(base)+1,"knot":law}
              for i,law in enumerate(prev_stage) if set(pair)<=set(law)]
    assert sponsors and set(T)<={n for law in prev_stage for n in law}
    first_order={str(n):0 if n<27 else next(i for i,law in enumerate(births,1) if n in law) for n in T}
    assert all(i<397 for i in first_order.values())
    gate={str(n):prior.previous.lawful(base,births[:n]) for n in (396,397)}
    assert all(x["endpoint"]["passes"] for x in gate.values())
    checked=prior.stream_refusals.verify_words(base,raw,rejects)
    return base,early,births,{"history":src.ref(CLOCK),"history_seal":CLOCK_SEAL,"raw_sources":[choice["raw_traces"],h["new_offers"],clock["phase_trace"]],
        "all_rows_from_existing_sealed_traces":True,"last_raw_row":last_row,"verdict_counts":dict(Counter(r[5] for r in raw)),
        "all_prior_written_sponsors":sponsors,"first_appearance_zero_means_original":first_order,
        "actual_holder_incidences_since_198":[r for r in raw if r[5]=="accepted" and 198<r[1]<=397 and H in r[4]],
        "stage_gates":gate,"prefix_refusals_rechecked":checked,"raw_prefix_sha256":src.fingerprint(raw),"stage397_sha256":src.fingerprint(base+births)}


def group_projection(stage,whole_words):
    """Pin each whole input and all three actual values. Retain and check each SAT model."""
    width=1+max(map(max,stage))
    assert max(T)<width
    all_words, signed, exhausted=src.legacy.words_with_blocking(stage,H)
    assert exhausted and set(all_words)<=set(whole_words)
    tables={}
    with Cadical195(bootstrap_with=S.clauses(stage)) as sat:
        for w in whole_words:
            fixed=S.pins(w)
            tab={}
            status=0
            for k in range(8):
                bits=f"{k:03b}"
                pins=fixed+[S.literal(n,int(s)) for n,s in zip(T,bits)]
                if sat.solve(assumptions=pins):
                    state=S.packed(sat,width)
                    assert state&S.ORIGINAL_MASK==w and all(S.allows(state,q) for q in stage)
                    assert all((state>>n)&1==int(v) for n,v in zip(T,bits))
                    tab[bits]=hex(state)
                    status|=1<<int(bits[0])
            assert status==all_words.get(w,0)
            tables[w]=tab
    assert signed==sum(m.bit_count() for m in all_words.values())
    for w,y in tables.items():
        complement=S.ORIGINAL_MASK^w
        assert {t.translate(str.maketrans("01","10")) for t in y}==set(tables[complement])
    return all_words,tables


def word_rows(source,before,after):
    fixed={r["original"]:r["licensed"] for r in source["selected"]}
    selected=[]
    population=[]
    affected=set()
    overlap={}
    for w,pre in before.items():
        post=after[w]
        assert set(post)==set(pre)-{"000","111"}
        lost=sorted(set(pre)-set(post))
        assert len(lost)<=1
        if lost:
            affected.add(w)
        cat="absent_before" if not pre else "erased_at_397" if not post else "surviving_lost_equal" if lost else "surviving_no_loss"
        row={"original":w,"hex":f"0x{w:07x}","status":cat,"before_words":sorted(pre),"after_words":sorted(post),"lost":lost}
        if w in fixed:
            sign=fixed[w]
            same=(w>>21)&1==sign
            assert all(int(word[0])==sign for word in pre)
            assert not lost or lost==[str(sign)*3] and same
            reason=("absent_before" if not pre else "bit_21_differs" if not same else
                    "licensed_equal_present" if lost else "157_cannot_take_licensed_sign")
            item={**row,"licensed_sign":sign,"bit_21":(w>>21)&1,"prior_exposure":reason,
                  "exact_396_states":pre,"exact_397_states":post}
            selected.append(item)
            if lost:
                overlap[w]=sign
        population.append(row)
    return selected,population,affected,overlap


def primary(commit):
    lock=frozen(commit)
    source=get(src.SOURCE)
    assert source["source_word_sign_sha256"]==SOURCE_WORD_SHA
    base,early,births,clock=chronology()
    all_words=[r[0] for r in source["all_projection_masks_197_198"]]
    stage=base+births
    pre_sign,pre=group_projection(stage[:-1],all_words)
    post_sign,post=group_projection(stage,all_words)
    source_rows,all_rows,affected,overlap=word_rows(source,pre,post)
    assert all(v & ~pre_sign[w]==0 for w,v in post_sign.items())
    assert all(overlap[S.ORIGINAL_MASK^w]==1-s for w,s in overlap.items())
    reported=list(dict.fromkeys(y for v in pre.values() for y in v))
    after_reported=list(dict.fromkeys(y for v in post.values() for y in v))
    assert set(reported)=={f"{i:03b}" for i in range(8)} and set(after_reported)==set(reported)-{"000","111"}
    details=src.store(src.OUT/"all_originals.json.gz",{"triple_order":T,"status_relative_to_198_feasible_inputs":all_rows,
                        "intact_396_full_models":[[w,pre[w]] for w in sorted(pre) if pre[w]],
                        "intact_397_full_models":[[w,post[w]] for w in sorted(post) if post[w]]})
    saved_rows=src.store(src.OUT/"source_to_use.json.gz",{"complete_source_rows_in_numerical_order":source_rows})
    by_w={r["original"]:r for r in source_rows}
    cat=Counter(r["status"] for r in source_rows)
    rare=Counter(r["prior_exposure"] for r in source_rows)
    univ=Counter(r["status"] for r in all_rows)
    categories=("absent_before","erased_at_397","surviving_no_loss","surviving_lost_equal")
    exposures=("absent_before","bit_21_differs","157_cannot_take_licensed_sign","licensed_equal_present")
    stats={k:cat[k] for k in categories}
    totals={k:univ[k] for k in categories}
    result={"frozen_design":lock,"source":src.ref(src.SOURCE),"clock":clock,"triple_order":T,"all_original_names":list(range(27)),
            "unrestricted_raw_words_396":sorted(reported),"unrestricted_raw_words_397":sorted(after_reported),
            "source_words":len(source_rows),"source_status_counts":stats,"source_pre_exposure_counts":{k:rare[k] for k in exposures},
            "feasible_before":src.legacy.totals(pre_sign),"feasible_after":src.legacy.totals(post_sign),
            "all_status_counts_among_198_feasible":totals,"all_affected_originals":len(affected),
            "affected_beyond_source":len(affected-overlap.keys()),"intersection_size":len(overlap),
            "overlapping_inputs_and_licensed_signs":[[f"0x{w:07x}",s] for w,s in sorted(overlap.items())],
            "intersection_digest":src.fingerprint(sorted(overlap.items())),
            "named_anchors":[by_w[w] for w in src.ANCHORS],"all_inputs_and_concrete_models":src.ref(details),
            "all_54_with_concrete_states":src.ref(saved_rows),"producer":src.ref(Path(__file__))}
    src.store(src.OUT/"primary.json",result)
    return result,overlap,base+early,stage[:-1],stage


def run(commit):
    record,overlap,ref198,stage396,stage397=primary(commit)
    if not overlap:
        final={"status":"inapplicable_no_source_overlap"}
    else:
        import static_omission
        idx=len(ref198)-1
        assert stage397[idx]==(11,55,58) and stage397[idx]==ref198[-1]
        omitted=stage397[:idx]+stage397[idx+1:]
        intervention=static_omission.analyze(ref198,stage396,stage397,omitted,overlap,holder=H,ports=(21,157))
        intervention.pop("seconds",None)
        ref=src.store(src.OUT/"static_omission.json",intervention)
        final={"status":"tested","physical_knot_removed":[11,55,58],"actual_use_retained":T,
               "reference_198_intact":True,"physical_and_reference_share_only_originals":True,
               "static_omission":src.ref(ref),"omission_checker":src.ref(Path(static_omission.__file__))}
    result={"primary":src.ref(src.OUT/"primary.json"),"intersection_size":record["intersection_size"],**final}
    return src.store(src.OUT/"combined.json",result)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode",choices=("source","primary","run"))
    parser.add_argument("--frozen")
    cfg=parser.parse_args(); ts=perf_counter()
    if cfg.mode=="source":
        src.produce(); p=src.SOURCE
    elif cfg.mode=="primary":
        r,*_=primary(cfg.frozen); p=src.OUT/"primary.json"
    else:
        p=run(cfg.frozen)
    print(json.dumps({"artifact":src.ref(p),"seconds":round(perf_counter()-ts,6)}),flush=True)
