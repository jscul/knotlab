"""Independently check the signed sources and one-name repairs on the fixed alternate at 65."""
from argparse import ArgumentParser
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
import json
from pathlib import Path
from subprocess import check_output

from pysat.solvers import Minisat22


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENT = Path("research/FREE-READING-FROM-58-20261205-001")
SEAL = "9c284ecc62146285fcd59cdba6e9a185b75b12e8"
TIP_SHA = "8a1fc17b1cfc84d9096aaf02fc892845bffa9680f0ca6b4fa32572b659c75988"
ROLES = ("omit_65", "omit_58", "omit_D", "omit_J")
S, R, Q = (46,4,44,25), (3,4,44,25), (3,4,18,25)
S_BAD, OLD_BAD = ("1110","0001"), ("0110","1001")
X = (3,44,46)


def require(ok, why):
    if not ok:
        raise ValueError(why)


def frozen(path, refs):
    raw = check_output(["git","show",f"{SEAL}:{path}"],cwd=ROOT)
    refs[str(path)] = sha256(raw).hexdigest()
    return raw


def fixed():
    refs={}
    path=PARENT/"next_source/check.py"
    require(frozen(path,refs)==(ROOT/path).read_bytes(),"Sealed source adapter changed")
    spec=spec_from_file_location("previous_static_tip",ROOT/path)
    previous=module_from_spec(spec)
    spec.loader.exec_module(previous)
    old_receipt=json.loads(frozen(PARENT/"next_source/result.json",refs))
    local_payment=json.loads(frozen(PARENT/"next_payment/result.json",refs))
    a, archived, prior, suffix, _, fork, _, _, _=previous.inputs()
    require(archived==old_receipt["source_refs"],"Input archive receipts differ")
    physical=prior+suffix+(X,)
    cuts={"omit_65":(len(physical)-1,), "omit_58":fork["cuts"]["bare_K"],
          "omit_D":fork["cuts"]["omit_D"], "omit_J":fork["cuts"]["omit_J"]}
    expected=((3,44,46),(6,15,44),(4,13,21),(14,23,28))
    require(len(physical)==99 and a.digest(physical)==old_receipt["after_X_sha256"]==TIP_SHA and
            all(tuple(physical[i] for i in cuts[role])==(law,) for role,law in zip(ROLES,expected,strict=True)),
            "Unexpected source laws or tip")
    return a,physical,{role:tuple(k for i,k in enumerate(physical) if i not in left) for role,left in cuts.items()},refs,local_payment


def tags(a,cohorts):
    out={}
    for size in range(1,4):
        good=[]
        for names in combinations(a.O,size):
            values=[{a.word(u,names) for u in cohort} for cohort in cohorts]
            if all(not x&y for x,y in combinations(values,2)):
                good.append(names)
        out[str(size)]={"tested":len(list(combinations(a.O,size))),"separators":good}
    require([len(e["separators"]) for e in out.values()]==[0,0,45],"Source tag changed")
    return out


def full_state_repair(a,cut,intact,units,axis,members):
    # All receiving laws outside the moved name occur unchanged in cut. Each possible
    # failure is precisely one of two equal words on a receiving law containing it.
    require(set(intact)-set(cut) <= {k for k in intact if axis in k}, "Unexamined reinstatement")
    laws=[k for k in intact if axis in k]
    with Minisat22(bootstrap_with=a.cnf(cut)) as solver:
        for law in laws:
            for bit in "01":
                bad_after=bit*3
                before=a.sibling(bad_after,law.index(axis))
                require(a.state(solver,units+a.pins(law,before),cut) is None,
                        "A receiving law would be broken by the one-name flip")
    u,original_state = min(members.items())
    changed=original_state^(1<<axis)
    require(a.valid(changed,intact) and (changed&a.ORIGINAL_MASK)==u, "The concrete mate fails")
    return {"axis":axis,"receiving_incident_laws":laws,"equal_words_checked_per_law":2,
            "all_full_returns_repair":True,"example":{"U":hex(u),"cut":hex(original_state),
                "intact":hex(changed),"before_46_44":a.word(original_state,(46,44)),
                "after_46_44":a.word(changed,(46,44))}}


def cells_on_three(a,cut,slots,retained_word,ancestry):
    out={}
    old_axes,old_bad=ancestry
    old_allowed=[w for w in a.WORDS if w not in old_bad]
    new_allowed=[w for w in a.WORDS if w not in S_BAD]
    with Minisat22(bootstrap_with=a.cnf(cut)) as solver:
        for old_type,old_words in (("allowed",old_allowed),("missing",old_bad)):
            for new_type,new_words in (("allowed",new_allowed),("missing",S_BAD)):
                state=None
                for w in old_words:
                    for s in new_words:
                        state=a.state(solver, a.pins(slots,retained_word)+a.pins(old_axes,w)+a.pins(S,s),cut)
                        if state is not None:
                            break
                    if state is not None:
                        break
                out[f"{old_type}_old__{new_type}_S"]=None if state is None else hex(state)
    return out


def run():
    a,intact,cuts,refs,local_payment=fixed()
    out={}
    all_users={}
    for orientation,old_word in zip(S_BAD,OLD_BAD,strict=True):
        signed={}
        cohorts=[]
        for role,cut in cuts.items():
            restored=a.projected(cut,a.pins(S,orientation))
            require(len(restored)==dict(zip(ROLES,(137,12,1,2),strict=True))[role],"Source cohort changed")
            cohorts.append(set(restored))
            row={"originals":list(map(hex,sorted(restored)))}
            if role=="omit_65":
                row["intact_mate"]=full_state_repair(a,cut,intact,a.pins(S,orientation),46,restored)
            else:
                old_axes=R if role=="omit_58" else Q
                require(set(a.projected(cut,a.pins(S,orientation)+a.pins(old_axes,old_word)))==set(restored),
                        "Missing old sign on a restored S original")
                row["ancestral_axes"]=old_axes
                row["ancestral_word"]=old_word
                sector={}
                for j in (1,3):
                    kept=tuple(n for i,n in enumerate(S) if i!=j)
                    bits="".join(b for i,b in enumerate(orientation) if i!=j)
                    cells=cells_on_three(a,cut,kept,bits,(old_axes,OLD_BAD))
                    require(cells["allowed_old__missing_S"] is None and cells["missing_old__allowed_S"] is None
                            and all(cells[key] is not None for key in ("allowed_old__allowed_S","missing_old__missing_S")),"Older and S classes differ")
                    sector[str(S[j])]=cells
                row["retained_three_by_removed_slot"]=sector
                if role=="omit_58":
                    row["intact_mate"]=full_state_repair(a,cut,intact,a.pins(R,old_word),44,restored)
                else:
                    require(not a.projected(intact,a.pins(Q,old_word)), "An original with missing Q survives intact")
                    row["intact_originals_in_this_cohort"]=0
            signed[role]=row
        require(all(not x&y for x,y in combinations(cohorts,2)), "Source originals overlap")
        classifiers=tags(a,cohorts)
        tags_by_role={role:sorted({a.word(u,(3,0,1)) for u in us}) for role,us in zip(ROLES,cohorts,strict=True)}
        out[orientation]={"old_word":old_word,"roles":signed,"all_separating_original_sets_at_sizes_1_to_3":classifiers,
                          "original_bits_3_0_1_by_role":tags_by_role}
        all_users[orientation]=cohorts
    require(all({a.ORIGINAL_MASK^u for u in low}==high for low,high in zip(*all_users.values(),strict=True)),"Complemented cohorts differ")
    local=local_payment["evidence"]
    require(local["local_preparation"]["passes"] and local["all_eleven_older_arms_pay"]
            and all(local["exact_local_projections"].values()) and local["hypothetical_tip"]["stage_sha256"]==TIP_SHA,
            "Missing antecedent for the new 65 paid comparison")
    return {"stage":65,"stage_sha256":TIP_SHA,"source_file_sha256":refs,
            "inherited_matched_65_fork":local["local_preparation"]["status"],
            "source_missing_S":S_BAD,"S":S,"R":R,"Q":Q,"signed":out,
            "future_laws_tested":0,"fresh_proposals":0}


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true")
    opt=p.parse_args()
    row=run()
    raw=(json.dumps(row,separators=(",",":"),sort_keys=True)+"\n").encode()
    out=HERE/"source.json"
    if opt.write and not out.exists():
        with out.open("xb") as f:
            f.write(raw)
    if out.exists():
        require(out.read_bytes()==raw,"Sealed source calculation differs")
    print("Source calculations verified",sha256(raw).hexdigest())
