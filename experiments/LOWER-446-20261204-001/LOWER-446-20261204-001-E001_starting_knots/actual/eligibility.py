"""Choose by the intact pre-use reading and certify the signed before/after baseline."""
from collections import Counter
from contextlib import closing
import json
from pathlib import Path
import sys
from time import perf_counter

from pysat.solvers import Cadical195

import source_roster as R

sys.path.insert(0,str(R.ROOT/"experiments"/R.OLD_FAMILY/"reading"))
import tuple_projector as dual

SOURCE_SEAL="22e55d0150f347ca06f7a7d7a5a1461477e73ae0"
CARRY="CARRY-157-20261204-001"
CARRY_FAMILY=Path(CARRY)/(CARRY+"-E001_remaining_uses")
ARCH=R.ROOT/"artifacts"/CARRY_FAMILY
CARRY_SEAL="6026234f43b1290701cfedabf5855bef6f6b1bc6"
SRC,S=R.SRC,R.S
AXES=(157,75,156)
RAWWORDS=tuple(f"{i:03b}" for i in range(8))


def sources():
    source=R.OUT/"source_roster.json"
    SRC.seal(SOURCE_SEAL,(source,R.OUT/"source_states.json.gz",R.HERE/"source_roster.py"))
    d=SRC.read(source)
    assert d["rank_digest"]==SRC.digest([r["mask"] for r in d["ranked_minima"]])
    parent=ARCH/"replay/validated_chronology.json"
    SRC.seal(CARRY_SEAL,(parent,))
    chronology=SRC.read(parent)
    gate=chronology["exact_gates_and_prefix_checks"]["446"]
    assert gate["endpoint"]["passes"] and gate["individual_prefixes"]["prefixes_certified"]==446
    assert not gate["individual_prefixes"]["failures"] and not gate["held_pair_support"]["failures"]
    base,births=R.stage397()
    born=list(births)
    trace=chronology["raw_source"]
    path=R.ROOT/trace["file"]
    assert SRC.ref(path)["sha256"]==trace["sha256"]
    with closing(R.prefix.rows_until(path,"rows")) as stream:
        for row in stream:
            if row[1]<=397:
                continue
            assert row[1]==len(born)+1
            if row[5]=="accepted":
                born.append(tuple(row[4]))
                if len(born)==446:
                    break
    assert row==chronology["last_raw_row"] and row[2:5]==[[75,157],156,[75,156,157]]
    assert born[350]==(75,104,157) and SRC.digest(base+tuple(born))==chronology["complete_stage_sha256"]
    return d,base,tuple(born),{"source_seal":SOURCE_SEAL,"source_roster":SRC.ref(source),
        "clock":SRC.ref(parent),"final_offer":row,"sponsor":chronology["sponsors_of_the_actual_drawn_pair"]}


def all_originals(stage):
    axes=tuple(range(27))+AXES
    width=max(map(max,stage))+1
    law_masks=[sum(1<<v for v in k) for k in stage]
    models={}
    with Cadical195(bootstrap_with=S.clauses(stage)) as sol:
        while sol.solve():
            state=S.packed(sol,width)
            word=state&R.FULL
            triple="".join(str(state>>x&1) for x in AXES)
            assert all(state&mask not in (0,mask) for mask in law_masks)
            bucket=models.setdefault(word,{})
            assert triple not in bucket
            bucket[triple]=hex(state)
            sol.add_clause([-S.literal(x,state>>x&1) for x in axes])
        assert not sol.solve()
    for w,m in models.items():
        assert {(7-int(t,2)) for t in m}=={int(t,2) for t in models[w^R.FULL]}
    return {w:dict(sorted(m.items())) for w,m in sorted(models.items())}


def bin_data(table,mask):
    bins=[]
    for anchor,sign in zip(R.ANCHORS,R.SIGNS):
        counts=Counter()
        reps={}
        pop=0
        for w,codes in table.items():
            if (anchor^w)&mask:
                continue
            pop+=1
            for code in codes:
                assert int(code[0])==sign
                counts[code]+=1
                reps.setdefault(code,w)
        assert pop and counts
        bins.append({"originals":pop,"sign":sign,"words":sorted(counts),
                     "partner_pairs_present":sorted(k[1:] for k in counts),
                     "partner_pairs_missing":sorted(set(("00","01","10","11"))-{k[1:] for k in counts}),
                     "original_count_by_triple":dict(sorted(counts.items())),
                     "first_witness_original_by_triple":dict(sorted(reps.items()))})
    assert bins[0]["originals"]==bins[1]["originals"]
    assert {str(7-int(k,2)) for k in bins[0]["words"]}=={str(int(k,2)) for k in bins[1]["words"]}
    return bins


def run():
    source,base,births,history=sources()
    source_stage=base+births[:397]
    stage=base+births
    before=all_originals(stage[:-1])
    rows=[]
    for item in source["ranked_minima"]:
        pre=bin_data(before,item["mask"])
        eligible=all(len(x["words"])==4 for x in pre)
        rows.append({"rank":item["rank"],"mask":item["mask"],"support":item["pins"],"pre_use_eligible":eligible,"before":pre})
    winners=[r for r in rows if r["pre_use_eligible"]]
    chosen=winners[0] if winners else None
    after=all_originals(stage)
    assert all(set(after.get(w,{}))==set(m)-{"000","111"} for w,m in before.items())
    assert set(after)<=set(before) and all(w in before and w in after for w in R.ANCHORS)
    context=ARCH/"context.json"
    SRC.seal(CARRY_SEAL,(context,))
    old_table=SRC.read(context)["all_original_rows_before_and_after_3bit_masks"]
    observed=[[w,sum(1<<int(k,2) for k in m),sum(1<<int(k,2) for k in after.get(w,{}))] for w,m in before.items()]
    assert old_table==observed
    for r in rows:
        post=bin_data(after,r["mask"])
        for a,b in zip(r["before"],post):
            assert set(b["words"])==set(a["words"])-{"000","111"}
        r["after"]=post
        assert r["pre_use_eligible"]==all(len(b["words"])==3 for b in post)
    anchors=[{"original":w,"hex":f"0x{w:07x}","sign":t,"before":before[w],"after":after[w]} for w,t in zip(R.ANCHORS,R.SIGNS)]
    states=SRC.store(R.OUT/"all_intact_states.json.gz",{"axes":AXES,
        "before_445":[[w,m] for w,m in before.items()],"after_446":[[w,m] for w,m in after.items()],
        "source_anchor_as_reference":SRC.ref(R.OUT/"source_states.json.gz"),
        "witness_join":"Use the cited complete actual model and the independently checked source anchor model. Their only identified variables are the pins of the chosen minimum; both models agree there. The source sign stays fixed throughout its bin."})
    baseline=SRC.store(R.OUT/"ranked_baseline.json.gz",{"source":history["source_roster"],"physical_axes":AXES,
        "substituted_axes":["intact 397 157","actual 75","actual 156"],"seal":SOURCE_SEAL,
        "factored_exact":"In each bin only the anchored holder sign is feasible in the intact source. Every actual completion extends that source on the identical names and takes its sign. Pairing any actual completion with the complete intact source anchor witness realizes the substituted triple with only the bin pins shared.",
        "before_and_after_by_rank":rows,"concrete_models":SRC.ref(states),"unrestricted_before":sorted({c for m in before.values() for c in m}),
        "unrestricted_after":sorted({c for m in after.values() for c in m}),"original_words_445":len(before),"original_words_446":len(after)})
    counts=Counter((tuple(r["before"][0]["partner_pairs_present"]),tuple(r["after"][0]["partner_pairs_present"])) for r in rows)
    mask=(chosen or max(rows,key=lambda r:len(r["before"][0]["words"])))["mask"]
    selected_names=R.minimal.names(mask)
    explicit=dual.analyze(source_stage,stage[:-1],stage,selected_names,R.ANCHORS,holder=157,ports=(75,156))
    row=next(r for r in rows if r["mask"]==mask)
    for i,b in enumerate(explicit["bins"]):
        for label in ("before","after"):
            expect=row[label][i]["words"]
            assert b[label]["raw"]["words"]==b[label]["substituted"]["words"]==expect
    assert explicit["binding"]==row["pre_use_eligible"]
    direct=SRC.store(R.OUT/"literal_baseline.json.gz",explicit)
    summary={"history":history,"base":base,"births":births,"use":446,"pre_use":445,"source_birth":397,
             "holder":157,"anchors":R.ANCHORS,"licensed_signs":R.SIGNS,"ports":[75,156],"triple_order":AXES,
             "support":chosen["support"] if chosen else None,"rank":chosen["rank"] if chosen else None,
             "source_count":len(rows),"eligible_count":len(winners),"eligible_ranks":[r["rank"] for r in winners],
             "first_rank_chosen_using_only_445":True,"qualified":bool(chosen),"full_anchor_evidence":anchors,
             "counts_by_lower_anchor_pre_post_pairs":[[a,b,c] for (a,b),c in sorted(counts.items())],
             "selected_baseline":chosen,"literal_checked_rank":row["rank"],"literal_baseline":SRC.ref(direct),
             "all_minimum_baselines":SRC.ref(baseline),"all_intact_states":SRC.ref(states),
             "complete_stage_sha256":SRC.digest(stage),"before_sha256":SRC.digest(stage[:-1]),"source_stage_sha256":SRC.digest(source_stage),
             "published_intact_crosscheck":SRC.ref(context),"producer":SRC.ref(Path(__file__))}
    if not chosen:
        best=max(len(r["before"][0]["words"]) for r in rows)
        summary["closest_ranks"]=[r["rank"] for r in rows if len(r["before"][0]["words"])==best]
    return SRC.store(R.OUT/"selection.json",summary)


if __name__=="__main__":
    ts=perf_counter()
    path=run()
    data=SRC.read(path)
    print(json.dumps({"selected":SRC.ref(path),"rank":data["rank"],"support":data["support"],"eligible":data["eligible_count"],
                      "seconds":round(perf_counter()-ts,6)}),flush=True)
