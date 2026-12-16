# Independent backward replay of two free uses

The pilot checked the whole positive 40-name menu, all exact
next-draw and immediate-second branches, both loss routes, both
newborn controls, and ten payments of the longer turnover route.
It took 0.26 seconds at 16,224 KiB peak resident memory. A
linear extension of the long route and the same checks on the
clear opening gives an estimate under five seconds. The full run
is limited to 30 seconds and 384 MiB.

## Free immediate draws

Both named seed preparations cost \(1/1373598860046336000\).
The clear opening has permanent parts of 34 and 6, with the
marked issue forming the six. Its first-use and two-use event
probabilities are exactly zero. The copy opening has one
complete part of 40 and supports odd words on the marked
51–56. The next payment joins the families with probability
\(17/65\) at that opening. Each of the 204 across-family pairs
costs \(1/780\) and gives odd support to its actual output.

| Older payer of the first joint | First pairs | Next joint after that payment |
| --- | ---: | ---: |
| 3–8 | 36 | 2/11 |
| 17, 34–38 or 45–50 | 72 | 16/77 |
| 22–26, 28–32 or 39–44 | 96 | 12/55 |

The probability that the **next two actual payments** are
successive joint uses is \(1362/25025\) on copy. The second
payment in this event must use the first payment's own new
six and an older name, and it too has an odd-support output.
The permanent-parts rival has the same first probability and
takes both consecutive uses with probability \(1938/30745\).
The clear rival also has zero first joint probability and
its initial parts remain separate.

## Loss, turnover and the same newborn

The named older reader beginning (3,4),(5,6) costs
\(1/1103667776640\) from copy when done immediately and
\(1/6064889293139668992000\) when preceded by the three
marked doubles. Each path leaves the two families in
separate permanent parts. The corresponding prices on clear
are \(1/618513667200\) and \(1/9726003713986560000\).
Clear already has permanent separation. On copy the
fixed-parts rival gives the loss paths the same prices and
retains chances \(15/77\) and \(450/1139\) of a next joint
payment. The paths witness actual loss even after all six
original marked names are spent.

In the long copy route, every one of the original 40 names
has been spent when (57,141) pays at 120 names. Its named
conditional price is \(1/7140\), and its new issue is 177–182.
The resulting complete parts have sizes 70, 18 and 36.
Three internal doubles spend all six of 177–182. The literal
next joint (183,58) costs \(1/5508\) at 136 names and issues
201–206. Both joint outputs admit odd words. The older
exterior to the second mark has not turned over. The clear
matching with 17 and 27 exchanged passes the first 20
payments and refuses (57,141) on the same live names.

For the actual first joint (51,3), the two tested newborn
routes keep the first newborn and the older partner 4 fixed.
They each spend all six first newborn names. Both lead to
the actual pair (81,4) with both names still alive. The route
using (61,63) has separated permanently and refuses it despite
odd support on 81–86. The alternative (61,70) offers it at
\(1/930\), and the whole positive path from 40 costs
\(1/49349108704896000\). The permanent-parts rival gives the
common last pair \(1/1770\) on both.

## Free-event bounds

Let \(L_1,L_2\) be the immediate and post-replacement loss
prices above. Their first payments differ. Thus \(17/65\) and
\(1-L_1-L_2\) bound the unbounded first-use chance on copy.
Let \(W\) be the exact named price of the 25-payment turnover
path in the receipt. It independently lower-bounds the event
with both observed sixes spent and the first exterior turned
over. It starts with a marked double, so this named route is
disjoint from the immediate-two event. The unrestricted
two-use chance is at least \(1362/25025+W\). The prefix of the
first newborn-route refusal gives a further disjoint loss
event of mass \(1/53063557747200\), starting with the joint
(51,3). Subtracting it together with \(L_1,L_2\) gives an
upper bound on two uses. The exact fractions are in the
receipt. These bounds do not price the unbounded event exactly.

A record with names and issue origins identifies both families
by assigning each new group to the family of its parents until
the next joint payment. The second mark is the actual birth
from that payment. Erasing who paid and which issue was born
can retain the same population history while losing the
family memberships, the first-versus-second designation and
the proof of turnover.

## Independent check

A free two-name block asks whether its two letters can be
reversed at a common exterior. A required-even two-name
block asks whether the two equal fillings are both missing
there, which supplies odd output after the payment. The
script pulls each question backward through the entire actual
tape, preserving the independent groups and merging only
those tied by the new issue. At the seed it checks that a
product's sign choices have even total and exclude both
constant words. Direct expansion at the seed verifies these
tests for all opening pairs.

The physical complete-part theorem and within-birth exchange
symmetry let one representative identify every live part.
The draw includes every part's size. In a part of size \(m\)
at population \(N\), each named pair has price
\(2/(N(m-1))\). Exact sums use every possible first joint,
grouped only by its unspent older birth slots, and count all
partners of that payment's own output for the second. No
later selected path is treated as a free-event probability.
The receipt records ages, named identities, part memberships,
partner counts, origin multiplicities and exact route prices.

The full run took 0.46 seconds at 16,504 KiB peak resident
memory.

~~~sh
timeout 30s prlimit --as=402653184 python3 -B research/FREE-EXPOSURE-20261215-001/replay/check.py --pilot
timeout 30s prlimit --as=402653184 python3 -B research/FREE-EXPOSURE-20261215-001/replay/check.py
~~~

[Replay](check.py) · [Pilot](pilot.json) · [Exact receipt](receipt.json)
