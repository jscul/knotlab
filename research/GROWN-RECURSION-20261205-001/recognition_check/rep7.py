"""Audit the distinct retrospective b54→b58 lead on the saved N replicate 7."""

from functools import cache
from itertools import combinations, product
import gzip
import json
from pathlib import Path
from time import perf_counter

from recognize import (FAMILY, HERE, SEAL, digest, inverse, model, names, pins, read,
                       require, roster, solver, source, stage_check, words_at)


MARK, USE = 54, 58
R = (28, 29, 32, 35)
TARGET = (28, 32, 35, 45)
SOURCE_SIGNS = ("0100", "1011")
TARGET_SIGNS = ("0000", "1111")
SIGNED = dict(zip(TARGET_SIGNS, SOURCE_SIGNS, strict=True))


def omit(stage, index):
    return stage[:index]+stage[index+1:]


def held(stage):
    return {pair for law in stage for pair in combinations(law, 2)}


def original_pins(value):
    return tuple((v+1) * (1 if value >> v & 1 else -1) for v in range(27))


def projected(stage, units):
    """One full witness per complete original assignment, with exact blocking."""
    states = {}
    with solver(stage) as board:
        while board.solve(assumptions=units):
            sample = model(board)
            u = int(sample, 16) & ((1 << 27) - 1)
            require(hex(u) not in states, "A full-original blocking clause failed")
            states[hex(u)] = sample
            board.add_clause([-lit for lit in original_pins(u)])
    return states


def fixed_original(stage, cohorts, units):
    with solver(stage) as board:
        return {u: model(board) for u in cohorts if board.solve(assumptions=original_pins(int(u, 16)) + tuple(units))}


def ancestor_bypass(stage, axes, target, ancestor, expected):
    """Any solution whose ancestral word differs from the prescribed sign."""
    units = pins(axes, target)
    with solver(stage) as board:
        for bit in pins(ancestor, expected):
            if board.solve(assumptions=units+[-bit]):
                sample = model(board)
                return {"state": sample, "ancestor_word": "".join(str((int(sample, 16) >> v) & 1) for v in ancestor)}
    return None


def signed_returns(stage, *, target_axes=TARGET,earlier_axes=R,signs=SIGNED):
    result = {}
    for target, earlier in signs.items():
        units = pins(target_axes, target)
        earlier_units = pins(earlier_axes, earlier)
        total = projected(stage, units)
        aligned = projected(stage, units+earlier_units) if total else {}
        bypass = ancestor_bypass(stage, target_axes, target, earlier_axes, earlier) if total else None
        result[target] = {"all": total, "aligned": aligned, "bypass": bypass,
                          "exclusive": bool(aligned) and bypass is None}
    return result


def payment(base, events, *, omit_age=None, base_count=None, allow_alternates_before=None):
    """Record each actual payer and aliases from literal preceding writes."""
    stage, rows, first_actual_missing, first_unpaid = base, [], None, None
    origin_count = len(base) if base_count is None else base_count
    for event in events:
        age = event["birth"]
        if age == omit_age:
            continue
        pair, law = tuple(event["held_pair"]), tuple(event["knot"])
        pairs = held(stage)
        donors = [i for i, old in enumerate(stage) if set(pair) < set(old)]
        aliases = [p for p in combinations(law, 2) if p in pairs]
        # The inherited rule in control.funding prefers the actual pair,
        # then the first held pair in the sorted knot. Every member of a
        # held pair is already present, including in a deleted-roster case.
        chosen = None
        if donors:
            chosen = pair
        elif allow_alternates_before is not None and age < allow_alternates_before and aliases:
            chosen = aliases[0]
        row = {"age": age, "payer": pair, "knot": law, "donor_positions": donors,
               "aliases": aliases, "chosen_payer":chosen, "uses_actual":chosen==pair,
               "historically_payable": chosen is not None and first_unpaid is None}
        if not donors and first_actual_missing is None:
            first_actual_missing = age
        if chosen is None and first_unpaid is None:
            first_unpaid = age
        rows.append(row)
        stage += (law,)
    return {"initial_roster_count": origin_count, "first_missing_actual_payer": first_actual_missing,
            "first_unpaid":first_unpaid,"alternates":[r for r in rows if r["historically_payable"] and not r["uses_actual"]],"writes": rows}


def deletion_gate(stage_at, index, first, end):
    """Removing one NAE law can newly require only that law's missing signs."""
    written = stage_at(end)[index]

    def allowed(age):
        before_cut = stage_at(age)
        with solver(omit(before_cut, index)) as board:
            return board.solve(assumptions=pins(written, "000"))

    if allowed(end):
        return {"reached": end, "first_loss": None, "removed_knot": written}
    low, high = first, end
    while low < high:
        mid = (low + high) // 2
        if allowed(mid):
            low = mid + 1
        else:
            high = mid
    return {"reached": low-1, "first_loss": low, "removed_knot": written, "missing": ("000", "111")}


@cache
def private_gate(roster, private):
    """Test every triple involving a private name after proving real lifts."""
    written = set(roster)
    width = 1 + max(names(roster))
    with solver(roster) as board:
        for axes in combinations(range(width), 3):
            if not any(v in private for v in axes):
                continue
            for a, b in product("01", repeat=2):
                word = "0"+a+b
                if axes in written and word == "000":
                    continue
                if not board.solve(assumptions=pins(axes, word)):
                    return {"passes": False, "triple": axes, "missing": (word, inverse(word))}
    return {"passes": True}


def ordered_match(before, event, forbidden):
    """Rank original sponsors from this source stage before fixed future replay."""
    p = 1 + max(names(before))
    q = p+1
    true = tuple(event["knot"])
    drawn, third = tuple(event["held_pair"]), event["third"]
    pairs = [pair for pair in sorted(held(before)) if pair[1] < 27 and set(pair).isdisjoint(forbidden)]
    attempted = []
    for rank, (a, b) in enumerate(pairs, 1):
        first, second = (a,b,p), (a,p,q)
        neutral = (third,p,q)
        first_gate = private_gate(before+(first,), (p,))
        row = {"rank": rank, "anchors": (a,b), "first_sponsor": first_gate}
        attempted.append(row)
        if not first_gate["passes"]:
            continue
        context = before+(first,second)
        require(drawn in held(context) and (p,q) in held(context) and (a,p) in held(before+(first,)),
                "Matched sponsor steps need the original or previously written payers")
        row["second_sponsor"] = private_gate(context, (p,q))
        if not row["second_sponsor"]["passes"]:
            continue
        row["fork_gates"] = {"true": private_gate(context+(true,), (p,q)), "neutral": private_gate(context+(neutral,), (p,q))}
        if all(gate["passes"] for gate in row["fork_gates"].values()):
            return {"passes": True, "private": (p,q), "anchors": (a,b), "eligible_count": len(pairs),
                    "true": context+(true,), "neutral": context+(neutral,), "drawn_third": third,
                    "chosen_rank": rank, "attempts": attempted}
    return {"passes": False, "eligible_count": len(pairs), "attempts": attempted}


def continue_match(match, events, *, mark=MARK,use=USE,target_axes=TARGET,target_words=TARGET_SIGNS):
    p,q = match["private"]

    def mapped(numbers):
        return tuple(v+2 if v >= p else v for v in numbers)

    progression = {}
    for role in ("true", "neutral"):
        stage = match[role]
        steps = []
        live_through = mark
        for e in events:
            knot, payer = mapped(e["knot"]), mapped(e["held_pair"])
            need = payer in held(stage)
            trial = stage+(knot,)
            gate = private_gate(trial, (p,q)) if need else None
            steps.append({"age": e["birth"], "actual_payer": e["held_pair"], "mapped_knot": knot, "mapped_payer": payer,
                          "available": need, "private_triple_gate": gate})
            if not need or not gate["passes"]:
                break
            stage = trial
            live_through = e["birth"]
        progression[role] = {"live_through": live_through, "steps": steps, "terminal_paid_sha256": digest(stage)}
        if live_through >= use:
            at_use = stage[:len(match[role])+use-mark]
            cohorts = {sign: projected(at_use, pins(mapped(target_axes), sign)) for sign in target_words}
            progression[role]["originals_at_use"] = cohorts
    return progression


def read_run():
    refs = {}
    origin, base, start = source(refs)
    folder = FAMILY / "suffixes" / "rep-7"
    tape = read(SEAL, folder / "physical.json.gz", refs)
    stop = read(SEAL, folder / "stop.json", refs)
    grown = roster(tape["births"])
    full = start+grown
    stage_check(start, grown, tape, full, stop)
    return refs, base, full, origin, origin["events"]+tape["absolute_accepted_events"]


def introducing_comparison(before, introducing, events):
    """Replace (a,b,g) by the two registered writes, preserving the (a,g) pair.

    The private name r takes the old numerical name of g and all real names
    from g onward shift by one. The choice r=1-a lifts every retained real
    state, and removing r from a paid state satisfies the literal real cut.
    """
    a,b,g = tuple(introducing["knot"])
    age = introducing["birth"]
    require(g==introducing["third"] and g==1+max(names(before)) and (a,b)==tuple(introducing["held_pair"]),
            "The registered introducing comparison needs the actual fresh law and ordered payer")
    r = g

    def renumber(numbers):
        return tuple(v+(v>=g) for v in numbers)

    one,two = (a,b,r),(a,r,g+1)
    paid = before
    logs, states = [],{}
    for index, (new, pair) in enumerate(((one,(a,b)),(two,(a,r))),1):
        funded = pair in held(paid)
        trial = paid+(new,)
        gate = private_gate(trial,(r,)) if funded else None
        logs.append({"age":age,"sponsor_step":index,"law":new,"payer":pair,"funded":funded,"private_triples":gate})
        if not funded or not gate["passes"]:
            return {"live_through":age-1,"first_failure":logs[-1],"steps":logs},states,renumber
        paid = trial
    states[age] = paid
    for event in events:
        actual_age = event["birth"]
        old_law,old_pair = event["knot"], event["held_pair"]
        new,pair = renumber(old_law), renumber(old_pair)
        pairs = held(paid)
        funded = pair in pairs
        trial = paid+(new,)
        gate = private_gate(trial,(r,)) if funded else None
        donor_indices = [i for i,k in enumerate(paid) if set(pair)<set(k)]
        logs.append({"age":actual_age,"law":new,"payer":pair,"read_law":old_law,"read_payer":old_pair,"funded":funded,
                     "donor_positions":donor_indices,"available_aliases":[x for x in combinations(new,2) if x in pairs],"private_triples":gate})
        if not funded or not gate["passes"]:
            return {"live_through":actual_age-1,"first_failure":logs[-1],"steps":logs},states,renumber
        paid = trial
        states[actual_age] = paid
    return {"live_through":max(states),"first_failure":None,"steps":logs},states,renumber


def lifted_introduction_witnesses(physical, paid, models, introducing, renumber):
    a,_,r = introducing["knot"]
    real_names = sorted(names(physical))
    translated = dict(zip(real_names,renumber(real_names),strict=True))
    lifts = {}
    for original,witness in models.items():
        raw = int(witness,16)
        grown = sum(((raw>>name)&1)<<paid_name for name,paid_name in translated.items())
        grown |= (1-((raw>>a)&1))<<r
        require(all(len({(grown>>name)&1 for name in law})==2 for law in paid),
                "The prescribed private value did not lift a literal complete model")
        lifts[original] = hex(grown)
    return lifts


def earlier_omissions(at, base, events):
    results = []
    index0 = len(base)
    mark = events[MARK-1]
    for holder in sorted((set(mark["knot"]) & set(R)) - names(base)):
        introduced = next(e for e in events[:MARK-1] if holder in e["knot"])
        source_birth = introduced["birth"]
        index = index0+source_birth-1
        custody = payment(base, events, omit_age=source_birth)
        failure = custody["first_missing_actual_payer"]
        old_returns = signed_returns(omit(at(USE),index))
        mark_originals = {w: projected(omit(at(MARK),index),pins(R,w)) for w in SOURCE_SIGNS}
        matched, roster_at, map_real = introducing_comparison(at(source_birth-1),introduced,events[source_birth:])
        signed_paid, lifts = None,{}
        if MARK in roster_at:
            lifts["mark"] = {w: lifted_introduction_witnesses(omit(at(MARK),index), roster_at[MARK], models, introduced, map_real)
                             for w,models in mark_originals.items()}
        if USE in roster_at:
            signed_paid = signed_returns(roster_at[USE],target_axes=map_real(TARGET),earlier_axes=map_real(R))
            require(all(x["all"].keys()==old_returns[w]["all"].keys() for w,x in signed_paid.items()),
                    "The matched starting comparison did not preserve the complete original cohort")
            lifts["use"] = {w: lifted_introduction_witnesses(omit(at(USE),index),roster_at[USE],y["all"],introduced,map_real)
                           for w,y in old_returns.items()}
        results.append({"holder": holder, "introducing_offer": introduced, "registered_paid":matched,
                        "registered_paid_target_originals":signed_paid,"registered_explicit_private_lifts":lifts,
                        "first_missing_write": next((r for r in custody["writes"] if r["age"] == failure), None),
                        "payment": custody, "gate": deletion_gate(at,index,source_birth,len(events)),
                        "mark_originals": mark_originals,
                        "target_originals": old_returns})
    return results


def run():
    t = perf_counter()
    refs, base, full, origin, events = read_run()
    require(names(base) == set(range(27)), "Complete original masks require the sealed 27 originals")
    m = len(base)
    at = lambda age: full[:m+age]
    pre54, post54, pre58, post58 = map(at, (MARK-1, MARK, USE-1, USE))
    for before, after, axes, missing in ((pre54,post54,R,SOURCE_SIGNS), (pre58,post58,TARGET,TARGET_SIGNS)):
        left, right = words_at(before, axes), words_at(after, axes)
        require(len(left)==16 and set(left)-set(right)==set(missing), "The nominated root and use are not exact marked losses")
    phys = {}
    for source_sign in SOURCE_SIGNS:
        cohort = projected(pre54, pins(R,source_sign))
        physical_siblings = {}
        for i, name in enumerate(R):
            opposite = source_sign[:i]+inverse(source_sign[i])+source_sign[i+1:]
            physical_siblings[str(name)] = fixed_original(post54, cohort, pins(R, opposite))
        phys[source_sign] = {"before": cohort, "sibling_by_flipped_name": physical_siblings}
    use_intact = {}
    for sign, ancestor in SIGNED.items():
        cohort = projected(pre58,pins(TARGET,sign))
        h_opposite = sign[:-1]+inverse(sign[-1])
        use_intact[sign] = {"before": cohort, "sibling": fixed_original(post58,cohort,pins(TARGET,h_opposite)),
                            "sibling_also_flips_old_29": fixed_original(post58,cohort,pins(TARGET,h_opposite)+pins((29,),inverse(ancestor[1])))}

    candidates = []
    refidx = m+MARK-1
    raw_reference = signed_returns(omit(post58, refidx))
    reference = {"cut": at(MARK)[-1], "return": raw_reference, "payment": payment(base, events, omit_age=MARK),
                 "gate": deletion_gate(at, refidx, MARK, len(events))}
    for index, knot in enumerate(base):
        source_restore = {sign: projected(omit(post54,index), pins(R,sign)) for sign in SOURCE_SIGNS}
        target_restore = signed_returns(omit(post58,index))
        current = {"lower_index": index, "lower": knot, "mark_return": source_restore, "target_return": target_restore,
                   "payment": payment(omit(base,index),events), "gate": deletion_gate(at,index,0,len(events))}
        if all(source_restore.values()) and all(z["exclusive"] for z in target_restore.values()):
            current["original_overlap"] = {}
            for word, older in SIGNED.items():
                d = target_restore[word]["all"].keys()
                r = raw_reference[word]["all"].keys()
                target_sibling = word[:-1]+inverse(word[-1])
                keep_holder = inverse(word[0])+word[1:]
                units = pins(TARGET,target_sibling)+pins((29,),inverse(older[1]))
                current["original_overlap"][word] = {
                    "common_D_and_b54": sorted(d&r), "D_b54_same_sign": sorted(d&source_restore[older].keys()),
                    "D_intact_with_h45_and_old29_reversed": fixed_original(post58,d,units),
                    "b54_cut_intact_with_h45_and_old29_reversed": fixed_original(post58,r,units),
                    "b54_cut_intact_with_45_fixed_and_28_reversed": fixed_original(post58,r,pins(TARGET,keep_holder)),
                    "D_intact_with_45_fixed_and_28_reversed": fixed_original(post58,d,pins(TARGET,keep_holder))}
            mark = events[MARK-1]
            excluded = set(R) | set(mark["knot"]) | set(knot)
            match = ordered_match(pre54,mark,excluded)
            if match["passes"]:
                progression = continue_match(match, events[MARK:])
                current["matched_b54"] = {**{key: value for key, value in match.items() if key not in ("true","neutral")},
                                          "continued": progression}
                null = progression["neutral"].get("originals_at_use")
                if null is not None:
                    require(all(null[w].keys() == raw_reference[w]["all"].keys() for w in TARGET_SIGNS),
                            "The constructive matched neutral lost a complete original input")
            else:
                current["matched_b54"] = match
        candidates.append(current)
    return {"scope": "retrospective relabelled source on one sealed physical tape", "refs": refs,
            "source": {"birth": MARK, "axes": R, "lost": SOURCE_SIGNS, "actual_offer": events[MARK-1], "originals": phys},
            "target": {"birth": USE, "axes": TARGET, "lost": TARGET_SIGNS, "actual_offer": events[USE-1], "originals": use_intact},
            "source_omission": reference, "all_lower_rows": candidates, "original_designated_lower": origin["configuration"]["D"],
            "introducing_omissions": earlier_omissions(at, base, events),
            "new_draws": 0, "seconds": perf_counter()-t}


if __name__ == "__main__":
    result = run()
    blob = json.dumps(result, sort_keys=True, separators=(",", ":")).encode()
    with (HERE / "rep7.json.gz").open("xb") as out:
        out.write(gzip.compress(blob, mtime=0))
    print(result["seconds"])
