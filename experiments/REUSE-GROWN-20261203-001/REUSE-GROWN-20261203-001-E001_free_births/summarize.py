"""Recompute signed separations, proposal support, and every literal deletion panel."""
import argparse
import gzip
import hashlib
import json
import shutil
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from determination import verify_certificates
from job import ARTIFACTS, cases, unpack
from starts import starts


def catalogue(knots, n, screen, holders, twins):
    states = [int(s, 16) for s in screen.get("separating_states_hex", ())]
    if not states:
        states = [int(s, 16) for pair in twins for s in pair]
    if not states:
        raise ValueError("no terminal states")
    columns = [0] * n
    full = (1 << len(states)) - 1
    for j, state in enumerate(states):
        if state >> n:
            raise ValueError("unknown variable in terminal state")
        for v in range(n):
            columns[v] |= ((state >> v) & 1) << j
    for x,y,z in knots:
        if (columns[x] & columns[y] & columns[z]) or (columns[x] | columns[y] | columns[z]) != full:
            raise ValueError("terminal state violates a knot")
    def majority(a,b,c):
        return (a & b) | (a & c) | (b & c)
    bottom = [majority(*columns[i:i+3]) for i in range(0,27,3)]
    top = [majority(*bottom[i:i+3]) for i in range(0,9,3)]
    matches = {(v,level,j,sign) for v in range(27,n) for level,values in ((1,bottom),(2,top))
               for j,bits in enumerate(values) for sign in (-1,1)
               if columns[v] == (bits if sign == 1 else full ^ bits)}
    reported = {(h["output"],h["layer"],h["index"],h["sign"]) for h in holders}
    if matches != reported:
        raise ValueError(f"unreplayed signed pairs: {matches ^ reported}")
    return len(states)


def histories_and_deletions(base, births):
    seen = set(range(27))
    knots = set(base)
    pairs = {p for k in knots for p in combinations(sorted(k),2)}
    eligible = []
    counts = [0,0,0,0]
    new_births = 0
    partial = defaultdict(list)
    for j,t in enumerate(births,1):
        ps = list(combinations(t,2))
        if len(set(t))!=3 or t in knots or not pairs.intersection(ps):
            raise ValueError("invalid held-pair birth")
        old_fresh = sum(v >= 27 and v in seen for v in t)
        counts[old_fresh] += 1
        if old_fresh:
            eligible.append(t)
        new_births += any(v not in seen for v in t)
        for x,y in ps:
            if y < 27 and x//3 == y//3:
                v = next(z for z in t if z not in (x,y))
                if v >= 27:
                    partial[v,x//3].append((j,x,y))
        seen.update(t)
        knots.add(t)
        pairs.update(ps)
    # For each accepted using birth independently remove every starting knot.
    # The written upper law still present is an exact local certificate that
    # both equal words are impossible at that birth.
    for lower in base:
        retained = knots - {lower}
        if not all(t in retained for t in eligible):
            raise ValueError("literal deletion removed the upper law")
    near = [dict(output=o,block=b,born_pairs=ps,
                 missing=sorted(set(combinations(range(3*b,3*b+3),2))-{(x,y) for _,x,y in ps}))
            for (o,b),ps in partial.items() if len(ps)>=2]
    return counts,len(seen)-27,new_births,near



def summarize(source, final=False):
    cells=defaultdict(Counter)
    total=Counter()
    stop_file = ARTIFACTS / "verified_witness.json"
    expected = dict(cases()) if not stop_file.exists() else {}
    completed=set()
    status=Counter()
    details={"two_pair_examples":[], "determined_outputs":[], "signed_events":[]}
    opener=gzip.open if source.suffix==".gz" else open
    with opener(source,"rt") as f:
        for line in f:
            d=json.loads(line)
            status[d["status"]]+=1
            if d["status"]!="ok":
                continue
            row=d["result"]; key=row["case"]
            if key in completed or (expected and any(row[k]!=v for k,v in expected[key].items())):
                raise ValueError(f"duplicate or misconfigured case {key}")
            index = int(key.removeprefix("h"))
            if not 0 <= index < 2000 or row["seed"] != 202612030000 + index:
                raise ValueError(f"case outside frozen seed budget: {key}")
            cell = index % 8
            wanted = ("plain" if cell % 2 else "grown", 2 if cell % 4 >= 2 else 1,
                      0.9 if cell >= 4 else 0.6, 600, "pair")
            if tuple(row[k] for k in ("start","cadence","old_probability","horizon","weighting")) != wanted:
                raise ValueError(f"unexpected start, cadence, horizon or weighting: {key}")
            completed.add(key)
            base=BASES[row["start"]]
            births=[tuple(t) for t in unpack(row["births_zlib"],row["births_sha256"])]
            twins=unpack(row["twins_zlib"],row["twins_sha256"])
            det={**row["determination"],"twin_states_hex":twins}
            verify_certificates(base,births,det)
            rd=row["reading"]; g=row["growth"]
            raw,fresh,new_births,near=histories_and_deletions(base,births)
            assert len(births)==row["horizon"]==row["n_births"]==g["accepted_births"]
            assert raw==rd["raw_reuse"]["by_prior_fresh_count"] and fresh==det["examined"]==g["final_names"]-27
            states=catalogue(base+births,27+fresh,rd["screen"],rd["holders"],twins)
            for near_case in near:
                details["two_pair_examples"].append({"case":key,**near_case})
            fixed=det["determined"]
            details["determined_outputs"].extend({"case":key,**x} for x in fixed)
            if rd["holders"] or rd["events"]:
                details["signed_events"].append(dict(case=key,holders=rd["holders"],events=rd["events"]))
            h=rd["partial_holders"]["bottom_pairs_histogram"]
            assert len(near)==h[2]+h[3]
            vals=Counter(histories=1,births=len(births),fresh=fresh,old_third_births=len(births)-new_births,
                         raw_reuses=sum(raw[1:]),all_three_prior_fresh=raw[3],
                         raw_deletion_entries=sum(raw[1:])*len(base),raw_deletions_freeing=0,
                         signed_tests=rd["screen"]["signed_pairs"],terminal_states_replayed=states,
                         twin_pairs=len(twins),varying_fresh=fresh-len(fixed),determined=len(fixed),
                         histories_with_determined=int(bool(fixed)),
                         determined_used=sum(bool(x["later_uses"]) for x in fixed),
                         uses_of_determined=len({j for x in fixed for j in x["later_uses"]}),
                         lower_dependent_determined=sum(bool(x["uses_with_lower_dependent_determination"]) for x in fixed),
                         lower_dependent_uses=len({j for x in fixed for j in x["uses_with_lower_dependent_determination"]}),
                         catalogue_holders=len(rd["holders"]),catalogue_events=len(rd["events"]),
                         catalogue_positive=int(rd["positive"]),offers=g["raw_offers"],rejected_batches=g["rejected_batches"],
                         failed_intermediate=len(g["failed_intermediate_prefixes"]),
                         histories_with_failed_intermediate=int(bool(g["failed_intermediate_prefixes"])),
                         one_pair=h[1],two_pairs=h[2],three_pairs=h[3],histories_two_or_more=int(bool(near)))
            total.update(vals)
            cells[f'{row["start"]}/every-{row["cadence"]}/old-{row["old_probability"]}'].update(vals)
    if final and expected and completed!=set(expected):
        raise ValueError(f"{len(completed)} completed cases; the declared cap or witness is still outstanding")
    if final and stop_file.exists() and len(completed) != json.loads(stop_file.read_text())["completed_histories"]:
        raise ValueError("record count disagrees with verified stop receipt")
    for values in details.values():
        values.sort(key=lambda x:(x["case"],x.get("output",0),x.get("block",0)))
    return dict(totals=dict(total),cells={k:dict(v) for k,v in sorted(cells.items())},**details,
                runner_statuses=dict(status),source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                literal_deletion_panel="All reported raw deletion entries are zero, checked individually by preserving the using knot in each starting-knot deletion. Births and start order identify every cell.")


BASES=starts()
if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("source",type=Path)
    ap.add_argument("--output",type=Path,required=True)
    ap.add_argument("--archive",type=Path)
    ap.add_argument("--final",action="store_true")
    opts=ap.parse_args()
    source=opts.source/"results.jsonl" if opts.source.is_dir() else opts.source
    result=summarize(source,opts.final)
    opts.output.write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
    if opts.archive is not None:
        with source.open("rb") as src, opts.archive.open("wb") as raw:
            with gzip.GzipFile(filename="",mode="wb",fileobj=raw,mtime=0,compresslevel=6) as out:
                shutil.copyfileobj(src,out)
    print(json.dumps(result["totals"],sort_keys=True))
