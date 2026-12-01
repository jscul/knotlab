"""Replay both unrestricted searches and compare the two state enumerations."""
import argparse
import json
from pathlib import Path
from subprocess import PIPE, run
from time import perf_counter


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary",type=Path,required=True)
    parser.add_argument("--reference",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--pilot",action="store_true")
    args=parser.parse_args()
    started=perf_counter()
    reference=json.loads(args.reference.read_text())
    result={}
    for shared,mode in ((2,"global"),(1,"globalsign")):
        command=[args.binary,mode]
        if args.pilot:
            command.append("3")
        output=run(command,stdout=PIPE,check=True,text=True).stdout.splitlines()
        seen=[line.split() for line in output if line.startswith(f"unrestricted_{shared} ")]
        key=f"shared_{shared}_blocks"
        depths=[int(parts[2]) for parts in seen]
        assert depths==reference[key]["counts_by_first_depth"]
        assert not any(line.startswith("FOUND_") for line in output)
        row=dict(counts_by_first_depth=depths,states=int(seen[-1][3]))
        assert row["states"]==sum(depths)
        if args.pilot:
            assert "prefix_only" in output and not reference[key]["saturated"]
        else:
            done,=[l.split() for l in output if l.startswith(f"all_unrestricted_{shared}_accounted")]
            row["accepts"]=int(done[-1])
            assert row["states"]==reference[key]["states"]
            assert row["accepts"]==reference[key]["recognized"] and reference[key]["other"]==0
        result[key]=row
    result["runtime_seconds"]=round(perf_counter()-started,4)
    args.output.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result))

if __name__=="__main__":
    main()
