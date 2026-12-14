"""Keep h, skip exactly its users, and compare on the same named pairs."""
from collections import Counter
import argparse
import json
from itertools import islice
from pathlib import Path
from time import perf_counter
from replay import Overlaps, ReplayPart, Tape
from law import State

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "results"


class KeepBirth(Overlaps):
    def __init__(self, prime):
        self.state = State.from_parts(prime.move.parts)
        self.replay = {part: ReplayPart() for part in self.state.parts}
        self.factual = {}
        self.whole = self.direct = self.names = 0
        for label, part in enumerate(prime.move.parts):
            self.add(part, part.name_mask & ~prime.fresh_mask, label)
        assert self.direct == self.whole == 0


def compare(tape, prime, original):
    alt = KeepBirth(prime)
    omitted = prime.fresh_mask
    summary = Counter()
    trace = {}
    for label,birth in islice(tape.family(prime), original["fam"]):
        skipped = bool(omitted & ((1<<birth.x)|(1<<birth.y)))
        if skipped:
            omitted |= birth.fresh_mask
        less = alt.advance(birth,label,not skipped)
        full = original["transfers"].get(str(birth.number),0)
        assert 0 <= less <= full and alt.direct == 0
        if full:
            summary["transfer_events"] += 1
            summary["also_with_h_kept"] += bool(less)
            summary["only_if_h_withheld"] += not bool(less)
            summary["h_adds_some_pairs"] += full>less
            summary["all_pairs"] += full
            summary["users_only_pairs"] += less
            trace[birth.number] = [full,less]
    return summary,trace


def read(path):
    return json.loads(path.read_text())


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seeds",type=int,nargs="+")
    parser.add_argument("--limit",type=int)
    parser.add_argument("--output")
    args=parser.parse_args()
    totals={"loss":Counter(),"control":Counter()}
    out={}
    started=perf_counter()
    for seed in args.seeds:
        if seed:
            tape = Tape(read(DATA/f"tapes/tape_name_{seed}.json")["rows"])
            saved=read(HERE/f"replay_name_{seed}.json")["results"]
        else:
            saved=read(HERE/"replay_recorded.json")["results"]
            tape=Tape(list(read(HERE.parents[1]/"CARRY-CAUSES-20261213-001/replay/recharge.json")["actual_rows"].values()))
        day={}
        for arm,records in saved.items():
            count=Counter()
            traces={}
            for r in records[:args.limit]:
                v,t=compare(tape,tape.events[r["k"]-1],r)
                count.update(v)
                count["births"]+=1
                if not seed or (r["at"].get("240",{}).get("all_sides_acted") and r["final"]["kdir"]):
                    traces[r["k"]]=t
            if seed:
                totals[arm].update(count)
            day[arm]=dict(counts=count,traces=traces)
        out[seed]=day
    data=dict(totals=totals,per_seed=out,seconds=perf_counter()-started)
    if args.output:
        (HERE/args.output).write_text(json.dumps(data,indent=2)+"\n")
    print(json.dumps(dict(totals=totals,seconds=data["seconds"])))

if __name__=="__main__":
    main()
