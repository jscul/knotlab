"""Stop the ordered archived stream at the first returned, previously lost grown partner value."""
from collections import Counter
from contextlib import closing
from itertools import combinations
import json
from pathlib import Path
from time import perf_counter

from pysat.solvers import Cadical195, Minisat22

import carry_source as C


S = C.SAT
FROZEN = "42b3ff5511b2fa20dd2495f22739456426b0f9c3"


def freeze():
    declaration = C.ROOT / "research" / C.FAMILY.parent.name / "preregistration.md"
    contract = C.FAMILY / "contract.json"
    C.SRC.seal(FROZEN, (declaration,contract))
    assert C.SRC.read(contract)["status"] == "Frozen"
    return {"commit":FROZEN, "declaration":C.SRC.ref(declaration), "contract":C.SRC.ref(contract)}


def classify(before, after, axes, sources, pre_width):
    records = []
    candidates = []
    counts = Counter()
    for s in sources:
        w, t = s["original"], s["sign_157"]
        pre = list(before[w]["full_state_hex_by_word"])
        post = list(after[w]["full_state_hex_by_word"])
        assert all(int(b[0])==t for b in pre+post)
        assert set(post)==set(pre)-{"000","111"}
        lost = sorted(set(pre)-set(post))
        assert not lost or lost==[str(t)*3]
        ma, mb = C.old.marginals(pre), C.old.marginals(post)
        older, fresh = [], []
        for j, partner in enumerate(axes[1:],1):
            if len(ma[j])==2 and len(mb[j])==1:
                missing = 1-mb[j][0]
                assert missing==t and lost and post
                if partner >= pre_width:
                    fresh.append(partner)
                else:
                    assert partner >= 27
                    older.append(partner)
                    candidates.append({"original":w,"sign_157":t,"partner":partner,"lost_value":missing})
        if any(v>=pre_width for v in axes):
            assert not older and bool(pre)==bool(post)
        opposed = [p for j,p in enumerate(axes[1:],1) if pre and ma[j]==[1-t]]
        separate = bool(pre and not lost and all(t in m for m in ma[1:]))
        status = ("absent_before" if not pre else "erased" if not post else "grown_fix" if older else
                  "fresh_born_fixed" if fresh else "joint_only" if lost else "unchanged")
        counts[status]+=1
        records.append({"original":w,"hex":s["hex"],"complement":f"0x{w^C.SRC.ORIGINAL_MASK:07x}",
                        "t":t,"before":pre,"after":post,"lost":lost,"marginals_before":ma,"marginals_after":mb,
                        "existing_grown_newly_fixed":older,"fresh_born_fixed":fresh,"already_opposed_partners":opposed,
                        "both_separately_could_equal_t_but_never_together":separate,"status":status})
    return records, candidates, dict(counts)


def marginal_decision(base, births, candidates):
    if not candidates:
        return []
    removal = len(base)+397-1
    stage = tuple(base)+tuple(births)
    assert stage[removal]==(21,30,157) and stage[len(base)+442-1]==(21,157,172)
    changed = stage[:removal]+stage[removal+1:]
    width = 1+max(map(max,stage))
    result = []
    with Cadical195(bootstrap_with=S.clauses(changed)) as sol, Minisat22(bootstrap_with=S.clauses(changed)) as cross:
        for r in candidates:
            w,t,p,v = (r[k] for k in ("original","sign_157","partner","lost_value"))
            pins = S.pins(w)+[S.literal(p,v)]
            returned = sol.solve(assumptions=pins)
            assert returned == cross.solve(assumptions=pins)
            witness = None
            if returned:
                state=S.packed(sol,width)
                assert state & C.SRC.ORIGINAL_MASK == w and state >> p & 1 == v
                assert all(S.allows(state,k) for k in changed) and not S.allows(state,stage[removal])
                assert {state >> n & 1 for n in (21,30,157)}=={1-t}
                witness=hex(state)
            result.append({**r,"returned":returned,"post_omitted_full_state":witness})
    return result


def evaluate(base,births,raw_row,sources):
    stage = tuple(base)+tuple(births)
    law = stage[-1]
    assert tuple(raw_row[4])==law and C.HOLDER in law
    axes = (C.HOLDER, *sorted(set(law)-{C.HOLDER}))
    pre_width = max(map(max,stage[:-1]))+1
    orig = [s["original"] for s in sources]
    before, pre_meta = C.old.exact_panel(stage[:-1],axes,orig)
    after, post_meta = C.old.exact_panel(stage,axes,orig)
    assert set(before[None]["full_state_hex_by_word"])==set(C.old.WORDS)
    assert set(after[None]["full_state_hex_by_word"])==set(C.old.WORDS[1:-1])
    rows, candidates, counts = classify(before,after,axes,sources,pre_width)
    outcome = marginal_decision(base,births,candidates)
    by_word = {r["original"]:r for r in rows}
    for r in rows:
        other = by_word[r["original"]^C.SRC.ORIGINAL_MASK]
        assert other["t"]==1-r["t"] and r["status"]==other["status"]
        assert r["existing_grown_newly_fixed"]==other["existing_grown_newly_fixed"]
    by_read = {(r["original"],r["partner"]):r for r in outcome}
    assert all(by_read[r["original"]^C.SRC.ORIGINAL_MASK,r["partner"]]["returned"]==r["returned"] for r in outcome)
    sponsors = [{"base_index":i,"knot":k} if i<len(base) else {"birth":i-len(base)+1,"knot":k}
                for i,k in enumerate(stage[:-1]) if set(raw_row[2])<=set(k)]
    assert sponsors
    origins = {str(v):{"kind":"original" if v<27 else "fresh" if v>=pre_width else "previously_grown",
                       "first_birth":None if v<27 else next(i for i,k in enumerate(births,1) if v in k)}
               for v in axes}
    event = {"birth":len(births),"raw":raw_row,"sponsors":sponsors,"triple_order":axes,"origins":origins,
             "pre_width":pre_width,"status_counts":counts,"source_rows":rows,"marginal_tests":outcome}
    full = {"birth":len(births),"axes":axes,"before_meta":pre_meta,"after_meta":post_meta,
            "unconditioned_before":before[None],"unconditioned_after":after[None],
            "by_original":[[w,before[w],after[w]] for w in orig]}
    return event, full


def scan():
    declared = freeze()
    sources = C.source_inputs()
    z = C.saved_prefix()
    base = z["base"]
    births = list(z["births"])
    source_recovery = C.old.source_recovery(sources,base,tuple(births))
    path = C.ROOT/z["raw_ref"]["file"]
    prior_data = z["raw"]
    accepted_prior_in_file = 198
    start_idx = next(i for i,r in enumerate(prior_data) if r[1]==accepted_prior_in_file+1)
    raw_new, events, panels = [],[],[]
    stop_reason = None
    with closing(C.old.prefix.rows_until(path,"rows")) as archived:
        for r in prior_data[start_idx:]:
            assert r==next(archived)
        for row in archived:
            number, age, pair, third, law, verdict, reason = row
            assert number == len(prior_data)+len(raw_new)+1 and age==len(births)+1
            assert C.START<age<=C.CAP and sorted((*pair,third))==law
            raw_new.append(row)
            if verdict != "accepted":
                continue
            births.append(tuple(law))
            if C.HOLDER in law:
                event, full = evaluate(base,births,row,sources)
                events.append(event)
                panels.append(full)
                print(json.dumps({"birth":age,"knot":law,"counts":event["status_counts"],
                                  "marginal_returns":sum(x["returned"] for x in event["marginal_tests"])}),flush=True)
                if any(x["returned"] for x in event["marginal_tests"]):
                    stop_reason="first_marginal_return"
                    break
            if age==C.CAP:
                stop_reason="cap"
                break
    end=len(births)
    assert stop_reason and (end==C.CAP or stop_reason=="first_marginal_return")
    assert [r[1] for r in raw_new if r[5]=="accepted" and C.HOLDER in r[4]]==[e["birth"] for e in events]
    suffix = C.SRC.store(C.OUT/"scanned_raw.json.gz",{"after_birth":C.START,"through_birth":end,"rows":raw_new,
                                                      "rows_sha256":C.SRC.digest(raw_new)})
    states = C.SRC.store(C.OUT/"use_states.json.gz",{"source_count":len(sources),"uses":panels})
    payload = {"freeze":declared,"source_seal":C.OLD_SEAL,"source":C.SRC.ref(C.OLD_ART/"source.json"),
               "source_recovery_before_scanning":source_recovery,"negative_control_442":C.SRC.ref(C.OUT/"pilot.json"),
               "source_raw_sha256":C.SRC.digest(prior_data),"source_stage_sha256":C.SRC.digest(base+z["births"]),
               "suffix_raw":C.SRC.ref(suffix),"use_states":C.SRC.ref(states),"absolute_stop_birth":end,"stop_reason":stop_reason,
               "ordered_stage_sha256":C.SRC.digest(base+tuple(births)),"stopped_at_raw":raw_new[-1][0],
               "accepted_after_442":end-C.START,"raw_verdicts_after_442":dict(Counter(r[5] for r in raw_new)),
               "germane_raw_verdicts_after_442":dict(Counter(r[5] for r in raw_new if C.HOLDER in r[4])),
               "uses":events}
    return C.SRC.store(C.OUT/"scan.json",payload)


if __name__ == "__main__":
    start = perf_counter()
    result = scan()
    print(json.dumps({"scan":C.SRC.ref(result),"seconds":round(perf_counter()-start,6)}),flush=True)
