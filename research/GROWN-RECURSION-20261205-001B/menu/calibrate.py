"""Calibrate the pre-offer interface on three closed snapshots and compare the actual next offer only afterwards."""
from argparse import ArgumentParser
import gzip
from hashlib import sha256
from importlib.util import module_from_spec,spec_from_file_location
import json
from pathlib import Path
from subprocess import check_output
from time import perf_counter


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
TICKET=HERE.parent.name
SEAL="3a2e1cbab25a078bbb4dba20ecf5b9d5881c5b4e"
FIRST="FREE-READING-FROM-58-20261205-001"
SECOND="FREE-READING-AFTER-65-20261205-001"


def module(path):
    sp=spec_from_file_location("calibration_"+path.stem,path)
    m=module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


def archive(path):
    raw=check_output(["git","show",f"{SEAL}:{path}"],cwd=ROOT)
    return json.loads(gzip.decompress(raw) if str(path).endswith(".gz") else raw)


class PaidArm:
    def __init__(self,layout):
        self.stage=tuple(map(tuple,layout["roster"]))
        self.offsets=tuple(map(tuple,layout["shifts"]))
        self.private_bits=tuple(map(tuple,layout["private_bits"]))
        self.first_failure=None

    def names(self,names):
        return tuple(n+sum(k for boundary,k in self.offsets if n>=boundary) for n in names)


def snapshot(study,group,age,menu):
    setup=module(ROOT/"research"/SECOND/"mechanism"/"source.py")
    a,at65,_,_,_=setup.fixed()
    mark=58 if study==FIRST else 65
    stage=at65[:34+mark]
    folder=Path("artifacts")/study/(study+"-E001_free")/"streams"/f"stream-{group}"
    actual=archive(folder/"physical.json")
    log=archive(folder/"readings.json.gz")
    fork=archive(Path("research")/study/"reader/fork.json")
    arms={k:PaidArm(v) for k,v in fork["paid"].items()}
    menu.need(menu.stamp(stage)==fork["fork_stage_sha256"]==log["fork_stage_sha256"],"Calibration origin differs")
    born={}
    for idx in range(age-mark):
        law=tuple(actual["births"][idx])
        event=actual["accepted_events"][idx]
        paid=log["retained_steps"][idx]
        width=1+max(max(k) for k in stage)
        if max(law)==width:
            born[width]=event["birth"]
        for role,arm in arms.items():
            step=paid["arms"][role]
            if arm.first_failure is not None:
                continue
            if not step["passes"]:
                arm.first_failure=step
                continue
            k=arm.names(law)
            menu.need(tuple(step["mapped_knot"])==k and step["before_sha256"]==menu.stamp(arm.stage) and step["drawn_used"],
                      "A retained paid mapping changed")
            arm.stage+=(k,)
            menu.need(menu.stamp(arm.stage)==step["gate"]["ordered_stage_sha256"],"The declared paid prefix differs")
        stage+=(law,)
        menu.need(menu.stamp(stage)==event["stage_sha256"],"Wrong real law order")
    cfg=menu.first() if study==FIRST else menu.second((46,4,44,25),("0001","1110"),46,latest="omit_65",true="fresh_true_65",neutral="fresh_null_65")
    return stage,born,fork["cuts"],arms,cfg


def manifest(stage,age,group,study,result):
    known={(FIRST,3,64):((3,44,46),(3,46)),(SECOND,7,98):((25,46,58),(25,58))}
    # Only now read the next actual row for comparison; this call is outside menu.build.
    path=Path("artifacts")/study/(study+"-E001_free")/"streams"/f"stream-{group}"/"physical.json"
    data=archive(path)
    next_offer=data["accepted_events"][age-data["birth_offset"]]
    actual=(tuple(next_offer["knot"]),tuple(next_offer["held_pair"]))
    positive={(tuple(row["knot"]),tuple(row["payer"])) for row in result["qualified"]}
    if (study,group,age) in known:
        assert positive=={known[study,group,age]}
        assert actual not in positive
    return {"study":study,"history":group,"age":age,"stage_sha256":result["pre_stage_sha256"],
            "complete_menu_sha256":None,"afterwards_observed_next":{"law":actual[0],"payer":actual[1],"member":actual in positive},
            "receipt":result}


def run():
    menu=module(next((ROOT/"experiments"/TICKET).glob("*/menu.py")))
    records=[]
    times={}
    cases=((FIRST,3,64),(SECOND,7,98),(SECOND,1,70),(FIRST,0,70))
    for study,group,age in cases:
        args=snapshot(study,group,age,menu)
        book=menu.gate_book()
        start=perf_counter()
        r=menu.build(*args,book=book)
        elapsed=perf_counter()-start
        summary=manifest(args[0],age,group,study,r)
        summary["complete_menu_sha256"]=menu.stamp(r)
        records.append(summary)
        times[f"{study}/{group}/{age}"]={"seconds_including_cold_gate_checks":elapsed,"distinct_whole_stage_checks":len(book.proofs)}
        print(group,age,len(r["structural_candidates"]),len(r["pure_signed"]),len(r["qualified"]),r["exact_raw_mass"],
              r.get("permanent_zero"),round(elapsed,3),len(book.proofs),flush=True)
    for dropped,holder,words in ((0,46,("0001","1110")),(1,48,("0110","1001")),(3,45,("0111","1000"))):
        axes=tuple(holder if i==dropped else name for i,name in enumerate(menu.R))
        cfg=menu.second(axes,words,holder)
        assert set(cfg["slots"])=={i for i,n in enumerate(axes) if n<27}
        assert all(sign in menu.R_BAD for sign in (x["bare_K"] for x in cfg["aligned"].values()))
    return {"input_revision":SEAL,"producer_sha256":sha256(Path(menu.__file__).read_bytes()).hexdigest(),"cases":records},times


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true")
    opt=p.parse_args()
    out,times=run()
    path=HERE/"calibration.json"
    if path.exists():
        prior=json.loads(path.read_bytes())
        assert json.dumps(prior["evidence"],sort_keys=True)==json.dumps(out,sort_keys=True)
    elif opt.write:
        with path.open("x") as f:
            json.dump({"evidence":out,"timing":times},f,separators=(",",":"),sort_keys=True)
            f.write("\n")
    print("Four closed snapshots and all source-slot normalizations checked")
