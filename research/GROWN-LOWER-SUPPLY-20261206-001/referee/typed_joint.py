"""Group the sufficient typed C/C original panels, and test their genuinely crossed eight returns."""
from argparse import ArgumentParser
from collections import Counter,defaultdict
from functools import lru_cache
from itertools import combinations
import json
from pathlib import Path

from lower_supply import ARTIFACTS, Snapshot, all_feeds, both_signed, describe, four_cause_parents, merged
from signed_group import Group, count_pair, names, pair_of_masks
from typed_cc import source_roles


class TrueIntact:
    def panel(self,cut,zero,one):
        assert cut==-1 and not zero&one
        return 1


def grouped(parents):
    settings={}
    retained={}
    for p in parents:
        ctx=pair_of_masks(p["pins"])
        if ctx not in settings:
            settings[ctx]=Group(0,ctx)
        feeds=all_feeds(p)
        roles=tuple(sorted((d,1<<feeds[k][1],1<<feeds[k^1][1]) for k,d in enumerate(p["cuts"])))
        settings[ctx].variants[roles]+=1
        retained[ctx,roles]=p
    for g in settings.values():
        g.finish(TrueIntact())
    return list(settings.values()),retained


def run(stream,level,max_groups,histogram=False):
    raw=next(r for r in json.loads((ARTIFACTS/f"growth-{stream}.json").read_bytes())["snapshots"] if level in r["target_sizes"])
    snap=Snapshot(raw)
    report={}
    first=None
    best=(-1,None)
    histogram_counts=Counter()
    try:
        leaves,leaf_counts=source_roles(snap)
        rowmask=tuple(sum(1<<v for v in t) for t in snap.roster)
        @lru_cache(maxsize=262144)
        def release(z,o,d):
            for za,oa in ((z|rowmask[d],o),(z,o|rowmask[d])):
                if za&oa:
                    continue
                pins=tuple((v,0) for v in names(za))+tuple((v,1) for v in names(oa))
                if snap.permits(pins,d):
                    return True
            return False
        def possible(g,z,o):
            admitted=[]
            for roles,w in g.variants.items():
                if all(release(z|rz,o|ro,d) for d,rz,ro in roles):
                    admitted.append((roles,sum(1<<d for d,_,_ in roles),w))
            return admitted
        for (shared,main,sign),rows in sorted(leaves.items()):
            pp=four_cause_parents(snap,rows)
            groups,mapping=grouped(pp)
            counts=Counter()
            counts["parents"]=len(pp)
            counts["signed_settings"]=len(groups)
            mark=1<<shared
            for a,b in combinations(groups,2):
                if a.names&b.names!=mark:
                    continue
                weight=count_pair(a,b)
                if not weight:
                    continue
                counts["eight_distinct"]+=weight
                counts["distinct_setting_pairs"]+=1
                if counts["checked_setting_pairs"]>=max_groups:
                    continue
                counts["checked_setting_pairs"]+=1
                counts["checked_eight_distinct"]+=weight
                z,o=a.zero|b.zero,a.one|b.one
                assert not z&o
                if histogram:
                    def scores(group):
                        return [(rs,sum(1<<d for d,_,_ in rs),w,
                                 sum(release(z|rz,o|ro,d) for d,rz,ro in rs)) for rs,w in group.variants.items()]
                    left_scores,right_scores=scores(a),scores(b)
                    for lr,ld,lw,ls in left_scores:
                        for rr,rd,rw,rs in right_scores:
                            if ld&rd:
                                continue
                            score=ls+rs
                            histogram_counts[score]+=lw*rw
                            if score<=best[0]:
                                continue
                            lp,rp=mapping[((a.zero,a.one),lr)],mapping[((b.zero,b.one),rr)]
                            positive=[d for d,rz,ro in (*lr,*rr) if release(z|rz,o|ro,d)]
                            best=(score,{"signed_fixed_original":merged(lp["pins"],rp["pins"]),"parents":[describe(lp),describe(rp)],
                                         "passing_cut_indices":positive,"all_cut_indices":[d for d,_,_ in (*lr,*rr)]})
                    continue
                left=possible(a,z,o)
                if not left:
                    continue
                right=possible(b,z,o)
                for lr,ld,lw in left:
                    for rr,rd,rw in right:
                        if ld&rd:
                            continue
                        counts["eight_passes"]+=lw*rw
                        if first is None:
                            ls,rs=mapping[((a.zero,a.one),lr)],mapping[((b.zero,b.one),rr)]
                            fixed=merged(ls["pins"],rs["pins"])
                            witness=both_signed(snap,fixed,(ls,rs))
                            assert witness is not None
                            first={"shared_physical_original":shared,"main_type":main,
                                   "parents":[describe(ls),describe(rs)],"actual_original_signs":witness}
            report[f"{shared}/{main}/{sign}"]=dict(counts)
        out={"stream":stream,"size":level,"first_joins":dict(leaf_counts),"per_stratum":report,
                "total":dict(sum((Counter(c) for c in report.values()),Counter())),
                "first_eight_return_witness":first,"distinct_cached_omission_predicates":release.cache_info().misses}
        if histogram:
            assert sum(histogram_counts.values())==out["total"].get("checked_eight_distinct",0)
            out.update(signed_returns_histogram=dict(histogram_counts),highest_number_of_own_returns=best[0] if best[1] else None,
                       example_at_highest_count=best[1])
        return out
    finally:
        snap.close()


if __name__=="__main__":
    p=ArgumentParser()
    p.add_argument("--stream",type=int,required=True)
    p.add_argument("--level",type=int,required=True)
    p.add_argument("--limit",type=int,default=1000000)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--hist",action="store_true")
    args=p.parse_args()
    result=run(args.stream,args.level,args.limit,args.hist)
    args.out.write_text(json.dumps(result,separators=(",",":"))+"\n")
    print(result["total"],result["first_eight_return_witness"] is not None)
