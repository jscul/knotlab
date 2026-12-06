"""Verify the common four-original obstruction in the first eight signed supply witnesses."""
import gzip
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

from lower_supply import ARTIFACTS, Snapshot, projection


def verify():
    data=(ARTIFACTS/"spread_0_51.json.gz").read_bytes()
    claims=json.loads(gzip.decompress(data))["passing_candidates"]
    assert len(claims)==8
    raw=next(r for r in json.loads((ARTIFACTS/"growth-0.json").read_bytes())["snapshots"] if 51 in r["target_sizes"])
    board=Snapshot(raw)
    archive=Path(__file__).with_name("four_obstructions.json.gz")
    record=next(r for r in json.loads(gzip.decompress(archive.read_bytes())) if r["stream"]==0 and r["level"]==51)
    original=(6,7,27,34)
    rows=(board.roster[69],board.roster[86])
    assert rows==((7,34,67),(6,27,67))
    missing=set(product((0,1),repeat=4))-projection(board.roster,original)
    assert missing=={(0,1,0,1),(1,0,1,0)}
    for i in range(4):
        assert len(projection(board.roster,original[:i]+original[i+1:]))==8
    cells={}
    for item in claims:
        pinned=dict(board.pins(item["original_projection"]["absent"]))
        assert tuple(pinned[v] for v in original) in missing
        panel=tuple(sorted(pinned))
        local=[(t,direct) for t,_,direct in record["four_name_exclusions"] if set(t)<=pinned.keys()]
        cells.setdefault(panel,{"exact_four_name_exclusions":len(local),"direct_two_row_exclusions":sum(d for _,d in local),"cases":[]})["cases"].append(item["case_id"])
        assert set(pinned)==dict(board.pins(item["signed_original_pins"])).keys()
        assert set.union(*(set(board.pins(p["original_pins"])) for p in item["parents"]))==set(board.pins(item["signed_original_pins"]))
    board.close()
    return {"certificate_sha256":sha256(data).hexdigest(),"source_rows":rows,"obstruction_names":original,
            "absent_signs":sorted(missing),"each_three_name_projection":8,"original_settings":[{"physical_names":q,**v} for q,v in cells.items()]}


if __name__=="__main__":
    print(json.dumps(verify(),separators=(",",":")))
