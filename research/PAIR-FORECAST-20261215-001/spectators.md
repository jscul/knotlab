# Including every other offer

This calculation supplies absolute probabilities for the two constructions, including the probability of the event selected. The separation itself needs only the common positive factor and differences in two small parts. See [prices](prices/), [construction](build/) and [exact fractions](spectators.json). All words in the following calculations are **missing** words.

## Earliest replacement

At the opening write \(N\) for the entire population and \(Q=N/2\). If all opening names are spent by the next Q payments, every one of these payments spends two opening names. An unordered pair in a current part of size c costs \(2/[(N+4t)(c-1)]\) at the t-th step, counting t from zero, even if most of its rivals would break the event E. Parts never join each other. All descendants of one opening part are treated as that part's family in the calculation. The process needs no family labels.

For a part of size \(2q\), sum the products of \(2/(c-1)\) over all its possible local orders spending only opening names, through q payments. Divide by \(q!\) and call this W. Every choice of orders in the different parts can be interleaved in \(Q!/\prod q!\) ways. Thus
\[
 P(E)=\frac{Q!}{\prod_{t=0}^{Q-1}(N+4t)}\prod W .
\]
This also proves independence of local orders under conditioning, with each weighted by its own product and normalized by \(q!W\). Conditioning on a capable old-only pair locally instead would give the wrong answer. [Special parts](prices/results.json) and [all other parts](spectators.py) are calculated separately.

## Local recurrence for the common parts

The initial common parts consist of free letters and disjoint mixed groups subject to one total parity p. Their specifications are a mixed-even six, two free letters with three mixed sixes at even total, and one free letter with mixed groups of sizes 3, 5, 5, 6, 6 at even total. The last one has 26 members. These parts are identical on both sides, down to their entire missing predicates.

Every fresh six U produced during the shortest replacement gap stays untouched. It must mix and its bit \(a_U=1+p(U)\) fixes the parity of the two old letters spent. At fixed surviving old letters and fresh groups, the simultaneous missing test requires **every** orientation of each such pair to satisfy the earlier requirements. This follows by iterating the two-completion operation on disjoint pairs. The total parity of remaining letters plus the sum of these bits must equal p. An original mixed group is safe exactly when its remaining old letters mix or at least one of its already paid internal pairs has bit one. Indeed a split pair with one member in the group can always be oriented to continue a proposed constant there. So can each internal pair with bit zero. To disprove the universal test it suffices to make just that group constant. There is no need to arrange simultaneous failures.

Record a group as (r,k), the number of remaining old letters and already paid internal pairs. Keep the number of remaining original free letters too. The following claims identify the denominator for every possible next old pair.

* At (2,0) the two letters must be opposite and form a separate part. Their payment gives a mixed-even six. With \(r<2,k=1\) the single internal issue is likewise forced to have bit one, hence is a separate mixed-even six. There is no reached case \(r<2,k=0\), since the last opposite pair cannot pay outside.
* Every remaining variable belongs to a flexible set of letters and bits. This can be one unrestricted letter, one cross-pair bit, or a group's remaining letters and internal bits after the preceding removals. Each such variable can change alone in the local condition before imposing global parity. With no internal bits and at least three letters leave the others mixed. With at least two bits keep another one set when changing a bit. With just one bit and at least two letters leave them mixed when changing the bit. To change a letter in the presence of bits, set one bit. A fresh issue bit can always be changed by flipping any specified member with the other five mixed.
* Given two different such sets, any specified variable in each can therefore change together at some allowed total parity setting of the missing predicate. Either direction of the first local change gives a choice of starting parity. Hence every cross is possible. By the [complete-part theorem](../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md#why-the-physical-menus-are-disjoint-complete-menus) there is just one remaining part if there are at least two flexible sets. There are at least two for the 20 and 26. With two or more cross payments this follows from their untouched sixes. With at most one, each original six still supplies a flexible set. It cannot have reached (2,0) or \(r<2,k\le1\) by losing at most one member outside. The 20 and 26 each start with at least two sixes. Count a payment of two free letters as a cross. In the standalone six the initial, once-paid and twice-paid old members can all meet each other and every earlier issued slot. At (4,1) leave three old letters mixed for a cross, at (2,2) keep the other internal bit set, and fit total parity with the remaining letters. This suffices for its old-pair denominators.

Thus at local step t the main size is \(2q+4t-2b-6h\), where b counts the separated old pairs and h the forced issues. Sum the exact weights for a payment of two opening names. Inside one class of size r use multiplicity \(\binom r2\), across two classes r and u use \(ru\). Exclude crosses involving a separate pair. Its own denominator is one. Remove the two letters and increase k only for a payment inside an original mixed group. Sorting the group records merges equal future calculations. This is the recurrence in [the checker](spectators.py). It permits no knowledge of a future result when choosing the denominator.

## A single yes or no on the actual tape

Let D mean that both paid members of the second observed meeting came from the first observed issue. With population M when observation begins write
\[
 P(D)=\frac{30}{M(M+4)}
       \sum_{\{i,j\}\ {\rm offered}}\frac{2}{d_i\,d'_{ij}} ,
\]
where \(d_i\) is the number of partners of i and \(d'_{ij}\) is the number of partners of one new slot after the indicated payment. The sum is additive over families. At the opening in these common parts a single on a triple releases a pair, a double there sends the issue into its own six and other payments put the issue in the full enlarged part. This follows from the same local cases above. At the end of E use \(M=3N\) and average the family contributions over their actual conditional weights.

For the final score the missing predicate on q intact issues reduces to an array of q bits of total parity p. Each earlier group requires a one in at least one of its k internal bits. The other bits are unrestricted. At this stage no original letters remain. Two slots can meet when some allowed setting of this bit array also admits toggling the bits of the two slots together, canceling repeated indices. To count a possible partner z of a fresh slot after spending x,y require all four settings given by the original and the toggles xy, xz and yz. Indeed the two original completions differ by xy. Changing z with one new slot reverses their required parity and selects the other two completions. Intact groups permit these simultaneous tests since at most three of six slots are specified and the others can ensure mixing with either parity. Add five other new slots. This evaluates the formula without enumerating all words on 78 letters.

## Results

These probabilities are conditional on the indicated reached opening. Within each comparison, N, B, prices, observation and cut are identical. [Exact joint and conditional probabilities](spectators.json) · [Independent audit](audit/turnover.md)

| Two special part sizes | Allocation of triples | N | Immediate D | E at earliest cut | D given E |
| --- | --- | ---: | ---: | ---: | ---: |
| 6 and 8 | 0 and 2 | 264 | 0.006207311762 | \(1.96378\,10^{-142}\) | 0.002114728554 |
| 6 and 8 | 1 and 1 | 264 | 0.006212052772 | \(1.92972\,10^{-142}\) | 0.002114728554 |
| 8 and 8 | 0 and 2 | 304 | 0.005441613636 | \(6.86317\,10^{-165}\) | 0.001828632253 |
| 8 and 8 | 1 and 1 | 304 | 0.005432102592 | \(6.71340\,10^{-165}\) | 0.001829544286 |

The last two rows have \(P(E)\) ratio \(701688/686375\) and exact difference in conditional D of \(-1/1096452\). The corresponding selection ratio for the first two is \(173/170\). Their conditional D difference is exactly zero. The post-replacement equality in that case holds for the entire future by the product calculation in the pricing proof. These are existence checks under a very low probability conditioning event at these particular ranks under the stated weighting.

**Cost and reproduction.** A pilot through four steps for the 20 and 26 and a terminal price took 0.036 seconds together with a complete six. The largest pilot layer had 332 records. Even allowing 100 times as many records for each later step and dozens of final score arrays suggested a run of seconds. The complete recurrence peaked at 1,013 records and took about half a second with a 512 MiB cap. Run from the repository root after the small-parts replay.

~~~sh
prlimit --as=536870912 python3 -B research/PAIR-FORECAST-20261215-001/spectators.py | cmp - research/PAIR-FORECAST-20261215-001/spectators.json
~~~
