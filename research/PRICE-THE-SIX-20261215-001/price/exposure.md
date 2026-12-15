# Using the mixed groups already present

At a four-input merger the raw table, before fixing the total, contains freely mixed groups of sizes \(4,6,6\) or \(5,5,6\) on the two early routes in [the opening count](root.md). Work on the actual fixed-total family against the opposite total. There is one independent rate-two expiration. No comparison anywhere else can increase this price.

**Claim.** With the [inductive allowances](../context.md), subsequent effects from these openings cost at most \(2T/5\). The calculation pays **all** later effects, including those in an exposed part.

The unit for this calculation is \(G=120\), the general allowance per name. At the start of any coming count, charge \(U/G=5/2\) if a tracked group has six members. The remaining complement may have been prepared arbitrarily. This is precisely the U test. The same allowance works if any tracked group has three or five. Indeed the whole raw size is even and that group and its complement both have odd sizes. Each admits both totals by complementation after any private work. A restored payment must wait for a cross. Two disjoint old proposals cannot fix the total as long as both factors admit both totals, unless one fixes each. Neither odd factor can be fixed. A cross itself supplies a new free mixed six, also preventing an effect at that payment. Thus the allowance suffices at the first such cross, regardless of the delay.

There is always a second estimate, charging the size of the newly exposed stock at the loss of the last freely mixed group. Its expected price is at most \(15/2\) for one group, \(45/8\) for several. [Independent drift bound](../../ONE-HIDDEN-SUM-20261214-001/checks/follow.md) · [Several groups](../../ONE-HIDDEN-SUM-20261214-001/checks/epoch.md). Here a last double in a triple may end tracking, with the whole resulting stock charged in that case too. Its extra drift is at most six as in the original bound. The allowance G for an arbitrary cut applies to that stock. Previously detached factors are identical on both totals, by the [substitution argument](../../ONE-HIDDEN-SUM-20261214-001/inside/four.md). A payment up to and including the last double cannot itself give a restored loss. Exterior work and the independent expiration continue throughout.

## The estimate on a large stock

Write \(w=\sum(r-2)\) over tracked groups of sizes r, with a total of a names in one actual part of size s. All such names share a part since their variable letters can flip against one another at a prescribed total. A service touching any tracked group increases w by at least two unless it is a double in one group, which costs at most four. A single shortens its group by one, stops tracking at two, and supplies a new mixed six. Two different groups touched together supply the six just once. A double removes the group from tracking. The [mixed-group argument](../../ONE-HIDDEN-SUM-20261214-001/general/group.md) gives the raw products for all these updates.

For \(w\ge20\), \(s\ge a\ge 3w/2\). Conditional on a touch the double probability is at most \(5/(s-1)\le5/29\). The expectation of \((4/5)^w\) therefore cannot rise up to first passage below twenty, since
\[
 (5/29)(5/4)^4+(24/29)(4/5)^2<1 .
\]
This calculation also works without expiration. At a starting \(w\ge38\) the chance to reach below twenty is at most \((4/5)^{w-20}\), first for a bounded number of services and then in the limit. At passage w is still at least sixteen, so a further allowance of \(15/2\) suffices. Use the product of these bounds there.

## A rational calculation for the smaller stocks

Take up to 46 tracking touches. At any stopping point take the best available allowance just proved. For a further touch, consider all ordered pairs in the acting part. Multiply all rates by \(s-1\), including expiration. Each same-group double from group i has total weight \(r_i(r_i-1)\). Each unordered choice of two different groups has weight \(2r_i r_j\). Singles with an untracked payer have weight \(2r_i(s-a)\). At every transition charge the bound for the updated list with one fewer touch. If no tracked group remains after a double, instead charge \(s+4\), the combined resulting size. The denominator is the sum of all touch weights and \(2(s-1)\). The numerator and denominator are affine in s, including the charge for a last group, since that double's weight is constant. Thus a maximum is bounded by the larger of evaluation at \(s=a\) and at the limit \(s\to\infty\). Even impossible endpoint values merely enlarge this upper bound. The rate comparison holds pointwise through any other waiting activity that changes the host. A finite remaining horizon may only shorten the nonnegative charge.

[Exact recursion](exposure.py) rounds each updated bound upward to the next multiple of \(10^{-7}\), with the large-stock expression kept exact. It yields

| Starting groups | Upper charge in G units |
| --- | ---: |
| \(4,6,6\) | \(0.6532453\) |
| \(5,5,6\) | \(0.4614767\) |

Both are below \(0.66\), hence below \(0.4T/G\). The calculation can be repeated from here with `python3 -B exposure.py 46`. The first seven-touch timing was 0.03 seconds. A fourteen-touch check including the earlier cutoff took 0.26 seconds. The 24 and 46 levels together took 5.09 seconds and 83,488 KiB under a 30-second, 2 GiB limit. The [independent integer calculation](../checks/stock.py) rounds the large-stock price up as well. Only the first two displayed starting lists enter the proof. The bounded calculation is an inequality on the whole subsequent process because every residual state is priced.
