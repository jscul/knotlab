"""Verify both signs of the first eight registered C/C cases on each positive size."""
import gzip
from hashlib import sha256
from itertools import product
import json

from lower_positive import readout
from lower_supply import ARTIFACTS, Snapshot, projection


def check(stream,size,filename):
    data=(ARTIFACTS/filename).read_bytes()
    results=json.loads(gzip.decompress(data))
    growth=json.loads((ARTIFACTS/f"growth-{stream}.json").read_bytes())
    raw=next(r for r in growth["snapshots"] if size in r["target_sizes"])
    board=Snapshot(raw)
    panels={}
    cases=[]
    try:
        for row in results["passing_candidates"]:
            result=readout(board,row)
            axes=tuple(board.labels[v] for v,_ in row["signed_original_pins"])
            if axes not in panels:
                table=projection(board.roster,axes)
                absent=sorted(set(product((0,1),repeat=len(axes)))-table)
                panels[axes]={"allowed":len(table),"missing":len(absent),"first_absent":absent[0]}
            signed=[e for entry in result["both_signs"] for e in entry["individual_returns"]]
            assert len(signed)==16 and all(e["all_other_hidden_held_state_hex"] is not None for e in signed)
            assert result["original_root_payers_survive_every_individual_cut"]
            cases.append({"rank":row["rank"],"signed_axes":axes,"original_rows":[e["lower_index"] for e in row["cut_originals_hex"]],
                          "signed_original_own_releases_with_seven_crossed_signs":len(signed)})
        assert len(cases)==8
    finally:
        board.close()
    return {"roster":results["roster_id"],"original_receipt_sha256":sha256(data).hexdigest(),
            "actual_cases":cases,"original_tables":[{"axes":q,**table} for q,table in panels.items()]}


if __name__=="__main__":
    rows=[check(2,39,"grouped_stream2_39_handoff.json.gz"),check(0,51,"spread_0_51.json.gz")]
    print(json.dumps(rows,separators=(",",":")))
