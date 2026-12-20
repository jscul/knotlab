"""Exact reached return comparisons, with explicit whole-roster weighting."""

import argparse
import hashlib
import json
import sys
import time
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, combinations_with_replacement
from math import comb
from pathlib import Path


RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(RESEARCH / "KEEP-BOTH-20261219-001/replayA"))
from literal_parts import fixed_word, ledger, require, resources, seed_check_and_state, words, witness


def launch():
    state,twelve = seed_check_and_state()
    trace = []
    q = require(state,(1,2),trace,"seed")
    p = tuple(range(3,9))
    a,b,c = [require(state,(p[i],q[i]),trace,"open two ordinary triples") for i in range(3)]
    d,e,f = [require(state,(a[i],b[i]),trace,"open two more ordinary triples") for i in range(3)]
    w,v = [require(state,(c[i],d[i]),trace,"build both ordinary fours") for i in range(2)]
    x = require(state,(e[0],f[0]),trace,"build both ordinary fives")
    g = require(state,(p[3],q[3]),trace,"release two opposed pairs")
    spectator = require(state,p[4:],trace,"redeem one opposed pair")
    groups = [a[3:],b[3:],c[2:],d[2:],e[1:],f[1:],w,v,x,g]
    return state,groups,{"twelve":twelve,"steps":trace,"menu":ledger(state),"spectator_even_six":spectator}


def mixed(size):
    return tuple((1<<(size-1))-sum(w%2==p for w in (0,size)) for p in (0,1))


def combine(tables):
    even,odd = 1,0
    for a,b in tables:
        even,odd = even*a+odd*b,even*b+odd*a
    return even,odd


def certify_ordinary(state,groups):
    factor = state.at(groups[0][0])
    assert factor.names=={n for g in groups for n in g}
    for g in groups:
        assert all(not fixed_word(factor.root,tuple((n,v) for n in g)) for v in (0,1))
    total = int(factor.even_odd[1]>0)
    assert combine(mixed(len(g)) for g in groups)[total]==factor.words
    return factor,{"groups":groups,"part_total":total,"missing_words":factor.words}


def issue_groups(names):
    groups = defaultdict(list)
    for n in sorted(names):
        groups[words.issue(n)].append(n)
    return list(groups.values())


def attached_in(factor):
    if len(factor.names)<=6:
        return ()
    return tuple(g[0] for g in issue_groups(factor.names) if len(g)==6 and g[0]>=9)


def intact_sixes_after(factor,pair):
    """A whole issued six at one parity factors by its full mixed-word slice."""
    candidates = [first for first in attached_in(factor) if all(not first<=n<first+6 for n in pair)]
    if not candidates:
        return ()
    a = words.cofactors(factor.root,*pair)
    # The new issue marks which two old orientations are required. Counting
    # the old six in their residue avoids building a full speculative update.
    residues = [t for t in (words.intersect(a[0,0],a[1,1]),words.intersect(a[0,1],a[1,0])) if t]
    assert residues
    separated = []
    for first in candidates:
        signs = {n%2 for root in residues for n in words.weights(root,first)}
        assert signs
        if len(signs)==1:
            separated.append((first,signs.pop()))
    return tuple(separated)


def confirm_positive(state,pair,predicted):
    after,receipt = state.copy(),[]
    require(after,pair,receipt,"check literal old-six separation")
    for first,bit in predicted:
        factor = after.at(first)
        assert factor.names==set(range(first,first+6)) and factor.even_odd[bit]==mixed(6)[bit]
    return receipt[0]


def pair_classes(grouped):
    for i,g in enumerate(grouped):
        if len(g)>=2:
            yield tuple(g[:2]),comb(len(g),2)
        for h in grouped[i+1:]:
            yield (g[0],h[0]),len(g)*len(h)


def ordinary_classes(groups):
    by_size = defaultdict(list)
    for group in groups:
        by_size[len(group)].append(group)
    sizes = sorted(by_size)
    for i,s in enumerate(sizes):
        a = by_size[s]
        yield tuple(a[0][:2]),len(a)*comb(s,2),f"double {s}"
        if len(a)>1:
            yield (a[0][0],a[1][0]),comb(len(a),2)*s*s,f"cross {s}+{s}"
        for t in sizes[i+1:]:
            b = by_size[t]
            yield (a[0][0],b[0][0]),len(a)*len(b)*s*t,f"cross {s}+{t}"


def release_census(state,factor,restrict=None,all_pairs=False,touch=False,allowed_sixes=None):
    """Count first-pair cases. Each within-holder class has exact transpositions."""
    if all_pairs:
        names = sorted(restrict if restrict is not None else factor.names)
        choices = [(pair,1) for pair in combinations(names,2)]
    else:
        groups = issue_groups(factor.names)
        if restrict is not None:
            groups = [tail for g in groups for side in (True,False) if (tail:=[n for n in g if (n in restrict)==side])]
        assert all(words.swap(factor.root,g[0],n) for g in groups for n in g[1:])
        choices = [(pair,m) for pair,m in pair_classes(groups)
                   if restrict is None or (any(n in restrict for n in pair) if touch else all(n in restrict for n in pair))]
    total = sum(m for pair,m in choices)
    hits,rows,checked = 0,[],None
    if attached_in(factor):
        for pair,m in choices:
            releases = intact_sixes_after(factor,pair)
            if allowed_sixes is not None:
                releases = tuple((g,s) for g,s in releases if g in allowed_sixes)
            if releases:
                hits += m
                if checked is None:
                    checked = confirm_positive(state,pair,releases)
            rows.append({"pair":pair,"names_of_this_type":m,"released_old_sixes":releases})
    return {"total_pairs":total,"releases":hits,"tested_types":len(choices),"paid_example":checked,"rows":rows}


def two_draws(state,groups,certificate):
    main = state.at(groups[0][0])
    c,n = len(main.names),len(state.live())
    classes = list(ordinary_classes(groups))
    assert sum(m for pair,m,_ in classes)==comb(c,2)
    first = release_census(state,main)
    assert not first["releases"]
    step_mass = Fraction(2,n*(c-1))
    global_return = projected_return = consecutive_parent = Fraction(0)
    rows = []
    for pair,m,label in classes:
        after,receipt = state.copy(),[]
        issue = require(after,pair,receipt,"first global draw type inside parent")
        descendants = (main.names-set(pair))|set(issue)
        parts = [f for f in after.factors if f.names<=descendants]
        assert set().union(*(p.names for p in parts))==descendants
        larger = max(parts,key=lambda f: len(f.names))
        assert sum(len(p.names)==len(larger.names) for p in parts)==1
        nc = len(larger.names)
        results = [release_census(after,item) for item in parts]
        projected = next(result for pair_,result in zip(parts,results,strict=True) if pair_ is larger)
        full = sum(Fraction(2*sc["releases"],(n+4)*(len(f.names)-1)) for f,sc in zip(parts,results,strict=True))
        assert full == Fraction(2*projected["releases"],(n+4)*(nc-1))
        assert all(r["total_pairs"]==comb(len(p.names),2) for r,p in zip(results,parts,strict=True))
        global_return += m*step_mass*full
        projected_return += Fraction(m,comb(c,2))*Fraction(projected["releases"],comb(nc,2))
        consecutive_parent += m*step_mass*Fraction(nc,n+4)
        rows.append({"type":label,"first_pair_multiplicity":m,"receipt":receipt[0],
                     "after_parent_sizes":sorted(len(f.names) for f in parts),"successful_second_pairs":projected["releases"],
                     "second_pair_types":sum(r["tested_types"] for r in results),"positive_example":projected["paid_example"]})
    # An exterior draw keeps every parent word and therefore cannot qualify at either step.
    outside = [(len(f.names),comb(len(f.names),2)) for f in state.factors if f is not main]
    assert sum(size for size,pairs in outside)==n-c
    four_count = sum(len(g)==4 for g in groups)
    analytic = Fraction(12*four_count,n*(c-1))*Fraction(4*(c+4-8),(n+4)*(c+4-1))
    assert global_return==analytic
    return {"ordinary":certificate,"C":c,"N":n,"outside_parts":outside,"outside_first_probability":str(Fraction(n-c,n)),
            "global_two_draw_probability":str(global_return),"parent_service_two_draw_probability":str(projected_return),
            "given_both_global_draws_service_parent":str(global_return/consecutive_parent),
            "both_global_draws_service_parent":str(consecutive_parent),"first_parent_types":rows}


def next_named(state,g,outside,expect):
    next_,steps = state.copy(),[]
    u = require(next_,(g[1],g[2]),steps,"common donor double")
    parent = next_.at(u[0])
    was_attached = len(parent.names)>6
    require(next_,(g[3],outside),steps,"common survivor with ordinary outsider")
    separates = was_attached and next_.at(u[0]).names==set(u)
    assert separates==expect
    return {"steps":steps,"old_six":u,"attached_after_double":was_attached,"released":separates}


def compare_c(start,groups,all_sizes):
    a,b,e,f,w,v,x,g = groups[2:]
    guard,steps = start.copy(),[]
    u = require(guard,a[:2],steps,"build the single size-two guard")
    r = a[2:]
    first = w[0]
    rows = []
    for size in all_sizes:
        donor = {4:b,5:e,6:v}[size]
        outcomes = []
        for choice in ("remainder","head"):
            state, trace = guard.copy(),[]
            inside = choice=="remainder"
            z = require(state,(first,r[0] if inside else u[0]),trace,"first outside payer changes its partner")
            released = state.at(u[0] if inside else r[0])
            assert released.names==set(u if inside else r)
            assert released.even_odd==((30,0) if inside else (0,2))
            beta = require(state,(r[1],donor[0] if inside else r[0]),trace,"repeat with the same surviving first payer")
            active = [*(g_ for g_ in groups if g_ not in (a,w,donor)),w[1:],z]
            independent = u if inside else beta
            if inside:
                active.extend((donor[1:],beta))
            else:
                active.extend((donor,u[1:]))
            assert state.at(independent[0]).names==set(independent)
            assert state.at(independent[0]).even_odd==(30,0)
            main,cert = certify_ordinary(state,active)
            receipts = two_draws(state,active,cert)
            mechanism = next_named(state,donor,w[1],(inside and size==5) or (not inside and size==4))
            outcomes.append({"first_choice":choice,"steps":trace,"menu":ledger(state),"independent_six":independent,
                             "first_released":sorted(released.names),"two_draws":receipts,"named_mechanism":mechanism})
        assert outcomes[0]["steps"][0]["price"]==outcomes[1]["steps"][0]["price"]
        p,q = (Fraction(result["two_draws"]["global_two_draw_probability"]) for result in outcomes)
        c,n = (outcomes[0]["two_draws"][key] for key in ("C","N"))
        delta = {4:-1,5:1,6:0}[size]
        assert all(result["two_draws"]["C"]==c and result["two_draws"]["N"]==n for result in outcomes)
        assert p-q==Fraction(12*delta,n*(c-1))*Fraction(4*(c+4-8),(n+4)*(c+4-1))
        if size==6:
            a_,b_ = (result["two_draws"]["ordinary"] for result in outcomes)
            assert sorted(map(len,a_["groups"]))==sorted(map(len,b_["groups"])) and a_["part_total"]==b_["part_total"]
            assert sorted((len(t["names"]),t["even_odd"]) for t in outcomes[0]["menu"]["parts"]) == sorted((len(t["names"]),t["even_odd"]) for t in outcomes[1]["menu"]["parts"])
        rows.append({"donor_size":size,"global_difference_remainder_minus_head":str(p-q),"settings":outcomes})
    return {"guard_preparation":steps,"R":r,"U":u,"outside_first":first,"rows":rows}


def section_check(before,after,pair,issued,daughter):
    old = before.at(pair[0])
    new = after.at(daughter[0])
    terminal_ones = set().union(*(witness(f.root) for f in after.factors))
    target = 1^(sum(n in terminal_ones for n in issued)%2)
    exterior = old.names-set(daughter)-set(pair)
    outside = [(n,int(n in terminal_ones)) for n in exterior]
    checks = []
    for x in (0,1):
        old_section = fixed_word(old.root,tuple(outside+[(pair[0],x),(pair[1],x^target)]))
        checks.append({"payer_orientation":[x,x^target],"equals_daughter":old_section==new.root})
    assert all(v["equals_daughter"] for v in checks)
    return {"live_exterior_ones":sorted(n for n,bit in outside if bit),"sections":checks}


def compare_e(start,groups):
    a,b = groups[2:4]
    outside = groups[6]
    prepared,steps = start.copy(),[]
    u,v = [require(prepared,g[:2],steps,"make a size-two guard") for g in (a,b)]
    x = require(prepared,u[:2],steps,"double original slots in U")
    y = require(prepared,u[2:4],steps,"double the next original pair in U")
    q = require(prepared,v[:2],steps,"double original slots in V")
    w = require(prepared,(v[2],q[0]),steps,"cross old slot with the first issue in V")
    families = (u[4:]+x+y,v[3:]+q[1:]+w)
    starts = ({x[0],y[0]},{w[0]})
    assert all(set(family)<prepared.at(family[0]).names and len(family)==14 for family in families)
    rows,states = [],[]
    for i,r in enumerate((a[2:],b[2:])):
        state,trace = prepared.copy(),[]
        pair = outside[0],r[0]
        issue = require(state,pair,trace,"release the named 14 with the same first payer")
        chosen,other = families[i],families[1-i]
        daughter = state.at(chosen[0])
        assert daughter.names==set(chosen) and set(other)<state.at(other[0]).names
        assert set(chosen+other).isdisjoint(pair+issue)
        local = release_census(state,daughter,all_pairs=True)
        assert local["total_pairs"]==91 and local["releases"]==(24 if i==0 else 0)
        attached = state.at(other[0])
        attached_internal = release_census(state,attached,restrict=set(other),all_pairs=True,allowed_sixes=starts[1-i])
        attached_touch = release_census(state,attached,restrict=set(other),touch=True,allowed_sixes=starts[1-i])
        assert attached_internal["total_pairs"]==91 and attached_touch["total_pairs"]==91+14*(len(attached.names)-14)
        rows.append({"released_family":i,"release":trace[0],"menu":ledger(state),"released_names":sorted(chosen),
                     "daughter_word_count":daughter.words,"first_internal":local,"still_attached_internal":attached_internal,
                     "first_service_release_probability":str(Fraction(local["releases"],local["total_pairs"])),
                     "still_attached_touch":attached_touch,"old_sections":section_check(prepared,state,pair,issue,chosen)})
        states.append(state)
    assert rows[0]["release"]["price"]==rows[1]["release"]["price"]
    same_pair = u[4],x[0]
    trials = []
    for i,state in enumerate(states):
        next_,receipts = state.copy(),[]
        require(next_,same_pair,receipts,"same named payment in first 14")
        partner = next_.at(y[0])
        signs = sorted({w_%2 for w_ in words.weights(partner.root,y[0])})
        assert signs==([0] if i==0 else [0,1])
        assert (partner.names==set(y))==(i==0)
        later = []
        works = next_.birth((y[0],outside[1]),later,"outside meeting of the same surviving six")
        assert bool(works)==bool(i)
        trials.append({"payment":receipts[0],"other_old_six":y,"old_six_signs":signs,"outside_test":later[0]})
    return {"preparation":steps,"before_release":ledger(prepared),"families":families,"releases":rows,"same_pair_control":trials}


def control_e6(start,six):
    state,trace = start.copy(),[]
    parent = state.at(six[0])
    assert parent.names==set(six) and parent.even_odd==(30,0)
    assert all(words.swap(parent.root,six[0],n) for n in six[1:])
    u = require(state,six[:2],trace,"one of fifteen equivalent first doubles in E6")
    local = state.at(u[0])
    second = release_census(state,local,all_pairs=True)
    assert second["total_pairs"]==45 and second["releases"]==0
    rows,result = [],Fraction(0)
    for pair,m in pair_classes([six[2:],u]):
        later,steps = state.copy(),[]
        v = require(later,pair,steps,"representative second local service in E6")
        daughter = later.at(v[0])
        assert len(daughter.names)==14
        third = release_census(later,daughter,all_pairs=True)
        assert third["total_pairs"]==91
        result += Fraction(m,45)*Fraction(third["releases"],91)
        rows.append({"second":steps[0],"second_multiplicity":m,"third":third})
    assert result==Fraction(16,455)
    return {"first":trace[0],"second_cases":rows,"no_release_first_two":True,"local_three_probability":str(result)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    schedule = parser.add_mutually_exclusive_group()
    schedule.add_argument("--pilot",action="store_true",help="donor four, the E comparison, and the E6 control")
    schedule.add_argument("--donor",type=int,choices=(4,5,6),help="run one C size in a fresh process")
    args = parser.parse_args()
    began = time.monotonic()
    start,groups,preparation = launch()
    result = {"launch":preparation,"C":compare_c(start,groups,(args.donor or 4,))}
    if args.donor is None:
        result.update(E=compare_e(start,groups),old_E6_control=control_e6(start,preparation["spectator_even_six"]))
    result["resources"] = resources(began)
    result["registration_sha256"] = hashlib.sha256((Path(__file__).parents[1]/"preregistration.md").read_bytes()).hexdigest()
    print(json.dumps(result,separators=(",",":")))


if __name__=="__main__":
    main()
