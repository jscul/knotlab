# Equal combined counts, different predictions

**Standard statement.** For two prescribed finite Boolean relations, join the same odd-or-constant rule twice, hiding two selected variables per join. Uniformly sample a nonisolated variable and then a legal partner at each step. The unconditional probabilities of using two variables from the first issue on the second step differ.

**Nearest known result.** [Equal totals and matching offers](../COUNT-DEPENDENCE-20261215-001/balance/proof.md) gives the histories, exact products of missing predicates and their present offers. The new calculation prices a free, anonymous observation for each product. [Frozen comparison](design.md)

In a missing word no assignment of the spent letters satisfies every copy. Denote the three types of 14-name part by AB, AA and BB according to the second payment, on the two groups left by the first payment in a released six. Let R0 and R1 be the unchanged 24- and 22-name parts from the construction. The left opening has 139 AA. The right has 27 AB and 112 BB. Each has one R0 and 137 R1. Their equal totals count unordered pairs of reversals each preserving the same missing word while their joint action makes it allowed. There are 2,778,813 such yes answers on either side. Their indexed answers differ, already in the number of overlapping yes answers.

## All competitors

Set \(N=4984\). Every name in a part of size n may meet the other \(n-1\) names in that part and no others. All are eligible. The chance of each unordered first pair there is \(2/[N(n-1)]\). The part is therefore selected with probability \(n/N\), followed *conditionally* by a uniform unordered pair in that part. Checks on the five types below establish that all names still have partners after each choice. Growth spends two and issues six. Thus \(N+4=4988\) names are eligible. Unselected parts do not change, by the [product rule](../EIGHT-MAKERS-20261211-001/proof/identities.md).

If the six new names each have d partners including all their siblings, the chance of the event given this first pair is
\[
             \frac{6}{4988}\frac{5}{d}.
\]
The draw has an order even though the record does not. This expression counts both orders. No stop is possible here. With h the average of \(1/d\) over all pairs of a part, its term in the complete price is \(30nh/(4984\cdot4988)\). The first factor 6/4988 includes competition from the entire opening after the first draw. The other parts never get a second independent trial.

## Checking d from the actual predicates

Write M for mixed (both letters occur), p for parity. The first three predicates have even total parity. All groups must be mixed except that in AA group A need not be mixed if C has even parity, and in BB the same exemption holds for B. R0 and R1 require odd total and all groups mixed. Their group sizes are (6,6,6,6) and (4,6,6,6).

Here is the complete finite calculation. Choose the groups i,j of the first pair, allowing equality. Subtract the two payers from their group sizes to obtain r. For every tuple z of remaining group weights from zero to r inclusive, let q be the original total parity plus the parity of z, modulo two. Keep z in X just when the old predicate holds on both
\[
 z+a e_i+(a\mathbin{\mathrm{xor}} q)e_j,\qquad a=0,1,
\]
where \(e_i\) increments the specified group by one. This addition of weights is ordinary integer addition, including when i=j. By the [two-completion identity](../EIGHT-MAKERS-20261211-001/proof/identities.md), at exactly these survivor settings the new six may be any mixed word of parity \(1-q\) in a missing word.

Two fresh siblings can always exchange opposite letters at a suitable mixed setting. A survivor from k may meet a given fresh name exactly if X contains z and \(z+e_k\). Indeed that old letter and no other can change while the new parity switches, and the five other fresh letters can be kept mixed. Within a surviving group an opposite-letter exchange needs an intermediate weight, or two equal letters can move the weight by two. Between two surviving groups one needs simultaneous unit changes in the two weights. This checks all old eligibility and verifies a complete part of size \(d+1\) containing the new six. It needs no supplied rule for splitting. No reversal across earlier parts can pass, by fixed part parity. The [executable arithmetic](degrees.py) and [all pair types](degrees.txt) use these tests.

| Part | Group sizes | Number of first pairs by fresh partner count d | h |
| --- | --- | --- | --- |
| AB | 3,5,6 | 3 at 5, 33 at 15, 55 at 17 | 513/7735 |
| AA | 2,6,6 | 24 at 11, 36 at 15, 31 at 17 | 5989/85085 |
| BB | 4,4,6 | 91 at 17 | 1/17 |
| R0 | 6,6,6,6 | 276 at 27 | 1/27 |
| R1 | 4,6,6,6 | 231 at 25 | 1/25 |

For example, inside the triple of AB there are three first pairs. For equal fillings 00 and 11 the one remaining letter would have to differ from both values. Only opposite fillings work. Every missing word then has even parity on the fresh six. None of those six can meet an old name. Each has just five partners. In contrast, a pair from the mixed four of BB leaves two places that can be kept opposite, so both kinds of filling can occur. The table accounts also for reversals elsewhere, including those touching the exempt group.

## The two sums

With \(K=30/(4984\cdot4988)\) and \(C=24/27+137\cdot22/25\), the full probabilities are
\[
\begin{aligned}
 D_L &= K(C+14\cdot139 h_{AA})=\frac{2524141}{8093990190},\\
 D_R &= K(C+14(27h_{AB}+112h_{BB}))=\frac{2968009}{10301442060},\\
 D_L-D_R&=\frac{179325}{7554390844}>0.
\end{aligned}
\]
Only the subtraction cancels C. The proposed three-type reduction is exact for the difference. The probabilities are about 0.0311854% and 0.0288116%. Each of the two ordered second payers has a uniform marginal because all parts have complete menus. Consequently exactly one fresh payer has probability \(12/4988-2D\). This is an independent identity to test against a full record calculation.

A different weighting that is uniform on all unordered legal pairs would favor larger parts in the first draw and give a different second denominator. Neither the frequency of the initial histories nor their preparation enters these conditional-on-opening calculations. No intervention or survival conditioning is used. The two-payment event distinguishes the anonymous laws, ending this test before three payments. This disproves predictive sufficiency of the total even with the entire immediate menu supplied. The [indexed reading](../COMMON-SETTING-20261215-001/inverse.md) already distinguishes these relations and recovers them under the fixed law. There is no counterexample here to that theorem and no evidence that growth computes the count.

**Reproduction.** From the root, with assertions enabled, run the following. The largest part trial (R0, two payers in its first group) took 0.01 seconds. Allowing twice this time per type with extra margin for the 38 types gave two seconds. The full run took 0.03 seconds, 11,792 KiB peak.

~~~sh
r=research/GROWN-PERMISSION-20261215-001
prlimit --as=536870912 -- python3 -B "$r/degrees.py" | cmp - "$r/degrees.txt"
~~~
