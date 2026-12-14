"""Follow each all-sides-acted survivor beyond its 240th family birth to tape end."""
from replay import Tape,replay
from compare import read,HERE,DATA
import json


def main():
    out={}
    for seed in (103,105,106,110):
        tape=Tape(read(DATA/f"tapes/tape_name_{seed}.json")["rows"])
        rows=read(HERE/f"replay_name_{seed}.json")["results"]["loss"]
        for r in rows:
            if not (r["final"]["all_sides_acted"] and r["final"]["kdir"]):
                continue
            t=replay(tape,tape.events[r["k"]-1],None,trace=True)
            tail=r["last"]
            counts=[(k,v["kdir"]) for k,v in t["by_birth"].items() if k>=tail]
            falls=[(a,b) for a,b in zip(counts,counts[1:]) if b[1]<a[1]]
            out[f"{seed}/{r['k']}"]=dict(family=t["fam"],direct=t["final"]["kdir"],last=t["last"],
                                         emptied=t["emptied_birth"],decreases_after_240=len(falls),
                                         first_decrease=falls[:1])
    (HERE/"follow_seven.json").write_text(json.dumps(out,indent=2)+"\n")

if __name__=="__main__":
    main()
