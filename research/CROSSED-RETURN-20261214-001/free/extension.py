"""Exact short-family prices for successive links with a live control.

Run from this directory with the repository Python. The output conditions
on the 24/45 old-new second payment unless recorded otherwise.
"""
from census import *
from dataclasses import dataclass


@dataclass
class Edge:
    time: int
    watch: tuple
    doubles: int
    alts: list
    entered: list


def source(now, paid, j, saved):
    target = which(now)[paid[0]]
    alts = []
    for r in combinations(sorted(target.names), 2):
        if r == paid:
            continue
        alt = move(now,r,j)
        pure = not losses(now,alt)
        live = which(alt)
        mask = sum(1<<i for i,m in enumerate(saved) if possible(live,m))
        if pure or mask:
            alts.append((r,alt,mask,pure))
    return Edge(j,tuple(saved),0,alts,[])


def replay(e,p,j):
    updated = []
    entered = []
    for rival,st,mask,pure in e.alts:
        alt=move(st,p,j)
        if alt:
            updated.append((rival,alt,mask,pure))
            entered.append(st)
    return Edge(e.time,e.watch,e.doubles+int(set(p)<=set(L.six(e.time+1))),updated,entered)


def lost_hits(e,watches,earlier,history,examples):
    # Earlier saves the first watch. Test it separately on the final one.
    out=set()
    for m in watches:
        alive=0
        pure_alive=0
        shortcut=0
        loose=False
        for (r,st,mask,pure),before in zip(e.alts,e.entered):
            if not possible(which(before),m):
                continue
            if possible(which(st),m):
                alive |= mask
                if pure:
                    pure_alive |= mask
            else:
                shortcut |= mask
                if pure:
                    loose=True
        if not alive:
            continue
        tags={'matched'}
        if pure_alive:
            tags.add('pure')
        if alive & ~shortcut:
            tags.add("watch")
        if pure_alive and not loose:
            tags.add("any_old_pair")
        if pure_alive & ~shortcut and not loose:
            tags.add("both")
            if not possible(earlier,m):
                tags.add("both_direct")
        if possible(earlier,m):
            tags.add("incoming_saves")
        for tag in sorted(tags):
            out.add(tag)
            if tag in ('both_direct','watch','any_old_pair','incoming_saves'):
                k=f'{tag} {e.time}-{len(history)+2}'
                if k not in examples:
                    mask=(alive & ~shortcut if tag=="watch" else
                          pure_alive & ~shortcut if tag=="both_direct" else
                          pure_alive if tag=="any_old_pair" else alive)
                    index=(mask & -mask).bit_length()-1
                    data=dict(path=history, earlier=e.watch[index], later=m,
                              prior_issue_spending=e.doubles, controls=[])
                    for (r,st,ma,pure),bf in zip(e.alts,e.entered):
                        if ma&(1<<index) and possible(which(st),m) and possible(which(bf),m):
                            data['controls'].append([r,pure])
                    examples[k]=data
    return out


def series(maximum, limit=None, used=False):
    totals=defaultdict(Counter)
    examples={}
    stats=Counter()
    price=Fraction(24,45)
    def visit(now, rich, past, rivals, hist, prob):
        j=len(hist)+3
        cases=list(pairs(now))
        assert sum(w for _,w in cases)==1
        left=set(which(now)) & set(L.six(4))
        assert len(which(now))==6+4*(j-1)
        for paid,w in cases:
            if used and j>3 and len(left-set(paid)) > 2*(maximum-j-1) and (j<maximum or left):
                continue
            new=move(now,paid,j)
            removed=sorted(losses(now,new))
            if used and j==3 and not removed:
                continue
            if j==3:
                if limit and stats[j]>=limit:
                    break
            stats[j]+=1
            newrich=move(rich,paid,j) if rich else None
            other=which(newrich or [])
            path=hist+[paid]
            permit=[m for m in removed if possible(other,m)]
            previous=dict(past)
            extended=[]
            event=set()
            if j<maximum or removed:
                extended=[replay(e,paid,j) for e in rivals]
            if permit and j<maximum and (not used or j==3):
                extended.append(source(now,paid,j,permit))
            if removed and (not used or (j>3 and not left)):
                event.add('final_loss')
                for e in extended:
                    if e.time==j:
                        continue
                    tags=lost_hits(e,removed,other,path,examples)
                    for tag in tags:
                        event.update([tag, f'{tag} {e.time}-{j}'])
            mass=prob*w
            agg=totals[j]
            agg['total']+=mass
            if permit:
                agg['incoming']+=mass
            for tag in event:
                agg[tag]+=mass
                previous[tag]=1
            if j<maximum:
                visit(new,newrich,previous,extended,path,mass)
            else:
                totals["overall"]["total"]+=mass
                for tag in previous:
                    totals["overall"][tag]+=mass
    visit(cut(False),cut(True),{},[],[],price)
    if not used and not limit:
        assert all(t['total']==price for t in totals.values())
    return dict(horizon=maximum,full_spending=used,representatives=stats,
                weights={j:{k:str(x) for k,x in sorted(t.items())} for j,t in totals.items()},
                examples={k:v for k,v in sorted(examples.items())})


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("horizon",type=int)
    ap.add_argument("--spent",action="store_true")
    ap.add_argument("--limit",type=int)
    args=ap.parse_args()
    print(json.dumps(series(args.horizon,args.limit,args.spent),indent=2))
