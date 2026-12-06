"""Check the closed 54-to-58 event, then restore the unchanged reader at 60."""
from argparse import ArgumentParser
from contextlib import ExitStack
import gzip
import json
from pathlib import Path
import resource
import sys
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
P = "GROWN-RECURSION-20261205-001"
FAMILY = ROOT/"experiments"/(P+"T")/(P+"T-E001_continue")
sys.path.insert(0,str(FAMILY))
import observer
import physical


def score():
    t=perf_counter()
    source=observer.load("t_scientific_source_pilot",ROOT/observer.SOURCE).origin()
    ref=observer.previous()
    stage=ref.read.laws_of(source["stage"])
    base=ref.read.laws_of(source["base"])
    lower=len(base)
    initial=observer.Observer(source)
    need=ref.require
    old=observer.OLDER
    incoming=(28,45,32,35)
    slots=[old,old,incoming,incoming]
    stages=[stage[:lower+53],stage[:lower+54],stage[:-1],stage]
    with ExitStack() as stack:
        masks=[ref.sat.whole_mask(ref.sat.solver(stack,s),a) for s,a in zip(stages,slots)]
    need(masks==[65535,65535^(1<<4)^(1<<11),65535,65535^(1<<0)^(1<<15)],"Historical source marks changed")
    roles={"omit_D":{"axes":old,"holder":None},"omit_J":{"axes":old,"holder":None},
           "omit_54":{"axes":old,"holder":28}}
    align={w:{r:w for r in roles} for w in ("0100","1011")}
    raw={r:ref.without(stage,source["cuts"][r]) for r in roles}
    signed=ref.read_signed(stage[:-1],stage,raw,roles,align,("0100","1011"),incoming,("0000","1111"),1)
    width=ref.engine.source.width(stage)
    raw_cohorts={}
    mapped={}
    for w in ("0000","1111"):
        old_sign=align[signed[w]["source_word"]]["omit_54"]
        need(all(signed[w]["checks"].values()),"Source case failed its signed controls")
        raw_cohorts[w]={}
        mapped[w]={}
        for role,arm in initial.arms.items():
            cut=ref.without(stage,source["cuts"][role])
            restored=ref.engine.original_models(cut,incoming,w,width)
            if role in ("omit_54","fresh_null_54","omit_D","omit_J"):
                need(len(restored)=={"omit_54":96,"fresh_null_54":96,"omit_D":25,"omit_J":240}[role],
                     "The closed source's signed original cohort changed")
                need(all(ref.read.bits(value,old)==old_sign for value in restored.values()),
                     "A restoring comparison bypassed its assigned older sign")
            if role in ("omit_58","fresh_null_58"):
                need(len(restored)==609,"Withdrawing the last actual write did not give its full pre cohort")
            if role in ("physical","fresh_true_54","fresh_true_58"):
                need(not restored,"An intact source still admits the excluded word")
            raw_cohorts[w][role]={hex(u):hex(value) for u,value in restored.items()}
            fitted={}
            for u,value in restored.items():
                paid=arm.lift(value)
                need(ref.third.transfer.deep.law_holds(paid,arm.stage),"A complete raw witness failed its paid lift")
                fitted[hex(u)]=hex(paid)
            mapped[w][role]=fitted
    before_54=ref.engine.original_models(stages[0],old,"0100",ref.engine.source.width(stages[1]))
    with ExitStack() as stack:
        slv=ref.sat.solver(stack,stages[1])
        mates={u:ref.sat.model(slv) for u in before_54 if slv.solve(assumptions=ref.sat.original_pins(u)+ref.sat.pins(old,"1100"))}
    need(len(before_54)==len(mates)==96,"Historical b54 original sibling changed")
    t1=perf_counter()
    fixed=physical.fixed()
    reader=observer.build_observer(fixed)
    known=reader.receipts()
    need(known["end"]==60 and known["actual_postmark_holder_uses"]==0 and
         not known["first_paid_failure"] and not known["first_lost_slot"],"The two closed writes changed the source disposition")
    return {"source_ms":(t1-t)*1000,"closed_59_60_ms":(perf_counter()-t1)*1000,
            "complete_source":{"axes_54":old,"axes_58_in_source_slot_order":incoming,"masks":masks,
                               "raw_one_model_per_original":raw_cohorts,"paid_lifts":mapped,"signed_58":signed,
                               "54_sign_0100_pre_and_opposite_28":{hex(u):[hex(v),hex(mates[u])] for u,v in before_54.items()},
                               "54_other_sign":"global complementation of all old values including the original input and counterpart"},
            "no_new_draws":True,"known_fixed_59_60":known,"maxrss_KiB":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}


if __name__=="__main__":
    parser=ArgumentParser()
    parser.add_argument("--output",required=True,type=Path)
    args=parser.parse_args()
    resource.setrlimit(resource.RLIMIT_AS,(3*1024**3,3*1024**3))
    result=score()
    args.output.write_bytes(gzip.compress(json.dumps(result,sort_keys=True,separators=(",",":")).encode()+b"\n",mtime=0))
    print(json.dumps({k:result[k] for k in ("source_ms","closed_59_60_ms","maxrss_KiB","no_new_draws")}))
