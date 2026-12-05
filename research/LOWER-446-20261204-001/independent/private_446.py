"""Independent private roster and matched starting-law witness checks."""

from collections import Counter
from itertools import combinations

from pysat.solvers import Cadical195

from replay_446 import ALL,AGE,HOLDER,MIXED,OLD_SIGNATURE,PORTS,SOURCE_USE,admitted,clauses,exact,model,names,pins,require


def signed_port_tables(stage,support,q):
    with Cadical195(bootstrap_with=list(clauses(stage))) as solver:
        return [tuple(w for w in ALL if solver.solve(assumptions=(pins(support,exact.as_word(raw,support))+pins((q,*PORTS[1:]),w))))
                for raw in OLD_SIGNATURE]


def standalone_reference(core,support,q):
    with Cadical195(bootstrap_with=list(clauses(core))) as solver:
        for raw,t in OLD_SIGNATURE.items():
            kept=pins(support,exact.as_word(raw,support))
            require(solver.solve(assumptions=kept+pins((q,),str(t))) and not solver.solve(assumptions=kept+pins((q,),str(1-t))),
                    "The private source needs the old current roster to supply its licensed sign")


def recorded_private_matches(base,retained,old_names,private,final,support,q,releases):
    tested=[]
    for row in releases:
        drop=row["zero_based_starting_law"]
        previous=base[:drop]+base[drop+1:]+retained+private
        with (Cadical195(bootstrap_with=list(clauses(previous))) as pre,
              Cadical195(bootstrap_with=list(clauses(previous+(final,)))) as post):
            for r in row["signed_checks"]:
                if not r["released"]:
                    continue
                state=int(r["actual_state_hex"],16)
                t=r["equal_copied_word"][0]
                fixed=pins(old_names,exact.as_word(state,old_names))
                small=pins(support,exact.as_word(state,support))+pins(PORTS[1:],t*2)
                present=pre.solve(assumptions=fixed+pins((q,),t))
                extension=None
                if present:
                    have=model(pre)
                    require(all(admitted(have,k) for k in previous) and exact.as_word(have,old_names)==exact.as_word(state,old_names)
                            and exact.as_word(have,(q,*PORTS[1:]))==t*3,"A full private extension changes a stored raw value or held source sign")
                    extension=hex(have)
                survives=post.solve(assumptions=fixed)
                reduced=[pre.solve(assumptions=small+pins((q,),t)),post.solve(assumptions=small)]
                tested.append({"zero_based_starting_law":drop,"equal_word":t*3,"actual_state_hex":hex(state),"extends_before":present,"extends_after":survives,
                               "full_private_extension_hex":extension,"reduced_before_after":reduced})
    return tested


def private_singles(base,retained,assembly,final,support,q):
    width=max(names(base+retained+assembly+(final,)))+1
    guards=tuple(range(width+1,width+1+len(base)))
    switches=[(-g,*term) for g,k in zip(guards,base,strict=True) for term in clauses((k,))]
    ledger=[]
    with Cadical195(bootstrap_with=list(clauses(retained+assembly+(final,)))+switches) as solver:
        for removed,knot in enumerate(base):
            active=tuple(-g if i==removed else g for i,g in enumerate(guards))
            kept=base[:removed]+base[removed+1:]+retained+assembly+(final,)
            cells=[]
            for raw,t in OLD_SIGNATURE.items():
                desired=str(t)*3
                pinned=pins(support,exact.as_word(raw,support))+pins(PORTS[1:],str(t)*2)
                released=solver.solve(assumptions=active+pinned)
                witness=None
                if released:
                    raw_state=model(solver)&((1<<width)-1)
                    require((raw_state>>q)&1==1-t and not admitted(raw_state,knot) and all(admitted(raw_state,k) for k in kept),
                            "A below-only private release breaks a retained law or keeps the copying holder at the old equal value")
                    witness=hex(raw_state)
                cells.append({"equal_word":desired,"released":released,"private_state_hex":witness})
            require(cells[0]["released"]==cells[1]["released"],"A private starting-law release disagrees with its complement")
            ledger.append({"zero_based_starting_law":removed,"starting_law":knot,"signed_checks":cells})
    return ledger


def audit_compared_rosters(base,births,support,retained,source_age,indices,name_map,core,sponsors,final,releases):
    """Replay an already selected control without sourcing a new comparator."""
    require(len(births)==AGE and source_age in (SOURCE_USE,AGE-1),"The private comparator refers to an unfrozen source")
    old_names=names(base+births[:-1])
    raw_names=set(old_names)
    allowed_context=(births[:-1],tuple(k for k in births[:-1] if HOLDER not in k))
    private_names=set(name_map.values())
    q=name_map[HOLDER]
    require(retained in allowed_context and set(name_map).isdisjoint(support) and private_names.isdisjoint(raw_names)
            and len(private_names)==len(name_map) and final==tuple(sorted((q,*PORTS[1:]))),"A reported comparator changes the stated pre-use roster, source identity or any actual operand")
    source=base+births[:source_age]
    copied=tuple(tuple(sorted(name_map.get(v,v) for v in source[i])) for i in indices)
    require(core==copied and set(names(core))<=private_names|set(support) and not set(base)&set(core+sponsors),
            "The isolated private copy has a differently relabelled source or brings back a starting law verbatim")
    standalone_reference(core,support,q)
    earlier=base+retained+core+sponsors
    require(final not in earlier and len(earlier)==len(set(earlier)),"The diagnostic already holds this law or contains a repeated one")
    here={p for law in earlier for p in combinations(law,2)}
    principal=sorted(set(combinations(final,2))&here)
    require(principal and set(final)<=set(names(earlier)),"The final observed join has no held native sponsor or changes an old status")
    pair_counts=Counter(p for law in core for p in combinations(law,2) if set(p)<=private_names)
    connected={q}
    while True:
        enlarged=connected|{x for p in pair_counts if connected.intersection(p) for x in p}
        if enlarged==connected:
            break
        connected=enlarged
    fresh=[[list(p),n] for p,n in sorted(pair_counts.items()) if n>=2 and set(p)<=connected]
    require(fresh,"No repeated fresh pair belongs to the private reading")
    post=earlier+(final,)
    independent=exact.gate_and_prefixes(base,retained+core+sponsors+(final,),require_offer_support=False)
    before_outputs=signed_port_tables(earlier,support,q)
    after_outputs=signed_port_tables(post,support,q)
    require(before_outputs==[tuple(w for w in ALL if int(w[0])==t) for t in OLD_SIGNATURE.values()]
            and after_outputs==[tuple(w for w in MIXED if int(w[0])==t) for t in OLD_SIGNATURE.values()],
            "The private join alters the same two jointly projected bins")
    tested=recorded_private_matches(base,retained,old_names,core+sponsors,final,support,q,releases)
    matched=all(r["extends_before"] and not r["extends_after"] and r["reduced_before_after"]==[True,False] for r in tested)
    return {"private_q":q,"full_actual_names_tested":len(old_names),"written_prefix_gates":independent,"private_repeated_pairs":fresh,
            "sponsors_of_final_join":principal,"same_joint_tables":[before_outputs,after_outputs],"full_releases_comparison":tested,
            "full_match":matched,"all_33_private_single_deletions":private_singles(base,retained,core+sponsors,final,support,q) if matched else None}
