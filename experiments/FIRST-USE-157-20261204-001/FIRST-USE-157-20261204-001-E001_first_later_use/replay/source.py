"""The twelve complete original identities and their licensed physical 157 signs at birth 397."""
import gzip
from hashlib import sha256
import json
from pathlib import Path
import subprocess
from time import perf_counter

HERE=Path(__file__).resolve().parent
FAMILY=HERE.parent
ROOT=FAMILY.parents[2]
OUT=ROOT/"artifacts"/FAMILY.parent.name/FAMILY.name/"replay"
OLD="SAME-INPUT-397-20261204-001"
OLD_FAMILY=Path(OLD)/(OLD+"-E001_source_and_use")
PREVIOUS=ROOT/"artifacts"/OLD_FAMILY/"replay"
PRIMARY=PREVIOUS/"primary.json"
EVIDENCE=PREVIOUS/"source_to_use.json.gz"
SEAL="8ee42b2f2d32219ae50d925a1b07b5ebd6588b63"
SHA="6780fd67a38365bb2a0fc97de9380d4ef6bc5cb1541b0a1867f73faea5dc330e"
RECORD=OUT/"source.json"
HOLDER=157
ORIGINAL_MASK=(1<<27)-1
START,CAP=397,798


def ref(path):
    return {"path":str(path.relative_to(ROOT)),"sha256":sha256(path.read_bytes()).hexdigest()}


def seal(commit,paths):
    for path in paths:
        old=subprocess.check_output(["git","show",f"{commit}:{path.relative_to(ROOT)}"],cwd=ROOT)
        assert old==path.read_bytes(),path


def compact(value):
    return json.dumps(value,separators=(",",":")).encode("ascii")


def digest(value):
    return sha256(compact(value)).hexdigest()


def store(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    raw=compact(data)+b"\n"
    if path.suffix==".gz":
        raw=gzip.compress(raw,compresslevel=6,mtime=0)
    if not path.exists():
        with path.open("xb") as f:
            f.write(raw)
    assert path.read_bytes()==raw
    return path


def read(path):
    data=path.read_bytes()
    return json.loads(gzip.decompress(data) if path.suffix==".gz" else data)


def select():
    ts=perf_counter()
    seal(SEAL,(PRIMARY,EVIDENCE))
    assert ref(PRIMARY)["sha256"]==SHA
    cert=read(PRIMARY)
    assert cert["clock"]["last_raw_row"] == [1474,397,[21,30],157,[21,30,157],"accepted","word_scan"]
    assert cert["all_54_with_concrete_states"]==ref(EVIDENCE)
    admitted={int(w,16):s for w,s in cert["overlapping_inputs_and_licensed_signs"]}
    assert len(admitted)==12 and digest(sorted(admitted.items()))==cert["intersection_digest"]
    witnesses={x["original"]:x for x in read(EVIDENCE)["complete_source_rows_in_numerical_order"]}
    selected=[]
    for w,s in sorted(admitted.items()):
        y=1-s
        row=witnesses[w]
        tab=row["exact_397_states"]
        assert row["licensed_sign"]==s and row["lost"]==[str(s)*3] and row["status"]=="surviving_lost_equal"
        assert set(tab)=={f"{s}{s}{y}"} and {t[-1] for t in row["before_words"]}=={"0","1"}
        state=int(next(iter(tab.values())),16)
        assert state&ORIGINAL_MASK==w and [(state>>v)&1 for v in (30,21,157)]==[s,s,y]
        assert admitted[ORIGINAL_MASK^w]==y
        selected.append({"original":w,"hex":f"0x{w:07x}","sign_30":s,"sign_157":y,"actual_397_hex":hex(state)})
    data={"source_birth":397,"source_seal":SEAL,"source":ref(PRIMARY),"concrete_source":ref(EVIDENCE),
          "source_397_stage_sha256":cert["clock"]["stage397_sha256"],"source_raw_prefix_sha256":cert["clock"]["raw_prefix_sha256"],
          "selected":selected,"original_and_sign_157_sha256":digest([[x["original"],x["sign_157"]] for x in selected]),
          "named_originals":[0x003a53f,0x7fc5ac0]}
    store(RECORD,data)
    pilot=OUT/"pilot.json"
    if not pilot.exists():
        store(pilot,{"source_only":True,"verified_words":len(selected),"seconds":round(perf_counter()-ts,6)})
    return data


if __name__=="__main__":
    x=select()
    print(json.dumps({"source":ref(RECORD),"count":len(x["selected"]),"signs_digest":x["original_and_sign_157_sha256"]}))
