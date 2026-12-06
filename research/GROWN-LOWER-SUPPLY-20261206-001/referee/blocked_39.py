"""Literal independent check of the first signed A/A original panel and the old-word reimposition."""
import gzip
from hashlib import sha256
from itertools import product
import json

from lower_supply import ARTIFACTS, Snapshot, projection


def verify():
    path=ARTIFACTS/"grouped_stream2_39_original_panels.json.gz"
    data=path.read_bytes()
    receipt=json.loads(gzip.decompress(data))
    raw=next(r for r in json.loads((ARTIFACTS/"growth-2.json").read_bytes())["snapshots"] if 39 in r["target_sizes"])
    board=Snapshot(raw)
    item=next(row for row in receipt["passing_candidates"] if row["rank"]==6242023499)
    common=dict(board.pins(item["signed_original_pins"]))
    axes=tuple(common)
    admitted=projection(board.roster,axes)
    words=set(product((0,1),repeat=len(axes)))
    missing=words-admitted
    assert len(admitted)==572 and min(missing)==tuple(map(int,"00000001000"))
    codes=sorted("".join(map(str,w)) for w in admitted)
    a,b=map(set,(board.roster[31],board.roster[36]))
    assert a&b=={5} and a^b=={30,31,60,61} and a^b<=set(axes)
    parents=item["parents"]
    old_right=dict(board.pins(parents[1]["old_original_pins"]))
    missing_right=board.labels[parents[1]["replaced_original"]]
    assert missing_right==33 and common[missing_right]==old_right[missing_right]==1
    assert all(common[n]==value for n,value in old_right.items())
    assert missing_right in dict(board.pins(parents[0]["original_pins"]))
    board.close()
    return {"case":item["case_id"],"receipt_sha256":sha256(data).hexdigest(),"raw_original_panel":axes,
            "physical_original_allowed":len(admitted),"physical_original_missing":len(missing),
            "allowed_words_sha256":sha256(" ".join(codes).encode()).hexdigest(),
            "first_missing":"".join(map(str,min(missing))),"direct_four_name_obstruction_rows":[sorted(a),sorted(b)],
            "old_missing_right_word_reinstated_by_left":sorted(old_right.items()),"missing_right_name":missing_right}


if __name__=="__main__":
    print(json.dumps(verify(),separators=(",",":")))
