"""Count signed matches by exact two-group assignments and independent remaining variables."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from functools import lru_cache
import gzip
import json

from lower_supply import ARTIFACTS, Snapshot, all_feeds, four_cause_parents, unrestricted_sources


def names(mask):
    while mask:
        bit=mask & -mask
        yield bit.bit_length()-1
        mask-=bit


def pair_of_masks(pins):
    pins=tuple(pins)
    return tuple(sum(1<<name for name,value in pins if value==b) for b in (0,1))


class Allowed:
    """Bit i is a possible fixed assignment to all names in the first two groups."""
    def __init__(self,snapshot):
        appearing=snapshot.labels
        groups=sorted(({n for n in appearing if n//27==g} for g in range(3)),key=lambda group:(len(group),min(group)))
        free=groups[-1]
        two=sorted(groups[0]|groups[1])
        width=1<<len(two)
        full=(1<<width)-1
        individual={}
        for i,n in enumerate(two):
            block=1<<i
            zero=full//((1<<block)+1)
            individual[n]=(zero,full^zero)
        events=[]
        for knot in snapshot.roster:
            x,y=sorted(set(knot)-free)
            z,=set(knot)&free
            monochrome=tuple(individual[x][b]&individual[y][b] for b in (0,1))
            events.append((z,monochrome))
        self.queries={}
        self.valid={}
        for removed in range(-1,len(events)):
            forced={z:[0,0] for z in free}
            compatible=full
            for d,(z,bits) in enumerate(events):
                if d==removed:
                    # The omitted row must actually be violated. All three values agree.
                    compatible &= bits[0]|bits[1]
                    forced[z][0]|=bits[0]
                    forced[z][1]|=bits[1]
                else:
                    forced[z][0]|=bits[1]
                    forced[z][1]|=bits[0]
            for low,high in forced.values():
                compatible &= ~(low&high)
            self.valid[removed]=compatible
            self.queries[removed]=individual|{z:(full^high,full^low) for z,(low,high) in forced.items()}

    @lru_cache(maxsize=4096)
    def panel(self,which,zero,one):
        if zero & one:
            return 0
        state=self.valid[which]
        allowing=self.queries[which]
        for digit,mask in enumerate((zero,one)):
            for name in names(mask):
                state &= allowing[name][digit]
                if not state:
                    return 0
        return state


class Group:
    def __init__(self,pub,pins):
        self.pub=pub
        self.zero,self.one=pins
        self.names=self.zero|self.one
        self.variants=Counter()
        self.count=0

    def finish(self,oracle):
        self.intact=oracle.panel(-1,self.zero,self.one)
        self.by_cutset=Counter()
        for roles,weight in self.variants.items():
            self.by_cutset[tuple(sorted(d for d,_,_ in roles))]+=weight
            self.count+=weight
        self.off=defaultdict(int)
        where=0
        for cutset,weight in self.by_cutset.items():
            at=((1<<weight)-1)<<where
            where+=weight
            for d in cutset:
                self.off[d]|=at


def organize(snap):
    counts,leaves=unrestricted_sources(snap,sorted(snap.donors))
    parents=four_cause_parents(snap,leaves)
    groups={}
    for p in parents:
        feeds=all_feeds(p)
        pub=sum(1<<m for m in p["public"])
        for dropped in (None,*sorted({m for m,_ in feeds})):
            pins=pair_of_masks((n,b) for n,b in p["pins"] if n!=dropped)
            key=pub,pins
            if key not in groups:
                groups[key]=Group(pub,pins)
            roles=tuple(sorted((d,1<<feeds[slot][1],1<<feeds[slot^1][1]) if dropped is None else (d,0,0)
                        for slot,d in enumerate(p["cuts"])))
            groups[key].variants[roles]+=1
    return counts,len(parents),list(groups.values())


def count_pair(left,right):
    if len(left.by_cutset)>len(right.by_cutset):
        left,right=right,left
    reject=right.off.get
    return sum(weight*(right.count-(reject(i,0)|reject(j,0)|reject(k,0)|reject(m,0)).bit_count())
               for (i,j,k,m),weight in left.by_cutset.items())


def passing_variants(own,other,oracle):
    ok={}
    out=Counter()
    for roles,count in own.variants.items():
        for d,z,o in roles:
            check=d,z,o
            if check not in ok:
                ok[check]=not (z&other.one or o&other.zero) and bool(
                    oracle.panel(d,own.zero|z,own.one|o)&oracle.panel(d,other.zero,other.one))
            if not ok[check]:
                break
        else:
            out[sum(1<<d for d,_,_ in roles)]+=count
    return out


def flipped(group,oracle):
    reverse=Group(group.pub,(group.one,group.zero))
    reverse.variants=Counter({tuple((d,one,zero) for d,zero,one in roles):w for roles,w in group.variants.items()})
    reverse.finish(oracle)
    return reverse


def run(stream,cap,opposite):
    data=json.loads((ARTIFACTS/f"growth-{stream}.json").read_bytes())
    snap=Snapshot(data["snapshots"][0])
    try:
        leaf_counts,parent_count,groups=organize(snap)
        solver=Allowed(snap)
        for group in groups:
            group.finish(solver)
        right_groups={group:flipped(group,solver) for group in groups} if opposite else {g:g for g in groups}
        tally=Counter()
        indexed=defaultdict(list)
        for group in groups:
            for shared in names(group.pub):
                value=bool(group.one & (1<<shared))
                for old in indexed[shared,value^opposite]:
                    other=right_groups[old]
                    if group.names&other.names != 1<<shared:
                        continue
                    mult=count_pair(group,other)
                    if not mult:
                        continue
                    tally["opposite_groups" if opposite else "aligned_groups"]+=1
                    tally["raw"]+=mult
                    if not (group.intact&other.intact):
                        continue
                    tally["intact_groups"]+=1
                    tally["intact"]+=mult
                    own=passing_variants(group,other,solver)
                    if own:
                        cross=passing_variants(other,group,solver)
                        tally["eight"]+=sum(x*y for a,x in own.items() for b,y in cross.items() if not (a&b))
                indexed[shared,value].append(group)
            tally["finished_panel_groups"]+=1
            if tally["finished_panel_groups"]==cap:
                break
        if cap is None:
            fname="full_signed_1_30.json.gz" if stream==1 else f"screen-stream-{stream}-30.json.gz"
            saved=json.loads(gzip.decompress((ARTIFACTS/fname).read_bytes()))["counts"]
            if opposite:
                assert tally["raw"]==saved.get("opposite_relative_raw_eight_distinct",0)
            else:
                assert (tally["raw"],tally["intact"],tally["eight"])==(saved["raw_eight_distinct"],saved["signed_intact"],saved.get("signed_cuts_pass",0))
        return {"stream":stream,"lower_leaf_counts":dict(leaf_counts),"four_cause_parents":parent_count,
                "signed_panel_groups":len(groups),"variant_spellings":sum(g.count for g in groups),
                "inspected":dict(tally),"failed_one_or_more_cuts":tally["intact"]-tally["eight"],"all_eight":tally["eight"]}
    finally:
        snap.close()


if __name__=="__main__":
    parser=ArgumentParser()
    parser.add_argument("--stream",type=int,default=1)
    parser.add_argument("--groups",type=int)
    parser.add_argument("--opposite",action="store_true")
    opts=parser.parse_args()
    print(json.dumps(run(opts.stream,opts.groups,opts.opposite),separators=(",",":")))
