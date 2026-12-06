"""Spend the remaining 34-name allowance seeking a full original panel on a signed A/A case."""
from collections import Counter,defaultdict
from functools import lru_cache
import gzip
import json
import resource
import signal
from time import process_time

from interpolate import OUT, Allowed, Snapshot, count_pair, first_prefix, four_cause_parents, make_groups, names, receipt, unrestricted_sources
from panel_filter import Obstructions, bitmap, panel_projection, pieces
from projection_obstructions import exact


def check():
    source=first_prefix(1,34)
    original=json.loads(gzip.decompress((OUT/"first-34-stream-1.json.gz").read_bytes()))
    previous=original["cpu_seconds"]
    allowance=150-previous-1.5
    assert all(original["registered_group_census"]["compared"][k]["exhausted"]==1 for k in ("CC","AC"))
    state={"scope":"same lower, complete signed C/C and A/C already exhausted; A/A proper-original search",
           "previous_cpu_seconds":previous,"new_cpu_allowance_seconds":allowance}
    counts=Counter()
    marker=process_time()
    def stop(*_):
        raise TimeoutError
    signal.signal(signal.SIGPROF,stop)
    signal.setitimer(signal.ITIMER_PROF,allowance)
    snap=Snapshot(source)
    first=None
    proof_cores={}
    try:
        state["stage"]="four-name original obstructions"
        short,direct,_=exact(snap.roster,snap.labels)
        state["four_name_obstructions"]=len(short)
        three,four=Obstructions(snap.roster),Obstructions(short)
        state["stage"]="four-cause parent signatures"
        _,leaves=unrestricted_sources(snap,sorted(snap.donors))
        parents=four_cause_parents(snap,leaves)
        all_groups=make_groups(snap,parents)["A"]
        groups=[g for g in all_groups if not three.contains(g.names) and not four.contains(g.names)]
        state["all_signed_A_settings"]=len(all_groups)
        state["individually_small_obstruction_free_A_settings"]=len(groups)
        oracle=Allowed(snap)
        locus=defaultdict(int)
        support=defaultdict(int)
        for i,g in enumerate(groups):
            g.finish(oracle)
            for v in names(g.pub):
                locus[v,bool(g.one&(1<<v))]|=1<<i
            for sub in pieces(g.names):
                support[sub]|=1<<i
        deny3=three.part_masks(support)
        deny4=four.part_masks(support)
        state["stage"]="all A/A original contexts without a short obstruction"
        for i,a in enumerate(groups):
            counts["left_groups_visited"]+=1
            forbidden=0
            for sub in pieces(a.names):
                forbidden|=deny3.get(sub,0)|deny4.get(sub,0)
            for shared in names(a.pub):
                one=locus[shared,bool(a.one&(1<<shared))]&(-1<<(i+1))&~forbidden
                for v in names(a.names^(1<<shared)):
                    one &= ~support[1<<v]
                counts["compatible_settings_no_small_obstruction"]+=one.bit_count()
                for j in names(one):
                    b=groups[j]
                    q=a.names|b.names
                    if any(q&core==core for core in proof_cores):
                        counts["groups_rejected_by_additional_verified_core"]+=1
                        continue
                    weight=count_pair(a,b)
                    if not weight or not a.intact&b.intact:
                        continue
                    counts["intact_eight_distinct_in_remaining_groups"]+=weight
                    valid={}
                    def good(g):
                        for roles in g.variants:
                            for d,zero,one in roles:
                                assert zero==one==0
                                if d not in valid:
                                    valid[d]=bool(oracle.panel(d,a.zero,a.one)&oracle.panel(d,b.zero,b.one))
                                if not valid[d]:
                                    break
                            else:
                                yield sum(1<<d for d,_,_ in roles),g.representatives[roles]
                    left=tuple(good(a))
                    if not left:
                        continue
                    pair=next(((l,r) for rd,r in good(b) for ld,l in left if not ld&rd),None)
                    if not pair:
                        continue
                    counts["signed_group_pairs_without_known_obstruction"]+=1
                    test=panel_projection(snap.roster,tuple(names(q)))
                    if test["full"]:
                        first=receipt(snap,1,34,shared,pair)
                        assert first["source_grade"]["original_projection"]["full"]
                        first["case_id"]+="-full-original"
                        break
                    bad=test["missing_subword"]
                    proof_cores[bitmap(v for v,_ in bad)]=bad
                if first is not None:
                    break
            if first is not None:
                break
        status="signed positive with full literal original panel" if first is not None else "all A/A groups exhausted; no signed spelling has a full original panel"
    except (TimeoutError,MemoryError) as err:
        status=type(err).__name__+"; remaining A/A settings unresolved"
    finally:
        signal.setitimer(signal.ITIMER_PROF,0)
        snap.close()
    state.update(status=status,cpu_seconds=round(process_time()-marker,3),counts=dict(counts),
                 additional_signed_missing_subwords=list(proof_cores.values()))
    return {"roster_id":"native-stream-1-first-34-proper","n":34,"base":source["roster"],"base_sha256":source["roster_sha256"],
            "source_receipt":original["source_receipt"],"counts":dict(counts)|{"signed_passes_saved":int(first is not None)},
            "passing_candidates":[] if first is None else [first],"proper_search":state}


if __name__=="__main__":
    resource.setrlimit(resource.RLIMIT_AS,(3*2**30,3*2**30))
    item=check()
    (OUT/"proper-first-34-stream-1.json.gz").write_bytes(gzip.compress(json.dumps(item,separators=(",",":")).encode(),mtime=0))
    print(item["proper_search"])
