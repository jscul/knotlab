# One decrease with no upper size on several families

Use the [same prices, drawing and causal test](proof.md), with $P(s)=\binom{s}{2}$, $C=6949564$ and $\rho=999/1000$. A choice of what to **charge** puts no restriction on what can be **drawn**.

**Result.** In addition to $K_0$, include the following large kinds at all acting sizes $s\ge36$, simultaneously.

1. Every loss where the full table is one total parity and otherwise only separate groups of three to six requiring both letters, with any free individual letters. No restriction on how many triples have already been prepared.
2. On $n$ such sixes with exactly one odd, every payment between different sixes. Also include every designated payment of the four-class family below.
3. [All the losses on the specified tables of previously paid sixes](paid.md).
4. On any other large table a set of whole marked kinds satisfying the simultaneous test below. For a definite all-or-none example take all its losses whenever their combined first-service bills pass this test using the stated allowances, and none otherwise.

Use a **single** choice per entire prepayment relation, closed under all its symmetries. The same contraction and the same extinction conclusion hold through any changes among these kinds, including arbitrary excursions in the intervening work. An unpriced loss can still transmit. No claim covers all kinds at these widths, or the omitted widths below 36.

## How to check a whole menu

The continuing amount on an exterior service is at most $C(s+4)$ against $C(s+8)$. With an earlier six inside, it is at most $C(s-4)$ on each of the $P(s-6)$ safe pairs. When the earlier six isolates there is no further charge but we still pay the current loss. The available margin, divided by $CP(s)$, is at least
$$
 (s-8)-(s-4)P(s-6)/P(s)=(8s^2-86s+168)/(s(s-1))\ge4 .
$$
Thus a **total** new charge at most $4CP(s)$ suffices with any earlier placement. Or sum the true continuations and rewards on the menu, testing exterior and every possible internal placement. This is important when some outcomes divide into many small parts.

For a new kind with receipt part $c$ and exterior sizes $d_i$, use
$$
 q=\left(V_c+\sum_i U_{d_i}\right)/\rho \le C(s-4)/\rho
$$
if $c\ge8$, and zero at $c=6$. At every size one may take the least of this and the other valid openings for this full marked kind. A sufficient number of admissible named pairs on a large table is therefore up to $\lfloor4\rho P(s)/(s-4)\rfloor$. Their multiplicities matter. The [99-choice test](../review/extend.md#two-individually-affordable-kinds-can-fail-jointly) shows why separate tests on different sets of pairs cannot justify their union.

## A price for one ordinary group that can still pass a loss on

Suppose a whole table is one total and separate predicates. Pay a mixed triple against an ordinary mixed group of four to six. Here “mixed” means both letters must occur. Put $W$ for the newly issued six. The triple leaves an opposite pair, and the other group leaves a mixed list $S$ of $r=3,4,5$ names. Separate from $S,W$, take $b$ to be the number of names in the same part belonging to predicates other than ordinary mixing groups of three to six or individual free letters. The other predicates can be arbitrary on disjoint lists. The new opening **before** dividing by $\rho$ can be reduced to
$$
 C F(b),\qquad F(b)=5+3b/5.
$$
In particular when $b=0$ this bound is constant even for a part of a million names.

The [one-list proof](../arms/five.md) justifies which events must be paid. The original opposite pair cannot transmit that very payment. Its redemption to an odd six would need both equal fillings with one fixed restored third letter, making the triple constant in one. The same proof applies when a second shortened triple separates on the last single. Before that event or a first internal double of $S$, the only predicate whose difference can restore a meeting is on $S$. Every other updated predicate remains necessary on omission and $W$ fits the total. A single use leaving at least three names preserves every one- and two-letter flip in the list. A double within $S$ has no immediate reward either, since its new six can be held mixed even, but its continuation can matter **outside** the protected part. At the last single on three there is at most the present loss, anywhere, for this earlier comparison. A payment between two ordinary triples, or a triple and a free slot, is itself silent as a new issuer by the same opposite-pair argument.

Keep the separate lists while they are needed. On a cross between lists each shortened predicate requires both old values, and the new six is mixed independently at the total. A double inside one list updates only that predicate, with its new six. While $S,W$ remain, every name admitting a single flip in an outside predicate can meet $W$. A detached part has fixed parity. Its assignments can be projected out of its list and the total adjusted by this fixed parity. This leaves the other predicates unchanged. Indeed with $W$ fitting the total, every local filling extends, and the separated whole relations are independent. Any parts detached from an ordinary list leave no additional names in $b$. A name on another list contributes at most one to $b$, even if that list has a complicated history. Off-part services do not change this count.

Write $m=6+r+b+z$, where $z$ counts the remaining ordinary names in the current part. The following rates are multiplied by $m-1$. Costs in the rest of this paragraph are in units $C$.

* Using $W$ has rate $12m-42$ and ends the account. Internal doubles of ordinary unmarked lists have total rate at most $5z$ and add at most ten names apiece to $b$. Payments internal to the other $b$ names have rate at most $b(b-1)$ and add at most four. Other unmarked actions do not increase $b$.
* A double of $S$ has rate $r(r-1)$. Resume ordinary charges in **all** daughters, at most $m-4$ in total. A safe single when $r>3$ has no reward and cannot increase $b$.
* At $r=3$, a single against another ordinary name has rate $6z$. End the account. A nonsterile new issuer has this same form, with the previous $W$ now an ordinary mixed six, and $b'\le b$. Charge at most $F(b)/\rho$. A single against the other names has rate $6b$. End the account and pay at most $(m-4)/\rho$. This uses the full ordinary opening, at whatever size the loss actually occurs. If that loss is unlisted we have merely overpaid.

The drift multiplied by $(m-1)/C$ is consequently at most
$$
 \tfrac35[50z+4b(b-1)]+r(r-1)[m-4-F]-(12m-42)F
 +1_{r=3}\left(6zF/999+6b[(m-4)/\rho-F]\right).
$$
At $r=3,4,5$ respectively this simplifies to
$$
\begin{aligned}
&-2(1993b^2+991bz+82892b+19955z+274725)/1665,\\
&-6(4b^2+6bz+87b+15z+315)/5,\\
&-2(12b^2+18bz+271b+25z+1025)/5 .
\end{aligned}
$$
All are negative. The decrease pays for the creation of new restrictions, not just those visible at entry. This extends the [earlier charge for counting direct losses](../../REBUILD-SPLITS-20261213-001/mark/proof.md) to prices which can themselves grow with the size of the charged target.

## Apply the reserve to every ordinary table

In one total with only ordinary groups, only a cross shortening a triple can lose a meeting between old survivors. A double permits an even mixed new six and opposite old inputs, leaving all old watches available. For a cross, groups still of size at least three admit each required one- and two-letter flip. The new six fits the total. If both old groups were triples the new cause is silent. Consequently nonsterile marks have one name in a triple and the other in a mixed list of four to six. There are at most $s^2/4$ such pairs, in **any one** valid presentation. Each costs at most $5C/\rho$. The mean reward is at most $5Cs/[2\rho(s-1)]<2.58C$ for $s\ge36$. This includes every stock in the [large-return construction](size.md), whenever its acting size is at least 36. In the [actual 36-name example](../review/extend.md#one-earlier-exterior-loss-supports-every-one-of-the-99-choices) all 99 choices can be real consequences of 35. Their mean bill for new rewards is now at most $99\cdot5C/(630\rho)<0.787C$.

## Different full tables can have the same width

On $n\ge6$ mixed sixes with exactly one odd, crossing different sixes leaves a sixteen and $n-2$ independent sixes. Use price $[V_{16}+(n-2)U_6]/\rho$. Every selected exterior pair costs at most $C(s+4)$ including the reward. On a safe cross the old receipt is itself one of the isolated spectators. [Calculation for every width](../review/extend.md#the-one-odd-crossing)

On $n+2$ mixed sixes split into four nonempty classes of sizes $2,a,b,c$, with $a+b+c=n\ge4$, the set of odd groups is empty or a pair from different classes. Select every cross within a class of size two, including any other class of that size. Use $[V_{16}+U_{6n}]/\rho$. The [four-class calculation](../positive/extra.md) includes every old placement. At 48 the exterior inequality uses the saving from **864** other choices separating two small parts. Which crosses actually need 35 can vary even among fully matched payments.

These two tables have different total parity. Neither is an ordinary table. Their exchangeable groups are exactly the sixes, which have to remain mixed. An ordinary presentation with the same exchange classes would have to enforce within-six mixing on each, since each could otherwise be constant with a compensating total elsewhere. It would then admit extra sets of odd groups. The paid-six example is distinguished by its conditional restrictions. If two different allowances apply to one marked kind, take the lesser. Do not unite separately affordable sets on one table without checking their combined sum.

## Why these can be used together

Fix the proposed prices first, before testing mean payments. Each price is an upper allowance for that mark's successor bill divided by $\rho$. Every plan uses at most those proposed allowances or known upper bounds for them as later rewards. This includes the $F$ plan when another $F$ plan could start. Verify the inequalities on **arbitrary finite horizons** with the earlier account already in its designated plan. Decrease the remaining horizon at the next service, including when a double hands all daughters back to ordinary accounts. No hypothesis of extinction or independence is used. The [coverage audit](../review/extend.md#where-the-finite-certificate-uses-the-cap) checks the small plans. Increasing the horizon proves the expectation bound claimed. New positive prices have a common positive lower bound from the finite entries and the formulas. Zero-price kinds cannot continue a priced line. [Why size alone fails](size.md) · [What an endless line would have to do](escape.md)
