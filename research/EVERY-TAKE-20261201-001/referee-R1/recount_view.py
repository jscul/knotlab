"""Read the independent stage inventory during a run or after consolidation."""
import argparse
import base64
import gzip
import json
from pathlib import Path
import zlib

HERE=Path(__file__).resolve().parent


def results(run):
    records={}
    with (run/"results.jsonl").open() as stream:
        for line in stream:
            try:
                row=json.loads(line)
            except json.JSONDecodeError:
                continue
            if row["status"]=="ok":
                records[row["case"]]=row
    for row in records.values():
        yield from json.loads(zlib.decompress(base64.b64decode(row["result"]["records"])))


def expanded(row, archives):
    basis, needed, packed = row["inv"]
    return dict(stage=archives[row["archive"]][row["index"]]["stage"],n_start=row["n_start"],
                refs=row["refs"],triples=[[basis[a],basis[b],basis[c]] for a,b,c,*_ in packed],
                sign_blocks=row["sign_blocks"], sign_pairs=row["sign_pairs"],
                share_two=row["share_two"], disjoint=row["disjoint"])


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("runs",nargs="+",type=Path);p.add_argument("--sign-out",required=True,type=Path)
    args=p.parse_args()
    archives={x:[json.loads(s) for s in gzip.open(HERE/f"replay_stages_{x}.jsonl.gz","rt")]
              for x in ("stored","signs","other")}
    with gzip.open(args.sign_out,"wt",compresslevel=4) as out:
        for run in args.runs:
            for r in results(run):
                if r["sign_pairs"]:
                    out.write(json.dumps(expanded(r,archives),separators=(",",":"))+"\n")


if __name__=="__main__":
    main()
