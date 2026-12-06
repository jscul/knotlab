"""Check one positive-support path from the observed 58 using only previously sealed writes."""
from argparse import ArgumentParser
from fractions import Fraction
import gzip
from hashlib import sha256
from itertools import combinations
import json
from math import log10,prod
from pathlib import Path

import access


def as_ratio(x):
    return [x.numerator,x.denominator]


def path_weight(stage,knot,payer,third):
    n=1+max(max(k) for k in stage)
    donors=[i for i,s in enumerate(stage) if set(payer)<=set(s)]
    held=sorted({p for s in stage for p in combinations(s,2)})
    access.need(donors and len(set(knot))==3 and tuple(sorted((*payer,third)))==knot and knot not in stage and third<=n,
                "An alleged elementary raw choice cannot occur")
    branch="fresh" if third==n else "old"
    pair_mass=Fraction(1,len(held))
    p_old=Fraction(9,10)
    old_binary=Fraction.from_float(0.9)
    def elementary(p):
        return pair_mass*((1-p) if third==n else p/n)
    return {"width":n,"distinct_held_pairs":len(held),"donor_indices":donors,"third_status":branch,
            "ideal_raw_probability":as_ratio(elementary(p_old)),"binary_threshold_independent_bits":as_ratio(elementary(old_binary))}


def archive(study,group):
    prefix=Path("artifacts")/study/(study+"-E001_free")/"streams"/f"stream-{group}"
    physical=access.record(prefix/"physical.json")
    pay=json.loads(gzip.decompress(access.frozen(prefix/"readings.json.gz")))
    return physical,pay


def check_run(a,initial,study,group,first,length,roles,rows):
    physical,readings=archive(study,group)
    stage=initial
    access.need(physical["birth_offset"]==first-1 and readings["fork_stage_sha256"]==a.digest(stage) and
                len(readings["initial_paid_stage_sha256"])==len(roles),"Start of fixed recorded segment differs")
    n_panels=0
    for k in range(length):
        b=first+k
        law=tuple(physical["births"][k])
        event=physical["accepted_events"][k]
        written=readings["retained_steps"][k]
        mark=readings["prefixes"][k]
        pair=tuple(event["held_pair"])
        rows.append(dict(age=b,law=law,payer=pair,third=event["third"],source=f"recorded stream {group}",**path_weight(stage,law,pair,event["third"])))
        access.need(event["birth"]==mark["birth"]==written["birth"]==b and tuple(event["knot"])==law and tuple(written["payer"])==pair and
                    event["payer_roster_indices"]==rows[-1]["donor_indices"] and event["verdict"]=="accepted","Donor or acceptance differs")
        stage=stage+(law,)
        access.need(a.digest(stage)==event["stage_sha256"] and all(written["arms"][name]["passes"] and written["arms"][name]["drawn_used"]
                    for name in roles),"Earlier actual step or comparison is not admissible on the stated pair")
        for panel in mark["panels"]:
            access.need(panel["before_mask"]==panel["after_mask"],"An earlier registered target loss needs independent classification")
        n_panels+=len(mark["panels"])
    return stage,n_panels


def run():
    a,worlds=access.fixed()
    alt99=worlds["intact"]
    b58=alt99[:34+58]
    first_record=access.record(Path("research")/access.OLDER/"one_birth/intersection.json")
    earlier=next(r for r in first_record["all_eleven_and_full_signed"] if
                 (r["stream"],r["before_actual_birth"],r["knot"])==(3,65,[3,44,46]))
    second=access.record(Path("research")/access.PRIOR/"signed_options/result.json")
    later=next(r for r in second["raw_primary_cases"] if (r["stream"],r["before_birth"],r["candidate"])==(7,99,[25,46,58]))
    pay65=access.record(Path("research")/access.OLDER/"one_birth_payment/result.json")["evidence"]
    pay99=access.record(Path("research")/access.PRIOR/"one_birth_payment/result.json")["evidence"]
    new_source=access.record(Path("research")/access.OLDER/"next_payment/result.json")["evidence"]
    access.need(new_source["local_preparation"]["passes"] and all(new_source["exact_local_projections"].values()) and
                new_source["all_eleven_older_arms_pay"],"The intermediate was not locally enrollable")
    # Use only the two choices with lower or earlier slot order in each existing registered study.
    access.need(earlier["lost_words"]==["0001","1110"] and earlier["axes"]==[46,4,44,25] and
                len(earlier["payment_options"])==1 and earlier["payment_options"][0]["all_eleven"] and
                later["panel"]["axes"]==[46,4,44,58] and later["panel"]["direct_raw_primary"],"Signed mark differs")
    input_gates=[]
    rows=[]
    stage,p1=check_run(a,b58,access.OLDER,3,59,6,pay65["all_eleven_roles"],rows)
    def mark(record,stage,age,knot,pair,third):
        spot=next(r for r in record["options"] if r["stream"]==(3 if age==65 else 7) and
                  r.get("birth",r.get("before_actual_birth"))==age and tuple(r["knot"])==knot and tuple(r["payer"])==pair)
        gate_key="all_eleven" if age==65 else "all_fourteen"
        access.need(spot[gate_key] and spot["physical"],"The specified paid alias failed")
        receipt=path_weight(stage,knot,pair,third)
        rows.append(dict(age=age,law=knot,payer=pair,third=third,source="supplied historical alternate",**receipt))
        input_gates.append({"age":age,"label":gate_key,"passes":True,"before_sha256":a.digest(stage),"after_sha256":a.digest(stage+(knot,))})
        return stage+(knot,)
    stage=mark(pay65,stage,65,(3,44,46),(3,46),44)
    stage,p2=check_run(a,stage,access.PRIOR,7,66,33,pay99["all_fourteen_roles"],rows)
    stage=mark(pay99,stage,99,(25,46,58),(25,58),46)
    access.need(stage==alt99 and len(rows)==41 and [r["age"] for r in rows]==list(range(59,100)),
                "End of concatenated path differs")
    totals={}
    for key in ("ideal_raw_probability","binary_threshold_independent_bits"):
        weights=[Fraction(*r[key]) for r in rows]
        total=prod(weights)
        totals[key]={"specified_path_probability":as_ratio(total),"log10":log10(total.numerator)-log10(total.denominator),
                     "first_7":as_ratio(prod(weights[:7])),"remaining_34":as_ratio(prod(weights[7:]))}
    return {"from_observed_58_sha256":a.digest(b58),"ends_at_alternate_99_sha256":a.digest(stage),"source_seal":access.SEAL,
            "limit_per_mark":47,"actual_intervening_writes":[6,33],"actual_intervening_registered_panels":[p1,p2],
            "supplied_selected_thirds":[65,99],"selected_payers_checked":input_gates,"recorded_no_rejection_route":rows,
            "given_mark_58_probability_of_specified_elementary_route":totals,
            "evidence_scope":"Every listed paid spelling has positive mass in its own literal physical stage. The specific two historic alternatives are supplied. The ideal stochastic path is a lower bound on both first registered uses, not a claim that one previously run pseudorandom seed followed it; all other routes and rejection redraws are omitted."}


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true")
    args=p.parse_args()
    r=run()
    raw=(json.dumps(r,separators=(",",":"),sort_keys=True)+"\n").encode()
    dest=access.HERE/"route.json"
    if args.write and not dest.exists():
        with dest.open("xb") as f:f.write(raw)
    if dest.exists():access.need(dest.read_bytes()==raw,"Saved route has changed")
    print(r["actual_intervening_registered_panels"],r["given_mark_58_probability_of_specified_elementary_route"]["ideal_raw_probability"]["log10"],sha256(raw).hexdigest())
