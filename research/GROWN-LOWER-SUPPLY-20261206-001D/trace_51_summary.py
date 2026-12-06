"""Independently re-read the before/after words at every native prefix of the fixed history."""

from hashlib import sha256
import gzip
from itertools import combinations
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
E=HERE.name[:-1]
ROOT=HERE.parents[1]
CODE=next((ROOT/"experiments"/(E+"D")).glob("*-E001_older_words"))
sys.path.insert(0,str(CODE))
from trace_paid import OUT, Transport, read
sys.path.insert(0,str(ROOT/"research"/E))
from verify_native_tops import actual_tape, missing


def separation(base, first, second):
    from sample_distance_frame import OldSteps
    paths=OldSteps(base,1+max(v for row in base for v in row))
    return paths.minimum(*first),paths.minimum(*first,absent=second)


def main():
    old=read(OUT/"sample_distance_stream-0-51-full-48006-113019.json.gz")
    signed,=old["passing_candidates"]
    upper=read(OUT/"paid_native/stream-0-51-48006-113019.json.gz")["results"][0]["top"]["winner"]
    growth=next((ROOT/"artifacts"/(E+"B")).glob("*/growth-0.json"))
    assert sha256(growth.read_bytes()).hexdigest()==old["base_source"]["sha256"]
    seq=read(growth)["all_retained_raw_knots"]
    names=old["base_source"]["physical_name_for_original_index"]
    original_cuts=[sorted(old["base_source"]["physical_name_for_original_index"][v] for v in old["base"][r["lower_index"]]) for r in signed["cut_originals_hex"]]
    ages=sorted(seq.index(k)+1 for k in original_cuts)
    assert ages==[1,7,27,30,33,34,136,140]
    data=[]
    for age in range(140,153):
        f=OUT/"trace_51"/f"age-{age}.json.gz"
        rec=read(f)
        ref=Transport(names,seq[:age])
        assert ref.first_sources(signed)==rec["signed_parent_source"]
        proposal=ref.proposal(upper["proposal"])
        stage=actual_tape([list(row) for row in ref.base],ref.size,proposal["tape"])
        pre=missing(stage[:-1],proposal["axes"])
        post=missing(stage,proposal["axes"])
        assert not pre and post in ([],sorted(upper["proposal"]["losses"]))
        hidden=tuple(tuple(ref.name(feed["hidden"]) for leaf in par["first_joins"] for feed in leaf["feeds"]) for par in signed["parents"])
        distance,avoid=separation(ref.base,hidden,ref.name(signed["shared_public"][0]))
        entry={"retained_birth":age,"appearing":ref.size,"full_original_panel":not pre,"pre_word_count":2048-len(pre),
              "post_word_count":2048-len(post),"lost_words":post,"minimum_steps":distance,"minimum_without_shared":avoid,
              "status":rec["status"],"strictly_archived":rec["archive_passes"],"raw_paid":rec["passes"],"source_sha256":sha256(f.read_bytes()).hexdigest()}
        if rec["passes"]:
            assert rec["independent"]["passes"] and rec["independent"]["canonical"]["is_knot"]
            controls=[p["paid"] for p in rec["parents"]]+[rec["paid"]]
            forks=[p["receipt"] for p in controls]
            entry["accepted_matched_forks"]=[sum(len(f[g]) for g in ("final_forks","earlier_forks","nested_forks")) for f in forks]
            assert entry["accepted_matched_forks"]==[29,29,41]
            entry["decoded_comparisons"]=[f["decoded_table_comparisons"] for f in forks]
        data.append(entry)
    result={"seed":old["base_source"]["seed"],"original_cut_arrivals":ages,"last_cause":seq[139],"stages":data,
            "first_legal_retained_birth":next(d["retained_birth"] for d in data if d["raw_paid"]),"scope":"one frozen physical upper and eight identified causes",
            "design":str((HERE/"trace_51_design.md").relative_to(ROOT))}
    (HERE/"trace_51.json").write_text(json.dumps(result,indent=2)+"\n")
    print([(r["retained_birth"],r["appearing"],r["pre_word_count"],r["post_word_count"],r["strictly_archived"]) for r in data])


if __name__=="__main__":
    main()
