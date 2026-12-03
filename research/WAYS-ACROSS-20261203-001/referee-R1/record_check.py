"""Audit saved profiles, summary bookkeeping and the scope of the reported readings."""
from collections import Counter, defaultdict
import gzip
from itertools import accumulate
import json
from math import pi, tan
from pathlib import Path
from time import perf_counter

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent


def read(name):
    return json.loads((STUDY / name).read_text())


def audit(stages):
    size = Counter()
    splits = Counter()
    same = Counter()
    alternatives = Counter()
    comparison = Counter()
    alternate_widths = Counter()
    token_ranges = defaultdict(set)
    balanced_examples = {}
    singletons = []
    holder_example = None
    dense = defaultdict(set)
    offsets = Counter()
    for r in stages:
        s = r["round"] - 1
        size["stage readings"] += 1
        size["formally missing stages"] += int("not reached" in r)
        if "not reached" in r:
            continue
        if r["parts"] > 1:
            good, tested = r["P6 parts read from an end: near = far = e + 1"]
            splits["part observations"] += r["parts"]
            splits["ends satisfying chain count"] += good
            splits["ends tested"] += tested
            if tested != 2*r["parts"]:
                singletons.append([r["start"], r["law"], r["round"], r["part sizes"], good, tested])
        for label, ent in r["sources"].items():
            p = ent["profile"]
            D = len(p)-1
            cumul = list(accumulate(p, initial=0))
            total = cumul[-1]
            assert total == r["members in the largest part"] and p[0] == 1
            size["source profiles"] += 1
            assert len(ent["near, far, widest by e"]) == D+1
            for e, nf in enumerate(ent["near, far, widest by e"]):
                width = e+1
                n = cumul[width]
                f = total-cumul[D-e]
                widest = max(b-a for a,b in zip(cumul, cumul[width:]))
                assert [e,n,f,widest] == nf
                size["profile windows agreeing"] += 1
                if r["law"] == "L0" and r["m"] and r["parts"] == 1:
                    if label.startswith("balanced"):
                        if 0 < e < D:
                            sign = "far < near" if f < n else "far > near" if f > n else "far = near"
                            comparison[sign] += 1
                            if 2*e < D:
                                alternate_widths["widest > near" if widest>n else "widest = near"] += 1
                            if (r["start"],r["round"],e) == ("census:19",40,6):
                                balanced_examples["three chains, round 40, six steps"] = {
                                    "source":label,"D":D,"e":e,"near":n,"far":f,"widest":widest,
                                    "start steps for all maximizing windows":[i for i in range(len(p)-e)
                                                                            if cumul[i+width]-cumul[i]==widest]}
                            if 2*e < D:
                                comparison["disjoint positive " + sign] += 1
                            if sign == "far > near" and sign not in balanced_examples:
                                balanced_examples[sign] = [r["start"],r["round"],label,e,D,n,f]
                    if label.startswith("extra ") and "holder" not in label and 0<e<D:
                        # The window that ends one step before D omits the other extras.
                        matches = widest == total - cumul[D-e-1] - (r["m"]-1)
                        same["end one short maximizes" if matches else "fails"] += 1
                        if not matches:
                            offsets[D-e] += 1
            if r["law"] == "L0" and r["parts"] == 1 and "holder" in label and holder_example is None:
                holder_example = [r["start"],r["round"],label,p]
            if label.startswith("extra") and "holder" not in label and not r["m"] and r["parts"] == 1:
                token_ranges[(r["row"],r["law"])].add(tuple(p[:8]))
                if r["law"] == "L0":
                    for e in [2,5,8,11]:
                        if e<=D:
                            _,n,f,_=ent["near, far, widest by e"][e]
                            dense[(r["row"],r["round"],e)].add(round(f*e/(n*s),5))
        if r["law"] == "L0" and r["m"] and r["parts"] == 1:
            for label, ent in r["sources"].items():
                if label.startswith("extra ") and "holder" not in label:
                    assert ent["profile"][2]+2 == r["m"]+1  # N(2) = 1 + 1 + p[2]
                    alternatives["N(2) minus one equals the number of chains"] += 1
    return {"counts":size,"split parts":splits,"parts without two tested ends":singletons,
            "balanced ordinary whole m-term stages, all 0 < e < D":comparison,
            "balanced examples":balanced_examples,"balanced widest, positive disjoint near and far windows":alternate_widths,"widest ordinary extra member":same,
            "widest disagreement by D minus e":offsets,"two-step recovery comparison":alternatives,
            "holder-step profile showing missing odd counts":holder_example,
            "ordinary dense far/near times e/s":{str(k):sorted(v) for k,v in dense.items()},
            "whole dense source profile first eight":{str(k):sorted(v) for k,v in token_ranges.items()}}


def main():
    start = perf_counter()
    with gzip.open(STUDY/"a.json.gz","rt") as stream:
        stages=json.load(stream)
    pilot_start=perf_counter()
    audit(stages[:4])
    pilot_elapsed=perf_counter()-pilot_start
    full_start=perf_counter()
    evidence=audit(stages)
    full_elapsed=perf_counter()-full_start
    summary=read("summary.json")
    for label,filename in [("Part B","b.json"),("Part B, first run (four-chain roster at round 32)","b_round32.json"),("Part C","towers.json")]:
        assert summary[label] == read(filename)
    b=read("b.json")
    evidence["fit tolerance"] = {
        entry["structure"]:{key:round(values["D_return, step-by-step"]-dim,6)
                            for key,values in entry["sources"].items()}
        for dim,entry in zip((2,3),b[:2])}
    evidence["stored summary"]={"raw B, original B and C are exactly copied":True,
            "stale label":next(k for k in summary if "and the limit 3/a^2 = 300" in k),
            "stale label finite value":next(v for k,v in summary.items() if "and the limit 3/a^2 = 300" in k),
            "fixed-share four-chain limit at 1/10":(10**3-9**3),
            "rods at one degree under uniform orientation":1/tan(pi/360)}
    evidence["timing seconds"]={"pilot four stages":pilot_elapsed,"full profile audit":full_elapsed,
                                "whole script":perf_counter()-start}
    (HERE/"record_counts.json").write_text(json.dumps(evidence,indent=2)+"\n")


if __name__ == "__main__":
    main()
