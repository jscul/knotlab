"""Antecedent facts for a second use. No birth-25 proposal or projection is inspected."""
from hashlib import sha256
from pathlib import Path
import gzip
import json

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
Q=(3,22,28,24)
F=("0001","1110")
HOLDERS=(27,29,30)
OLD=ROOT/"artifacts/REPAIR-QUARTET-24-20261205-001/REPAIR-QUARTET-24-20261205-001-E001_paired_controls"
CASE_SHA="e88b534d7f3ec237e269cbe3acd06309b269ca9bd6b66df17604349fc38c9ddd"


def bits(state,names):
    return "".join(str((state>>v)&1) for v in names)


def prior():
    data=(OLD/"cases/holder-01.json.gz").read_bytes()
    assert sha256(data).hexdigest()==CASE_SHA
    case=json.loads(gzip.decompress(data))
    assert case["q"]==43 and case["h"]==59 and case["interface"]==[3,5,6,22,24]
    inp=case["full_state"]["after_24"]["private_on"]
    failures={}
    for w in inp["queried_complete_states"]:
        if w["extends"]:
            continue
        raw=int(w["raw_state"]["actual_state_hex"],16)
        actual=bits(raw,Q)
        assert actual in case["tables"]["after_24"]["actual"]["available"]
        # Both old interface values determine 3=22=x, 24=1-x. The old
        # quartet's two forbidden words then force the unseen 28 to 1-x.
        x=actual[0]
        assert actual==x*2+str(1-int(x))*2 and bits(raw,(3,6,22,5,24))==x*3+str(1-int(x))*2
        failures[actual]={"old_interface_word":w["interface_word"],"actual_complete_state":hex(raw)}
    assert set(failures)=={"0011","1100"} and len(inp["reachable_words"])==30
    snapshots={}
    for dropped in Q:
        keep=tuple(v for v in Q if v!=dropped)
        def shrink(w):
            return "".join(w[Q.index(v)] for v in keep)
        hits=sorted({shrink(w) for w in failures}&{shrink(w) for w in F})
        snapshots[str(dropped)]={"retained_old_names":keep,"in_scope_holders":HOLDERS,
                                "forbidden_words_on_the_retained_names":[shrink(w) for w in F],
                                "overlap_with_intact_states_lost_in_the_inherited_private_ON":hits,
                                "all_attached_intact_pre_snapshots_extend":not hits}
    assert [d for d,v in snapshots.items() if not v["all_attached_intact_pre_snapshots_extend"]]==["28"]
    cut_examples={}
    for x in (0,1):
        t=1-x
        # Restoring a genuinely excluded word with one law omitted requires
        # a violation of that law; the other laws and the candidate remain.
        omit24_5=x
        assert len({omit24_5,t,t})==2 and len({omit24_5,x,x})==1
        omit13_5=t
        assert len({omit13_5,t,t})==1 and len({omit13_5,x,x})==2
        cut_examples[F[x]]={"real_omit24":{"five":x,"24":t,"signed_private_q":t,
                          "private_join23_accepts_either_q":all(len({x,t,q})>1 for q in (0,1)),
                          "raw_law24_would_be_all_equal":True},
                    "real_omit13":{"five":t,"24":t,"signed_private_q":t,
                          "raw_law24_is_mixed":True,"final_private_join23_would_be_all_equal":True}}
    return {"archived_case_sha256":CASE_SHA,"old_quartet_order":Q,"old_missing":F,
            "only_nonextendible_intact_snapshot_sectors":failures,
            "three_retained_old_names_universal_requirement":snapshots,
            "separate_paid_switches":cut_examples,
            "forced_flip":"The three retained old values of a new lost word agree with at most one old "
             "forbidden word F. Where they agree, every surviving intact pre-25 realization of that word has "
             "dropped old name j opposite F[j]; every actual restoration attributable solely to the old "
             "quartet has j=F[j]. A restoration with the pre-25 sign is a bypass.",
            "interpretation":"Rejecting an exact omitted-24 post-state by restoring real 24 follows from its "
             "literal violation of that law. The projected later loss, paid pre-state extension, both proper "
             "erasure tests and absence of any restoration outside the old forbidden sectors carry the evidence."}


if __name__=="__main__":
    out=HERE/"prior.json"
    payload=json.dumps(prior(),indent=2)+"\n"
    if out.exists() and out.read_text()!=payload: raise ValueError("Antecedent certificate changed")
    if not out.exists(): out.write_text(payload)
    print(out.relative_to(ROOT),sha256(out.read_bytes()).hexdigest())
