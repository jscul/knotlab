"""Repeat outcome-blind control matching using the independently completed histories."""
from collections import Counter
from compare import read, match, HERE, DATA, tally
from replay import Tape
import json


def main():
    cohort = []
    samples = {}
    counts = Counter()
    for seed in range(101,111):
        file = read(HERE/f"replay_name_{seed}.json")
        tape = Tape(read(DATA/f"tapes/tape_name_{seed}.json")["rows"])
        sample = []
        for arm, name in (("loss","task3_name"),("control","control")):
            src = read(DATA/f"{name}_{seed}_1500.json")
            baseline = src["rows"] if arm=="loss" else src
            complete = {v["k"]:v for v in file["results"][arm]}
            for r in baseline:
                k = r["k"]
                event = tape.events[k-1]
                v = complete.get(k)
                a = dict(seed=seed,k=k,loss=(arm=="loss"),follow=bool(v),closed=r["lit_end"]<1500,
                         li=len(r["lit"]) if arm=="loss" else r["lit"],
                         tr=len(v["transfers"]) if v else None, line=event.lineage,
                         size=r["size"],split=len(event.move.parts)>1)
                assert a["size"]==len(event.move.old.names)
                if a["split"] and not a["loss"]:
                    counts["sampled_controls_separating_only_fresh"]+=1
                    if a["closed"]: counts["literal_closed_controls_separating_only_fresh"]+=1
                sample.append(a)
        samples[seed] = {arm:[tally([r for r in sample if r["loss"]==flag and r["follow"]],"tr"),
                              tally([r for r in sample if r["loss"]==flag and r["closed"]],"li")]
                         for arm,flag in [("loss",True),("control",False)]}
        cohort.extend(sample)
    brackets = {}
    for lo,hi in [(0,100),(100,400),(400,1000000)]:
        brackets[lo]={arm:tally([v for v in cohort if v["loss"]==flag and v["follow"] and lo<=v["size"]<hi],"tr")
                      for arm,flag in [("loss",True),("control",False)]}
    out = dict(per_seed=samples,by_size=brackets,control_definition=counts,
               matched={f:{mode:match(cohort,f,exact=mode=="exact",same_line=True,no_split=True)
                        for mode in ("exact","close")} for f in ("tr","li")})
    (HERE/"matched_full.json").write_text(json.dumps(out,indent=2)+"\n")

if __name__=="__main__":
    main()
