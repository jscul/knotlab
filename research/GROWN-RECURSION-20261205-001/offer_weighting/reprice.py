"""Reprice sealed pre-offer menus on the observed rosters, without drawing offers."""
import argparse
from collections import Counter
from fractions import Fraction
from functools import cache
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import gzip
import json
import subprocess


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PREFIX = "GROWN-RECURSION-20261205-001"
SEAL = {"J":"b0f8db3bd9335d0accb015188586d5582f54a8f1",
        "L":"81ab76c0cab0e6097e1f2249c08d5bdb010dcb38",
        "M":"9275c95c5332b90255f395e26fe80e6f66269961",
        "N":"082fc389957cb29b4af4b7fa85d75ac2114a7135"}
FAMILY = {"J":"unselected","L":"free_marks","M":"continue","N":"strict"}
BOUND = {}


@cache
def read(study, suffix):
    scope = PREFIX + study
    path = Path("artifacts") / scope / (scope+"-E001_"+FAMILY[study]) / suffix
    raw = subprocess.check_output(["git","show",f"{SEAL[study]}:{path}"],cwd=ROOT)
    BOUND[str(path)] = sha256(raw).hexdigest()
    return json.loads(gzip.decompress(raw) if path.suffix==".gz" else raw)


def digest(obj):
    return sha256(json.dumps(obj,separators=(",",":")).encode()).hexdigest()


def held(stage):
    return set(p for k in stage for p in combinations(k,2))


def spelling(raw):
    return tuple(raw["payer"]),raw["third"]


def raw_prob(H, latest_degree, width, hot, third):
    pair = Fraction(1,H)
    weighted = (pair + Fraction(int(hot),latest_degree))/2 if latest_degree else pair
    third_prob = Fraction(1,10) if third==width else Fraction(9,10*width)
    return pair*third_prob,weighted*third_prob


def encode(v):
    if isinstance(v,Fraction):
        return [v.numerator,v.denominator]
    if isinstance(v,dict):
        return {k:encode(w) for k,w in v.items()}
    if isinstance(v,(list,tuple)):
        return [encode(w) for w in v]
    return v


def context(stage, original_width=27):
    H=held(stage)
    next_name=1+max(max(k) for k in stage)
    newest=next_name-1 if next_name>original_width else None
    hp={p for p in H if newest in p}
    assert newest is None or hp
    return H,newest,hp,next_name


def q_marks(group, base):
    tape=read("J",f"streams/group-{group}/M.json")
    ed=tape["decision"]; n=tape["terminal_birth"]
    assert ed["birth"]==n
    stage=base+tape["births"][:n-1]
    H,u,hp,w=context(stage)
    _,_,pair,third,knot,verdict,_=tape["raw"][-1]
    pair=tuple(pair)
    assert verdict=="accepted" and knot==ed["knot"] and pair in H
    p,p2=raw_prob(len(H),len(hp),w,pair in hp,third)
    aliases = sorted(set(combinations(knot,2)) & H)
    return {"group":group,"birth":n,"knot":knot,"drawn_payer":pair,"latest":u,
            "physical_aliases":aliases,"latest_physical_aliases":[x for x in aliases if x in hp],
            "baseline":p,"mixture":p2,"ratio":p2/p}


def missing_at_mark(study, group, directory, roles):
    if study=="M":
        src=read("M",directory+"receiving-source.json.gz")
        layouts=src["layouts"]
    else:
        src=read("J",f"streams/group-{group}/receiving-source.json.gz")
        layouts=src["paid"]
    required=held(src["stage"])
    simultaneous=set(required)
    for role in roles:
        layout=layouts[role]
        image=lambda n:n+sum(d for cut,d in layout["shifts"] if n>=cut)
        inventory=held(layout["roster"])
        simultaneous={p for p in simultaneous if tuple(map(image,p)) in inventory}
    return required-simultaneous


def price(study, group, directory, files, role, label):
    menu_file,tape_file,reads_file=files
    base=read("J",f"donors/group-{group}.json")["base"]
    menus=read(study,directory+menu_file)
    tape=read(study,directory+tape_file)
    offset=tape.get("birth_offset",0)
    prefix=read("J",f"streams/group-{group}/R.json")["births"] if offset else []
    assert len(prefix)==offset
    births=prefix+tape["births"]
    known={v for k in base for v in k}
    assert known==set(range(27))
    for knot in births:
        additions=set(knot)-known
        assert not additions or additions=={len(known)}
        known.update(additions)
    linked={}
    for row in menus["raw_to_menu"]:
        linked.setdefault(row["menu_serial"],[]).append(row)
    assert not menus["disagreements"]
    assert len(linked)==len(menus["menus"])
    failures={}; first_stop=None; missing=set()
    if reads_file:
        receipt=read(study,directory+reads_file)
        logs=receipt["first_failures"]
        missing=missing_at_mark(study,group,directory,logs)
        when=min((z["birth"] for z in logs.values() if z),default=None)
        first_stop=when
        if when is not None:
            failures[when]=[k for k,z in logs.items() if z and z["birth"]==when and z.get("reason")=="actual_payer_unavailable"]
    facts=[]
    start_m = menus["menus"][0]["next_birth"]-1
    mark_width = max(map(max,base+births[:start_m]))+1
    total=Counter()
    seen=[]
    for row in menus["menus"]:
        n=row["next_birth"]
        stage=base+births[:n-1]
        assert row["pre_stage_sha256"]==digest(stage)
        H,u,hp,width=context(stage)
        assert (len(H),width)==(row["distinct_held_pairs"],row["present_names"])
        listing=row["menu"]
        union={spelling(z) for z in listing["qualified"]}
        assert len(union)==len(listing["qualified"])==listing["qualified_spellings"]
        assert all(pair in H and third <width for pair,third in union)
        count=len(union);hot=sum(pair in hp for pair,third in union)
        p=Fraction(9*count,10*len(H)*width)
        new=(p+Fraction(9*hot,10*len(hp)*width))/2 if hp else p
        assert p==Fraction(*listing["exact_raw_mass"])
        assert sum(raw_prob(len(H),len(hp),width,pair in hp,k)[1] for pair,k in union)==new
        rawlinks=linked[row["serial"]]; draws=len(rawlinks)
        countoriginal=sum(max(pair)<27 for pair in H)
        p_orig=Fraction(countoriginal,len(H));p2_orig=p_orig/2 if hp else p_orig
        total.update(stages=1,raw=draws,open_stages=int(bool(union)),exposed_raw=draws*bool(union),
                     increased_stages=int(new>p),decreased_stages=int(new<p),
                     exposed_raw_with_latest_spelling=draws*bool(hot),
                     spelling_instances=count,latest_spelling_instances=hot,
                     old_only_opportunity_stages=int(bool(union) and not hot),
                     old_only_opportunity_raw=draws*(bool(union) and not hot),
                     baseline_raw_mass=draws*p,mixture_raw_mass=draws*new,
                     baseline_stage_mass=p,mixture_stage_mass=new,
                     baseline_latest_qualified_raw_mass=draws*Fraction(9*hot,10*len(H)*width),
                     baseline_original_only_payer_mass=draws*p_orig,
                     mixture_original_only_payer_mass=draws*p2_orig)
        if reads_file and (first_stop is None or n<=first_stop):
            assert missing<=H and (width<=mark_width or not (missing & hp))
            oldrisk=Fraction(len(missing),len(H))
            newrisk=(oldrisk+Fraction(len(missing & hp),len(hp)))/2 if hp else oldrisk
            total.update(raw_before_first_paid_failure=draws,
                         raw_with_newest_born_after_mark=draws*(width>mark_width),
                         exposed_with_newest_born_after_mark=draws*(width>mark_width and bool(union)),
                         raw_with_latest_unfunded_alias=draws*bool(missing & hp),
                         baseline_missing_payer_mass=draws*oldrisk,mixture_missing_payer_mass=draws*newrisk,
                         baseline_original_missing_payer_mass=draws*Fraction(sum(p[1]<27 for p in missing),len(H)))
        for l in rawlinks:
            d,m,pair,third,knot,verdict,_=tape["raw"][l["raw_draw"]-1]
            pair=tuple(pair)
            assert d==l["raw_draw"] and m+offset==n and pair in H
            assert ((pair,third) in union)==l["qualified_choice"]
            if verdict=="accepted" and reads_file and (first_stop is None or n<=first_stop):
                assert (pair in missing)==bool(failures.get(n))
            total.update(actual_raw_latest=pair in hp,
                         actual_latest_accepted=(pair in hp and verdict=="accepted"))
            old,wgt=raw_prob(len(H),len(hp),width,pair in hp,third)
            if l["qualified_choice"] or (verdict=="accepted" and failures.get(n)):
                seen.append({"kind":"qualified" if l["qualified_choice"] else "first_payer_loss",
                             "birth":n,"roles":failures.get(n,[]),"latest":u,"pair":pair,"third":third,
                             "knot":knot,"latest_born_after_mark":width>mark_width,
                             "baseline":old,"mixture":wgt,"ratio":wgt/old})
        facts.append([n,row["pre_stage_sha256"],width,len(H),u,len(hp),count,hot,draws,p,new])
        if reads_file and (first_stop is None or n<first_stop):
            missing.difference_update(combinations(row["accepted"]["knot"],2))
    assert total["raw"]==menus["totals"]["raw_offers"] and total["open_stages"]==menus["totals"].get("stages_with_opportunity",0)
    assert total["baseline_raw_mass"]==Fraction(*menus["totals"]["sum_exact_raw_mass_across_draws"])
    return {"study":study,"phase":role,"label":label,"group":group,"totals":total,"events":seen,"stages":facts}


def run():
    # A tiny independent enumeration includes duplicate-third syntax and the fresh case.
    H,u,hp,width=context([(0,1,2),(1,2,3)],original_width=3)
    assert len(H)==5 and hp=={(1,3),(2,3)}
    for k in (0,1):
        assert sum(raw_prob(len(H),len(hp),width,p in hp,t)[k]
                   for p in H for t in range(width+1))==1
    candidate=(1,3)
    new_alias=sum(raw_prob(5,2,width,p in hp,width)[1] for p in H if p==candidate)
    assert new_alias==Fraction(7,200)
    data=[]; q=[]
    for g in range(8):
        q.append(q_marks(g,read("J",f"donors/group-{g}.json")["base"]))
        data.append(price("J",g,f"streams/group-{g}/",("R-menus.json.gz","R.json",None),
                          "J source formation",str(g)))
        if g in (4,5):
            data.append(price("J",g,f"streams/group-{g}/",("use-menus.json.gz","use.json","use-readings.json.gz"),
                              "J first receiving use",str(g)))
    files=("menus.json.gz","physical.json.gz","readings.json.gz")
    for g,r in [(4,0),(5,0),(4,1)]:
        data.append(price("L",g,f"suffixes/rep-{r}-group-{g}/",files,"L receiving use",f"{g}/{r}"))
    data.append(price("M",4,"rung-0/",files,"M three-grown use","4/1 continued"))
    for r in range(1,8):
        data.append(price("N",5,f"suffixes/rep-{r}/",files,"N strict receiving use",f"5/{r}"))
    totals={}
    for case in data:
        target=totals.setdefault(case["phase"],Counter());target.update(case["totals"])
    return encode({"seals":SEAL,"source_files_sha256":dict(sorted(BOUND.items())),
                   "stage_columns":["next_birth","roster_sha256","names","held_pairs","latest_upper_name",
                                    "incident_pairs","qualified_spellings","incident_qualified_spellings",
                                    "raw_attempts","uniform_menu_probability","mixture_menu_probability"],
                   "drawn_initial_marks_without_full_menu":q,"cases":data,"phase_totals":totals})


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    args=parser.parse_args()
    output=run()
    raw=(json.dumps(output,separators=(",",":"),allow_nan=False)+"\n").encode()
    path=HERE/"replay.json.gz"
    if args.write:path.write_bytes(gzip.compress(raw,mtime=0))
    else:assert gzip.decompress(path.read_bytes())==raw
    for name,case in output["phase_totals"].items():
        p,p2=[Fraction(*case[k]) for k in ("baseline_raw_mass","mixture_raw_mass")]
        print(name,case["exposed_raw"],case["raw"],f"{float(p):.8f}",f"{float(p2):.8f}",f"{float(p2/p):.3f}")
