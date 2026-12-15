"""Replay the old-pair redemption and its third-single return at physical names."""

import argparse
from collections import Counter
from itertools import combinations
import json
from math import prod
from pathlib import Path
import sys

RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / "CHANGE-THE-LOSS-20261215-001" / "finite"))
from transfer import all_j_watches, census_compare, literal_branch
from endpoints import Tape, actual, check_j_pretype, factor, word_pay, word_permission
from fresh import odds_at_fixed_exterior, parity_tests, verify_factor, word_filter
from restart import family_window, home, law


def prescription(m, route, pilot):
    tape = Tape()
    tape.spend_c()
    s = tape.append(tape.t, "redeem_T")
    u = tape.append(s[:2], "S_double")
    f = tape.append((s[2],u[0]), "S_cross")
    remaining = s[3:]
    five = u[1:]
    stock = []
    for _ in range(m):
        new = tape.append((five[0],f[0]), "bank_cross")
        stock.append(five[1:])
        five, f = f[1:], new
    h = tape.append((remaining[0],f[0]), "g")
    g = len(tape.rows)
    roles = {"f":9, "f_watch":tape.source_watch, "f_rival":(tape.a[0],tape.a[-1]),
             "S":s, "R":remaining, "body":stock+[five,f], "F":f, "H":h,
             "g":g, "g_watch":(remaining[1],f[1]), "g_rival":(f[0],f[-1])}
    if pilot:
        return tape,roles
    for i in (0,2,4):
        tape.append(h[i:i+2], "spend_H")
    if route == "filter":
        k = tape.append(f[1:3], "K")
        left = tape.append(k[:2], "K_left")
        right = tape.append(k[2:4], "K_right")
        tape.append((left[0],right[0]), "K_cross")
        tape.append((k[4],left[1]), "force_K_odd")
        d = tape.append(f[3:5], "D")
    else:
        d = tape.append(remaining[1:], "redeem_R_pair")
    roles.update(D_entry=len(tape.rows), D_names=d)
    groups, watch = tape.open_j(d)
    roles.update(J=len(tape.rows), J_groups=groups, J_watch=watch)
    return tape,roles


def sections(m,tape,roles,di,words):
    f, g = roles["f"], roles["g"]
    names = tuple(sorted(roles["R"] + sum(roles["body"],())))
    assert len(names)==14+4*m
    actual_word = words[g-1]
    changed = words[f-1]
    for row in tape.rows[f-1:g-1]:
        pair = roles["f_rival"] if row["rank"]==f else row["pair"]
        assert word_permission(di,changed,pair)=="offered"
        changed = word_pay(di,changed,row,pair)
        if row["rank"]==13:
            assert odds_at_fixed_exterior(di,changed,roles["S"])
    common = 1
    for body in roles["body"]:
        common = di.and_(common,word_filter(di,body,set(range(1,len(body)))))
    mixed_r = word_filter(di,roles["R"],{1,2})
    total = parity_tests(di,names)
    for q in (0,1):
        parity = total[(q+m)%2]
        expected = di.and_(parity,di.and_(common,mixed_r) if q==0 else common)
        if q==0:
            verify_factor(di,actual_word,names,expected)
        restricted = di.and_(di.negate(changed[0]),parity)
        if q==1:
            # Odd sector of the changed source factors at one common exterior.
            verify_factor(di,(di.negate(restricted),changed[1]),names,expected)
    factor(di,words[13],roles["S"],{2,4})


def census(di,words,states,tape,roles,start):
    rows = tape.rows
    pool = home(states[start-1],rows[start-1]["pair"][0]).names
    results = Counter()
    for alt in combinations(sorted(pool),2):
        if set(alt)==set(rows[start-1]["pair"]):
            continue
        status, stopped, saved, method, last = census_compare(
            di,words,states,rows,roles,start,roles["J"],alt)
        own = saved.get(start)==["offered","offered"]
        mid = saved.get(roles["g"])==["offered","offered"]
        results[(status,stopped,own,mid,last,method)] += 1
    return [[*k,v] for k,v in sorted(results.items(),key=str)]


def check(m,route,pilot,all_changes):
    tape,r = prescription(m,route,pilot)
    rows = tape.rows
    di,words,states = actual(tape)
    sections(m,tape,r,di,words)
    f,g = r["f"],r["g"]
    def branch(source,target,alt):
        return literal_branch(di,words,states,rows,r,source,target,alt)
    def window(source,target,issue):
        records = family_window(rows,states,source,target)
        uses = [(row["rank"],sorted(set(issue)&set(row["pair"]))) for row in rows[source:target-1]
                if set(issue)&set(row["pair"])]
        assert set(issue)=={name for _,names in uses for name in names}
        return {"ranks_and_slots":uses, "family_price":prod(z[3] for z in records)}
    x = branch(f,g,r["f_rival"])
    assert x["outcome"]=="saved" and x["watches"][f]==["offered","offered"]
    assert rows[g-1]["acting_part"]==14+4*m
    for key,mark in (("f",f),("g",g)):
        assert [word_permission(di,words[i],r[key+"_watch"])
                for i in (mark-1,mark)]==["offered","refused"]
    # The early alternative can use the identical named issue slots.
    result = {"m":m,"route":route,"rows":rows,"roles":r,
              "seed_price":prod(row["price"] for row in rows),"f_to_g":x,
              "f_spending":window(f,g,tape.c)}
    if pilot:
        assert branch(g,g,r["g_rival"])["outcome"]=="saved"
        return result
    j = r["J"]
    check_j_pretype(di,words[j-1],r["J_groups"])
    factor(di,words[r["D_entry"]],r["D_names"],{2,4})
    assert len(all_j_watches(r))==rows[j-1]["lost_meetings"]==20
    for w in all_j_watches(r):
        assert [word_permission(di,words[i],w) for i in (j-1,j)]==["offered","refused"]
    g_j, f_j = branch(g,j,r["g_rival"]), branch(f,j,r["f_rival"])
    assert g_j["watches"][g]==["offered","offered"]
    if route=="filter":
        assert g_j["outcome"]=="saved" and g_j["full_odd_at_D"]
        assert f_j["outcome"]=="lost"
        bank = r["body"][-2][0]
        small = (16,20,24,28,32,36,40,44,26)
        for i,row in enumerate(rows[g:j]):
            same = home(states[g+i],bank) is home(states[g+i],row["pair"][0])
            assert same == (i<len(small))
        assert [row["acting_part"] for row in rows[g:j]] == [s+4*m for s in small]+[6,10,14]
    else:
        assert g_j["outcome"]=="lost" and not g_j["full_odd_at_D"]
        assert f_j["outcome"]=="saved"
    omit_f,omit_g = branch(f,g,None),branch(g,j,None)
    assert omit_f["outcome"]==omit_g["outcome"]=="missing"
    result.update(g_to_J=g_j,f_to_J=f_j,g_spending=window(g,j,r["H"]),
                  missing_after_omission=[omit_f["stopped_at"],omit_g["stopped_at"]])
    if all_changes and m==0:
        candidates = census(di,words,states,tape,r,f if route=="filter" else g)
        assert all(item[4]==0 for item in candidates)
        result.update(census=candidates,number_of_changes=sum(x[-1] for x in candidates))
    return result


if __name__ == "__main__":
    arg = argparse.ArgumentParser()
    arg.add_argument("m",type=int)
    arg.add_argument("--route",choices=["filter","short"],default="filter")
    arg.add_argument("--pilot",action="store_true")
    arg.add_argument("--all-changes",action="store_true")
    arg.add_argument("--output",type=Path)
    opt=arg.parse_args()
    law.LIMIT=15
    result=check(opt.m,opt.route,opt.pilot,opt.all_changes)
    for k in ("m","route","seed_price","f_spending","g_spending","number_of_changes","census"):
        if k in result:
            print(k,result[k])
    if opt.output:
        opt.output.write_text(json.dumps(result,default=str,indent=2)+"\n")
