"""Check the measured four-name relations through the public KnotLab entry point."""
from argparse import ArgumentParser
import json
import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SCOPE = HERE.parent.name
OUT = ROOT / "artifacts" / SCOPE / (SCOPE + "-E001_free")
SOURCE = (46,4,44,25)


def check(axes, slot, words):
    names = [f"d{v}" for v in axes]
    clauses = [" ".join("~" + v if bit == "1" else v for v,bit in zip(names,word,strict=True)) for word in words]
    formula = ";".join(clauses)
    command = [sys.executable,"-B","-m","knotlab","check","--cnf",formula,"--loops",*(n for i,n in enumerate(names) if i!=slot),
               "--contact",names[slot],"--json"]
    data = json.loads(subprocess.check_output(command, cwd=ROOT, env={**os.environ,"PYTHONPATH":str(ROOT/"tools")}))
    assert data["is_knot"] and data["invisible_in_parts"] and data["coexistence"] and len(data["allowed"]) == 14
    return {"axes":axes,"holder":axes[slot],"missing_words":words,"measured_projection_as_cnf":formula,"canonical":data}


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--source-only",action="store_true")
    args=parser.parse_args()
    out={"source":check(SOURCE,0,["0001","1110"]),"observed":[],"verified_alternatives":[]}
    if not args.source_only:
        summary=json.loads((OUT/"summary.json").read_bytes())
        for row in summary["candidates"]:
            out["observed"].append({"stream":row["stream"],"birth":row["birth"],**check(row["axes"],row["slot"],row["words"])})
        if (HERE/"result.json").exists():
            seen=set()
            for row in json.loads((HERE/"result.json").read_bytes())["passing"]:
                key=(row["stream"],row["birth"],tuple(row["knot"]),row["slot"],row["holder"])
                if key not in seen:
                    out["verified_alternatives"].append({"stream":row["stream"],"birth":row["birth"],"knot":row["knot"],
                                                     **check(row["axes"],row["slot"],row["words"])})
                    seen.add(key)
        (HERE/"relations.json").write_text(json.dumps(out,indent=2)+"\n")
    print(f"Canonical relations checked: source plus {len(out['observed'])} observed and {len(out['verified_alternatives'])} alternative readings.")


if __name__=="__main__":
    main()
