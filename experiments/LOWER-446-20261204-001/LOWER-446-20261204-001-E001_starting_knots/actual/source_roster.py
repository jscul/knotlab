"""Rank all inclusion-minimal signed readings at 397, without opening a later birth."""
from collections import Counter
from contextlib import closing
from functools import lru_cache
import json
from pathlib import Path
import sys
from time import perf_counter

from pysat.solvers import Cadical195, Minisat22


HERE=Path(__file__).resolve().parent
FAMILY=HERE.parent
ROOT=FAMILY.parents[2]
OUT=ROOT/"artifacts"/FAMILY.parent.name/FAMILY.name/"actual"
OLD_ID="USE-CONDITIONAL-30-20261204-001"
OLD_FAMILY=Path(OLD_ID)/(OLD_ID+"-E001_birth_348")
FIRST_ID="FIRST-USE-157-20261204-001"
FIRST_FAMILY=Path(FIRST_ID)/(FIRST_ID+"-E001_first_later_use")
sys.path.insert(0,str(ROOT/"experiments"/OLD_FAMILY))
sys.path.insert(0,str(ROOT/"experiments"/FIRST_FAMILY/"replay"))
import all_supports as minimal
import prefix

SRC=prefix.source
S=prefix.prior.S
FULL=(1<<27)-1
ANCHORS=(0x003e73f,0x7fc18c0)
SIGNS=(1,0)
HOLDER=157
FREEZE="8941d6ed7235b6bd0c8c6f19055c6587662e26dc"
SOURCE_SEAL="8ee42b2f2d32219ae50d925a1b07b5ebd6588b63"
SOURCE_JOINED=SRC.PREVIOUS.parent/"successor_reading.json"
ALL_397=SRC.PREVIOUS/"all_originals.json.gz"
JOINED_SHA="46866114b11d364842116f646f3c18a120820d9ff8080b240befa4dd789f0a68"


def design():
    prereg=ROOT/"research"/FAMILY.parent.name/"preregistration.md"
    contract=FAMILY/"contract.json"
    SRC.seal(FREEZE,(prereg,contract))
    assert SRC.read(contract)["status"]=="Frozen"
    return {"commit":FREEZE,"preregistration":SRC.ref(prereg),"contract":SRC.ref(contract)}


def stage397():
    base,early=prefix.prior.src.base_and_births()
    ref=SRC.read(SRC.PRIMARY)["clock"]["raw_sources"][2]
    path=ROOT/ref["file"]
    SRC.seal(prefix.prior.CLOCK_SEAL,(path,prefix.prior.CLOCK))
    assert SRC.ref(path)["sha256"]==ref["sha256"] and SRC.ref(prefix.prior.CLOCK)["sha256"]==prefix.prior.CLOCK_SHA
    births=list(early)
    with closing(prefix.rows_until(path,"rows")) as stream:
        for r in stream:
            assert r[1]==len(births)+1
            if r[5]=="accepted":
                births.append(tuple(r[4]))
                if len(births)==397:
                    break
    stage=base+tuple(births)
    assert len(base)==33 and len(births)==397 and stage[-1]==(21,30,157)
    assert SRC.digest(stage)==SRC.read(SRC.PRIMARY)["clock"]["stage397_sha256"]
    return base,tuple(births)


def old_pilot():
    base,births=prefix.prior.src.base_and_births()
    support=(10,11,12,18)
    anchors=(0x003a53f,0x7fc5ac0)
    ts=perf_counter()
    result=[]
    for age in (197,198):
        stage=base+births[:age]
        with Cadical195(bootstrap_with=S.clauses(stage)) as sol, Minisat22(bootstrap_with=S.clauses(stage)) as cross:
            observed=[]
            for w in anchors:
                pre=[S.literal(v,w>>v&1) for v in support]
                vals=[]
                for sign in (0,1):
                    q=pre+[S.literal(30,sign)]
                    ok=sol.solve(assumptions=q)
                    assert ok==cross.solve(assumptions=q)
                    if ok: vals.append(sign)
                observed.append(vals)
            result.append(observed)
    assert result==[[[0,1],[0,1]],[[0],[1]]]
    out=OUT/"pilot.json"
    if not out.exists():
        SRC.store(out,{"published_support":support,"old_anchors":anchors,"holder":30,"old_197_198_signs":result,
                       "distinct_supports":1,"eight_cells_per_backend":True,"seconds":round(perf_counter()-ts,6)})
    return out


def projected_signs(stage):
    vals=minimal.projected_table(stage,tuple(range(27))+(HOLDER,))
    table={}
    for n in vals:
        w,s=n&FULL,n>>27
        table[w]=table.get(w,0)|(1<<s)
    assert len(vals)==sum(m.bit_count() for m in table.values())
    assert all(table[w^FULL]==((m&1)<<1)|(m>>1) for w,m in table.items())
    return table


def known_check(stages,tables):
    SRC.seal(SOURCE_SEAL,(SOURCE_JOINED,ALL_397,SRC.PRIMARY))
    published=SRC.read(SOURCE_JOINED)
    assert SRC.ref(SOURCE_JOINED)["sha256"]==JOINED_SHA
    precursor=SRC.read(SRC.PRIMARY)
    assert precursor["all_inputs_and_concrete_models"]==SRC.ref(ALL_397)
    all_rows=SRC.read(ALL_397)["status_relative_to_198_feasible_inputs"]
    witnesses=[]
    for age,stage,tab,field in zip((396,397),stages,tables,("before_words","after_words")):
        expected={r["original"]:sum(1<<int(s) for s in {b[-1] for b in r[field]}) for r in all_rows if r[field]}
        assert tab==expected and len(tab)==published[f"complete_{age}_domain"]
        exact={r["original"]:r["pairs"] for r in published["tables"][f"{age}_intact"]["literal_states"]}
        anchor_states=[]
        for word,sign in zip(ANCHORS,SIGNS):
            vals={p["distinction_157"]:p["state"] for p in exact[word]}
            assert sorted(vals)==([0,1] if age==396 else [sign])
            for s,v in vals.items():
                state=int(v,16)
                assert state&FULL==word and state>>HOLDER&1==s and all(S.allows(state,k) for k in stage)
            anchor_states.append([word,vals])
        witnesses.append({"age":age,"distinct_originals":len(tab),"signed_originals":sum(m.bit_count() for m in tab.values()),
                          "original_masks":[[w,tab[w]] for w in sorted(tab)],"anchor_states":anchor_states})
    return witnesses


@lru_cache(None)
def count_supports(free,edges):
    if not edges:
        return 1<<free.bit_count()
    if not edges[0]:
        return 0
    shortest=edges[0]
    bit=shortest & -shortest
    rest=free^bit
    yes=tuple(q for q in edges if not (q&bit))
    no=tuple(minimal.inclusion_minimal(q&~bit for q in edges))
    return count_supports(rest,yes)+count_supports(rest,no)


def build():
    locked=design()
    pilot=old_pilot()
    base,born=stage397()
    at397=base+born
    at396=at397[:-1]
    before,after=(projected_signs(s) for s in (at396,at397))
    checks=known_check((at396,at397),(before,after))
    assert all(before[w]==3 and after[w]==1<<s for w,s in zip(ANCHORS,SIGNS))
    wrong=[{w^a for w,m in after.items() if m&(1<<(1-t))} for a,t in zip(ANCHORS,SIGNS)]
    assert wrong[0]==wrong[1] and 0 not in wrong[0]
    edges=minimal.inclusion_minimal(wrong[0])
    assert all(any(d&e==e for e in edges) for d in wrong[0])
    mins=minimal.minimal_supports(edges)
    greed=[minimal.greedily_free(FULL,o,edges) for o in (range(27),reversed(range(27)))]
    ranks=list(dict.fromkeys(greed+mins))
    assert set(ranks)==set(mins)
    readings=[]
    for i,mask in enumerate(ranks,1):
        assert mask and all(mask&d for d in wrong[0])
        for v in minimal.names(mask):
            assert any((mask&~(1<<v))&d==0 for d in edges)
        populations=[]
        for a,t in zip(ANCHORS,SIGNS):
            pre=[m for w,m in before.items() if not ((w^a)&mask)]
            post=[m for w,m in after.items() if not ((w^a)&mask)]
            assert 3 in pre and post and set(post)=={1<<t}
            populations.append({"396":len(pre),"397":len(post),"both_157_signs_at_396":sum(m==3 for m in pre)})
        assert populations[0]==populations[1]
        readings.append({"rank":i,"mask":mask,"pins":minimal.names(mask),"source_populations":populations})
    source_tab=SRC.store(OUT/"source_states.json.gz",{"axes":[*range(27),HOLDER],"stages":checks})
    payload={"design":locked,"source_record":SRC.ref(SOURCE_JOINED),"source_original_table":SRC.ref(ALL_397),
             "old_source_pilot":SRC.ref(pilot),"literal_source_replay":SRC.ref(source_tab),"holder":HOLDER,
             "anchors":ANCHORS,"licensed_signs":SIGNS,"source_age":397,"base_knot_count":len(base),
             "source_stage_sha256":SRC.digest(at397),"stage_396_sha256":SRC.digest(at396),
             "wrong_sign_originals_per_anchor":len(wrong[0]),"minimal_forbidden_differences":edges,
             "all_original_pin_sets":1<<27,"all_source_valid_supports":count_supports(FULL,tuple(edges)),
             "minimal_source_support_count":len(ranks),"size_counts":dict(sorted(Counter(m.bit_count() for m in ranks).items())),
             "greedy_ascending_and_descending_masks":greed,"greedy_ascending_and_descending_names":[minimal.names(m) for m in greed],
             "ranking":"Deduplicated ascending and descending greedy removals, then all other minima by size and name list.",
             "ranked_minima":readings,"rank_digest":SRC.digest(ranks),
             "algorithm":"Blocked every signed original projection at 396 and 397 to exhaustion. A support must hit every wrong-sign difference. Each emitted minimum was checked against every difference and after freeing every retained pin; clauses blocking its supersets exhaust the monotone hitting-set search."}
    return SRC.store(OUT/"source_roster.json",payload)


if __name__=="__main__":
    ts=perf_counter()
    path=build()
    d=SRC.read(path)
    print(json.dumps({"source":SRC.ref(path),"count":d["minimal_source_support_count"],"all":d["all_source_valid_supports"],
                      "greedy":d["greedy_ascending_and_descending_names"],"seconds":round(perf_counter()-ts,6)}),flush=True)
