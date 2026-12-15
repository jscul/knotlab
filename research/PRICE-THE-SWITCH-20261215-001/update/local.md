# The complete relation on a tree of local counts

[Question](../plan/prices.md) · [Recovering all words by counts](counts.md) · [The direct update](direct.md)

Here is a way to avoid listing the partitions of the direct update. Use any exact presentation of the minimum words by a forest of local counts of the kind justified in the exchange proof. Each tree has available names at leaves. At an internal node v exactly \(q_v\) of its incident positions must be selected. The two selections on each internal link are opposite. A leaf is selected at its node exactly when the word has a 1 there. A word belongs to M exactly when these conditions can be met. Eliminate links fixed in every minimum word first, splitting at those links and decreasing the local quota by the fixed selected end. All remaining internal links can take both values. Every leaf also takes both values by [minimum witnesses and eligibility](../../KEEP-THE-BLOCK-20261215-001/scale/recover.md#what-it-gives-growth). Keep one tree per factor, with no fixed position. An internal node of degree t has \(1\le q_v<t\). A tree with d internal nodes contributes \(\sum_v q_v-(d-1)\) ones to every minimum word.

Consider any node v. The leaves split into branches A at its incident positions, using just the tree containing v. Put \(l_A=\min_{B\in M}|B\cap A|\). For a proposed set X of ones evaluate **two bits** at that position,
\[
              x_A=(|X\cap A|-l_A)\bmod 2,\qquad
              y_A=(|A\setminus X|-l_A)\bmod 2.
\]
For leaves this is the ordinary pair 10 or 01. The value of \(|B\cap A|\) for any minimum B is \(l_A\) plus the selected bit at v. Indeed sum the requirements on the far side, subtract one per internal link there and subtract the selection at the far end of the linking position. Both choices occur. Thus at v the total number of ones in that tree for a minimum is \(\sum_A l_A+q_v\).

**Exact test.** At every node require
\[
       \sum_A x_A\ge q_v,\quad
       \sum_A y_A\ge q_v,\quad
       \sum_A x_A\equiv\sum_A y_A\equiv q_v\pmod 2 .
\]
The word X is missing exactly when it passes throughout the forest. These arithmetic checks compute the entire relation regardless of the history that originally supplied the forest.

## Necessity

Each tree has fixed total on M, so by the [fixed-count rule](counts.md) the parity equations hold. At v all incident branches have count range one. If fewer than \(q_v\) of the x bits were positive, the zero branches could not attain their low counts simultaneously on a minimum word, as even saturating the remaining positions would fall short of \(q_v\). This contradicts test 2 of the [same rule](counts.md). Apply it also to the complement to obtain the second inequality.

## Sufficiency

At the two ends of any internal link the x bits are opposite and so are the y bits. In fact the two low counts sum to the minimum total of the tree less one. The parity equations at any one node put its minimum total and each proposed count at the same parity.

At node v write \(n_{ij}\) for the number of positions carrying the pair \(ij\). There are
\[
            n_{11}+\min(n_{10},n_{01})\ \ge\ q_v
\]
disjoint choices giving binary sum 11, either a position with 11 or two positions with 10 and 01. Choose \(q_v\) such sets. Put every leftover position on the first set. The total parity conditions make the sum of the leftovers 00. We have partitioned all positions at each node into sets each of binary sum 11.

Join the corresponding sets at the two ends of each internal link. Splitting a tree's vertices in this way cannot create a cycle, so each resulting component with t local sets has exactly \(t-1\) internal links. Summing its bit pairs subtracts 11 per link. Its leaves therefore give total 11. In particular there are leaves, with odd numbers both in X and outside X. Each resulting class has even size. There are exactly \(k=N/4\) classes because each glued link decreased the number of local sets by one.

Every independent choice of one leaf in each class gives a minimum word. In each component select at each local set the position towards the one chosen leaf. This gives opposite selections across links, one per local set and therefore exactly \(q_v\) at each original node. It follows from [minimum-word reconstruction](../../KEEP-THE-BLOCK-20261215-001/scale/recover.md) that X is missing. This proves sufficiency, including the case of different presentations of the same collection M.

## Using the test

Given such a forest, both bits can be obtained on each link by summing on one side and using the opposite bits on the other side, or by one traversal and the total parity test. The work to test a proposed word is linear in the number of positions with ordinary counts fitting in a word of memory. To decide the one-fresh case after paying a,b, test this rule at the old minimum B extended by a,b. The two-fresh case needs only old minimum membership. This decides membership of one proposed minimum word, given the forest. Listing the minimum words, constructing the forest from an unknown observation, and updating the forest after an arbitrary birth are distinct costs.
