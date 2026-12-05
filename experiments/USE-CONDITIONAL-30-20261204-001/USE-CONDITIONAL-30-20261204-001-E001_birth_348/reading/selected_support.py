"""Independently check the selected four pins, the exact aliases, and the omission of birth 198."""
from collections import Counter
import json
from pathlib import Path
import subprocess

from pysat.solvers import Cadical195, Glucose3

import conditional as s
import tuple_projector


PINS = (10,11,12,18)
PORTS = (44,74)
ROSTER = s.OUT.parent / "source_roster.json"
SUPPORT_SEAL = "0059679afd7a2d854e832aabaab53f5dedece7f1"
DESIGN = "84752ea8cf761e01d3a50c5371eb1e73e2d5773a"


def cnf(stage):
    return [[sign*(n+1) for n in law] for law in stage for sign in (1,-1)]


def word_at(raw,names):
    return "".join(str((raw>>n)&1) for n in names)


def read_originals(stage,target):
    """Projected blocking on all original bits and physical 30, with four raw pins held fixed."""
    result={}
    fixed=s.actual._bin_pins(PINS,target)
    with Glucose3(bootstrap_with=cnf(stage)+[[lit] for lit in fixed]) as sat:
        while sat.solve():
            model=set(sat.get_model())
            w=sum(1<<n for n in s.ORIGINALS if n+1 in model)
            h=int(s.HOLDER+1 in model)
            mask=result.get(w,0)
            assert not mask&(1<<h) and word_at(w,PINS)==word_at(target,PINS)
            result[w]=mask|(1<<h)
            assignment=s.actual._bin_pins(s.ORIGINALS,w)+[s.actual._pin(s.HOLDER,h)]
            sat.add_clause([-lit for lit in assignment])
    return result


def projection_terms(stage,words,expected):
    """Pin each complete original word, its holder and both raw join ports; check all eight terms."""
    width=max(map(max,stage))+1
    certificate={}
    with Cadical195(bootstrap_with=cnf(stage)) as sat:
        for w in words:
            result={}
            holder_mask=0
            original=s.actual._bin_pins(s.ORIGINALS,w)
            for code in range(8):
                bits=f"{code:03b}"
                query=original+[s.actual._pin(n,int(bit)) for n,bit in zip(s.LAW348,bits)]
                if not sat.solve(assumptions=query):
                    continue
                state=sum(1<<(v-1) for v in sat.get_model() if 0<v<=width)
                assert state&((1<<27)-1)==w and word_at(state,s.LAW348)==bits
                assert all(0<sum((state>>n)&1 for n in law)<3 for law in stage)
                holder_mask |= 1 << int(bits[0])
                result[bits]=hex(state)
            assert holder_mask==expected.get(w,0)
            certificate[w]=result
    return certificate


def signed_summary(d):
    n=Counter(d.values())
    return {"feasible":len(d),"fixed_0":n[1],"fixed_1":n[2],"open":n[3]}


def survival(before,after):
    assert after.keys()<=before.keys()
    assert all(value & ~before[w]==0 for w,value in after.items())
    return {"before":signed_summary(before),"after":signed_summary(after),"survived":len(after),
            "erased_hex":[f"0x{w:07x}" for w in sorted(before.keys()-after.keys())],
            "newly_fixed_hex":[f"0x{w:07x}" for w in sorted(after) if before[w]==3 and after[w] in (1,2)]}


def tuple_summary(table):
    before,after=(table["pooled"][phase] for phase in ("before","after"))
    mismatch=lambda p:[x for x in p["joint"]["words"] if x[0]!=x[1]]
    by_bin=[]
    for b in table["bins"]:
        row={"original_anchor":b["target_hex"],"bin":b["support_word"]}
        for phase in ("before","after"):
            row[phase]={kind:b[phase][kind]["words"] for kind in ("joint","raw","substituted")}
        by_bin.append(row)
    return {"before_joint":before["joint"]["words"],"after_joint":after["joint"]["words"],
            "removed_joint":sorted(set(before["joint"]["words"])-set(after["joint"]["words"])),
            "mismatches_before":mismatch(before),"mismatches_after":mismatch(after),
            "current_holder_always_agrees_before":not mismatch(before),
            "current_holder_always_agrees_after":not mismatch(after),
            "equal_port_states_require_agreement_before":all(x[2]!=x[3] for x in mismatch(before)),
            "raw_masks_pre_post":[p["raw"]["mask"] for p in (before,after)],
            "substituted_masks_pre_post":[p["substituted"]["mask"] for p in (before,after)],
            "raw_eight_to_six":table["raw_8_to_6"],"substituted_eight_to_six":table["binding"],
            "unrestricted_raw_masks_pre_post":[table["unconditioned_raw"][phase]["mask"] for phase in ("before","after")],
            "canonical_projected_relation":table["canonical_knot"],"bins":by_bin}


def alias_rows(before,after,before_map,after_map,target,licensed):
    eq=[f"{licensed}"*3]
    original_domain=[]
    affected=[]
    for w in sorted(before_map):
        old=set(before[w]); new=set(after[w])
        assert new=={x for x in old if x not in ("000","111")}
        removed=sorted(old-new)
        if removed:
            affected.append({"word":f"0x{w:07x}","exact_anchor":w==target,"removed_words":removed,
                             "survives_348":w in after_map,
                             "retained_words":sorted(new),
                             "whole_states_before":{x:before[w][x] for x in removed},
                             "one_survivor_after":after[w][min(new)] if new else None})
        original_domain.append(w)
    return {"full_inputs_affected":len(affected),"full_inputs_supplying_the_licensed_equal_word":sum(
                any(x in row["removed_words"] for x in eq) for row in affected),
            "affected_inputs_that_survived":sum(row["survives_348"] for row in affected),
            "complete_inputs_newly_erased":len(set(before_map)-set(after_map)),"words_and_states":affected,
            "exact_anchor_over_ports_before":sorted(before[target]),"exact_anchor_over_ports_after":sorted(after[target])}


def run():
    s.frozen(DESIGN)
    assert subprocess.check_output(["git","show",f"{SUPPORT_SEAL}:{ROSTER.relative_to(s.ROOT)}"],cwd=s.ROOT)==ROSTER.read_bytes()
    roster=json.loads(ROSTER.read_bytes())
    encoded=sum(1<<n for n in PINS)
    rank=roster["ranked_minimal_masks"].index(encoded)+1
    base,early=s.early_stages()
    se=base+early
    original,joined=s.later_stages(base,early)
    cut=len(base)+197
    assert original[cut]==joined[cut]==early[-1]==(11,55,58)
    omit_pre=original[:cut]+original[cut+1:]
    omit_post=joined[:cut]+joined[cut+1:]
    stages={"197":se[:-1],"198":se,"347":original,"348":joined,"347_without_198":omit_pre,"348_without_198":omit_post}
    tables={}
    basic={}
    for treatment,prior,final in (("intact",original,joined),("without_198",omit_pre,omit_post)):
        t=tuple_projector.analyze(se,prior,final,PINS,s.TARGETS,holder=s.HOLDER,ports=PORTS)
        for phase,stage in (("before",prior),("after",final)):
            assert [r[phase]["joint"]["mask"] for r in t["bins"]]==s.independently_expected(stage,se,PINS)
        tables[treatment]=t
        basic[treatment]=tuple_summary(t)
    signed={k:{"anchor":s.direct(stage,s.ORIGINALS,s.TARGETS,s.HOLDER,models=True),
               "bins":s.direct(stage,PINS,s.TARGETS,s.HOLDER,models=True)} for k,stage in stages.items()}
    all_rows=[]
    bins=[]
    complete_projection={}
    for j,target in enumerate(s.TARGETS):
        maps={key:read_originals(value,target) for key,value in stages.items()}
        words=sorted(maps["197"])
        assert all(m.keys()<=set(words) for m in maps.values())
        triples={key:projection_terms(stage,words,maps[key]) for key,stage in stages.items() if key.startswith(("347","348"))}
        for name,d in maps.items():
            assert (sum(1<<sign for sign in (0,1) if any(m&(1<<sign) for m in d.values())) ==
                    signed[name]["bins"]["holder_masks"][j])
            complete_projection.setdefault(name,{}).update(d)
        for w in words:
            all_rows.append({"original":f"0x{w:07x}","bin":j,"signed_masks":{name:d.get(w,0) for name,d in maps.items()},
                    "triple_witnesses":{name:cases[w] for name,cases in triples.items()}})
        entry={"target":f"0x{target:07x}","target_on_support":word_at(target,PINS),
               "signed_population":{key:signed_summary(m) for key,m in maps.items()},
               "from_197_to_198":survival(maps["197"],maps["198"]),"from_198_to_347":survival(maps["198"],maps["347"]),
               "from_347_to_348":survival(maps["347"],maps["348"]),
               "from_347_to_348_without_198":survival(maps["347_without_198"],maps["348_without_198"])}
        for name,old,new in (("intact","347","348"),("without_198","347_without_198","348_without_198")):
            entry[name+"_individual_aliases"]=alias_rows(triples[old],triples[new],maps[old],maps[new],target,j)
        bins.append(entry)
    low=(1<<27)-1
    for mapping in complete_projection.values():
        assert all(mapping.get(low^w)==((m&1)<<1 | (m&2)>>1) for w,m in mapping.items())
    details=s.write("selected_support_witnesses.json.gz",{"support":PINS,"targets":s.TARGETS,
                    "two_copy_tables":tables,"all_197_feasible_originals_and_later_tuple_witnesses":all_rows})
    result={"source_seal":SUPPORT_SEAL,"rank_in_sealed_roster":rank,"support":PINS,"roster":s.ref(ROSTER),
            "targets":s.TARGETS,"holder":s.HOLDER,"use":348,"actual_join":s.LAW348,"omitted_birth":198,
            "omitted_knot":early[-1],"omission_keeps_every_other_law":True,
            "comparison":"The reference is the intact birth-198 reading in both treatments. Only physical birth 198 is withdrawn in the omission control.",
            "signed_anchors_and_bins":signed,"upper_tables":basic,"populations_and_exact_aliases":bins,
            "concrete_states":s.ref(details),"source_early":s.ref(s.EARLY_STAGE),"source_later":s.ref(s.LATE_STAGE),
            "producer":s.ref(Path(__file__)),"tuple_reader":s.ref(Path(tuple_projector.__file__))}
    return s.write("selected_support.json",result)


if __name__=="__main__":
    written=run()
    d=json.loads(written.read_bytes())
    print(json.dumps({"file":s.ref(written),"support_rank":d["rank_in_sealed_roster"],
          "each_bin_population":[x["signed_population"] for x in d["populations_and_exact_aliases"]],
          "intact_affected_aliases":[x["intact_individual_aliases"]["full_inputs_affected"] for x in d["populations_and_exact_aliases"]]}))
