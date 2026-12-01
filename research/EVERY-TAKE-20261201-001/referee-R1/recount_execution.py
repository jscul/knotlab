"""Record concrete inputs, original runner outcomes and the current rerun source hashes."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from statistics import median
from recount_view import HERE,results

NAMES=("recount_weighted_sign","recount_weighted_repair","recount_saved",
       "recount_weighted_rest","recount_dev","recount_dev_a","recount_dev_b","recount_dev_c",
       "recount_heavy_pilot","recount_heavy","recount_heavy_b")


def digest(path):
    h=sha256()
    with path.open("rb") as f:
        for part in iter(lambda:f.read(65536),b""):h.update(part)
    return h.hexdigest()


def main():
    runs={}
    for name in NAMES:
        path=HERE/name
        job=json.loads((path/"job.json").read_text())
        all_rows=[json.loads(line) for line in (path/"results.jsonl").open()]
        measured=[round(r["seconds"],4) for r in all_rows if r["status"]=="ok"]
        per_stage=[r["seconds"] for r in results(path)]
        runs[name]=dict(panel=job["params"],workers=job["workers"],case_seconds=job["case_timeout"],
                   case_memory=job["case_mem"],runner_outcomes=Counter(r["status"] for r in all_rows),
                   fresh_stage_occurrences_in_run=len(per_stage),sum_stage_seconds=round(sum(per_stage),3),
                   median_stage_seconds=round(median(per_stage),4),maximum_stage_seconds=max(per_stage),
                   successful_runner_case_seconds=round(sum(measured),3),
                   maximum_case_resident_mib=round(max(r["peak_rss_mb"] for r in all_rows),3),
                   results_sha256=digest(path/"results.jsonl"))
    source_files=["lower.py","lower_search.cpp","lower_bdd.hpp","lower_controls.py","lower_sign_control.py",
                  "lower_predicate_controls.py","recount_job.py","recount_repair.py","recount_view.py",
                  "recount_compare.py","recount_heavy.py","recount_strength.py","recount_witness.py",
                  "recount_sign_coverage.py","recount_small_stage.py","recount_route_witness.py","recount_run.sh"]
    input_files=[f"replay_stages_{k}.jsonl.gz" for k in ("stored","signs","other")]
    outputs=[p for p in ("recount_summary.json","recount_strength.json","recount_inventory.jsonl.gz",
                         "recount_sign.jsonl.gz","recount_sign_coverage.json","recount_carrier_witness.json",
                         "recount_stage_witness_3878.json","recount_history_witness_388.json")
             if (HERE/p).exists()]
    record=dict(runs=runs,regenerated_input_sha256={p:digest(HERE/p) for p in input_files},
                rerun_source_sha256={p:digest(HERE/p) for p in source_files},
                consolidated_output_sha256={p:digest(HERE/p) for p in outputs},
                controls=dict(omp_threads=1,openblas_threads=1),
                notes=["The four-case departure pilot overlaps the later disjoint subsequences. The wider-budget pilot repeats one stored stage. Consolidation keys each exact ordered stage once.",
                       "The original weighted sign pass exceeded its memory allowance on two stages. The separate repair recovered both.",
                       "The heavy rows target explicit archive indices whose ordinary cases exhausted the time limit. Their budget and alternate variable orders change only computation.",
                       "The complete rerun source includes a choice of variable order, an exact cache of earlier queries, and a sparse fallback. Early timings correspond to the implementation used when each case ran."])
    (HERE/"recount_execution.json").write_text(json.dumps(record,indent=1)+"\n")

if __name__=="__main__":main()
