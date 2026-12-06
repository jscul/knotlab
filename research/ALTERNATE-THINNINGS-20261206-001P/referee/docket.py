"""Independent exact projection of the fixed residual sixteen-knot systems and mandatory coarse checks."""

from collections import Counter
from functools import lru_cache
from hashlib import sha256
from itertools import chain, combinations, product
from pathlib import Path
from time import process_time
import gzip
import json

from pysat.solvers import Cadical195
from semantics import formula, project, table, two_knot_certificate


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
SIX="SIXTEEN-CAUSES-20261206-001"
UPSTREAM=ROOT/"artifacts"/(SIX+"A")/(SIX+"A-E001_sixteen_roles")
GROWTH=ROOT/"artifacts/GROWN-LOWER-SUPPLY-20261206-001B/GROWN-LOWER-SUPPLY-20261206-001B-E001_size_and_supply/growth-2.json"
COARSE=ROOT/"artifacts/GROWN-RECURSION-20261205-001J/GROWN-RECURSION-20261205-001J-E001_unselected/donors/group-0.json"
OLD=ROOT/"research"/SIX/"thinning/required_causes.json"
LABELS=("no one- or two-row certificate in the required sixteen","one retained cause","two retained causes")


def read(path):
    raw=path.read_bytes()
    return json.loads(gzip.decompress(raw) if path.suffix==".gz" else raw)


def compact(x):
    return json.dumps(x,separators=(",",":")).encode()


def parts(row,lookup):
    proof=row["proof"]
    measured=frozenset(lookup[n] for n,b in proof["signed_original_pins"])
    feeds=tuple((p["family"],None if p["replaced_original"] is None else lookup[p["replaced_original"]],
                 tuple(lookup[n] for n in first["public"]),first["word"],
                 lookup[f["measured"]],lookup[f["hidden"]],f["lower_index"])
                for p in proof["parents"] for first in p["first_joins"] for f in first["feeds"])
    cuts=frozenset(f[-1] for f in feeds)
    assert len(cuts)==len(feeds)==8 and cuts=={c["lower_index"] for c in proof["cut_originals_hex"]}
    return tuple(proof["physical_variant_indices"]),measured,cuts,feeds


class Mandated:
    def __init__(self,coarse,physical):
        self.coarse=coarse; self.physical=physical
        self.board=Cadical195()
        self.base_selector=128
        for i in range(27):
            majority=82+i
            for a,b in combinations(range(3*i+1,3*i+4),2):
                self.board.add_clause([-a,-b,majority])
                self.board.add_clause([a,b,-majority])
        for row in coarse:
            for polarity in (1,-1):
                self.board.add_clause([polarity*(82+v) for v in row])
        for idx,row in enumerate(physical):
            for signed in formula([row]):
                self.board.add_clause([-self.base_selector-idx,*signed])
        self.coarse_projection=lru_cache(maxsize=None)(self.test_coarse)

    def test_coarse(self,axes):
        coarse_full=set(tuple(w) for w in table(self.coarse,axes))
        if len(coarse_full)==1<<len(axes):
            return None
        return next(w for w in product((0,1),repeat=len(axes)) if w not in coarse_full)

    def signed(self,cuts,fixed):
        result=[]
        for s in (0,1):
            pins=[(v+1)*(1 if b^s else -1) for v,b in fixed]
            val=self.board.solve(assumptions=[self.base_selector+i for i in cuts]+pins)
            if val:
                model={x-1 for x in self.board.get_model() if x>0}
                assert all(0<sum(v in model for v in self.physical[i])<3 for i in cuts)
                majority={i for i in range(27) if sum(v in model for v in range(3*i,3*i+3))>=2}
                assert all(0<sum(v in majority for v in k)<3 for k in self.coarse)
                assert all((v in model)==bool(b^s) for v,b in fixed)
            result.append(val)
        assert result[0]==result[1]
        return result[0]


def identity_example(left,right,raw,coupon):
    name,opposite=left[1],right[1]; together=name|opposite; rows=[]
    for family,dropped,public,word,m,h,cut in left[3]:
        source=raw[cut]
        deficit=sorted(set(source)-name)
        donors=coupon[m,h]
        hit=h in opposite
        if not hit and not set(source)<=together:
            continue
        rows.append({"family":family,"dropped_original":dropped,"source_public":public,"local_public_word":word,
                     "m":m,"h":h,"other_measures_h":hit,"own_measures_h":h in name,"m_in_union":m in together,
                     "fully_measured_cause":set(source)<=together,"cause":source,"cause_index":cut,"own_missing":deficit,
                     "root_payer_visible":{m,h}<=together,"all_payer_donors":donors,
                     "fully_measured_payer_donors":[raw[i] for i in donors if set(raw[i])<=together]})
    return rows


def run():
    started=process_time()
    en=read(UPSTREAM/"enrollment.json.gz");scan=read(UPSTREAM/"scan.json.gz")
    h=read(GROWTH);snap,=[v for v in h["snapshots"] if v["target_sizes"]==["thinned"]]
    names=snap["physical_name_for_original_index"]
    base=tuple(tuple(names[v] for v in row) for row in en["base"])
    assert tuple(tuple(names[v] for v in row) for row in snap["roster"])==base
    assert all(tuple(k) in map(tuple,h["all_retained_raw_knots"]) for k in base)
    roles={}
    for row in en["old_roles"]+en["new_roles"]:
        val=parts(row,names); assert val[0] not in roles; roles[val[0]]=val
    paid=sorted(tuple(x["proof"]["physical_variant_indices"]) for x in en["old_roles"] if x["old_paid_status"]=="existence_witness")
    old=sorted(tuple(x["proof"]["physical_variant_indices"]) for x in en["old_roles"] if x["old_paid_status"]!="existence_witness")
    new=sorted(tuple(x["proof"]["physical_variant_indices"]) for x in en["new_roles"])
    scheduled=( (a,b) for a,b in chain(product(paid,new),product(old,new),combinations(new,2))
               if len(roles[a][1]&roles[b][1])==1 and roles[a][2].isdisjoint(roles[b][2]))
    cq=read(COARSE)
    coarse=tuple(tuple(k) for k in cq["base"])
    assert len(coarse)==h["coarse_knots"] and sha256(compact(coarse)).hexdigest()==cq["base_sha256"]==h["coarse_sha256"]
    raw=Mandated(coarse,base); coupons={}
    for r in roles.values():
        for _,_,_,_,m,hid,_ in r[3]:
            c=tuple(i for i,k in enumerate(base) if m in k and hid in k)
            assert c
            coupons[m,hid]=c
    signed=Counter(); examples={}; contingency=Counter(); joint_status=Counter(); antecedent_overlap=Counter()
    origin=Cadical195(bootstrap_with=formula(base))
    @lru_cache(maxsize=None)
    def check_source(public,word,m,h):
        # The locally enrolled orientation sets m and h to one. Check both signs
        # and the nonemptiness of the required setting on the original stage.
        for flip in (0,1):
            lead=[(v+1)*(1 if int(bit)^flip else -1) for v,bit in zip(public,word,strict=True)]
            lead.append((m+1)*(-1 if flip else 1))
            assert origin.solve(assumptions=lead+[(h+1)*(-1 if flip else 1)])
            assert not origin.solve(assumptions=lead+[(h+1)*(1 if flip else -1)])
        return True
    archive=sha256(); residual=sha256()
    retained=[]; registered=read(OLD)["new_eligible_prefix"]
    pilot=None; est=None; counts=Counter()
    for row,pos in zip(scan["eligible_pairs"][:50_000],range(1,50_001),strict=True):
        a,b=next(scheduled)
        assert a==tuple(row[2]) and b==tuple(row[3])
        left,right=roles[a],roles[b]
        observed=tuple(sorted(left[1]|right[1]))
        ids=sorted(left[2]|right[2]); knots=tuple(base[i] for i in ids)
        class_id,local=two_knot_certificate(knots,observed)
        why=[ids[i] for i in local]
        archive.update(compact([[a,b],LABELS[class_id],why])+b"\n")
        counts[class_id]+=1
        hit=any(f[-2] in right[1] for f in left[3]) or any(f[-2] in left[1] for f in right[3])
        complete_cause=(class_id==1)
        key=f"hidden_cross_{int(hit)}_designated_row_{int(complete_cause)}"
        contingency[key]+=1
        if key not in examples:
            examples[key]={"eligible_rank1":pos,"id_pair":[a,b],"physical_measured":[sorted(left[1]),sorted(right[1])],
                           "physical_causes":{i:base[i] for i in ids},
                           "sourced_feeders":[identity_example(left,right,base,coupons),identity_example(right,left,base,coupons)]}
        if class_id:
            continue
        if not retained: pilot=process_time()
        result,partial,steps=project(knots,observed)
        signed["sixteen_"+result]+=1
        if len(retained)==31:
            est=(process_time()-pilot)*1414/32
            print("32 residual exact projections plus signed mandatory tests; projected CPU s",round(est,2),flush=True)
            assert est<600
        panel=scan["original_projections"][row[5]]
        assert tuple(names[n] for n in panel["axes"])==observed
        frag=tuple((names[n],z) for n,z in panel["forbidden_pins"])
        full=tuple(zip(observed,map(int,panel["full_missing_word"]),strict=True))
        assert set(frag)<=set(full)
        # Degrees are numbers of distinct observed raw children in each disjoint coarse block.
        degrees=Counter(n//3 for n in observed)
        t=tuple(sorted(i for i,v in degrees.items() if v>=2))
        missing=raw.coarse_projection(t)
        direct=next((k for k in coarse if set(k)<=set(t)),None)
        if direct: assert missing is not None
        coarse_word=None
        if missing is not None:
            prescribed=dict(zip(t,missing,strict=True))
            coarse_word=tuple((n,prescribed[n//3]) for n in observed if n//3 in prescribed)
            assert not raw.signed((),coarse_word)
        c_f=raw.signed((),full); both_f=raw.signed(ids,full); core_f=raw.signed(ids,frag)
        if not c_f: assert missing is not None
        if not core_f: assert not both_f
        if not c_f: assert not both_f
        signed["coarse_alone_has_a_missing_word"]+=missing is not None
        signed["coarse_alone_contains_visible_majority_sextet"]+=direct is not None
        signed["coarse_alone_already_forbids_archived_full_word"]+=not c_f
        signed["coarse_plus_sixteen_forbids_archived_full_word"]+=not both_f
        signed["coarse_plus_sixteen_forbids_archived_partial_certificate"]+=not core_f
        crucial=result=="missing" or missing is not None or not both_f
        signed["blocked_on_every_lawful_thinning_by_these_tests"]+=crucial
        usable=[]; merged=set(observed)
        for side,other in ((left,right),(right,left)):
            for family,dropped,public,word,m,hid,ci in side[3]:
                if not {*public,m,hid}<=merged:
                    continue
                assert check_source(public,word,m,hid)
                usable.append({"side":"first" if side is left else "second","family":family,"cut":ci,
                               "public":public,"word":word,"m":m,"h":hid,"h_in_opposite":hid in other[1],
                               "h_in_own":hid in side[1],"m_in_own":m in side[1],"dropped":dropped})
        cross=any(v["h_in_opposite"] for v in usable)
        antecedent_overlap[crucial,bool(usable),cross]+=1
        signed["has_a_verified_source_with_visible_antecedent_and_hidden"]+=bool(usable)
        signed["such_a_source_has_physical_hidden_in_opposite_measurements"]+=cross
        signed["either_order_independent_original_or_same_source_obstruction"]+=crucial or bool(usable)
        joint_status[(result,bool(missing),not both_f)]+=1
        record={"eligible_rank1":pos,"physical_spelling_pair":[a,b],"cause_indices0":ids,
                "measured_raw":observed,"sixteen_only":result,"sixteen_forbidden_partial":partial,
                "elimination":steps,"coarse_threshold_indices":t,"coarse_missing_word":missing,"coarse_direct_triple":direct,
                "earlier_forbidden_subword":frag,"earlier_full_word":panel["full_missing_word"],
                "coarse_allows_earlier_full":c_f,"coarse_and_sixteen_allow_earlier_full":both_f,
                "coarse_and_sixteen_allow_earlier_partial":core_f,"actual_sources_with_all_antecedents_and_h_visible":usable}
        retained.append(record)
        residual.update(compact([pos,a,b,ids,observed])+b"\n")
    assert len(retained)==1414 and archive.hexdigest()==registered["ordered_digest"]
    assert {LABELS[i]:n for i,n in counts.items()}==registered["counts"]
    raw.board.delete(); origin.delete()
    heavy=HERE/"systems.json.gz"
    heavy.write_bytes(gzip.compress(compact(retained),mtime=0))
    return {"seal":"29611abc0b","source_lower_raw_sha256":sha256(GROWTH.read_bytes()).hexdigest(),
            "input_scan_sha256":sha256((UPSTREAM/"scan.json.gz").read_bytes()).hexdigest(),
            "input_enrollment_sha256":sha256((UPSTREAM/"enrollment.json.gz").read_bytes()).hexdigest(),
            "first_50000_digest_and_old_certificates":archive.hexdigest(),"residual_roles_and_names_digest":residual.hexdigest(),
            "first_50000_by_short_obstruction":{LABELS[i]:n for i,n in counts.items()},"first_50000_contingency":contingency,
            "selected_native_contingency_examples":examples,"all_1414":signed,
            "original_and_source_obstruction_overlap":[[coarse,role,cross,k] for (coarse,role,cross),k in sorted(antecedent_overlap.items())],
            "distinct_local_source_implications_rechecked_on_intact_165_both_signs":check_source.cache_info().currsize,
            "joint_classes":[[result,coarse,earlier,n] for (result,coarse,earlier),n in sorted(joint_status.items())],
            "systems_file_sha256":sha256(heavy.read_bytes()).hexdigest(),"first_32_projected_seconds":round(est,3),
            "cpu_seconds_including_archived_order":round(process_time()-started,3)}


if __name__=="__main__":
    report=run()
    (HERE/"docket.json").write_text(json.dumps(report,indent=2)+"\n")
    print(report["all_1414"],report["first_50000_contingency"],flush=True)
