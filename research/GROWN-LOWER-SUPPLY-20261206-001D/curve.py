"""Assemble the original-word size/step curve with exact and sampled denominators."""

from pathlib import Path
from collections import Counter
import gzip
import json


HERE = Path(__file__).resolve().parent
EPIC = HERE.name[:-1]
ROOT = HERE.parents[1]
ART = ROOT / "artifacts" / HERE.name / (HERE.name+"-E001_older_words")
B = ROOT / "research" / EPIC / "referee" / "interpolation"
SEEDS = (5078700923687054580,10215739220932528004,8199010456300486550)


def read(path):
    raw=path.read_bytes()
    return json.loads(gzip.decompress(raw) if path.suffix == ".gz" else raw)


def empty(size,stream):
    return {"size":size,"stream":stream,"seed":SEEDS[stream],"authority":"complete","signed":0,"blocked":0,
            "fraction":None,"minimum":{},"without_shared_original":{}}


def sampled(stream,size):
    target="thinned" if size>=80 else "39" if size==36 else str(size)
    doc=read(ART/f"sample_distance_stream-{stream}-{target}-at-8000000.json.gz")
    counts=doc["conditional_original_fraction"]
    def cell(values):
        return {"signed":values["signed"],"blocked":values["original_missing"],"fraction":values["missing_fraction"],
                "exact_95":values["exact_95"],"simultaneous_95":values.get("simultaneous_95")}
    total=cell(counts["all"])
    return {"size":size,"stream":stream,"seed":SEEDS[stream],"authority":"sample" if size!=36 else "same 39-name sample by transport",
            **total,"minimum":{k:cell(x) for k,x in counts["minimum"].items()},
            "without_shared_original":{k:cell(x) for k,x in counts["avoiding_shared_name"].items()}}


def exact_positive(size,stream,distances):
    cells={k:{"signed":v,"blocked":v,"fraction":1 if v else None} for k,v in distances.items()}
    total=sum(distances.values())
    return {"size":size,"stream":stream,"seed":SEEDS[stream],"authority":"complete" if size!=36 else "complete by transport from 39",
            "signed":total,"blocked":total,"fraction":1,"minimum":cells,"without_shared_original":cells}


def make():
    small=read(B/"series.json")
    rows=[empty(30,s) for s in range(3)]
    for cohort in small["cohorts"]:
        for x in cohort["cells"]:
            if x["status"]=="exhausted negative":
                rows.append(empty(cohort["size"],x["stream"]))
    first=read(HERE/"referee"/"complete_34.json.gz")
    bins=("0","1","2","3","4+","unreachable")
    at34=dict.fromkeys(bins,0)
    for family,steps,without_shared,full,count in first["distance_and_original_projection"]:
        assert not full and steps==without_shared
        at34[str(steps)]+=count
    assert sum(at34.values())==len(first["physical_matches"])
    rows.append(exact_positive(34,1,at34))
    full39=read(ART/"group_distance_2_39.json.gz")
    at39={}
    for key,cell in full39["by_minimum"].items():
        assert cell["signed_spellings"]==cell["banned_spellings"]
        at39["unreachable" if key=="infinite" else key]=cell["signed_spellings"]
    for size in (36,39):
        rows += [sampled(0,size),exact_positive(size,2,at39)]
    for stream,size in ((0,51),(2,51),(2,80),(0,81)):
        rows.append(sampled(stream,size))
    return sorted(rows,key=lambda x:(x["size"],x["stream"]))


def pair(row):
    n=row["signed"]
    return f"{row['blocked']:,}/{n:,}" if n else "—"


if __name__=="__main__":
    rows=make()
    assert len(rows)==26 and sum(r["signed"]==0 for r in rows)==17
    counts=Counter(row["size"] for row in rows if row["signed"])
    assert counts=={34:1,36:2,39:2,51:2,80:1,81:1}
    (HERE/"size_and_steps.json").write_text(json.dumps(rows,indent=2)+"\n")
    out=["# Older impossible words by original size, growth history and hidden steps apart","",
         "A blocked match already lacked at least one word on its measured original names before any upper birth. Every nominated signed original word had a completion. The columns headed 0, 1 and 2 count blocked matches out of the signed matches at that minimum, measured across the sixteen cross-parent pairs of hidden names. A dash means no signed denominator. Sampling weights each physical spelling equally within its own history.","",
         "| Names | History | Coverage | Blocked / signed | 95% interval for sampled fraction | 0 steps | 1 step | 2 steps |",
         "| ---: | --- | --- | ---: | --- | ---: | ---: | ---: |"]
    for row in rows:
        ci=row.get("exact_95")
        interval=f"{ci[0]:.2%}–{ci[1]:.2%}" if ci else "—"
        steps=[pair(row["minimum"].get(str(i),{"signed":0})) for i in range(3)]
        out.append(f"| {row['size']} | {row['stream']} | {row['authority']} | {pair(row)} | {interval} | "+" | ".join(steps)+" |")
    out.extend(["","The three registered history seeds, in order 0, 1 and 2, are 5078700923687054580, 10215739220932528004 and 8199010456300486550. History 1 exhausted the registered unit retry limit later. The size axis counts distinctions appearing in retained knots. Sizes 80 and 81 are the final thinned lowers. The two 36-name observations use the last native checkpoint before an independent knot introduced three fresh names. Those two rows reuse their respective 39-name catalogue or sample. Intermediate 35-name checkpoints were outside the stopped interpolation. [Retained growth stages](../"+EPIC+"B/size_curve.md) · [Exact 36-name comparison](../../proofs/"+EPIC+"T/"+EPIC+"T-P001_isolated_original/proof.md)",
        "","All fifteen smaller first-attained cells from 28 through 33 exhausted their signed menus. The two other 34-name histories also had no signed matches. On history 1 at 34, all twelve signed matches contain the old knot (3,32,67) in their measured originals. At 39 on history 2 the exact signed catalogue was already blocked at each of 0, 1 and 2 steps. The supplied two-copy control has full original projections at two steps, and a one-step paid control also has full projections. [34-name certificate](referee/complete_34.json.gz) · [Exact 39-name census](group_distance.md) · [Supplied controls](../"+EPIC+"Q/paid_check/analysis.md)",
        "","No signed observation was more than two steps apart. This is also an exact upper limit on every structurally aligned match of history 2 at 36/39. Removing the public original from the possible routes changed many individual step counts and no observed minimum. The archive carries both matrices for each physical observation, with exact binomial intervals for each sampled bin and a simultaneous-interval sensitivity. [Machine-readable curve](size_and_steps.json) · [Five fixed samples and physical records](../../experiments/"+EPIC+"D/"+EPIC+"D-E001_older_words/sample_distance_findings.md)",
        "","At size 80 the blocked fractions at 0, 1 and 2 steps are 92.72%, 79.07% and 92.11%. At size 81 they are 97.75%, 99.01% and 98.12%. The 80-name history has the most survivors at one step. Separation alone gives no decreasing curve across these histories. The same 51-name lower uses an old knot to obstruct one candidate and permits a paid candidate with two hidden names one step apart through that very knot. [Paid histories on the actual lowers](../"+EPIC+"/one_start.md)"])
    out.extend(["", "The two kinds of older impossibility are observable separately. A written original knot already occurred among the measured originals in 3,106,804 of the 3,127,874 blocked exact matches at 39. The remaining 21,070 needed an implied missing subword. In the samples of the two thinned lowers, 2,928 of 4,199 blocked matches at 80 and 3,689 of 4,255 at 81 needed such an implication. A missing word derived from several knots can be checked in the saved original roster. These counts establish which certificates suffice, without identifying a unique forcing route for every word. [Five per-history certificate inventories](../../artifacts/"+EPIC+"D/"+EPIC+"D-E001_older_words/sample_distance_summary.json)"])
    (HERE/"size_and_steps.md").write_text("\n".join(out)+"\n")
