"""Profile only the 276 reported readings of eight closed histories on their actual knots."""
from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction
import gzip
from hashlib import sha256
import json
from pathlib import Path
from subprocess import check_output

from pysat.solvers import Minisat22

import source
import transition


RELEASE="87dabfb2345147d5e59880035831f36cfa614038"


def panel_rows(a,tip,cuts,group):
    physical,phys_ref=transition.tape(RELEASE,group)
    read_path=Path(phys_ref["path"]).with_name("readings.json.gz")
    raw=check_output(["git","show",f"{RELEASE}:{read_path}"],cwd=source.ROOT)
    official=json.loads(gzip.decompress(raw))
    stage=tip
    after=tuple(map(tuple,physical["births"]))
    results=[]
    for birth,(last,record) in enumerate(zip(after,official["prefixes"],strict=True),66):
        source.require(birth==record["birth"] and tuple(record["knot"])==last and
                       a.digest(stage+(last,))==physical["accepted_events"][birth-66]["stage_sha256"],"Mismatched physical tape")
        width=1+max(max(k) for k in stage)
        with Minisat22(bootstrap_with=a.cnf(stage)) as solver:
            for panel in record["panels"]:
                h,slot=panel["holder"],panel["slot"]
                axes=tuple(panel["axes"])
                source.require(h in last and slot in (1,3) and axes[slot]==h and
                               panel["before_mask"]==panel["after_mask"],"Unexpected registered panel")
                pairs=tuple(n for n in last if n!=h)
                for bit in "01":
                    sw=source.S_BAD[0]
                    w=sw[:slot]+bit+sw[slot+1:]
                    paid=record["all_fourteen_paid"]
                    conditions=record["source_signs_open_before"]
                    broad=all(sw in conditions[name] for name in ("omit_65","fresh_null_65")) and all(
                        source.OLD_BAD[0] in conditions[name] for name in ("bare_K","fresh_null","omit_D","omit_J"))
                    base={"group":group,"age":birth,"holder":h,"slot":slot,"word":w,"original_replaced":source.S[slot],
                          "N":last,"paid":paid,"four_source_signs_before":broad,
                          "complete_physical_panel":panel["before_mask"]==65535,"fresh_partner":width in last}
                    y=a.pins(axes,w)
                    ystar=a.pins(axes,a.complement(w))
                    exists=a.state(solver,y,stage) is not None
                    symmetric=a.state(solver,ystar,stage) is not None
                    source.require(exists==symmetric and exists==bool(panel["before_mask"]&(1<<int(w,2))),"Published prebirth mask differs")
                    if not exists or width in last:
                        results.append({**base,"possible":exists,"outcome":"fresh_extension" if exists else "word_already_absent"})
                        continue
                    signed={}
                    for bits in transition.BITS:
                        m=a.state(solver,y+a.pins(pairs,bits),stage)
                        comp=a.state(solver,ystar+a.pins(pairs,a.complement(bits)),stage)
                        source.require((m is None)==(comp is None),"Unmirrored partner set")
                        if m is not None: signed[bits]=m
                    forbidden=bit*2
                    survived=[b for b in signed if b!=forbidden]
                    source.require(survived,"The drawn knot erased a word contrary to the sealed tape")
                    full_killed=forbidden in signed
                    core={**base,"possible":True,"partners":pairs,"pre_partner_words":sorted(signed),
                          "surviving_partner_words":sorted(survived),
                          "outcome":"some_complete_states_removed" if full_killed else "no_complete_state_removed",
                          "permitted_example":hex(signed[survived[0]])}
                    if full_killed: core["removed_example"]=hex(signed[forbidden])
                    if full_killed and paid and broad and base["complete_physical_panel"]:
                        poststage=stage+(last,)
                        strict={}
                        suffix=after[:birth-65]
                        for role,root in cuts.items():
                            roster=root+suffix
                            with Minisat22(bootstrap_with=a.cnf(roster)) as cut:
                                strict[role]=cut.solve(assumptions=a.pins(source.S,sw)+a.pins((h,),bit))
                        core["four_signs_on_this_h_after"]=strict
                        if all(strict.values()):
                            before_u=a.projected(stage,y)
                            after_u=a.projected(poststage,y)
                            killed_u=set(before_u)-set(after_u)
                            core["physical_originals"]={"before":len(before_u),"after":len(after_u),"lost":len(killed_u)}
                            if killed_u:
                                u=min(killed_u)
                                core["one_original_losing_target"]={"U":hex(u),"state_before":hex(before_u[u])}
                    results.append(core)
        stage+=(last,)
    return results,{"physical":phys_ref,"readings":{"path":str(read_path),"sha256":sha256(raw).hexdigest()}}


def run():
    a,tip,cuts,_,_=source.fixed()
    rows=[]
    refs={}
    for g in range(8):
        rr,ref=panel_rows(a,tip,cuts,g)
        rows.extend(rr)
        refs[str(g)]=ref
    source.require(len(rows)==552,"Expected two aligned orientations on each of 276 registered panels")
    eligible=[r for r in rows if "physical_originals" in r]
    def key(r):
        counts=r["physical_originals"]
        return (len(r["surviving_partner_words"]),Fraction(counts["after"],counts["before"]),r["group"],r["age"],r["holder"],r["slot"],r["word"])
    best=min(eligible,key=key) if eligible else None
    tallies={}
    for label,part in (("all",rows),("paid_full_panel_with_all_four_source_signs_before",
                    [r for r in rows if r["paid"] and r["complete_physical_panel"] and r["four_source_signs_before"]])):
        tallies[label]={"total_aligned_complement_pairs":len(part),"outcome_counts":dict(Counter(r["outcome"] for r in part)),
            "surviving_partner_words_on_some_state_loss":dict(sorted(Counter(len(r["surviving_partner_words"]) for r in part
                        if r["outcome"]=="some_complete_states_removed").items()))}
    return {"release":RELEASE,"targets_only_at_registered_uses":276,"held_aligned_complement_pairs":len(rows),
            "stats":tallies,"full_paid_with_state_loss_and_four_specific_h_returns_after":len(eligible),
            "example_selection":"Among paid pre-complete panels with some actual state loss and all four specific h returns after, fewest surviving partner words, then least surviving fraction of intact originals, then published order.",
            "selected":best,"all_reads":rows,"refs":refs,"new_proposals":0}


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true")
    opt=p.parse_args()
    r=run()
    raw=(json.dumps(r,separators=(",",":"),sort_keys=True)+"\n").encode()
    dest=source.HERE/"observed.json"
    if opt.write and not dest.exists():
        with dest.open("xb") as f: f.write(raw)
    if dest.exists(): source.require(dest.read_bytes()==raw,"Statistics differ from saved receipt")
    print(json.dumps({k:r[k] for k in ("stats","full_paid_with_state_loss_and_four_specific_h_returns_after","selected")}))
    print("Receipt",sha256(raw).hexdigest())
