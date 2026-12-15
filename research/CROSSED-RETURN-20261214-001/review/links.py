"""Check the registered six payments on named physical knots, including rivals."""

import argparse
from collections import Counter
from fractions import Fraction
from itertools import combinations
import json
from pathlib import Path
import sys

RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / "AFTER-USE-20261214-001/review"))
from suppliers import loss, offered, parts, payment_price, row, where
from collective_return import Cut, roots, support


def template(retire):
    tape, start, _ = roots(False)["even"]
    schedule = []
    slot = tape.slot

    def issue(title,p):
        nonlocal slot
        r = row(slot,tuple(p))
        schedule.append((title,tuple(p),r))
        slot += 1
        return r.fresh

    def spent(label,out):
        for i in (0,2,4):
            issue(label+str(i//2+1),out[i:i+2])

    src = tape
    u = issue("intro a",start[:2])
    v = issue("intro b",start[2:4])
    intro = issue("incoming",(u[0],v[0]))
    spent("retire incoming ",intro)
    q = issue("new Q",start[4:6])
    a = issue("one",q[:2])
    c = issue("two",(q[2],a[0]))
    w = issue("three",(q[3],a[1]))
    if retire:
        spent("retire W ",w)
    b = issue("four",a[2:4])
    j = issue("five",(b[0],c[2]))
    if retire:
        spent("retire J ",j)
    d = issue("six",a[4:6])
    t = issue("read A",d[:2])
    k = issue("read C",(d[2],t[0]))
    issue("read",(d[3],t[1]))
    watches = {"incoming":[(start[4],u[2])], "three":[(q[4],c[4]),(q[4],a[4])],
               "five":[(a[4],b[1])],"read":[(d[4],k[4]),(d[4],t[4])]}
    rivals = {"incoming":(u[0],u[1]),"three":c[:2],"five":c[2:4]}
    return src,schedule,watches,rivals,dict(q=q,u=a,c=c,b=b,d=d,w=w,j=j)


def follow(start,steps,watches,changes,full=False):
    tape, cost = start.tape,start.cost
    records = {}
    payments = []
    for title,p,r in steps:
        if title in changes:
            p = changes[title]
        if p is None:
            continue
        if offered(tape,p) != "yes":
            return {"failure":[title,*p,offered(tape,p)],"watches":records},tape
        pr = payment_price(tape,p)
        cost *= pr
        after = tape + (type(r)(p[0],p[1],r.fresh,r.fresh_mask),)
        if title in watches:
            records[title] = {"watch":[[offered(tape,q),offered(after,q)] for q in watches[title]],
                              "separates":loss(tape,after,p[0]),"prepart":len(where(tape,p[0]))}
        payments.append([title,p,r.fresh[0],str(pr)])
        tape = after
    res = {"watches":records,"from_seed":str(cost)}
    if full:
        res["rows_after_six_births"] = payments
    return res,tape


def enum(start,steps,ws,base,role,final,pilot):
    idx = next(i for i,s in enumerate(steps) if s[0]==role)
    end = next(i for i,s in enumerate(steps) if s[0]==final)+1
    _,pre = follow(start,steps[:idx],ws,{})
    candidates = sorted(combinations(sorted(where(pre,steps[idx][1][0])),2))
    classes = Counter()
    examples = {}
    for p in candidates[:10 if pilot else None]:
        rec,_ = follow(start,steps[:end],ws,{role:p})
        if "failure" in rec:
            what,_,_,reason = rec["failure"]
            key = what+" "+reason
        else:
            old = rec["watches"][role]
            target = rec["watches"][final]["watch"][0]
            key = f"old {old['separates']} "+"/".join(old["watch"][0])+"; next "+"/".join(target)
        classes[key] += 1
        if key not in examples:
            examples[key] = {"pair":p,**rec}
    return {"offered_including_actual":len(candidates),"counts":classes,"examples":examples}


def prove_pair(start,steps,ws,ids,pilot):
    idx = next(i for i,s in enumerate(steps) if s[0]=="three")
    _,pre = follow(start,steps[:idx],ws,{})
    a,c,q = (ids[k] for k in ("u","c","q"))
    tally = Counter()
    for p in sorted(combinations(sorted(where(pre,a[1])),2))[:10 if pilot else None]:
        _,changed = follow(start,steps[:idx+1],ws,{"three":p})
        can = offered(changed,q[4:6])
        if can != "yes":
            tally["pair "+can] += 1
            continue
        m = Cut(changed,len(changed),Fraction(1))
        m,r = m.issue(q[4:])
        got = support(m,r)
        assert got == {0}
        tally["paid; even"] += 1
    return tally


def check(retire,pilot):
    start,steps,ws,rivals,ids = template(retire)
    q,a,c,b = (ids[k] for k in ("q","u","c","b"))
    changes = {"actual":{},**{k:{k:v} for k,v in rivals.items()},
               "keep Q4 instead":{"three":(q[3],c[1])},
               "keep U2 instead":{"three":(a[1],c[0])},
               **{"omit "+k:{k:None} for k in rivals}}
    trials = {key:follow(start,steps,ws,val,True)[0] for key,val in changes.items()}
    tests = {role:enum(start,steps,ws,rivals,role,final,pilot)
             for role,final in (("three","five"),("five","read"))}
    return {"named":trials,"all_rivals":tests,"released_Q_pair":prove_pair(start,steps,ws,ids,pilot)}


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--pilot",action="store_true")
    a = p.parse_args()
    print(json.dumps({str(r):check(r,a.pilot) for r in (False,True)},indent=2))
