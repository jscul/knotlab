"""Canonical finite checks on every reached full-to-fourteen source or holder reading."""

from importlib.util import module_from_spec, spec_from_file_location
import gzip
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "artifacts" / HERE.name / (HERE.name+"-E001_free")
spec = spec_from_file_location("prior_canonical_checks", ROOT / "research/DIRECT-DEEP-REUSE-20261205-001/native_readings.py")
reference = module_from_spec(spec)
spec.loader.exec_module(reference)


def get(p):
    opener = gzip.open if p.suffix==".gz" else open
    with opener(p,"rt") as f:
        return json.load(f)


def run():
    rows=[]
    for row in get(OUT/"enrollment-summary.json")["groups"]:
        i=row["group"]
        if row["M"] is None:
            continue
        s=get(OUT/"source-control"/f"group-{i}.json.gz")["source"]
        rows.append({"role":"source","group":i,"birth":s["source_birth"],"axes":s["quartet"],
                     "contact":s["quartet"][-1],"missing":s["old_excluded"],"native":reference.verified(tuple(s["after_words"]),3)})
    for stream in get(OUT/"result.json")["opened"]:
        i=stream["group"]
        for prefix in get(OUT/"later-readings"/f"group-{i}.json.gz")["readings"]:
            for v in prefix["losses"]:
                if v["exact_16_to_14"]:
                    rows.append({"role":"target","group":i,"birth":v["birth"],"axes":v["axes"],"direct":v["offer_contains_holder"],
                                 "contact":v["holder"],"missing":v["lost_by_bin"],
                                 "native":reference.verified(tuple(v["after_words"]),v["replaced_slot"])})
    assert all(row["native"]["is_knot"] for row in rows)
    dest=HERE/"native_readings.json"
    if dest.exists():
        assert get(dest)==rows
    else:
        with dest.open("x") as f:
            json.dump(rows,f,indent=2)
            f.write("\n")
    print(len(rows),"canonical finite relations passed")


if __name__=="__main__":
    run()
