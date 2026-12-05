"""Produce cohort dispositions from the sealed physical and comparison ledgers."""

import sys
from collections import Counter
from itertools import combinations

import job


def donors():
    selected = []
    for i in job.growth.GROUPS:
        d = job.engine.read(job.path("donors",i))
        if d["outcome"] == "selected":
            job.growth.checked_base(i,d)
        selected.append({k:d[k] for k in ("group","outcome","seed_count","seed","base_sha256")})
    return {"groups":selected,"reference_layers":203,"earlier_group_comparisons":sum(i for i in range(8)),
            "seeds_examined":sum(a["seed_count"] for a in selected)}


def sources():
    groups = []
    for donor in job.engine.read(job.OUT/"donor-summary.json")["groups"]:
        i = donor["group"]
        if donor["outcome"] != "selected":
            groups.append({"group":i,"M":None,"reason":"no donor"})
            continue
        m = job.engine.read(job.path("enrollment",i))
        receipt = job.engine.read(job.path("formation-readings",i,True))
        groups.append({"group":i,"M":m["terminal_birth"] if m["decision"] else None,
                       "decision":m["decision"],"accepted":m["terminal_birth"],"draws":len(m["raw"]),
                       "attempts":dict(Counter(t["status"] for t in receipt["attempts"])),
                       "stage_sha256":m["stage_sha256"]})
    return {"groups":groups}


def repeats():
    groups = []
    for source in job.engine.read(job.OUT/"enrollment-summary.json")["groups"]:
        i,m = source["group"],source["M"]
        if m is None:
            groups.append({"group":i,"M":None,"K":None,"reason":"no source"})
            continue
        reading = job.engine.read(job.path("source-control",i,True))["source"]
        data = job.engine.read(job.path("repeat",i))
        ref = job.engine.read(job.path("repeat-control",i,True))["pair"]
        k = data["terminal_birth"] if data["decision"] else None
        panel = {}
        base = tuple(map(tuple,reading["base"]))
        laws = tuple(map(tuple,data["births"]))
        c=len(base)
        j=source["decision"]["founder"]["founder_birth"]
        d=reading["starting_index"]
        stage=base+laws
        Q=tuple(reading["quartet"])
        signs=tuple(reading["old_excluded"])
        choices={"keep_M_K":(),"omit_M":(c+m-1,), "omit_D":(d,), "omit_J":(c+j-1,)}
        if k is not None:
            choices.update(omit_K=(c+k-1,), omit_M_K=(c+m-1,c+k-1))
        for name,indices in choices.items():
            target=tuple(v for pos,v in enumerate(stage) if pos not in indices)
            panel[name]=job.paired.source_signs(target,max(map(max,stage))+1,Q,signs)
        groups.append({"group":i,"M":m,"K":k,"end":len(laws),"source":source["decision"]["source"],
                       "founder":source["decision"]["founder"],"decision":data["decision"],"accepted":len(laws)-m,
                       "draws":len(data["raw"])-len(job.engine.read(job.path("enrollment",i))["raw"]),
                       "source_signs_at_end":panel,
                       "first_failure":{arm:dict(birth=v["birth"],status=v["status"]) for arm,v in ref["first_failure"].items()},
                       "stage_sha256":data["stage_sha256"]})
    return {"groups":groups}


def distinct(rows):
    return {"readings":len(rows),"births":len({(v["group"],v["birth"]) for v in rows}),"histories":sorted({v["group"] for v in rows})}


def outcomes():
    ms = job.engine.read(job.OUT/"enrollment-summary.json")["groups"]
    ks = job.engine.read(job.OUT/"repeat-summary.json")["groups"]
    opened=[]
    cells=[]
    decision=None
    for row in ks:
        i=row["group"]
        if row["K"] is None or decision is not None:
            job.engine.require(not job.path("later",i).exists(),"Unexpected later use opening")
            continue
        s=job.engine.read(job.path("summary",i))
        bundle=job.engine.read(job.path("later-readings",i,True))["pair"]
        cells.extend(dict(x,group=i) for x in s["losses"])
        opened.append({k:v for k,v in s.items() if k not in ("losses","decision")} | {
            "first_failure":{arm:{"birth":v["birth"],"status":v["status"]} for arm,v in bundle["first_failure"].items()},
            "first_double_reclosure":bundle["double_Q_first_closed"]})
        if s["decision"]:
            decision=dict(s["decision"],group=i)
    counts={}
    for name,rows in (("direct",[x for x in cells if x["direct"]]),("indirect",[x for x in cells if not x["direct"]])):
        criteria={"losses":lambda x:True,"shape_and_survival":lambda x:x["exact_16_to_14"] and x["all_survive"],
            "double_Q_alive":lambda x:x["double_Q_both_available"], "single_erasures_ineffective":lambda x:x["singles_absent"],
            "joint_restores":lambda x:"omit_M_K" in x["restoring_cuts"], "joint_exclusive":lambda x:"omit_M_K" in x["exclusive"],
            "both_sources_necessary_to_restore_exclusively":lambda x:x["singles_absent"] and "omit_M_K" in x["exclusive"],
            "complete_logical_cuts":lambda x:x["singles_absent"] and {"omit_M_K","omit_D","omit_J"}<=set(x["exclusive"]),
            "strict_with_surviving_inputs":lambda x:x["raw_passes"], "full_raw":lambda x:x["full_raw"],"primary":lambda x:x["primary"]}
        counts[name]={k:distinct([x for x in rows if yes(x)]) for k,yes in criteria.items()}
        for size in range(1,4):
            for labels in combinations(("omit_M_K","omit_D","omit_J"),size):
                counts[name]["exclusive_"+"+".join(labels)]=distinct([x for x in rows if set(labels)<=set(x["exclusive"])])
    return {"donors":job.engine.read(job.OUT/"donor-summary.json")["groups"],"enrollment":ms,"repeats":ks,
        "opened":opened,"unopened_selected":[x["group"] for x in ks if x["K"] is not None and x["group"] not in {r["group"] for r in opened}],
        "later_births":sum(v["births"] for v in opened),"later_draws":sum(v["draws"] for v in opened),
        "readings":sum(v["coverage"].get("readings",0) for v in opened),
        "direct_readings":sum(v["coverage"].get("direct_readings",0) for v in opened),
        "all_losses":distinct(cells),"counts":counts,"decision":decision}


if __name__ == "__main__":
    actions={"donors":("donor-summary",donors),"enroll":("enrollment-summary",sources),
             "repeat":("repeat-summary",repeats),"later":("result",outcomes)}
    name,action=actions[sys.argv[1]]
    result=action()
    job.write(job.OUT/(name+".json"),result)
    if name=="result":
        print(name,result["later_births"],result["all_losses"],bool(result["decision"]))
    else:
        print(name,[(row["group"],row.get("K",row.get("M",row.get("outcome")))) for row in result["groups"]])
