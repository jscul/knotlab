"""Recount saved data, check literal clocks from names, and pair control births."""
from pathlib import Path
from collections import Counter, defaultdict
import json

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "results"


def read(path):
    return json.loads(path.read_text())


def tally(rows, field):
    return [sum(r[field] for r in rows), len(rows)]


def depth(records, field):
    longest = {}
    for r in reversed(records):
        longest[r["k"]] = 1 + max((longest[int(d) + 1] for d in r[field]), default=0)
    return max(longest.values(), default=0)


def match(rows, field, exact=False, same_line=False, no_split=False):
    """Same tape, at most 25 births apart. Exact size, or within max(4, 5%).
    Greedy one-to-one matching minimizes relative size gap, then birth gap.
    No outcome is used to choose a pair.
    """
    groups = defaultdict(list)
    for r in rows:
        if r["follow" if field == "tr" else "closed"]:
            groups[r["seed"]].append(r)
    pairs = []
    for group in groups.values():
        losses = [r for r in group if r["loss"]]
        controls = [r for r in group if not r["loss"] and (not no_split or not r["split"])]
        candidates = []
        for a in losses:
            for b in controls:
                gap = abs(a["k"] - b["k"])
                if gap > 25 or (same_line and a["line"] != b["line"]):
                    continue
                small = min(a["size"], b["size"])
                change = abs(a["size"] - b["size"])
                if change <= (0 if exact else max(4, 0.05 * small)):
                    candidates.append((change / small, gap, a["k"], b["k"], a, b))
        used = set()
        for *_, a, b in sorted(candidates, key=lambda c: c[:4]):
            if a["k"] not in used and b["k"] not in used:
                used.update((a["k"], b["k"]))
                pairs.append((a,b))
    diffs = Counter()
    for a,b in pairs:
        diffs[a["seed"]] += b[field] - a[field]
    return dict(n=len(pairs), losses=sum(a[field] for a,b in pairs),
                controls=sum(b[field] for a,b in pairs), by_seed=dict(sorted(diffs.items())))


def audit(weight, seeds):
    rows, summary, clock_diffs = [], {}, []
    scores = defaultdict(Counter)
    for seed in seeds:
        records = read(DATA / f"task3_{weight}_{seed}_1500.json")["rows"]
        tape = read(DATA / f"tapes/tape_{weight}_{seed}.json")["rows"]
        n = len(tape)
        spent = {x:i for i,ev in enumerate(tape) for x in ev[:2]}
        losses = {r["k"] for r in records}
        groups = [(True, records)]
        if weight == "name":
            control = read(DATA / f"control_{seed}_1500.json")
            assert [r["k"] for r in control] == [k for k in range(1,n+1) if k not in losses][::4]
            groups.append((False,control))
        for flag, group in groups:
            for r in group:
                k = r["k"]
                stop = min(spent.get(x,n) for x in tape[k-1][2:])
                if stop != r["lit_end"]:
                    clock_diffs.append([seed,k,stop,r["lit_end"]])
                a = dict(seed=seed,k=k,size=r["size"],loss=flag,follow=r["fam"]==240,
                         closed=0<=r["lit_end"]<n,tr=len(r["transfers"]) if flag else r["transfers"],
                         li=len(r["lit"]) if flag else r["lit"])
                rows.append(a)
                if flag:
                    a.update(sw=len(r["sw"]),swclosed=abs(r["sw_end"])<n)
                    if r["undetermined_from"] is not None:
                        scores["size_stops"][seed]+=1
                    if a["follow"]:
                        for cut in (60,120,240):
                            v=r["at"][str(cut)]
                            c=scores[str(cut)]
                            c["n"]+=1
                            c["direct"]+=bool(v["kdir"])
                            c["whole"]+=bool(v["K"])
                            c["acted"]+=v["all_sides_acted"]
                            c["acted_kept"]+=v["all_sides_acted"] and bool(v["kdir"])
                        scores["terminals"][str(r["how"])]+=1
                        if r["at"]["240"]["kdir"] and r["at"]["240"]["all_sides_acted"]:
                            scores["exceptions"][f"{seed}/{k}"]=[r["at"][str(c)]["kdir"] for c in (60,120,240)]+[a["tr"]]
        day=[r for r in rows if r["seed"]==seed]
        summary[seed]=dict(depths={f:depth(records,f) for f in ("transfers","lit","sw")},
                          by_arm=[[tally([r for r in day if r["loss"]==flag and r["follow"]],"tr"),
                                   tally([r for r in day if r["loss"]==flag and r["closed"]],"li")]
                                  for flag in (True,False)])
    by_size={}
    for lo,hi in [(0,100),(100,400),(400,10**6),(0,10**6)]:
        bucket={}
        for flag,label in [(True,"loss"),(False,"control")]:
            arm=[r for r in rows if lo<=r["size"]<hi and r["loss"]==flag]
            bucket[label]=dict(transfer=tally([r for r in arm if r["follow"]],"tr"),
                               literal=tally([r for r in arm if r["closed"]],"li"))
            if flag:
                bucket[label]["switched"]=tally([r for r in arm if r["swclosed"]],"sw")
        by_size[str((lo,hi))]=bucket
    results=dict(per_seed=summary,scores=dict(scores),by_size=by_size,clock_differences=clock_diffs)
    if weight=="name":
        results["matched"]={f:{mode:match(rows,f,exact=mode=="exact") for mode in ("exact","close")}
                           for f in ("tr","li")}
    return rows,results


if __name__=="__main__":
    output={}
    for weight,seeds in (("name",range(101,111)),("pair",[201,202])):
        _,output[weight]=audit(weight,seeds)
    (HERE/"comparison.json").write_text(json.dumps(output,indent=2)+"\n")
