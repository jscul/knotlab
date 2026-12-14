# What the twelve can cost on the same history

**Claim.** Count *all* new parts away from the fresh receipt of each direct successor in the twelve, including later work in every part that separates there. Charge 1 for a nonpair and $1/5$ for a pair. For the advanced loss the expected total is at most **0.149240**. There is a second allowance of **0.110833** if we also count one later independent mixed-even six in that family on the original comparison. This latter option need not arise at a loss. All charges are conditional on the opening, under uniform eligible first name followed by uniform legal partner. No limit on waits or cuts is imposed.

If only the actual split is known, with the stated twelve and an unspent receipt in a complete menu of 24, the first price still holds with **0.248723** in place of 0.149240. It needs no knowledge of the actual omissions.

## How long can the earlier payment matter?

Let $W$ be the six new names of the loss $h$ producing both parts. Use the [rate-one clocks on eligible first names](../../RENEW-CAUSES-20261213-001/escape/sharp.md#many-independent-opportunities-by-a-given-birth-count). A time used in this proof is an auxiliary variable. The order of rings and legal partner choices gives exactly the stated physical drawing. Separate families have independent local choices and times. Arbitrary draws in the rest of the history are retained.

For the [advanced split](../structure/proof.md) a loss in the twelve needing $h$ can occur only before the first use of $W$ or the first crossing of the marked five with the other thirteen, including their respective descendants. The first service in the 24 has rate 24. Of its 276 pairs only $10+78=88$ leave the test alive. Thereafter the rate of ending is at least eight while it can still matter. Indeed, while the two classes have not crossed, let $a,b$ be their counts in the menu of $W$. Each is positive odd, and only this menu permits a cross between classes. The ending rate is
$$
  12+\frac{2ab-30}{5+a+b}\ \ge\ 8
$$
by monotonicity and $a,b\ge1$. This argument uses the whole 24 family, even if most of the work occurs outside the remaining menu.

For the general price use first service avoiding $W$, with $153$ choices. From that cut the [effective ending argument](../../PAY-RETURNS-20261213-001/review/isolation.md) gives the same rate eight. In a menu of eight any service ends the comparison. In a menu of six there is already no future successor. In larger menus contact with the six suffices. If already sterile the observation can be stopped at once.

For either count write $q$ for 88/276 or 153/276. After the first safe service we may keep the observation alive until an independent rate-eight clock rings. Formally at each cut the hazard lower bound gives conditional tail at most $e^{-8t}$ for the remaining time by thinning the ending rates. No choice or time in the twelve is used. Thus the survival function of a dominating observation time, independent of the twelve, is
$$
 e^{-24t}+24q\int_0^t e^{-24s} e^{-8(t-s)}\,ds
  = (1-3q/2)e^{-24t}+(3q/2)e^{-8t}.
$$
Only a monotone count is compared at that time. In particular this is **not** a claim that selecting a later successful child preserves the law of earlier draws.

## One computation for both stopping rates

At each physical payment in the twelve or its descendants, the number of parts increases by exactly the number issued outside its new receipt. The number of nonpair parts increases by the number of those which are nonpairs, plus one on redemption of a pair. Thus with a charge $l$ on a pair, $0\le l\le 1$, the cumulative weighted increase, including the possible extra on redemption, is
$$
                    l(C-1)+(1-l)(U-1).
$$
Here $C$ and $U$ are the last counts of all parts and of nonpairs. It is monotone. For the [virtual twelve](../../REBUILD-SPLITS-20261213-001/mix/proof.md#which-tables-admit-that-calculation) this increase is at most the sum over suppliers of $R(r)$ at that same cut. $R(0)=R(1)=1,R(2)=l$, with zero elsewhere. Each supplier has $r$ unspent original names. Start with a five, a six and one uncharged singleton. Every service issues a new six. This applies through arbitrary divisions.

At an independent stop of rate $b$, bound the expected final reward of one currently present supplier by $v_r$, with $v_0=v_1=1$ and
$$
 v_r=\max_{d=0,\,2\lfloor r/2\rfloor}
 \frac{(2r-2d)v_{r-1}+d v_{r-2}+b R(r)}{2r+b-d}.
$$
The double rate $d$ on that supplier is at most the displayed upper endpoint by [the one-record calculation](../../PAY-RETURNS-20261213-001/accounting/universal.md#one-charge-per-supplier-at-that-cut), with single rate $2r-2d$. The two endpoint inequalities give the intervening ones by linearity after clearing the denominator. Truncating at finite times and then taking limits proves the estimate. At current size $m$ the mean count of new suppliers before the stop is $m/(b-4)$, since the size increases by four at rate equal to itself. Equivalently, telescope the product of survival factors $(m+4i)/(m+4i+b)$. Each of these later suppliers costs at most $v_6$ at issue.

Use the following improvement for the first eight services. Up to the first depletion to two or fewer names on any supplier there has been no division by the same rank bound. At each earlier step the menu is complete. With probability $m/(m+b)$ choose an unordered pair uniformly, reduce the supplying lists accordingly, append a six and continue. Otherwise the bill is zero. At first depletion or at eight services take the upper continuation
$$
                \sum v_r + m v_6/(b-4).
$$
The first term includes all expenditure made so far at this cut. No terminal contribution is lost by waiting for the first depletion. The depth-zero version uses the displayed price immediately.

| Averaged steps | Pair charge | Rate 8 | Rate 24 | Receipt alone | Advanced split |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 1/5 | 0.358731 | 0.029878 | 0.303326 | 0.187155 |
| 3 | 1/5 | 0.319838 | 0.017533 | 0.268906 | 0.162114 |
| 8 | 1/5 | 0.296169 | 0.014555 | 0.248723 | 0.149240 |
| 8 | 0 | 0.223093 | 0.007927 | 0.186842 | 0.110833 |
| 8 | 1 | 0.611252 | 0.042129 | 0.515367 | 0.314318 |

The last two columns are rounded up **after** mixing, with slow coefficients $153/184$ and $11/23$ respectively. The [exact calculation](twelve.py) uses rational arithmetic. The three-service pilot took 0.01 s. The full table took 0.05 s and 11,540 KiB.

    timeout 10s prlimit --as=268435456 -- python3 -B research/COMPETING-RETURNS-20261213-001/accounting/twelve.py

Finally, at any cut with an independent intact six in this family there must be at least two nonpair parts. Otherwise after $j$ services the remaining $12+4j-6$ names form $3+2j$ pairs. This exceeds the number $2+j$ of possible charged suppliers and contradicts $C-1\le 2+j$. An independent six able to give the next direct successor of $h$ must have arrived before the ending time. Thus $U-1$ at the dominating stop pays for **one** such additional entry. The count of actual direct successors already includes every later effect in the twelve regardless of how many intact sixes occur.
