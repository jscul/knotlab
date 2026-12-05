"""Issue and replay unit-propagation certificates for the negative cells of the two endpoint tables."""
from pathlib import Path
import json
from time import perf_counter

import endpoint as E
import negative_proofs as proof


def cells(table):
    return [{"original":r["original"],"axes":list(E.AXES),"word":bits}
            for r in table["rows"] for bits in E.TABLE if r["full_state_or_null_by_tuple"][bits] is None]


def run():
    stage,meta=E.source_stage()
    primary=E.SRC.read(E.OUT/"primary.json")
    E.design(primary["design"]["commit"])
    index=meta["birth_198_zero_based_roster_index"]
    changed=stage[:index]+stage[index+1:]
    bundles={}
    counts={}
    for name,roster,file in (("intact",stage,"intact_446.json"),("omitted",changed,"omitted_198.json")):
        path=E.OUT/file
        assert E.SRC.ref(path)==primary[name]
        table=E.SRC.read(path)
        assert E.SRC.digest(roster)==table["ordered_stage_sha256"]
        pending=cells(table)
        receipt=proof.certify(roster,pending)
        replay=proof.verify(roster,receipt,pending)
        bundles[name]={"table":E.SRC.ref(path),"expected_negative_cells":len(pending),
                       "receipt":receipt,"replay":replay}
        counts[name]=len(pending)
    out=E.SRC.store(E.OUT/"negative_proofs.json.gz",{"primary":E.SRC.ref(E.OUT/"primary.json"),"arms":bundles})
    summary=E.SRC.store(E.OUT/"proof_receipt.json",{"primary":E.SRC.ref(E.OUT/"primary.json"),"negative_cells":counts,
        "proofs":E.SRC.ref(out),"verification":{k:y["replay"] for k,y in bundles.items()},
        "programs":[E.SRC.ref(Path(__file__)),E.SRC.ref(Path(proof.__file__))]})
    return summary


if __name__=="__main__":
    started=perf_counter()
    path=run()
    print(json.dumps({"receipt":E.SRC.ref(path),"seconds":round(perf_counter()-started,6)}))
