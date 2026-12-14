# Prices for the other early fourteen-name payments

Use $X$ for the cross between the two intact sixes in the two-double table. Three further classes occur at the third service of a redeemed mixed-even six. One pays a residual name against either six on the two-double table, with 24 choices. Two pay a name of a mixed triple against the mixed five or the mixed six, with 15 and 18 choices respectively on the other table. These counts are for distinct physical pairs. In the latter table, checking subsets of at most six names identifies the three minimal sets required to mix, of sizes $3,5,6$. A subset containing none of the three full sets permits a constant assignment: finish each partly specified set mixed, and use a group with at least two spare names to fit its parity. Such a group exists since holding all but one name in each requires eleven slots. An entirely free group also permits either parity. On the two-double table only the two sixes are required to mix among the six-sets. Thus relabeling cannot transport a paid pair from either table to the other or change the three sizes in the second one. [Three-service table](../../FIRST-DEPARTURE-20261213-001/restart/earliest.md#the-first-three-local-draws) · [Two-double table](../../CARRY-CAUSES-20261213-001/replay/stock.md)

Give the three additional classes nonnegative prices $w_2,w_5,w_6$, in the order above. Define the weighted counts
$$
 \begin{split}
 A&=\max(24w_2,\ 15w_5+18w_6),\\
 C&=\max\left(12w_2,\
   \max_{\substack{a+b+c=8\\0\le a\le3,\;0\le b\le5,\;0\le c\le6}}
                            a(bw_5+cw_6)\right).
 \end{split}
$$
For an arbitrary source paid at width $m$, the expected sum on all direct matches of these classes is at most
$$
                  e(w)(m-4),\qquad e(w)=\tfrac14\max(A/91,C/39).
$$
If the new receipt is already isolated the true count is zero. Otherwise assign value $e(w)$ to each exterior name and $e(w)(s-8)$ to the receipt-bearing part. In each ready exterior fourteen the additional loss intensity is at most $14A/91$. In the fourteen containing the old receipt, its six names cannot be spent on a restoring payment. Only eight names remain. On the first table at most $2\cdot6=12$ of their pairs can meet the class requirement. On the other table, if respectively $a,b,c$ are available among the three groups, the count is bounded by the second expression in $C$. Thus the internal intensity is at most $2C/13=(C/39)(14-8)$. These are bounds also for a last true target first isolating the old receipt. The total intensity is at most $4e(w)$ times the effective population (all exterior names plus the receipt part's size minus eight). Its safe growth rate adds at most $4e(w)$ times that same population in value, and the common hard-ending rate of at least eight pays both amounts. Additional physical activity can only decrease the price upon effective ending.

With unit prices $A=33,\ C=15,\ e=5/52$. With price $w_X$ also on $X$, add $w_X d(m-4)$ from the [separate receipt-exterior proof](proof.md). This states the numerator cost of broadening the endpoints. A contraction for restarts from **all four** would in addition require paying the offspring rows for the other three starting types. In particular the price $d$ alone only pays for $X$ returns.

From $X$ the direct additional counts cost at most $e(w)(2+20p_3)$, by counting its opposite pair immediately and its sixteen only after three safe services. All three possible prepayment families during those three draws have widths $16,20,24$. Thus a passage from $X$, with the intermediate rule in [the division proof](cuts.md), has weighted endpoint allowance
$$
         w_X\kappa+e(w)\bigl(2+20p_3+J_*\bigr).
$$
For example the unit-$X$ bill can also pay $1/10$ on every other terminal class and stay below one. This gives extra terminal observations on every such passage from $X$. Iterating from the extra types at unit or tenth-unit opening credit would need their own compatible prices.
