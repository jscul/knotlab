"""Read-only checks of the other leaves' released original-count and prediction summaries."""

from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import chain, combinations, product
import gzip
import json

from replay import HERE, ROOT, PREVIOUS


def load(path):
    raw = path.read_bytes()
    return json.loads(gzip.decompress(raw) if path.suffix == ".gz" else raw)


def one(mask):
    return mask and not mask & (mask-1)


def names_mask(names):
    return sum(1 << v for v in set(names))


def supports(certificate, base):
    laws = [base[i] for i in certificate["lower_indices"]]
    fixed = dict(certificate["forbidden_pins"])
    assert set(fixed) <= set(certificate["axes"]) and len(laws) in (1,2)
    remaining = set(v for row in laws for v in row) - fixed.keys()
    assert len(remaining) == len(laws)-1
    for sign in (0,1):
        for bits in product((0,1),repeat=len(remaining)):
            assignment = {n:b^sign for n,b in fixed.items()} | dict(zip(remaining,bits,strict=True))
            assert any(len({assignment[n] for n in row}) == 1 for row in laws)


def supply():
    leaf = ROOT/"artifacts/SIXTEEN-CAUSES-20261206-001A/SIXTEEN-CAUSES-20261206-001A-E001_sixteen_roles"
    enrolled = load(leaf/"enrollment.json.gz")
    scanned = load(leaf/"scan.json.gz")
    def role(observation):
        r = observation["proof"]
        idx = tuple(r["physical_variant_indices"])
        measured = names_mask(dict(r["signed_original_pins"]))
        causes = [f["lower_index"] for s in r["parents"] for j in s["first_joins"] for f in j["feeds"]]
        assert len(set(causes)) == 8
        return idx,measured,names_mask(causes)
    old,new = [[role(s) for s in enrolled[k]] for k in ("old_roles","new_roles")]
    assert len({r[0] for r in old+new}) == len(old)+len(new) == 2401
    populations = Counter()
    for a,b in chain(product(old,new),combinations(new,2)):
        populations["total"] += 1
        if one(a[1]&b[1]):
            populations["one_shared"] += 1
            if not a[2]&b[2]:
                populations["one_shared_sixteen_distinct"] += 1
    physical = Counter(r[5] for r in scanned["eligible_pairs"])
    records = scanned["original_projections"]
    classes = Counter()
    for i, certificate in enumerate(records):
        supports(certificate,enrolled["base"])
        assert physical[i] == certificate["eligible_physical_pair_multiplicity"]
        classes[certificate["cause"]] += physical[i]
    assert populations["one_shared_sixteen_distinct"] == sum(classes.values())
    assert populations["total"] == scanned["counts"]["physical_pairs_reached"]
    assert populations["one_shared"] == scanned["counts"]["one_shared_measured_original"]
    assert all(n == scanned["counts"][kind] for kind,n in classes.items())
    return {"old_spellings":len(old),"new_spellings":len(new),"pair_counts":populations,
            "distinct_rejected_original_panels":len(records),"physical_rejections":classes,
            "scan_sha":sha256((leaf/"scan.json.gz").read_bytes()).hexdigest()}


def mean(values):
    entries = list(values)
    return sum(entries,Fraction())/len(entries)


def statistic():
    earlier = load(PREVIOUS/"target_context_39.json")
    small = earlier["complete_1_34"]
    large = earlier["complete_2_39"]
    names_by_frame = {(1,34):small, (2,39):large}
    for name, result in earlier["five_sampled_frames"].items():
        history, marker = name.split("-")
        n = 80 if name=="2-thinned" else 81 if name=="0-thinned" else int(marker)
        names_by_frame[int(history),n] = result
    rows = {}
    for stream,n in names_by_frame:
        origin = next((ROOT/"artifacts/GROWN-LOWER-SUPPLY-20261206-001B").glob(f"*/growth-{stream}.json"))
        growth = load(origin)
        if n in (80,81):
            snap, = [s for s in growth["snapshots"] if "thinned" in s["target_sizes"]]
            rules = {tuple(row) for row in snap["roster"]}
        else:
            seen=set()
            rules=set()
            for row in growth["all_retained_raw_knots"]:
                seen.update(row)
                rules.add(tuple(row))
                if len(seen) == n:
                    break
            assert len(seen) == n
        evidence = names_by_frame[stream,n]
        y = Fraction(evidence["any_original_word_blocked_on_unaltered_roster"],evidence["n"])
        rows[stream,n]=(n,Fraction(len(rules),n),y)
    target_path = next((ROOT/"artifacts/SIXTEEN-CAUSES-20261206-001C").glob("*/result.json"))
    reference = load(target_path)["fits"]
    matched = {}
    for idx,name in ((0,"names"),(1,"density"),(2,"zero_change")):
        losses=[]
        for hold in (0,2):
            other=2-hold
            def change(g,axis):
                return rows[g,51][axis]-rows[g,39][axis]
            expected = 0 if idx==2 else change(other,2)*change(hold,idx)/change(other,idx)
            losses.append((change(hold,2)-expected)**2)
        mse=mean(losses)
        assert abs(float(mse)-reference["matched_change"]["directional"][name]["mean_squared_error"]) < 1e-15
        matched[name]=str(mse)
    nearest={}
    for idx,name in ((0,"names"),(1,"density"),(2,"other_history_mean")):
        scored={}
        for (h,n), target in rows.items():
            training={k:r for k,r in rows.items() if k[0]!=h}
            if idx==2:
                estimate=mean(mean(r[2] for (g,_),r in training.items() if g==t) for t in {z[0] for z in training})
            else:
                nearest_gap = min(abs(r[idx]-target[idx]) for r in training.values())
                estimate=mean(r[2] for r in training.values() if abs(r[idx]-target[idx])==nearest_gap)
            scored[h,n]=(estimate-target[2])**2
        mse=mean(mean(s for (g,_),s in scored.items() if g==h) for h in {g for g,_ in scored})
        official=reference["nearest_other_history"]["include_thinned__include_34__unique_frames"][name]
        assert abs(float(mse)-official["mean_squared_error"]) < 1e-15
        nearest[name]=str(mse)
    return {"source_frames":[[h,n,str(ratio),str(y)] for (h,n),(_,ratio,y) in sorted(rows.items())],
            "equal_history_matched_mse":matched,"equal_history_nearest_mse":nearest,
            "published_result_sha":sha256(target_path.read_bytes()).hexdigest()}


if __name__=="__main__":
    results={"A_structure_and_one_or_two_knot_proofs":supply(),"C_density_statistic":statistic()}
    (HERE/"parallel_checks.json").write_text(json.dumps(results,indent=2)+"\n")
    print(results["A_structure_and_one_or_two_knot_proofs"]["pair_counts"])
