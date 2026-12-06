"""Replay sealed observations only. Run --help for the pilot and released cohort."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from subprocess import check_output
from time import perf_counter
import gzip
import json
import resource

from census import board, check_source, need, representatives, scan, stage_mask, stamp, terminal_candidates
from controls import check


ROOT = Path(__file__).resolve().parents[3]
PREFIX = "GROWN-RECURSION-20261205-001"
Q = Path("artifacts")/(PREFIX+"Q")/(PREFIX+"Q-E001_weighting")
N = Path("artifacts")/(PREFIX+"N")/(PREFIX+"N-E001_strict")
O = Path("research")/(PREFIX+"O")/"finite/source66.json.gz"
R = PREFIX+"R"
N_SEAL = "082fc389957cb29b4af4b7fa85d75ac2114a7135"
O_SEAL = "2866783e754a9d3479d8fdef21d1304b3ed261f1"


class Archive:
    def __init__(self, seal):
        self.seal = check_output(["git","rev-parse","--verify",seal+"^{commit}"],cwd=ROOT,text=True).strip()
        self.refs = {}

    def get(self, path):
        path = str(path)
        raw = check_output(["git","show",self.seal+":"+path],cwd=ROOT)
        self.refs[path] = sha256(raw).hexdigest()
        return json.loads(gzip.decompress(raw) if path.endswith(".gz") else raw)


def write(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    raw = json.dumps(value,sort_keys=True,separators=(",",":")).encode()+b"\n"
    if path.suffix==".gz":
        raw = gzip.compress(raw,mtime=0)
    path.write_bytes(raw)
    return str(path)


def o_fixture():
    archive = Archive(O_SEAL)
    value = archive.get(O)
    s = value["source"]
    stage = s["stage"][:-4]
    roles = {"physical":"physical","intact":"intact","omit_M":"omit_M","omit_D":"omit_D","omit_J":"omit_J",
             "bare_R":"omit_second","fresh_null":"fresh_null_second","fresh_true":"fresh_true_second"}
    layouts = {r:{**s["layouts"][k],"roster":s["layouts"][k]["roster"][:-4]} for r,k in roles.items()}
    cfg = dict(s["old_configuration"])
    cfg.update(R=s["routes"]["omit_second"]["axes"],g=s["routes"]["omit_second"]["holder"],
               R_words=["0000","1111"],alignment={w:{"R":v["omit_second"],"Q":v["omit_D"]} for w,v in s["alignment"].items()})
    source = {"birth":62,"base":s["base"],"stage":stage,"configuration":cfg,"cuts":{r:s["cuts"][k] for r,k in roles.items()},
              "paid":layouts,"primary_paid":list(roles),"source_stage_sha256":stamp(stage)}
    certificates = {e["birth"]:e["specified_payer"] for e in value["certificate"]["b65_b66"]}
    events = []
    for i,k in enumerate(s["stage"][-4:],63):
        pairs = [p for p in combinations(k,2) if any(set(p)<=set(law) for law in stage)]
        if i<65:
            need(len(pairs)==1,"Archived earliest introduction/close does not have a unique physical payer")
            pair = pairs[0]
        else:
            pair = certificates[i]
        stage = stage+[k]
        events.append({"birth":i,"knot":k,"held_pair":pair,"third":next(iter(set(k)-set(pair))),"stage_sha256":stamp(stage)})
    case = scan(source,events,complete=check)
    winning = [r for r in case["rows"] if r["birth"]==66 and tuple(r["axes"])==(44,45,46,48)]
    need(len(winning)==1 and winning[0]["joint_literal"] and winning[0]["full"]["passes"], "Historic positive did not pass")
    w = winning[0]
    return {"source":"archived prescribed stages 62 to 66, with the role at 62 kept in the receiving four",
            "seal":archive.seal,"file_sha256":archive.refs,"row":{k:v for k,v in w.items() if k!="full"},
            "full_passes":True,"passing_holders":[h["holder"] for h in w["full"]["holders"] if h["passes"]],
            "full_sha256":stamp(w["full"]),"paid_steps":len(w["full"]["paid_chronology"]),
            "tested_paid_roles":sorted(w["full"]["source_gate_initial"]),"stage_counts":case["counts"]}


def pilot():
    t=perf_counter()
    hist=Archive(N_SEAL)
    ref=hist.get(N/"binding.json")["source"]["sealed_L_source"]
    source_archive=Archive(ref["seal"])
    source=source_archive.get(ref["path"])["origin"]
    need(source_archive.refs[ref["path"]]==ref["sha256"],"N bound source mismatch")
    rows=[]
    for rep in range(1,8):
        t0=perf_counter()
        tape=hist.get(N/"suffixes"/f"rep-{rep}"/"physical.json.gz")
        data=scan(source,tape["absolute_accepted_events"])
        rows.append({"rep":rep,"start":data["source_birth"],"end":data["terminal_birth"],"stages":len(data["stages"]),
                     "seconds":perf_counter()-t0,"counts":data["counts"],"terminal_filter":data["terminal_candidate_filter"],
                     "transient":len(data["transient"]),"fourteen_appearances":sum(s["fourteen"] for s in data["stages"]),
                     "all_names_stage_exposures":sum(s["quartets"] for s in data["stages"]),
                     "event_identities":[[r["birth"],r["kind"],r["axes"],r["words"],r["all_writers_grown"]] for r in data["rows"]]})
    need(sum(len(r["event_identities"]) for r in rows)==54 and sum(r["counts"].get("D_literal",0) for r in rows)==0
         and sum(r["counts"].get("all_writers_grown",0) for r in rows)==7,"N main disposition differs from the historical census")
    small=[x for x in hist.get(N/"suffixes"/"rep-7"/"physical.json.gz")["absolute_accepted_events"] if x["birth"]<=54]
    checked=scan(source,small,direct_check=True)
    # A separate seven-law synthetic fixture makes the transient regression nonvacuous.
    axes=(27,28,29,30)
    toy=[(0,1,2),(0,1,3),(0,1,4),(2,3,4),(0,27,28),(1,29,30)]
    end=toy+[(27,28,29)]
    candidates,_=terminal_candidates(end)
    with board(toy) as pre,board(end) as post:
        m=stage_mask(pre,axes,255,candidates[axes])
        need(m==representatives(axes,pre) and m.bit_count()==7 and
             candidates[axes]==representatives(axes,post) and candidates[axes].bit_count()<7,
             "Terminal filter lost a transient fourteen-word reading")
    t1=perf_counter()
    positive=o_fixture()
    return {"data":"sealed pilot only","N_seal":hist.seal,"N_files":hist.refs,"N_source_sha256":ref["sha256"],
            "N":rows,"direct_all_tuples_all_words_crosscheck":checked["stages"],
            "synthetic_transient":{"axes":axes,"stage":toy,"added":end[-1],"old_halfmask":m,"new_halfmask":candidates[axes]},
            "N_seconds_including_direct":t1-t,
            "O_positive":positive,"O_seconds":perf_counter()-t1,"maxrss_KiB":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}


def run(seal, output):
    archive=Archive(seal)
    frozen=archive.get(Q/"summary.json")
    groups=sorted((entry for paired in frozen["groups"] for entry in paired.values()),
                  key=lambda entry:(entry["group"],("uniform","newest_pair").index(entry["arm"])))
    need([(s["group"],s["arm"]) for s in groups]==[(g,a) for g in range(8) for a in ("uniform","newest_pair")],
         "The released weighting cohort is incomplete")
    results=[]; totals=Counter(); ordered=[]
    for recorded in groups:
        group,arm=recorded["group"],recorded["arm"]
        path=Q/"streams"/f"group-{group}"/arm
        stop=archive.get(path/"stop.json")
        need(stop==recorded,"One stop differs from the released cohort")
        if not stop["marks"]["R"]:
            results.append({"group":group,"arm":arm,"higher_mark":False,"postmark_stages":0})
            continue
        start=perf_counter()
        origin=archive.get(path/"receiving-source.json.gz")
        initial=archive.get(path/"R.json")
        base=check_source(origin)
        age=origin["birth"]
        accepted=stop["accepted_births"]-age
        need(tuple(map(tuple,initial["births"]))==base[len(origin["base"]):] and initial["terminal_birth"]==age
             and initial["stage_sha256"]==stamp(base),"R's physical roster changed")
        if accepted:
            tape=archive.get(path/"use.json")
            need(tape["births"][:age]==initial["births"] and tape["accepted_events"][:age]==initial["accepted_events"]
                 and len(tape["accepted_events"])==tape["terminal_birth"]==stop["accepted_births"],
                 "The actual receiving phase does not extend the bound source")
            events=tape["accepted_events"][age:]
            need([e["knot"] for e in events]==tape["births"][age:],"Actual receipt has different knots")
        else:
            events=[]
        data=scan(origin,events,complete=check)
        need(data["stages"][-1]["stage_sha256"]==stop["stage_sha256"], "Wrong stopped receiving roster")
        data["past_payment"]=stop["historical_payers"]
        for row in data["rows"]:
            if row["kind"]=="existing_16_to_14":
                ordered.append({"birth":row["birth"],"group":group,"arm":arm,"axes":row["axes"],"words":row["words"],
                                "D":row["D"]["both_return"],"R":row["R"]["both_return"],
                                "R_exclusive":bool(row["R"]["exclusive_positive_orientations"]),
                                "joint":row["joint_literal"],"complete":row.get("full",{}).get("passes",False)})
        filename=f"group-{group}-{arm}.json.gz"
        write(Path(output)/filename,data)
        totals.update(data["counts"])
        results.append({"group":group,"arm":arm,"higher_mark":True,"postmark_stages":accepted,
                        "source_birth":age,"end":data["terminal_birth"],"counts":data["counts"],"transient":len(data["transient"]),
                        "elapsed_seconds":perf_counter()-start,"receipt":filename,"receipt_sha256":sha256((Path(output)/filename).read_bytes()).hexdigest()})
    ordered.sort(key=lambda row:(row["birth"],row["group"],("uniform","newest_pair").index(row["arm"]),row["axes"]))
    return {"Q_seal":archive.seal,"verified_source_files":archive.refs,"physical_draws_added":0,"ordered_physical_formations":ordered,
            "counts":dict(totals),"groups":results,"maxrss_KiB":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}


if __name__=="__main__":
    parser=ArgumentParser()
    parser.add_argument("phase",choices=("pilot","cohort"))
    parser.add_argument("--data-seal")
    parser.add_argument("--output",required=True,type=Path)
    args=parser.parse_args()
    resource.setrlimit(resource.RLIMIT_AS,(3*1024**3,3*1024**3))
    if args.phase=="cohort":
        need(args.data_seal,"A released terminal Q revision is required")
        result=run(args.data_seal,args.output.parent)
    else:
        result=pilot()
    write(args.output,result)
    print(json.dumps({k:result[k] for k in ("counts","N_seconds_including_direct","O_seconds","maxrss_KiB") if k in result},sort_keys=True))
