# Literal checks of three source comparisons

The bounded cases are the short overlapping loss on the other five, a source change consuming both center names, and the full turnover with zero or one extra growth round in the opposite-color stock. The pilot stops at the intermediate payment after one short preparation. For the turnover check compare exactly one fixed incoming and one fixed outgoing rival. Test the original and intermediate lost meetings separately. Check the full final fourteen and its lost meeting. Also extend the incoming double through the final destination on both turnover tapes and the overlapping-loss tape. This is independent replay using the symbolic missing-word operation and a separate physical part update. Each invocation writes no data to the checkout.

From the repository root extract the following block with sed and run \(\texttt{python3 -B - pilot}\), then substitute \(\texttt{other, TT, full, grow}\) for the larger checks. Set a 1.5 GiB address-space cap and 50-second timeout. This fixed test leaves arbitrary later partners and growing numbers of groups to the proof.

~~~python
from importlib import import_module
from pathlib import Path
import sys

sys.path.insert(0,str(Path("research/PRICE-A-CHANGE-20261215-001/replay").resolve()))
import_module("return")
from endpoints import Tape, actual, check_j_pretype, word_permission, word_pay
from restart import law

law.LIMIT=15
mode=sys.argv[1]
assert mode in ("pilot","other","TT","full","grow")
t=Tape()
f=t.source
x=t.append((t.b[1],t.c[0]),"X")
y=t.append((t.b[2],t.c[1]),"Y")
p=t.append(t.c[2:4],"P")
q=t.append(t.c[4:6],"Q")
old=set(t.a[1:])|set(t.b[3:])|set(x+y+p+q)
assert len(old)==32
if mode in ("pilot","other"):
    e=t.append(t.a[1:3],"A double")
    h=t.append((t.a[3],e[0]),"A cross")
    r=h
    middle_watch=(t.a[4],h[1])
elif mode=="TT":
    r=p
    middle_watch=(t.b[4],x[1])
else:
    t.append(t.t,"redeem T")
    au=t.append(t.a[1:3],"first A double")
    t.append(t.a[3:5],"second A double")
    t.append((t.a[5],au[0]),"pay last A original")
    group=[t.append((x[i],y[i]),"new cross six") for i in range(4)]
    t.append(x[4:],"redeem X pair")
    t.append(y[4:],"redeem Y pair")
    for old_group in (p,q):
        for i in (0,2,4):
            t.append(old_group[i:i+2],"spend all old issue names")
    if mode=="grow":
        left,right=group[:2]
        group=group[2:]+[t.append((left[i],right[i]),"another cross six") for i in range(3)]
    r=group[0]
    middle_watch=(t.b[4],group[1][1])
    spent={name for row in t.rows[13:] for name in row["pair"]}
    assert old-spent==set(t.b[3:])
w=t.append((t.b[3],r[0]),"g")
g=len(t.rows)
target_info=None
if mode in ("full","grow","other"):
    for i in (0,2,4):
        t.append(w[i:i+2],"spend W")
    u=t.append(r[1:3],"own-side double")
    first=t.append(u[:2],"odd test 1")
    second=t.append(u[2:4],"odd test 2")
    t.append((first[0],second[0]),"odd test 3")
    t.append((u[4],first[1]),"odd test 4")
    d=t.append(r[3:5],"independent even D")
    target_info=t.open_j(d)
diagram,states,parts=actual(t)
source_watch=(t.t[0],t.b[4])
watches={f:source_watch,g:middle_watch}
if target_info:
    j=len(t.rows)
    owners,jwatch=target_info
    check_j_pretype(diagram,states[j-1],owners)
    watches[j]=jwatch
for rank,watch in watches.items():
    assert word_permission(diagram,states[rank-1],watch)=="offered"
    assert word_permission(diagram,states[rank],watch)=="refused"

def replay(start,end,pair,watched):
    state=states[start-1]
    answer={}
    for rank in range(start,end+1):
        row=t.rows[rank-1]
        pay=pair if rank==start else row["pair"]
        assert word_permission(diagram,state,pay)=="offered", (rank,pay)
        if rank in watched:
            assert word_permission(diagram,state,watches[rank])=="offered"
        state=word_pay(diagram,state,row,pay)
        if rank in watched:
            answer[rank]=word_permission(diagram,state,watches[rank])
    return answer

bb=(t.b[0],t.b[5])
if mode=="TT":
    first_answer=replay(f,g,t.t,(f,g))
    assert first_answer=={f:"missing",g:"offered"}
    bb_answer=replay(f,g,bb,(f,g))
    assert bb_answer=={f:"offered",g:"offered"}
    print("same destination on the B double",bb_answer)
else:
    first_answer=replay(f,g,bb,(f,g))
    assert first_answer=={f:"offered",g:"offered"}
second_answer={}
first_at_target={}
if target_info:
    second_answer=replay(g,j,(r[0],r[5]),(g,j))
    assert second_answer=={g:"offered",j:"offered"}
    first_at_target=replay(f,j,bb,(f,g,j))
    assert first_at_target=={f:"offered",g:"offered",j:"refused"}
print("mode",mode,"at",f,g,len(t.rows),"g host",t.rows[g-1]["acting_part"],
      "rival observations",first_answer,second_answer,first_at_target)
~~~

## Recorded results

All checks used the fixed source at payment 9. “Saved” means the named meeting was offered immediately before the payment and remained offered after it on the specified changed history. On the actual history it was offered before and refused after.

| Mode | Intermediate and final payments | Intermediate part | Named changes checked | Seconds | Peak KiB |
| --- | --- | ---: | --- | ---: | ---: |
| pilot | 16 | 40 | The incoming double saves both earlier meetings | 0.08 | 22,180 |
| other | 16, 28 | 40 | Both direct links pass; the incoming double alone refuses the meeting at 28 | 0.18 | 31,564 |
| TT | 14 | 32 | The center double and the B double both save the later meeting; only the B double also preserves the source watch | 0.08 | 20,224 |
| full | 30, 42 | 74 | Both direct links pass; the incoming double alone refuses the final meeting | 0.78 | 109,384 |
| grow | 33, 45 | 86 | Both direct links pass; the incoming double alone refuses the final meeting | 0.84 | 107,204 |

Every specified payer was available and offered on every replay through its indicated endpoint. The assertions check the intermediate and final permissions on separate words at their respective cuts, as required by the matched comparison. The pilot justified all four short runs within the same cap.
