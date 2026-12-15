"""Spend all of C and W. Keep separate the earlier and later intervention horizons."""

import argparse
from collections import Counter
from itertools import combinations
import json

from links import follow, offered, row, template, where


def setup(complete_c):
    start,old,ws,old_rivals,ids = template(False)
    idx = next(i for i,s in enumerate(old) if s[0]=="three")
    rows = list(old[:idx+1])
    slot = start.slot + len(rows)
    q,u,c,w = [ids[k] for k in ("q","u","c","w")]

    def issue(title,p):
        nonlocal slot
        r = row(slot,p)
        rows.append((title,p,r))
        slot += 1
        return r.fresh

    def retire(label,r):
        return [issue(label+str(i//2+1),r[i:i+2]) for i in (0,2,4)]

    issue("redeem old pair",q[4:6])
    if complete_c:
        a = retire("C ",c)
        target_group = None
    else:
        s = issue("C first",c[:2])
        t = issue("C second",c[2:4])
        target_group = issue("C cross",(s[0],t[0]))
    l = retire("W ",w)
    b = issue("four",u[2:4])
    j = issue("five",(b[0],l[0][0] if complete_c else target_group[0]))
    retire("J ",j)
    d = issue("six",u[4:])
    x = issue("read A",d[:2])
    y = issue("read C",(d[2],x[0]))
    issue("read",(d[3],x[1]))
    ws["five"] = [(u[4],a[0][0] if complete_c else target_group[1]),(u[4],b[1])]
    ws["read"] = [(d[4],y[4]),(d[4],x[4])]
    alternatives = {"actual":{}, "incoming":{"incoming":old_rivals["incoming"]},
                    "Q4,U6":{"three":(q[3],u[5])},"U2,U6":{"three":(u[1],u[5])},
                    "older five":{"five":a[1][:2] if complete_c else l[1][:2]},
                    "C5,C6":{"three":c[4:6]}}
    if not complete_c:
        alternatives["C5,S2 at five"]={"five":(c[4],s[1])}
    return start,rows,ws,alternatives


def verify(pilot,complete_c):
    start,steps,ws,alternatives = setup(complete_c)
    third = next(i for i,s in enumerate(steps) if s[0]=="three")
    fifth = next(i for i,s in enumerate(steps) if s[0]=="five")
    _,pre = follow(start,steps[:third],ws,{})
    legal = list(combinations(sorted(where(pre,steps[third][1][0])),2))
    outcomes = Counter()
    live = []
    for p in legal[:5 if pilot else None]:
        result,_ = follow(start,steps[:fifth+1],ws,{"three":p})
        if "failure" in result:
            stage,_,_,status = result["failure"]
            outcomes[stage+" "+status] += 1
        else:
            outcomes["completed"] += 1
            live.append(dict(earlier=p,**result))
    named = {k:follow(start,steps,ws,ch,True)[0] for k,ch in alternatives.items()}
    ends=[]
    for p in legal[:5 if pilot else None]:
        rr,_ = follow(start,steps,ws,{"three":p})
        if "failure" not in rr:
            ends.append(dict(earlier=p,**rr))
    _,premid = follow(start,steps[:fifth],ws,{})
    late_set = sorted(combinations(sorted(where(premid,steps[fifth][1][0])),2))
    late = Counter()
    for p in late_set[:5 if pilot else None]:
        r,_ = follow(start,steps,ws,{"five":p})
        if "failure" in r:
            k,_,_,why = r["failure"]
            late[k+" "+why] += 1
        else:
            mine = r["watches"]
            late[str((mine["five"]["separates"],mine["five"]["watch"][0],mine["read"]["watch"][0]))] += 1
    return {"all_through_fifth":outcomes,"eligible_through_fifth":live,
            "eligible_through_final":ends,"all_fifth_pairs":late,"named":named}


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--pilot",action="store_true")
    pilot=p.parse_args().pilot
    print(json.dumps({label:verify(pilot,b) for label,b in (("first",True),("second",False))},indent=2))
