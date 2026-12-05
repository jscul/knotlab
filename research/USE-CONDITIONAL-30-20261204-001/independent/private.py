"""Independent gate, word-table and full-state checks for a reported private counterpart."""

from collections import Counter
from itertools import combinations

from pysat.solvers import Glucose4

from conditional import (ALL,ANCHOR,HOLDER,JOIN,MIXED,TARGETS,USE,admitted,clauses,exact,model,names,pins,require)


def reductions(stage,support,q):
    section = []
    ports = (q,*JOIN[1:])
    with Glucose4(bootstrap_with=list(clauses(stage))) as solver:
        for w in TARGETS:
            fixed = pins(support,exact.as_word(w,support))
            section.append(tuple(tag for tag in ALL if solver.solve(assumptions=fixed+pins(ports,tag))))
    return section


def all_private_deletions(base,retained,construction,final,support,q):
    width = max(names(base+retained+construction+(final,))) + 1
    guards = tuple(range(width+1,width+1+len(base)))
    restrictions = [(-guard,*term) for guard,law in zip(guards,base,strict=True) for term in clauses((law,))]
    formulas = list(clauses(retained+construction+(final,)))+restrictions
    results = []
    decisions = []
    with Glucose4(bootstrap_with=formulas) as solver:
        for cut in [(x,) for x in range(len(base))]+list(combinations(range(len(base)),2)):
            active = tuple(-g if i in cut else g for i,g in enumerate(guards))
            data = []
            for sign,target in enumerate(TARGETS):
                fixed = pins(support,exact.as_word(target,support)) + pins(JOIN[1:],str(sign)*2)
                if solver.solve(assumptions=active+fixed):
                    state = model(solver) & ((1 << width) - 1)
                    laws = tuple(law for i,law in enumerate(base) if i not in cut)+retained+construction+(final,)
                    require(exact.as_word(state,(q,)) != str(sign) and all(admitted(state,law) for law in laws),
                            "A private released equal word has no model in its whole dropped roster")
                    data.append({"reference_equal_word":str(sign)*3,"state_hex":hex(state)})
            if data:
                results.append({"removed_original_indices":cut,"released":data})
            decisions.append([cut,[r["reference_equal_word"] for r in data]])
    return {"singles_tested":len(base),"pairs_tested":len(base)*(len(base)-1)//2,"positive_cases":results,"decisions":decisions}


def replay_full_releases(base,old_context,old_raw,construction,final,support,holder,release_cases):
    observations = []
    for case in release_cases:
        cut = case["deleted_original_indices"]
        held = tuple(k for i,k in enumerate(base) if i not in cut)+old_context+construction
        with (Glucose4(bootstrap_with=list(clauses(held))) as before,
              Glucose4(bootstrap_with=list(clauses(held+(final,)))) as after):
            for release in case["released"]:
                raw = int(release["actual_state_hex"],16)
                sign = release["copied_equal_word"][0]
                fixed = pins(old_raw,exact.as_word(raw,old_raw)) + pins((holder,),sign)
                support_word = exact.as_word(TARGETS[int(sign)],support)
                require(exact.as_word(raw,support)==support_word and exact.as_word(raw,JOIN[1:])==sign*2,
                        "The test is not a true full raw counterexample of the actual intervention")
                passes = before.solve(assumptions=fixed)
                both = after.solve(assumptions=fixed)
                observation = {"actual_state_hex":hex(raw),"original_indices":cut,"reference_sign":int(sign),
                               "private_extension_before":passes,"private_extension_after":both}
                if passes:
                    state = model(before)
                    require(exact.as_word(state,old_raw)==exact.as_word(raw,old_raw) and all(admitted(state,law) for law in held)
                            and exact.as_word(state,(holder,*JOIN[1:])) == sign*3, "A purported match changes an actual raw value or guard law")
                    observation["intact_private_extension_hex"] = hex(state)
                reduced = pins(support,support_word) + pins(JOIN[1:],sign*2) + pins((holder,),sign)
                observation["reduced_extension_before"] = before.solve(assumptions=reduced)
                observation["reduced_extension_after"] = after.solve(assumptions=reduced)
                observations.append(observation)
    return observations


def audit_private(base,births,support,retained,core,sponsors,renaming,final,source_birth,releases,score=True):
    support = tuple(support)
    retained,core,sponsors = (exact.raw_knots(l) for l in (retained,core,sponsors))
    raw_prefix = births[:USE-1]
    raw_scope = names(base+raw_prefix)
    raw_all = set(raw_scope)
    q = renaming[HOLDER]
    require(retained in (raw_prefix,tuple(k for k in raw_prefix if HOLDER not in k)) and source_birth in (ANCHOR,USE-1)
            and final == tuple(sorted((q,*JOIN[1:]))) and q not in raw_all, "The supposed private match changes an existing operand or grows a different raw context")
    renamed = set(renaming.values())
    require(not set(support) & set(renaming) and len(renaming) == len(renamed) and not renamed & raw_all
            and set(names(core)) <= set(support) | renamed and not set(base) & set(core+sponsors),
            "An ostensibly private source core shares other old names or restores a withdrawn lower law")
    inverse = {v:k for k,v in renaming.items()}
    source = set(base + births[:source_birth])
    require(all(tuple(sorted(inverse.get(x,x) for x in law)) in source for law in core), "An alleged private core law has no real earlier predecessor")
    with Glucose4(bootstrap_with=list(clauses(core))) as solo:
        for sign, target in enumerate(TARGETS):
            fixed = pins(support,exact.as_word(target,support))
            require(solo.solve(assumptions=fixed+pins((q,),str(sign))) and not solo.solve(assumptions=fixed+pins((q,),str(1-sign))),
                    "The actual stage or an added sponsor is supplying a value missing from the isolated private source")
    earlier = base+retained+core+sponsors
    prior_pairs = {pair for law in earlier for pair in combinations(law,2)}
    private_pairs = Counter(pair for law in core for pair in combinations(law,2) if not set(pair) & raw_all)
    connected = {q}
    while True:
        reached = connected | {name for pair in private_pairs if connected.intersection(pair) for name in pair}
        if reached == connected:
            break
        connected = reached
    repeated = [[*pair,n] for pair,n in sorted(private_pairs.items()) if n>=2 and set(pair)<=connected]
    joined_pairs = sorted(prior_pairs.intersection(combinations(final,2)))
    require(final not in earlier and joined_pairs and repeated and set(final) <= set(names(earlier)),
            "No qualifying repeated fresh pair or already-held sponsor supports the private final offer")
    before,after = reductions(earlier,support,q),reductions(earlier+(final,),support,q)
    require(before == [tuple(w for w in ALL if w[0]==str(s)) for s in (0,1)]
            and after == [tuple(w for w in MIXED if w[0]==str(s)) for s in (0,1)], "The private join changes the exact two signed word tables")
    gates = exact.gate_and_prefixes(base,retained+core+sponsors+(final,),require_offer_support=False)
    joined = replay_full_releases(base,retained,raw_scope,core+sponsors,final,support,q,releases)
    success = all(r["private_extension_before"] and not r["private_extension_after"] and r["reduced_extension_before"]
                  and not r["reduced_extension_after"] for r in joined)
    panel = all_private_deletions(base,retained,core+sponsors,final,support,q) if score and success else None
    return {"is_matched_on_all_tested_raw_witnesses":success,"prefixes":gates,"qualifying_prior_pairs_at_join":joined_pairs,
            "repeated_private_pairs_connected_to_q":repeated,"before_by_bin":before,"after_by_bin":after,
            "all_private_deletions":panel,"full_raw_release_extension_checks":joined}
