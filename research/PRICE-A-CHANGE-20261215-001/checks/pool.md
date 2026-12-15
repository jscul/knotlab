# Checking the pair's exterior allowance

**Registered comparison.** I use the category-by-category calculation from [the earlier independent check](../../TWO-RETURNS-20261215-001/finite/pool.py), retaining positive pair counts and checking endpoint optimization against complete small menus. After the third internal service on the opposite five, cap its active count below by one for every following step. Keep two tracked mixed groups and the original issued six's remaining names. At fixed ranks \(0,\ldots,k-1\) score only living states with the original six spent. At \(k\) score survival alone for all later times. Use upper integer rounding to \(10^{-10}\). Start at \(k=12\), then compare the 64 and 192 rank arrays, largest earlier entries, tail entries and final combined expectation. Each separate check has a two-minute and 1 GiB cap under the [registered design](../plan/exterior.md). This tests an upper allowance at the eligible-name-first weighting.

Also check living credit at rank 384 with unit credit upon first complete spending at or after rank 192. This upper-bounds every observation rank from 192 onward. Use the same category engine with a single payoff column. At 12, compare the extremal menus against all feasible even \(h\) and all feasible odd \(b\) after the third service, on both kinds of terminal reward. No sampling.

## Result

For one rival's extra name \(x\), at every elapsed time \(t\), the probability that the full six \(C\) has paid and the old odd comparison through the opposite pair remains viable is at most
\[
       0.0678125405\,e^{-10t/3}.
\]
The resulting upper mean for **all directly rescued later losses through that pair** is \(0.6540519531225\). Adding every clean third single on the two remaining original fives costs at most \(2869/8316\). The combined mean bound is
\[
       \frac{830809604216671}{831600000000000}
       =0.99904954812009\ldots<1 .
\]
Even rounding the second price upward to \(0.345\) gives \(0.9990519531225\). The all-decrease estimate \(65881/93555\) instead gives a combined upper bound of \(1.3582473462\ldots\). This is a statement at the original fourteen-name loss. Other losses in the sixteen and the costs of restarting different kinds remain separate. [Third-single prices](../switch/proof.md) · [Exact discounted prices](../return/bill.py)

## Why one remaining opposite name is a valid replacement

Condition on any still viable actual path for a single rival. The [two-colour argument](../../TWO-RETURNS-20261215-001/checks/clock.md) gives the whole part containing \(x\), with \(b\ge1\) opposite-colour \(L\) names and \(h\ge2\) names on the \(H\) side containing the issue \(C\). Both using \(x\) and making an \(L,H\) payment kill the odd alternative. Before the third private \(L\) service, all \(5,9,13\) members of \(L\), respectively, are present. Afterwards the actual \(b\) can be larger than one and can itself change.

The even-\(h\) restriction continues to hold afterwards. Until a fatal crossing, raw \(L\) factors from the rest before imposing total parity. An actual cross-colour meeting gives a raw single-coordinate flip in \(L\). That name can also flip against \(x\) in the actual table, because the stronger raw \(H\) table admits both total parities while leaving \(x\) free. Thus any part containing both colours contains \(x\). Every other whole part consists of one colour and has even size. Each private service adds four names of that colour. The colour totals therefore stay even for \(H\) and odd for \(L\), just as their totals \(10,5\) started, and \(h,b\) have these parities in the host.

At rank \(j\), put \(N=16+4j\). Fix \(h\), the retained \(H\) groups, the \(u\) untracked \(C\) names in this part, the \(d\) others outside it, and their joint payment rate \(e\). After the third \(L\) service every \(L,L\) payment may receive the unchanged-summary continuation \(v_0\). Let \(A\) be the sum of the continuation credits over **ordered** \(H,H\) pairs in the host. The same \(A\) is used at all \(b\), and \(A,v_0\) are nonnegative. These are upper credits on the next physical states, so an actually fatal event can be granted such a credit. The other \(N-b-h-1\) names are exterior. Give each exterior payment \(v_0\) first, then correct for spending one or two of the \(d\) marked names there. The correction is independent of \(b\). Before division by \(N-10/3\), the entire \(b\)-dependent expression is
\[
  \frac{A+b(b-1)v_0}{b+h}-b v_0
    =\frac{A+h(h+1)v_0}{b+h}-(h+1)v_0 .
\]
It decreases in \(b\). Replacing \(b\) by one at fixed \(h,u,d,e\) leaves the old allocation admissible in the larger range of \(h\) and grants the extra \(b-1\) names the unmarked exterior rate. This proves domination even if the removed names would later have remained active through many services. No monotonicity in \(h\), in the number still to spend, or in the value of retaining a group is needed.

The other optimization is over the actual \(H\) size \(h\). An unchanged-host baseline has surviving rate \(N-2-2bh/(b+h)\). After subtracting the unchanged credit on every \(H,H\) pair, only pairs with a tracked group or a marked original need a correction. At fixed \(u,d,e\) their weighted numerators are affine in \(h\); the same is true of the \(L,L\) adjustment at the first three stages. The full expression is constant plus an affine function of \(h\) divided by \(b+h\), so its maximum on the feasible even interval is at an endpoint. The detached aggregate correction is affine in \(e\), with \(0\le e\le d\) and \(e=0\) for \(d\le1\). A relaxed endpoint can give a negative detached unchanged coefficient. The correct induction first upper-bounds the next-step values at the *physical* rates, which are all nonnegative, and then maximizes that evaluated expression over the relaxed endpoints.

Each source change fixes the restored old \(L\) total throughout every backward filling of an odd entrance. A first payment mixing the colours violates this condition. The spare must also remain unpaid. Their total failure rate is at least \(2+2bh/(b+h)\ge10/3\), throughout the priced path. Removing this much failure rate tilts the density by \(e^{10t/3}\) including the final wait. The new holding rate \(N-10/3\) is determined by rank. Thus a bound uniform over the ranks covers each fixed \(t\). For any tilted rank \(j\ge192\) with \(C\) spent and the comparison still viable, credit at the first such spending on or after 192, treating \(C\) already spent as success at 192. If that has not yet occurred by 384, continued viability at 384 receives unit credit. This is domination in *one* process over all later observation ranks, irrespective of dependence between spending, expiry and rank. [Tilted rank argument](../../TWO-RETURNS-20261215-001/pair/pool.md)

## Independent exact checks

The [category calculation](pool.cpp) enumerates the unordered pairs between the opposite-colour names, each of two tracked groups, tracked \(C\), the \(u\) untracked resident \(C\), and all other resident names. It multiplies their counts by two for the physical unordered rate, or counts ordered pairs directly within a group. For an exterior total \(M=N-b-h-1\), the no-change, one-mark and two-mark rates are \(M-2d+e,\ 2d-2e,\ e\). Each rank rounds upward to the next \(10^{-10}\). The implementation uses signed 64-bit integers: through the registered horizon \(N<1552\), absolute menu numerators sum to less than \(4N^2\), so even three times their dot product with \(10^{10}\)-scaled credits is below \(3\cdot4N^2 10^{10}<2^{63}\). The largest-horizon single-payoff check needs only two layers of values.

| Cutoff | Largest earlier spending credit in \(10^{-10}\) units | Later allowance in the same units | Elapsed, peak resident |
|---|---:|---:|---:|
| 12 | 217538592 at rank 11 | 1181292944 | 0.01 s, 3976 KiB |
| [64](pool64.txt) | 374856951 at rank 63 | 739431191 | 0.07 s, 4068 KiB |
| [192](pool192.txt) | 466442880 at rank 191 | 682131523 | 0.43 s, 5220 KiB |
| [First spending from 192 or survival at 384](pool384.txt) | use the preceding row through rank 191 | 678125405 | 0.47 s, 3884 KiB |

The all-\(h\), all-\(b\) pilot at 12 agreed on every entry (0.14 s, 3952 KiB). Starting the common spending stop at 6 and ending at 12 gave 1251081564 with and without those interior checks. All 65 entries at 64 and all 193 entries at 192 agree exactly with the [separate difference-based calculation](../return/continue.py). After the 12-rank pilot the quadratic time projection for the 64-rank endpoint run was under a second. The 64-rank timing projected under a second at 192, and the one-column tail run removes the horizon factor. The two-minute and 1 GiB caps were retained for each run. To reproduce, compile this file with C++17 and \(-O2\), then invoke it with arguments \(\texttt{12 all}\), \(\texttt{64}\), \(\texttt{192}\), or \(\texttt{384 192}\).

For the application, the pair's redemption has rate two independent of the sixteen. At \(r=10/3\) its discount is \(3/8\). I checked the [earlier three price inequalities](../../TWO-RETURNS-20261215-001/pair/discount.md) with \(G=2.255,\ U=5.264,\ T=2.572\). The general, coupled and single-six price slacks respectively equal \(29/92000,\ 3/4000,\ 237645097537/573469187200000\). The exposure comparison still applies since \(U/G=5264/2255<5/2\). Sum over the ten spare choices and then over distinct actual losses in the redeemed six family. Independence of the *two actual families* allows the fixed-time sixteen bound to be used at each discounted six-family loss. Its probability integrates to the mean allowance \(10(0.0678125405)(3/8)(2.572)\) above; shared successes may have been counted several times in this upper price. [Discounted count and integration](../../TWO-RETURNS-20261215-001/pair/proof.md)
