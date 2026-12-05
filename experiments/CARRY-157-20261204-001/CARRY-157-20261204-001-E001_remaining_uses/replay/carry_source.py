"""Source-only calibration on the last previously published use at 442."""
import json
from pathlib import Path
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
FAMILY = HERE.parent
ROOT = FAMILY.parents[2]
OUT = ROOT / "artifacts" / FAMILY.parent.name / FAMILY.name / "replay"
IDENTITY = "FIRST-USE-157-20261204-001"
PREV = Path(IDENTITY) / (IDENTITY + "-E001_first_later_use")
sys.path.insert(0,str(ROOT/"experiments"/PREV/"replay"))
import first_use as old

SRC = old.source
SAT = old.SAT
OLD_ART = ROOT / "artifacts" / PREV / "replay"
OLD_SEAL = "9aaed46e93731320d73ba4412cd666babe668312"
PRIMARY_SHA = "294eefe7df10aad8a0f9711bb51da091da1930a71cab5024150aaa70eeff27fc"
SIGNED_SHA = "5af3bfcea5ade4fb201ebb7aad46564d79b4851afc6b78ba329747d917457423"
START, CAP, HOLDER = 442, 798, 157


def source_inputs():
    checkpoint = SRC.read(OLD_ART/"primary.json")
    source_file = OLD_ART/"source.json"
    SRC.seal(OLD_SEAL,(OLD_ART/"primary.json",source_file,OLD_ART/"chronology.json",OLD_ART/"states.json.gz"))
    assert SRC.ref(OLD_ART/"primary.json")["sha256"] == PRIMARY_SHA
    assert checkpoint["source"] == SRC.ref(source_file)
    rows = SRC.read(source_file)["selected"]
    assert len(rows)==12 and SRC.digest([[r["original"],r["sign_157"]] for r in rows])==SIGNED_SHA
    assert checkpoint["selected_birth"]==START and checkpoint["status_counts"]["survived_unchanged"]==12
    return rows


def saved_prefix():
    z = old.prefix.pick(old.FROZEN)
    clock = SRC.read(OLD_ART/"chronology.json")
    assert z["target"]==START and len(z["base"])==33 and len(z["births"])==START
    assert SRC.digest(z["base"]+z["births"]) == clock["complete_stage_sha256"]
    assert SRC.digest(z["raw"]) == clock["ordered_raw_through_endpoint_sha256"]
    return z


def pilot():
    ts = perf_counter()
    z = saved_prefix()
    rows = source_inputs()
    stage = z["base"]+z["births"]
    original_words = [r["original"] for r in rows]
    projection = SRC.read(OLD_ART/"primary.json")["originals_and_marginals"]
    stages = []
    for laws, field in ((stage[:-1],"before"),(stage,"after")):
        now = perf_counter()
        panel,_ = old.exact_panel(laws,(157,21,172),original_words)
        assert all(list(panel[r["original"]]["full_state_hex_by_word"])==r[field] for r in projection)
        stages.append(round(perf_counter()-now,6))
    duration = round(perf_counter()-ts,6)
    data = {"source_only":True,"stage":START,"precursor_commit":OLD_SEAL,"primary":SRC.ref(OLD_ART/"primary.json"),
            "ordered_442_stage_sha256":SRC.digest(stage),"raw_prefix_sha256":SRC.digest(z["raw"]),
            "original_and_157_signs_sha256":SIGNED_SHA, "exact_441_442_words_reproduced":True,
            "both_backends_per_stage":104,"stage_seconds":stages,"seconds":duration}
    out = OUT/"pilot.json"
    if not out.exists():
        SRC.store(out,data)
    return data


if __name__ == "__main__":
    print(json.dumps(pilot()),flush=True)
