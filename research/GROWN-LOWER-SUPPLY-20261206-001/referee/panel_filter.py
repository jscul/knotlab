"""Conservative unsigned parent-set census and original proper-projection test."""
from argparse import ArgumentParser
from collections import Counter,defaultdict
from functools import lru_cache
import gzip
from itertools import combinations
import json
from pathlib import Path

from pysat.solvers import Cadical195

from lower_supply import ARTIFACTS, Snapshot, naes, unrestricted_sources

HERE=Path(__file__).resolve().parent


def bits(mask):
    while mask:
        b=mask&-mask
        yield b
        mask^=b


def bitmap(names):
    return sum(1<<v for v in names)


@lru_cache(maxsize=16384)
def pieces(mask):
    return [sum(sub) for k in (1,2,3) for sub in combinations(tuple(bits(mask)),k)]


def broad_parents(rows):
    # Omitting the signed input and crossed four-cause gates enlarges the family.
    leaves={(bitmap(source[0]),bitmap(m for m,_ in source[2])) for source,_ in rows}
    sources_by_name=defaultdict(list)
    for p,m in sorted(leaves):
        for bit in bits(p):
            sources_by_name[bit].append((p,m))
    strata=defaultdict(set)
    for group in sources_by_name.values():
        for (left,a),(right,b) in combinations(group,2):
            public=left|right
            measurements=a|b
            if public.bit_count()!=3 or measurements.bit_count() not in (3,4) or public&measurements:
                continue
            full=public|measurements
            for common in bits(public):
                strata[common].add(full)
                strata[common].update(full^m for m in bits(measurements))
    return len(leaves),strata


class Obstructions:
    def __init__(self,rows):
        self.rows=tuple(map(bitmap,rows))
        self.row_set=set(self.rows)
        self.size=self.rows[0].bit_count()
        self.splits={}
        for row in self.rows:
            for sub in pieces(row):
                if sub!=row:
                    self.splits.setdefault(sub,set()).add(row^sub)
    def contains(self,panel):
        return any(sum(sub) in self.row_set for sub in combinations(tuple(bits(panel)),self.size))

    def part_masks(self,support):
        done={}
        for sub,rests in self.splits.items():
            matched=0
            for rest in rests:
                matched|=support.get(rest,0)
            if matched:
                done[sub]=matched
        return done


def one_stratum(common,panels,original,four,sample_limit):
    panels=sorted(panels)
    n=len(panels)
    support=defaultdict(int)
    legal3=legal4=0
    for i,p in enumerate(panels):
        marker=1<<i
        for sub in pieces(p):
            support[sub]|=marker
        if not original.contains(p):
            legal3|=marker
            if not four.contains(p):
                legal4|=marker
    classical=original.part_masks(support)
    stronger=four.part_masks(support)
    counts=Counter()
    samples=[]
    for i,p in enumerate(panels):
        available=-1<<(i+1)
        for b in bits(p^common):
            available &= ~support[b]
        count=(available & ((1<<n)-1)).bit_count()
        counts["sole_common_relaxed_pairs"]+=count
        if not (legal3>>i)&1:
            continue
        splits=pieces(p)
        compatible=available & legal3
        for sub in splits:
            compatible &= ~classical.get(sub,0)
        counts["no_written_original_inside"]+=compatible.bit_count()
        if not (legal4>>i)&1:
            continue
        compatible &= legal4
        for sub in splits:
            compatible &= ~stronger.get(sub,0)
        counts["no_original_small_obstruction"]+=compatible.bit_count()
        while compatible and len(samples)<sample_limit:
            bit=compatible&-compatible
            j=bit.bit_length()-1
            samples.append((common,p,panels[j]))
            compatible-=bit
    return dict(counts),samples


def panel_projection(roster,names):
    """Stop at one minimal missing subword, or enumerate both signs of the whole panel."""
    with Cadical195(bootstrap_with=naes(roster)) as board:
        for state in range(1<<(len(names)-1)):
            pins=[(n+1)*(1 if state>>i&1 else -1) for i,n in enumerate(names)]
            if board.solve(assumptions=pins):
                continue
            core=list(board.get_core())
            for lit in tuple(core):
                forced=[a for a in core if a!=lit]
                if not board.solve(assumptions=forced):
                    core=forced
            assert not board.solve(assumptions=core)
            return {"full":False,"missing_subword":sorted((abs(a)-1,int(a>0)) for a in core)}
        return {"full":True,"width":len(names),"word_count":1<<len(names)}


def run(stream,level,max_examples):
    lower=json.loads((ARTIFACTS/f"growth-{stream}.json").read_bytes())
    raw,=[r for r in lower["snapshots"] if level in r["target_sizes"]]
    snapshot=Snapshot(raw)
    try:
        counts,source=unrestricted_sources(snapshot,sorted(snapshot.donors))
        leaves,strata=broad_parents(source)
        roster=snapshot.roster
    finally:
        snapshot.close()
    archive=json.loads(gzip.decompress((HERE/"four_obstructions.json.gz").read_bytes()))
    old,=[r for r in archive if (r["stream"],r["level"])==(stream,level)]
    three=Obstructions(roster)
    four=Obstructions([row for row,_,_ in old["four_name_exclusions"]])
    results={}
    all_counts=Counter()
    examples=[]
    full_examples=0
    for common,panels in sorted(strata.items()):
        values,broad=one_stratum(common,panels,three,four,max_examples)
        results[str(common.bit_length()-1)]={"unsigned_panels":len(panels),**values}
        all_counts.update(values)
        for _,p,q in broad:
            union=tuple(b.bit_length()-1 for b in bits(p|q))
            check=panel_projection(roster,union)
            examples.append({"shared_original":common.bit_length()-1,"left":[b.bit_length()-1 for b in bits(p)],
                             "right":[b.bit_length()-1 for b in bits(q)],"original_projection":check})
            if check["full"]:
                full_examples+=1
                break
    return {"stream":stream,"level":level,"source_counts":dict(counts),"distinct_unsigned_leaves":leaves,
            "total":dict(all_counts),"by_shared_original":results,"full_original_examples":full_examples,"examples":examples}


if __name__=="__main__":
    p=ArgumentParser()
    p.add_argument("--stream",type=int,required=True)
    p.add_argument("--level",type=int,required=True)
    p.add_argument("--examples",type=int,default=3)
    p.add_argument("--out",type=Path)
    args=p.parse_args()
    result=run(args.stream,args.level,args.examples)
    if args.out:
        args.out.write_text(json.dumps(result,separators=(",",":"))+"\n")
    print(json.dumps({k:v for k,v in result.items() if k not in ("by_shared_original","examples")}))
